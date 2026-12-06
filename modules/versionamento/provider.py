"""Vector data provider `dsgversioning`: one dataset of a repository served by DSG Versioning.

SAP 3.0 (contrato-sap.md, seção 7): portado de
`versionamento/qgis_plugin/dsg_versioning_qgis/provider.py` com o cache local e
o canal DSGP/1 intactos. O que mudou: o cliente fala com o repasse do SAP
(`<servidor SAP>/api/versionamento/servico`) com o token do SAP e sem `actor`
(o SAP põe o `X-Dsg-Actor`); o endereço da camada passa a ser lido pelo
`QgsDataSourceUri` do QGIS, com `schema` e `table` da camada do pacote, para
que `dataProvider().uri().schema()/table()` casem a camada como numa do
PostGIS (o formato antigo de `make_uri` continua aceito na leitura); as
mensagens falam do SAP, não do painel antigo.

D024: at headquarters QGIS never writes to the database. A layer of this
provider reads and edits a server-side activity clone through the service
API, never the storage.

Reading. A local SQLite cache with an R*Tree answers every feature request
(extent, fid list and attribute subset pushed down to SQL). Opening reads
only the extent and the count of the class; an iterator with a filter
rectangle loads that region (GET /features with `bbox`, without the map
preview), a request without rectangle loads the whole class once, and fid
requests use what is cached (read back by identity when a reload dropped
them). Loaded regions belong to one generation; a page read at another
generation that this session's own saves do not explain (the RepositoryState
chain) invalidates the cache, keeping the dsg_id -> fid table so fids stay
stable. Loading is serialized by a lock because iterators run on render
threads. The cache is a read copy at one generation: edits go to the service
when the edit buffer is saved and never stay only here.

Layer filter (setSubsetString, SAP Operador 4.1.0). The SAP Operador filters
the review layers by subphase with a QGIS expression. The service filters by
rectangle and identity only, so the reading is the same with or without a
filter (regions, DSGP/1 pages, the cache) and the expression is evaluated
over what the cache returns (SubsetIterator); the count of what passes it is
kept per generation. The filter goes in the `sql` key of the address, as
PostGIS keeps it, so a saved project reopens the layer filtered.

Saving (D026: a save is one service write). The beforeCommitChanges hook
plans the whole edit buffer (changed attributes and geometries, added and
deleted features), validates it locally (identity, types, geometry type, Z,
GEOS validity) and sends ONE POST /features with the generation this layer
saw: the service writes all of it in one transaction or nothing. The
provider write methods QGIS calls next only confirm (and give added features
their fids). Without the hook, each write call is its own batch.

Size (teto de vértices, decisão do chefe de 2026-12-05). A geometry above the
ceiling the service announces (`limits.geometry_vertices`, `geometry_bytes`)
is refused here, with the instruction to split the feature. When the service
announces `save_wkb`, each geometry travels as its WKB in base64
(`geometry_wkb`: 16 MB instead of 40 MB of GeoJSON for a million vertices),
and a batch above one request of the service (`limits.body_bytes`, and
`batch_operations` operations) goes in parts. With `save_parts` (decision of
2026-12-05, all or nothing with resumption) every part carries the same
request_id and `part: {index, count}`: the parts wait in the service's area
and the clone changes only with the last one, in one transaction; a refused
part refuses the whole save with today's message, and nothing was written.
Before the first part, the bodies of every part go to the QGIS profile with
the pending record: a QGIS that dies between parts finishes the save when the
activity opens again (`check_pending_saves`), sending only the parts the
service lacks, with the same keys, and tells the operator. Without
`save_parts` (an older service), each part is its own save chained on the
generation of the previous; a refused part stops the rest, and the message
says what was written. A read
that fails is shown in the message bar (`events.readFailure`), never only in
the log: the layer does not empty in silence.

The batch carries a request_id that is stable for the same content: saving
again after a lost response (the edit buffer and the generation seen
unchanged) repeats the key, and the service answers the original result
instead of writing twice. The key is forgotten once a response arrives.

The service must declare the capabilities of compat.REQUIRED_CAPABILITIES;
a layer of a service that lacks one does not open, and says which.

Undo (D026, `undo_last_save`): POST /undo undoes the last save of a live
clone; the cache is read again afterwards. The undo names the save it undoes
(`revision`, capability `undo_target`, `undo_save`), and the save named by an
undo left without answer is kept on disk and sent again by the next undo: if
the first one landed, the service answers its receipt (`replayed`) instead of
undoing the save before.

Repository model (`repository_model`, model.py). When the repository carries
a model, the fields of the layer take from it the labels of the codes the
class accepts (ValueMap editor widget), the default values of a new feature,
the maximum length and the integer ranges; a real of 4 bytes in the source
base is shown and saved as such. The validation of the edit buffer applies
the rules of the model with the codes of the service, and a refusal of the
service (`violations`) is kept per feature and field in `last_violations`.
Without the capability or without a model nothing changes.
"""
import atexit
import base64
from dataclasses import dataclass,field
from datetime import datetime,timedelta,timezone
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import threading
import time
from urllib.parse import parse_qsl
from uuid import uuid4
import weakref

from qgis.PyQt.QtCore import QObject,QTimer,pyqtSignal
from qgis.core import (Qgis,QgsAbstractFeatureIterator,QgsAbstractFeatureSource,QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,QgsCsException,QgsDataProvider,QgsDataSourceUri,QgsEditorWidgetSetup,QgsError,QgsExpression,
    QgsExpressionContext,QgsExpressionContextUtils,QgsFeatureIterator,QgsFeatureRequest,
    QgsField,QgsFieldConstraints,QgsFields,QgsGeometry,QgsMessageLog,QgsProject,QgsProviderMetadata,QgsProviderRegistry,
    QgsRectangle,QgsVectorDataProvider)
from qgis.PyQt.QtCore import QMetaType

from .client import REQUEST_REUSED,Client,ServiceError,check_url,query,refusal_message
from . import compat
from . import model as model_rules
from . import values

PROVIDER_KEY='dsgversioning'
PAGE_LIMIT=500
ID_FIELD='dsg_id'
CACHE_DIRECTORY=Path(tempfile.gettempdir())/'sap_versionamento_qgis'
LOAD_ATTEMPTS=3
# Identities per GET /features?ids=... when refreshing after a save (the
# service accepts up to 1000; the URL stays short with fewer).
REFRESH_CHUNK=200
# Value QGIS keeps in a ValueMap for "no value" (QgsValueMapFieldFormatter::NULL_VALUE).
VALUE_MAP_NULL='{2839923C-8B7D-419E-B84B-CA2FE9B80EC7}'
INT32_MIN=-(2**31); INT32_MAX=2**31-1


# Connections -------------------------------------------------------------------
# The token lives only here, in memory, registered by the plugin when it
# connects. The layer URI (saved in projects) carries service, repository and
# dataset, never the token. SAP 3.0: the token is the SAP's own (a function,
# read at each request) and there is no actor: the SAP sets X-Dsg-Actor.

LOG_TAG='SAP Versionamento'
NOT_CONNECTED=' Entre no plugin do SAP com seu usuário: o token não é gravado no projeto.'

# Camada SÓ PARA VER (decisão do chefe da DGEO de 2026-12-03, "Abrir Atividade
# do Operador" no SAP Gerente): o parâmetro `somente_leitura=1` do endereço
# tira do provedor as capacidades de edição, a camada fica só de leitura no
# QGIS e acompanha a geração do clone enquanto o operador salva. O servidor
# também recusa a escrita do gerente no clone de outro (repasse.js).
READ_ONLY_PARAM='somente_leitura'
READ_ONLY_REFUSAL=('Camada aberta só para ver ("Abrir Atividade do Operador"): o clone é do operador, e nada se grava '
                   'nele por aqui. Para corrigir, pause a atividade ou transfira-a.')
# Intervalo, em milissegundos, da conferência da geração das camadas só para
# ver: um GET /status por repositório a cada volta, não um por camada.
FOLLOW_INTERVAL_MS=10000


class Connection:
    def __init__(self,url,token,actor=None,reauth=None):
        self.client=Client(url,token,reauth)
        self._actor=actor
        self._capabilities=None
        self._lock=threading.Lock()
        # Models of the repositories of this service, one download per digest.
        self.models=model_rules.Models()

    def actor(self):
        """'' in the SAP: the identity of a write is the login of the token (X-Dsg-Actor)."""
        value=self._actor() if callable(self._actor) else self._actor
        return (value or '').strip()

    def capabilities(self):
        """Capabilities the service declares in /api/info. A service that
        lacks one this plugin needs is refused (compat.refusal)."""
        with self._lock:
            if self._capabilities is None:
                info=self.client.request('/info')
                refused=compat.refusal(info)
                if refused: raise ValueError(refused)
                self._capabilities=frozenset(info.get('capabilities') or [])
                self._limits=dict(info.get('limits') or {})
            return self._capabilities

    def limits(self):
        """Limits the service announces in /api/info (D044), {} when it announces none."""
        self.capabilities()
        return getattr(self,'_limits',{})

    def repository_model(self,repo):
        """(model document or None, required fields per class) of `repo`;
        (None, {}) when the service does not declare the model."""
        if model_rules.CAPABILITY not in self.capabilities(): return None,{}
        return self.models.repository(self.client,repo)

    def rules(self,repo,spec):
        """Rules of the class `spec` in `repo`, or None without model."""
        document,required=self.repository_model(repo)
        if document is None: return None
        return model_rules.class_rules(document,required,spec)


_connections={}
_connections_lock=threading.Lock()


def register_connection(url,token,actor=None,reauth=None):
    connection=Connection(url,token,actor,reauth)
    with _connections_lock:
        previous=_connections.get(connection.client.url)
        # The models are immutable and identified by digest: connecting again keeps them.
        if previous is not None: connection.models=previous.models
        _connections[connection.client.url]=connection
    return connection


def widget_setup(spec,rules):
    """Editor widget the model asks for a field: the labels of the codes the
    class accepts, or the range of an integer; None when it asks nothing."""
    if rules is None: return None
    rule=rules.rule(spec['name'])
    if rule.get('list'): return None
    codes=rules.codes(spec['name'])
    if codes is not None:
        entries=[{label:str(code)} for code,label in codes]
        if spec.get('nullable') is not False: entries.insert(0,{'(sem valor)':VALUE_MAP_NULL})
        return QgsEditorWidgetSetup('ValueMap',{'map':entries})
    if spec['kind']=='integer' and ('min' in rule or 'max' in rule):
        low=rule.get('min',INT32_MIN); high=rule.get('max',INT32_MAX)
        if INT32_MIN<=low<=high<=INT32_MAX:
            return QgsEditorWidgetSetup('Range',{'Min':int(low),'Max':int(high),'Step':1,'Style':'SpinBox','AllowNull':spec.get('nullable') is not False})
    return None


def connection_for(url):
    with _connections_lock: return _connections.get(check_url(url))


def make_uri(service,repo,dataset,schema='',table=None,subset='',read_only=False):
    """Address of a layer in the key='value' form QgsDataSourceUri reads:
    `service`, `repo` and `dataset` for the provider, `schema` and `table`
    (the layer of the SAP package) for whoever matches layers by
    `dataProvider().uri().schema()/table()`, and the layer filter
    (setSubsetString) in `sql`, as PostGIS keeps it, so a saved project
    reopens the layer filtered. `read_only` adds `somente_leitura=1`: the
    layer opens without edit capabilities (and a saved project reopens it so)."""
    uri=QgsDataSourceUri()
    uri.setDataSource(str(schema or ''),str(table or dataset),'',str(subset or ''))
    uri.setParam('service',check_url(service))
    uri.setParam('repo',str(repo))
    uri.setParam('dataset',str(dataset))
    if read_only: uri.setParam(READ_ONLY_PARAM,'1')
    return uri.uri(False).strip()


def _is_true(value):
    return str(value or '').strip().lower() in ('1','true','sim','yes')


def parse_uri(uri):
    """Parts of a layer address: the QgsDataSourceUri form of make_uri, or the
    former urlencoded form (service=...&repo=...&dataset=..., never with spaces)."""
    text=str(uri or '').strip()
    if ' ' in text:
        source=QgsDataSourceUri(text)
        parts={'service':source.service() or source.param('service'),'repo':source.param('repo'),
               'dataset':source.param('dataset'),'schema':source.schema(),'table':source.table(),
               'subset':source.sql(),'read_only':_is_true(source.param(READ_ONLY_PARAM))}
    else:
        parts=dict(parse_qsl(text,keep_blank_values=True))
        parts['read_only']=_is_true(parts.pop(READ_ONLY_PARAM,''))
    missing=[key for key in ('service','repo','dataset') if not parts.get(key)]
    if missing:
        raise ValueError('Endereço de camada do versionamento incompleto: falta '+', '.join(missing)+'.')
    parts['service']=check_url(parts['service'])
    parts.setdefault('schema','')
    parts['subset']=str(parts.get('subset') or '').strip()
    if not parts.get('table'): parts['table']=parts['dataset']
    return parts


class RepositoryState:
    """Generations this QGIS session produced in one repository.

    The API generation is repository-wide: saving one layer changes the
    generation every other layer of the same activity saw. Each successful
    write records `before -> (after, dataset, writer)`; a layer can follow
    the chain from the generation its cache was read at while the steps were
    writes by other layers to other datasets, which cannot have changed its
    features. A foreign write leaves no step, so the service still refuses
    the layer as stale."""
    LIMIT=100000

    def __init__(self):
        self.lock=threading.Lock()
        self.transitions={}

    def record(self,before,after,dataset,writer):
        with self.lock:
            if len(self.transitions)>=self.LIMIT: self.transitions.clear()
            self.transitions[before]=(after,dataset,writer)

    def follow(self,generation,dataset,writer):
        with self.lock:
            seen=set()
            while generation in self.transitions and generation not in seen:
                seen.add(generation)
                after,step_dataset,step_writer=self.transitions[generation]
                if step_dataset==dataset and step_writer!=writer: break
                generation=after
            return generation


_repositories={}


def repository_state(service,repo):
    with _connections_lock:
        return _repositories.setdefault((service,repo),RepositoryState())


class ProviderEvents(QObject):
    """Save outcomes for the plugin: (layer source, kind, message).

    kind is 'stale' (the activity changed in the service; reload), 'refused'
    (the service refused the save), 'local' (refused before any write) or
    'saved'.

    `pendingSave` (repositório, situação, mensagem) diz, ao reabrir a
    atividade, se o salvamento que ficou sem resposta (QGIS fechado depois
    do envio) chegou ao serviço: situação 'chegou', 'nao_chegou' ou
    'indeterminado' (`check_pending_saves`).

    `readFailure` (fonte da camada, mensagem): uma leitura pelo serviço que
    falhou (decisão de 2026-12-05). Antes ia só ao log, e a camada ficava
    vazia sem aviso; o painel a mostra na barra de mensagens."""
    saveReport=pyqtSignal(str,str,str)
    pendingSave=pyqtSignal(str,str,str)
    readFailure=pyqtSignal(str,str)


events=ProviderEvents()


# Edição sobre geração vencida -------------------------------------------------------
# Depois de "Recarregar camada" (a atividade mudou no serviço), o salvamento
# aplica os campos que o buffer mudou sobre o estado relido. Quando o serviço
# também mudou um desses campos desde a leitura em que o operador editou, o
# último a salvar venceria em silêncio: o provedor lista as sobreposições e
# pede a decisão a quem a interface registrou aqui (`set_overlap_decider`,
# painel.SaveReports). A função recebe (nome da camada, [sobreposições]) e
# devolve OVERLAP_KEEP_MINE, OVERLAP_TAKE_SERVER ou None (cancelar). Sem quem
# decida, o salvamento é recusado com a lista: nunca sobrescreve calado.
OVERLAP_KEEP_MINE='mine'
OVERLAP_TAKE_SERVER='server'
GEOMETRY_KEY='$geometry'
_overlap_decider=None


def set_overlap_decider(callback):
    global _overlap_decider
    _overlap_decider=callback if callable(callback) else None


def state_value(state,name):
    """Valor de um campo (ou da geometria, `$geometry`) num estado `{id, properties, geometry}`."""
    if state is None: return None
    if name==GEOMETRY_KEY: return state.get('geometry')
    return (state.get('properties') or {}).get(name)


def same_value(left,right):
    """Igualdade de dois valores da API como texto canônico (o lexema do número vale)."""
    return values.dumps(left)==values.dumps(right)


def overlap_text(overlaps,limit=12):
    lines=[]
    for item in overlaps[:limit]:
        field_name='geometria' if item['field']==GEOMETRY_KEY else item['field']
        lines.append('feição '+item['id']+', '+field_name)
    more=len(overlaps)-limit
    return '; '.join(lines)+(' e mais '+str(more) if more>0 else '')


# Salvamento sem resposta (QGIS fechado depois do envio) ----------------------------
# Antes de mandar o POST /features, o provedor grava um registro pequeno no
# perfil do QGIS: repositório, classe, request_id, o resumo SHA-256 do pedido,
# a geração esperada e as identidades de cada operação. Qualquer resposta do
# serviço (gravou ou recusou) apaga o registro; só a falta de resposta o deixa.
# Ao reabrir a atividade (`check_pending_saves`), o registro que sobrou é
# conferido no serviço, e o operador sabe se o salvamento chegou antes de
# redesenhar (uma feição redesenhada ganharia identidade nova e duplicaria a
# que chegou). Repetir o mesmo pedido, mesmo noutra instância do provedor,
# reusa o request_id do registro: o serviço responde o resultado guardado em
# vez de gravar duas vezes. O registro não leva estado de feição.
PENDING_DIRECTORY=None
PENDING_ENV='SAP_VERSIONAMENTO_PENDENTES'
BRASILIA=timezone(timedelta(hours=-3))


def pending_directory():
    if PENDING_DIRECTORY is not None: return Path(PENDING_DIRECTORY)
    override=os.environ.get(PENDING_ENV)
    if override: return Path(override)
    try:
        from qgis.core import QgsApplication
        base=Path(QgsApplication.qgisSettingsDirPath())
    except Exception:
        base=CACHE_DIRECTORY
    return base/'sap_versionamento'/'salvamentos_pendentes'


def _repo_tag(service,repo):
    return hashlib.sha256((check_url(service)+'|'+str(repo)).encode('utf-8')).hexdigest()[:20]


def _pending_path(service,repo,request_id):
    return pending_directory()/(_repo_tag(service,repo)+'-'+hashlib.sha256(str(request_id).encode('utf-8')).hexdigest()[:16]+'.json')


def write_pending(service,repo,record):
    """Grava o registro antes do envio (escrita atômica). False quando o disco recusa: o salvamento segue."""
    path=_pending_path(service,repo,record['request_id'])
    try:
        path.parent.mkdir(parents=True,exist_ok=True)
        temporary=path.with_suffix('.tmp')
        temporary.write_text(json.dumps(record,ensure_ascii=False),encoding='utf-8')
        os.replace(temporary,path)
        return True
    except OSError as error:
        QgsMessageLog.logMessage('Registro do salvamento em andamento não gravado: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
        return False


def _pending_parts_dir(service,repo,request_id):
    return _pending_path(service,repo,request_id).with_suffix('.partes')


def write_pending_parts(service,repo,record,texts):
    """Salvamento em partes (save_parts): o corpo de cada parte, como vai ao serviço,
    numa pasta ao lado do registro, e o registro por último (o registro só existe
    com a cópia completa). False quando o disco recusa: o salvamento segue, mas sem
    como concluir sozinho se o QGIS morrer no meio."""
    import shutil
    directory=_pending_parts_dir(service,repo,record['request_id'])
    try:
        if directory.exists(): shutil.rmtree(directory)
        directory.mkdir(parents=True)
        for index,text in enumerate(texts,start=1):
            temporary=directory/(str(index)+'.tmp')
            temporary.write_text(text,encoding='utf-8')
            os.replace(temporary,directory/(str(index)+'.json'))
    except OSError as error:
        QgsMessageLog.logMessage('Cópia das partes do salvamento não gravada: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
        shutil.rmtree(directory,ignore_errors=True)
        return False
    return write_pending(service,repo,record)


def pending_part_texts(service,repo,record):
    """Os corpos das partes de um registro de salvamento em partes, na ordem; None sem a cópia completa."""
    directory=_pending_parts_dir(service,repo,record['request_id'])
    try: return [(directory/(str(index)+'.json')).read_text(encoding='utf-8') for index in range(1,int(record['partes'])+1)]
    except (OSError,ValueError,TypeError,KeyError): return None


def drop_pending(service,repo,request_id):
    import shutil
    try: _pending_path(service,repo,request_id).unlink()
    except OSError: pass
    shutil.rmtree(_pending_parts_dir(service,repo,request_id),ignore_errors=True)


# Desfazer sem resposta (J5b, decisão do chefe de 2026-12-05) -----------------------
# O desfazer NOMEIA o salvamento que desfaz (`revision`, capability `undo_target`):
# o alvo é o `undoable` de GET /saves, gravado no perfil do QGIS antes do envio.
# Qualquer resposta do serviço o apaga; só a falta dela o deixa, e o próximo
# desfazer (do painel ou do provedor, nesta ou noutra sessão do QGIS) leva o MESMO
# alvo: se o primeiro chegou, o serviço responde o recibo dele (`replayed`) e não
# desfaz o salvamento anterior. Antes, a repetição relia a geração e desfazia
# outro salvamento. Um salvamento novo aceito apaga o alvo guardado: o próximo
# desfazer é o do que acabou de ser salvo.
UNDO_CAPABILITY='undo_target'


def _pending_undo_path(service,repo):
    # Fora do padrão `<tag>-*.json` dos salvamentos sem resposta.
    return pending_directory()/(_repo_tag(service,repo)+'.desfazer.json')


def pending_undo(service,repo):
    """O salvamento que um desfazer sem resposta de `repo` nomeou, ou None."""
    try: record=json.loads(_pending_undo_path(service,repo).read_text(encoding='utf-8'))
    except (OSError,ValueError): return None
    if isinstance(record,dict) and str(record.get('repo'))==str(repo) and record.get('revision'):
        return str(record['revision'])
    return None


def write_pending_undo(service,repo,revision):
    path=_pending_undo_path(service,repo)
    try:
        path.parent.mkdir(parents=True,exist_ok=True)
        temporary=path.with_suffix('.tmp')
        temporary.write_text(json.dumps({'versao':1,'repo':str(repo),'revision':str(revision),'epoch':time.time()},
                                        ensure_ascii=False),encoding='utf-8')
        os.replace(temporary,path)
        return True
    except OSError as error:
        QgsMessageLog.logMessage('Registro do desfazer em andamento não gravado: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
        return False


def drop_pending_undo(service,repo):
    try: _pending_undo_path(service,repo).unlink()
    except OSError: pass


def undo_save(client,service,repo,body):
    """POST /repos/{repo}/undo nomeando o salvamento a desfazer: o de um desfazer
    que ficou sem resposta, senão o `undoable` de GET /saves. Devolve a resposta do
    serviço (com `replayed` quando o desfazer daquele salvamento já tinha chegado).
    Sem salvamento a desfazer, vai sem nome e o serviço diz por quê."""
    path='/repos/'+str(repo)
    target=pending_undo(service,repo)
    if target is None:
        target=(client.request(path+'/saves') or {}).get('undoable')
    if target:
        body=dict(body,revision=str(target))
        write_pending_undo(service,repo,target)
    try:
        result=client.request(path+'/undo',body,'POST')
    except ServiceError as error:
        # Resposta do serviço (desfez, recusou) encerra o alvo; só a falta dela o guarda.
        if getattr(error,'status',0): drop_pending_undo(service,repo)
        raise
    drop_pending_undo(service,repo)
    return result


def pending_records(service,repo):
    """Registros de salvamento sem resposta de `repo`, do mais antigo ao mais novo."""
    directory=pending_directory(); found=[]
    try: paths=list(directory.glob(_repo_tag(service,repo)+'-*.json'))
    except OSError: return []
    for path in paths:
        try: record=json.loads(path.read_text(encoding='utf-8'))
        except (OSError,ValueError): continue
        if isinstance(record,dict) and record.get('request_id') and str(record.get('repo'))==str(repo): found.append(record)
    return sorted(found,key=lambda record:record.get('epoch',0))


def pending_request_id(service,repo,digest):
    """request_id de um pedido idêntico (mesmo resumo) que ficou sem resposta, ou None."""
    return next((record['request_id'] for record in pending_records(service,repo) if record.get('digest')==digest),None)


def _counts_text(record):
    n=len(record.get('inserts') or []); m=len(record.get('updates') or []); k=len(record.get('deletes') or [])
    return str(n)+' inclusão(ões), '+str(m)+' alteração(ões), '+str(k)+' exclusão(ões)'


def _brasilia(record):
    try: moment=datetime.fromtimestamp(float(record['epoch']),BRASILIA)
    except (KeyError,TypeError,ValueError,OverflowError,OSError): return 'em data desconhecida'
    return 'em '+moment.strftime('%d/%m/%Y às %H:%M')+' (horário de Brasília)'


PENDING_KINDS={True:'chegou',False:'nao_chegou',None:'indeterminado'}
# Salvamento em partes retomado ao reabrir: o plugin mandou as partes que faltavam.
PENDING_FINISHED='concluido'


def _clock(record):
    """HH:mm (Brasília) do salvamento: o `at` do recibo do serviço, senão a hora do envio."""
    moment=None
    at=record.get('receipt_at')
    if at:
        try: moment=datetime.fromisoformat(str(at).replace('Z','+00:00'))
        except ValueError: moment=None
        if moment is not None and moment.tzinfo is None: moment=moment.replace(tzinfo=timezone.utc)
    if moment is None:
        try: moment=datetime.fromtimestamp(float(record['epoch']),timezone.utc)
        except (KeyError,TypeError,ValueError,OverflowError,OSError): return None
    return moment.astimezone(BRASILIA).strftime('%H:%M')


def pending_save_text(record,landed):
    """O aviso ao operador sobre um salvamento que ficou sem resposta."""
    clock=_clock(record)
    head='O salvamento de '+clock+' (Brasília)' if clock else 'O último salvamento'
    where=(str(record.get('dataset'))+', enviado '+_brasilia(record)+'; o QGIS fechou antes da resposta')
    counts=_counts_text(record)
    if landed is True:
        return (head+' chegou ao servidor: '+counts+'. Não redesenhe essas feições: elas já estão na camada ('+where+').')
    if landed is False:
        return (head+' não chegou: refaça essas edições. Nada dele foi gravado ('+counts+'; '+where+').')
    return ('Não foi possível confirmar se o último salvamento de '+str(record.get('dataset'))+', enviado '+_brasilia(record)+
            ', chegou ao servidor ('+counts+'). Confira as feições na camada antes de redesenhar.')


def _present_ids(client,repo,dataset,ids):
    found=set()
    for start in range(0,len(ids),REFRESH_CHUNK):
        chunk=ids[start:start+REFRESH_CHUNK]
        page=values.loads(client.request_text('/repos/'+repo+'/features'+query(
            dataset=dataset,ids=json.dumps(chunk),limit=500,map_geometry='false')))
        found.update(str(item['feature']['id']) for item in page.get('items') or [])
    return found


RECEIPT_CAPABILITY='save_receipt_read'


def receipt_landed(client,record):
    """O recibo do serviço (`GET /repos/{repo}/saves/{request_id}`, capability
    `save_receipt_read`, serviço 3.56.0; controle_acervo, service/src/save.rs
    `receipt`): 200 é o salvamento que chegou (o `at` da revisão vai para
    `record['receipt_at']`), 404 o que não chegou. Outra falha: None, e quem
    chama confere pelo método antigo."""
    from urllib.parse import quote
    try:
        answer=client.request('/repos/'+quote(str(record['repo']),safe='')+'/saves/'+quote(str(record['request_id']),safe=''))
    except ServiceError as error:
        if getattr(error,'status',0)==404: return False
        QgsMessageLog.logMessage('Recibo do salvamento não lido ('+str(error)+'); a conferência segue pela geração.',LOG_TAG,
                                 Qgis.MessageLevel.Warning)
        return None
    if isinstance(answer,dict) and answer.get('at'): record['receipt_at']=answer['at']
    return True


def pending_landed(client,record,capabilities=()):
    """True quando o salvamento chegou, False quando não chegou, None quando não há como saber.

    Com a capability `save_receipt_read`, o recibo do `request_id` responde
    (`receipt_landed`); sem ela, ou sem resposta dele, valem os sinais abaixo.
    A geração igual à esperada prova que nada foi gravado desde o envio. As
    identidades das inclusões nascem no cliente (UUID): presentes, o
    salvamento chegou (ele é atômico). Sem inclusão, o último salvamento do
    clone (`GET /saves`) lista as identidades que tocou."""
    if RECEIPT_CAPABILITY in (capabilities or ()):
        landed=receipt_landed(client,record)
        if landed is not None: return landed
    repo=str(record['repo']); dataset=record['dataset']
    status=client.request('/repos/'+repo+'/status')
    if int(status['generation'])==int(record['expected_generation']): return False
    inserts=[str(i) for i in record.get('inserts') or []]
    if inserts:
        present=_present_ids(client,repo,dataset,inserts)
        if len(present)==len(set(inserts)): return True
        return False if not present else None
    ours={(dataset,str(i)) for i in (record.get('updates') or [])+(record.get('deletes') or [])}
    if not ours: return None
    saves=client.request('/repos/'+repo+'/saves')
    undo=saves.get('undo') or {}
    listed={(item.get('dataset'),str(item.get('id'))) for item in undo.get('listed') or []}
    if ours<=listed: return True
    if record.get('deletes') and not record.get('updates'):
        present=_present_ids(client,repo,dataset,[str(i) for i in record['deletes']])
        return not present
    complete=undo.get('features') is not None and int(undo.get('features'))==len(listed)
    return False if complete and not (ours&listed) else None


SAVE_PARTS_CAPABILITY='save_parts'


def finish_parts(client,repo,request_id,texts,rounds=3):
    """Conclui um salvamento em partes (capability `save_parts`): o recibo
    (`GET /repos/{repo}/saves/{request_id}`) diz se ele já está no clone (200);
    senão, o 404 `save_staged` lista em `staged.missing` as partes que faltam na
    área de espera do serviço, e o 404 sem área (nunca chegou ou expirou), todas.
    Manda só essas, com as mesmas chaves (o corpo guardado), até a última
    responder o salvamento. Devolve (resposta do salvamento, 'chegou' quando
    nada precisou ser mandado, 'concluido' quando mandou). A recusa do serviço
    sobe como ServiceError (com status); o serviço inacessível também (sem)."""
    from urllib.parse import quote
    base='/repos/'+quote(str(repo),safe='')
    sent=False
    for _ in range(rounds):
        try:
            answer=client.request(base+'/saves/'+quote(str(request_id),safe=''))
            return answer,(PENDING_FINISHED if sent else PENDING_KINDS[True])
        except ServiceError as error:
            if getattr(error,'status',0)!=404: raise
            staged=(error.answer or {}).get('staged') if getattr(error,'code',None)=='save_staged' else None
            missing=[int(i) for i in (staged or {}).get('missing') or []] if staged else list(range(1,len(texts)+1))
        for index in missing:
            if not 1<=index<=len(texts): continue
            result=values.loads(client.request_text(base+'/features',texts[index-1],'POST'))
            sent=True
            if 'staged' not in result: return result,PENDING_FINISHED
    raise ServiceError('As partes do salvamento foram enviadas e o serviço não o concluiu; confira a camada antes de '
                       'editar de novo.')


def parts_save_text(record,outcome,detail=None):
    """O aviso ao operador sobre um salvamento em partes que ficou pela metade quando o QGIS fechou."""
    clock=_clock(record)
    head=('O salvamento em '+str(record.get('partes'))+' partes de '+clock+' (Brasília)') if clock else \
         ('O último salvamento em '+str(record.get('partes'))+' partes')
    counts=_counts_text(record)
    where=str(record.get('dataset'))+', enviado '+_brasilia(record)
    if outcome==PENDING_FINISHED:
        return (head+' foi concluído ao reabrir a atividade: o QGIS fechou no meio do envio e o plugin mandou as partes '
                'que faltavam. '+counts+' gravadas de uma vez. Não redesenhe essas feições: elas já estão na camada ('+
                where+').')
    if outcome is True:
        return (head+' chegou ao servidor inteiro: '+counts+'. Não redesenhe essas feições: elas já estão na camada ('+
                where+').')
    return (head+' não pôde ser concluído ao reabrir a atividade: '+str(detail or 'recusado pelo serviço').rstrip().rstrip('.')+
            '. Nada dele foi gravado: refaça essas edições ('+counts+'; '+where+').')


def resume_parts(connection,service,repo,record):
    """(situação, chegou, mensagem) de um salvamento em partes pendente, concluído
    agora se faltavam partes; None com o serviço inacessível (o registro fica)."""
    texts=pending_part_texts(service,repo,record)
    if texts is None:
        # Sem a cópia das partes não há como concluir: só o recibo responde.
        try: landed=receipt_landed(connection.client,record)
        except ServiceError: landed=None
        return PENDING_KINDS[landed],landed,pending_save_text(record,landed)
    try:
        answer,kind=finish_parts(connection.client,repo,record['request_id'],texts)
    except ServiceError as error:
        if not getattr(error,'status',0): return None
        return PENDING_KINDS[False],False,parts_save_text(record,False,refusal_message(error))
    if isinstance(answer,dict) and answer.get('at'): record['receipt_at']=answer['at']
    record['concluido']=kind==PENDING_FINISHED
    return kind,True,parts_save_text(record,PENDING_FINISHED if kind==PENDING_FINISHED else True)


def check_pending_saves(service,repo):
    """Confere no serviço os salvamentos de `repo` que ficaram sem resposta e
    avisa (events.pendingSave) se cada um chegou. Devolve [(registro, chegou)].
    Com o serviço ainda inacessível, o registro fica para a próxima abertura.
    O salvamento em partes que ficou pela metade é concluído aqui (`resume_parts`):
    o registro volta com `concluido` True."""
    records=pending_records(service,repo)
    if not records: return []
    connection=connection_for(service)
    if connection is None: return []
    reports=[]
    try: capabilities=connection.capabilities()
    except (ServiceError,ValueError,KeyError,TypeError): capabilities=frozenset()
    for record in records:
        if record.get('partes'):
            outcome=resume_parts(connection,service,repo,record)
            if outcome is None: continue
            kind,landed,message=outcome
            drop_pending(service,repo,record['request_id'])
            QgsMessageLog.logMessage(message,LOG_TAG,Qgis.MessageLevel.Warning if landed is not True else Qgis.MessageLevel.Info)
            events.pendingSave.emit(str(repo),kind,message)
            reports.append((record,landed))
            continue
        try:
            landed=pending_landed(connection.client,record,capabilities)
        except ServiceError as error:
            if not getattr(error,'status',0): continue
            landed=None
        except (ValueError,KeyError,TypeError):
            landed=None
        drop_pending(service,repo,record['request_id'])
        message=pending_save_text(record,landed)
        QgsMessageLog.logMessage(message,LOG_TAG,Qgis.MessageLevel.Warning if landed is not True else Qgis.MessageLevel.Info)
        events.pendingSave.emit(str(repo),PENDING_KINDS[landed],message)
        reports.append((record,landed))
    return reports


# Local read cache --------------------------------------------------------------

def _cleanup_old_caches():
    try:
        CACHE_DIRECTORY.mkdir(parents=True,exist_ok=True)
        limit=time.time()-86400
        for path in list(CACHE_DIRECTORY.glob('*.sqlite*'))+list(CACHE_DIRECTORY.glob('*.gpkg*')):
            try:
                if path.stat().st_mtime<limit: path.unlink()
            except OSError:
                pass
    except OSError:
        pass


_cleanup_old_caches()


class Cache:
    SCHEMA='''
    CREATE TABLE ids(dsg_id TEXT PRIMARY KEY, fid INTEGER NOT NULL UNIQUE);
    CREATE TABLE features(fid INTEGER PRIMARY KEY, dsg_id TEXT NOT NULL UNIQUE, feature TEXT NOT NULL, wkb BLOB,
                          minx REAL, miny REAL, maxx REAL, maxy REAL);
    CREATE VIRTUAL TABLE extent_index USING rtree(fid, minx, maxx, miny, maxy);
    '''

    def __init__(self):
        CACHE_DIRECTORY.mkdir(parents=True,exist_ok=True)
        self.path=str(CACHE_DIRECTORY/(uuid4().hex+'.sqlite'))
        self.db=sqlite3.connect(self.path,check_same_thread=False,isolation_level=None)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('PRAGMA synchronous=OFF')
        self.db.executescript(self.SCHEMA)
        self.lock=threading.RLock()

    def reader(self):
        db=sqlite3.connect(Path(self.path).as_uri()+'?mode=ro',uri=True,check_same_thread=False)
        return db

    def _fid(self,dsg_id):
        row=self.db.execute('SELECT fid FROM ids WHERE dsg_id=?',(dsg_id,)).fetchone()
        if row: return row[0]
        fid=self.db.execute('SELECT coalesce(max(fid),0)+1 FROM ids').fetchone()[0]
        self.db.execute('INSERT INTO ids VALUES (?,?)',(dsg_id,fid))
        return fid

    def _store(self,dsg_id,text,wkb,box):
        fid=self._fid(dsg_id)
        self.db.execute('DELETE FROM extent_index WHERE fid=?',(fid,))
        self.db.execute('INSERT OR REPLACE INTO features VALUES (?,?,?,?,?,?,?,?)',
                        (fid,dsg_id,text,wkb,*(box if box else (None,None,None,None))))
        if box: self.db.execute('INSERT INTO extent_index VALUES (?,?,?,?,?)',(fid,box[0],box[2],box[1],box[3]))
        return fid

    def _store_page(self,items,z):
        if len(items)>PAGE_LIMIT:raise ValueError('Página de cache excede o limite de feições.')
        for item in items:self._store(*page_row(item,z))

    def begin(self):
        self.lock.acquire(); self.db.execute('BEGIN IMMEDIATE')

    def commit(self):
        try: self.db.execute('COMMIT')
        finally: self.lock.release()

    def rollback(self):
        try: self.db.execute('ROLLBACK')
        finally: self.lock.release()

    def clear(self):
        self.db.execute('DELETE FROM features'); self.db.execute('DELETE FROM extent_index')

    def put(self,dsg_id,text,wkb,box):
        with self.lock:
            self.db.execute('BEGIN IMMEDIATE')
            try:
                fid=self._store(dsg_id,text,wkb,box)
                self.db.execute('COMMIT')
            except BaseException:
                self.db.execute('ROLLBACK'); raise
            return fid

    def remove(self,dsg_id):
        with self.lock:
            row=self.db.execute('SELECT fid FROM features WHERE dsg_id=?',(dsg_id,)).fetchone()
            if row:
                self.db.execute('BEGIN IMMEDIATE')
                self.db.execute('DELETE FROM features WHERE fid=?',(row[0],))
                self.db.execute('DELETE FROM extent_index WHERE fid=?',(row[0],))
                self.db.execute('COMMIT')

    def by_fid(self,fid):
        with self.lock:
            return self.db.execute('SELECT dsg_id,feature FROM features WHERE fid=?',(int(fid),)).fetchone()

    def by_id(self,dsg_id):
        with self.lock:
            return self.db.execute('SELECT fid,feature FROM features WHERE dsg_id=?',(dsg_id,)).fetchone()

    def count(self):
        with self.lock: return self.db.execute('SELECT count(*) FROM features').fetchone()[0]

    def extent(self):
        with self.lock:
            return self.db.execute('SELECT min(minx),min(miny),max(maxx),max(maxy) FROM features WHERE minx IS NOT NULL').fetchone()

    def close(self):
        try: self.db.close()
        except sqlite3.Error: pass
        for suffix in ('','-wal','-shm'):
            try: os.remove(self.path+suffix)
            except OSError: pass


_open_caches=weakref.WeakSet()


@atexit.register
def _close_caches():
    for cache in list(_open_caches): cache.close()


def cache_row(feature,z):
    """(dsg_id, feature text, WKB, bounds) of a feature read with `values.loads`."""
    geometry=feature.get('geometry')
    wkb=box=None
    if geometry:
        wkb=values.geojson_to_wkb(geometry,z)
        box=values.bounds(geometry)
    return str(feature['id']),values.dumps(feature),wkb,box


def page_row(item,z):
    if '_bounds' in item:
        feature=item['feature']
        return str(feature['id']),values.dumps(feature),item['_wkb'],item['_bounds']
    return cache_row(item['feature'],z)


def _contains(outer,inner):
    return outer[0]<=inner[0] and outer[1]<=inner[1] and outer[2]>=inner[2] and outer[3]>=inner[3]


class ReadCancelled(Exception):
    pass


def read_failed(source,error):
    """Uma leitura que falhou: no log e na barra de mensagens (`events.readFailure`)."""
    message='Leitura pelo serviço falhou: '+str(error)
    QgsMessageLog.logMessage(message,LOG_TAG,Qgis.MessageLevel.Warning)
    try: events.readFailure.emit(str(getattr(source,'uri','') or ''),message)
    except RuntimeError: pass


def geometry_vertices(coordinates):
    """Vértices de coordenadas GeoJSON (os de fechamento dos anéis incluídos)."""
    if not coordinates: return 0
    if not isinstance(coordinates[0],(list,tuple)): return 1
    if coordinates[0] and not isinstance(coordinates[0][0],(list,tuple)): return len(coordinates)
    return sum(geometry_vertices(c) for c in coordinates)


def check_cancelled(feedback):
    if feedback is not None and feedback.isCanceled():raise ReadCancelled()


class Loader:
    """Fills the cache of one layer from the service: regions, or the whole class.

    Thread-safe: render threads and the main thread ask for regions through
    `ensure`, serialized by one lock. `generation` is the generation every
    cached feature belongs to. `resets` counts the times the cache was
    (re)initialized from the service (opening, reload, invalidation)."""

    def __init__(self,parts,cache,z,writer):
        self.parts=parts; self.cache=cache; self.z=z; self.writer=writer
        self.lock=threading.RLock()
        self.generation=None; self.regions=[]; self.full=False
        self.resets=0; self.full_reads=0; self.region_reads=0; self.pages=0

    def _client(self):
        connection=connection_for(self.parts['service'])
        if connection is None:
            raise ValueError('Sem conexão com o versionamento do SAP ('+self.parts['service']+') para ler esta camada.'+NOT_CONNECTED)
        return connection.client

    def reset(self,generation):
        """Forget every cached feature and region (the fid table stays)."""
        with self.lock:
            self.cache.begin()
            try: self.cache.clear()
            except BaseException: self.cache.rollback(); raise
            self.cache.commit()
            self.regions=[]; self.full=False; self.generation=generation; self.resets+=1

    def follow(self):
        """The generation past this session's own saves (RepositoryState chain)."""
        with self.lock:
            if self.generation is not None:
                self.generation=repository_state(self.parts['service'],self.parts['repo']).follow(
                    self.generation,self.parts['dataset'],self.writer)
            return self.generation

    def _consistent(self,page_generation):
        if self.generation is None:
            self.generation=page_generation; return True
        if page_generation==self.generation: return True
        if self.follow()==page_generation: return True
        return False

    def ensure(self,rect=None,feedback=None):
        """Make the cache hold every feature whose envelope meets `rect`
        (minx, miny, maxx, maxy in the layer CRS), or the whole class."""
        with self.lock:
            check_cancelled(feedback)
            if self.full: return
            if rect is not None and any(_contains(region,rect) for region in self.regions):
                return
            self._load(rect,feedback)

    def ensure_fids(self,fids,feedback=None):
        """Read back features known by fid that are not cached (after a reload
        or an invalidation, the dsg_id -> fid table outlives the features)."""
        with self.lock:
            check_cancelled(feedback)
            if self.full: return
            for _ in range(LOAD_ATTEMPTS):
                with self.cache.lock:
                    missing=[row[0] for row in self.cache.db.execute(
                        'SELECT i.dsg_id FROM ids i WHERE i.fid IN (SELECT value FROM json_each(?)) '
                        'AND NOT EXISTS (SELECT 1 FROM features f WHERE f.fid=i.fid)',(json.dumps([int(f) for f in fids]),))]
                if not missing: return
                client=self._client(); reset=False
                for start in range(0,len(missing),REFRESH_CHUNK):
                    check_cancelled(feedback)
                    chunk=missing[start:start+REFRESH_CHUNK]
                    after=''
                    self.cache.begin()
                    try:
                        while True:
                            check_cancelled(feedback)
                            page=client.feature_page('/repos/'+self.parts['repo']+'/features'+query(
                                dataset=self.parts['dataset'],ids=json.dumps(chunk),after=after,limit=500,map_geometry='false'),
                                materialize_geometry=not getattr(self.cache,'native',False))
                            check_cancelled(feedback)
                            generation=int(page['generation'])
                            if not self._consistent(generation):reset=True;break
                            self.cache._store_page(page['items'],self.z)
                            self.pages+=1
                            if page.get('next') is None:break
                            following=str(page['next'])
                            if following<=after:raise ServiceError('Paginação sem avanço; leitura interrompida.')
                            after=following
                    except BaseException:
                        self.cache.rollback(); raise
                    if reset:
                        self.cache.rollback();self.reset(generation);break
                    self.cache.commit()
                if not reset: return
            raise ServiceError('A atividade mudou durante a releitura por identidade; tente de novo.',409)

    def _load(self,rect,feedback=None):
        client=self._client()
        for _ in range(LOAD_ATTEMPTS):
            after=''; first=None; restart=False; foreign=False
            self.cache.begin()
            try:
                while True:
                    check_cancelled(feedback)
                    parameters=dict(dataset=self.parts['dataset'],after=after,limit=PAGE_LIMIT,map_geometry='false')
                    if rect is not None: parameters['bbox']=','.join(repr(float(v)) for v in rect)
                    page=client.feature_page('/repos/'+self.parts['repo']+'/features'+query(**parameters),
                        materialize_geometry=not getattr(self.cache,'native',False))
                    check_cancelled(feedback)
                    generation=int(page['generation'])
                    if first is None:
                        first=generation
                        if not self._consistent(generation):
                            foreign=True; break
                    elif generation!=first:
                        restart=True; break
                    self.cache._store_page(page['items'],self.z)
                    self.pages+=1
                    if page.get('next') is None: break
                    following=str(page['next'])
                    if following<=after:raise ServiceError('Paginação sem avanço; leitura interrompida.')
                    after=following
                if restart or foreign:
                    self.cache.rollback()
                    # Another writer changed the activity: what is cached may
                    # be stale, so everything is read again at the new generation.
                    if foreign: self.reset(first)
                    continue
                self.cache.commit()
            except BaseException:
                self.cache.rollback(); raise
            self.generation=first
            if rect is None: self.full=True; self.full_reads+=1
            else: self.regions.append(tuple(rect)); self.region_reads+=1
            return
        raise ServiceError('A atividade mudou durante a leitura em '+str(LOAD_ATTEMPTS)+' tentativas; tente de novo.',409)


# Reading -------------------------------------------------------------------------

class FeatureSource(QgsAbstractFeatureSource):
    """Snapshot of what an iterator needs; independent of the provider's lifetime."""
    def __init__(self,provider):
        super().__init__()
        self.cache_path=provider._cache.path if provider._cache else None
        self.loader=provider._loader
        self.fields=QgsFields(provider._fields)
        self.specs=list(provider._specs)
        self.crs=QgsCoordinateReferenceSystem(provider._crs)
        self.native_cache=provider._cache if getattr(provider._cache,'native',False) else None
        self.subset=provider._subset
        self.uri=provider._uri

    def getFeatures(self,request=QgsFeatureRequest()):
        if self.subset:
            return QgsFeatureIterator(SubsetIterator(self,request))
        return self.read(request)

    def read(self,request):
        """Iterator over the cache, loading from the service what `request` needs."""
        if self.native_cache:
            preparation=FeatureIterator(self,request,prepare_only=True)
            if preparation._closed:return QgsFeatureIterator()
            return self.native_cache.get_features(request)
        return QgsFeatureIterator(FeatureIterator(self,request))


def subset_expression(text,fields):
    """(QgsExpression, referenced field indexes or None for all) of a layer
    filter; ValueError when it does not parse or names a missing field."""
    expression=QgsExpression(text)
    if expression.hasParserError():
        raise ValueError('Filtro da camada inválido ('+expression.parserErrorString()+'): '+text)
    indexes=set()
    for name in expression.referencedColumns():
        if name==QgsFeatureRequest.ALL_ATTRIBUTES: return expression,None
        index=fields.lookupField(name)
        if index<0: raise ValueError('Filtro da camada cita o campo '+name+', que a classe não tem: '+text)
        indexes.add(index)
    return expression,indexes


def _truthy(value):
    """Value of a filter as QGIS reads a condition: NULL and zero are false."""
    if value is None: return False
    if isinstance(value,(bool,int,float)): return bool(value)
    try: return float(str(value))!=0
    except ValueError: return False


class SubsetIterator(QgsAbstractFeatureIterator):
    """The layer filter (setSubsetString), evaluated here on what the cache
    returns: the service filters only by rectangle and identity, so the
    reading (regions, DSGP/1 pages, local cache) is the same with or without
    the filter, and the filter only drops features from the answer."""

    def __init__(self,source,request):
        super().__init__(request)
        self._expression,indexes=subset_expression(source.subset,source.fields)
        self._context=QgsExpressionContext()
        self._context.appendScope(QgsExpressionContextUtils.globalScope())
        self._context.setFields(source.fields)
        self._expression.prepare(self._context)
        inner=QgsFeatureRequest(request)
        # The limit counts what passes the filter: it is applied here.
        inner.setLimit(-1)
        flags=inner.flags()
        if flags&Qgis.FeatureRequestFlag.SubsetOfAttributes:
            if indexes is None:
                inner.setFlags(flags&~Qgis.FeatureRequestFlag.SubsetOfAttributes)
            else:
                inner.setSubsetOfAttributes(sorted(set(request.subsetOfAttributes())|indexes))
        if self._expression.needsGeometry() and inner.flags()&Qgis.FeatureRequestFlag.NoGeometry:
            inner.setFlags(inner.flags()&~Qgis.FeatureRequestFlag.NoGeometry)
        self._inner=source.read(inner)

    def fetchFeature(self,feature):
        while self._inner.nextFeature(feature):
            self._context.setFeature(feature)
            if _truthy(self._expression.evaluate(self._context)):
                return True
        feature.setValid(False)
        return False

    def rewind(self):
        return self._inner.rewind()

    def close(self):
        return self._inner.close()


class FeatureIterator(QgsAbstractFeatureIterator):
    def __init__(self,source,request,prepare_only=False):
        super().__init__(request)
        self._source=source
        self._request=QgsFeatureRequest(request)
        self._db=None; self._cursor=None; self._closed=False
        self._transform=QgsCoordinateTransform()
        destination=request.destinationCrs()
        if destination.isValid() and source.crs.isValid() and destination!=source.crs:
            self._transform=QgsCoordinateTransform(source.crs,destination,request.transformContext())
        try:
            self._rect=self.filterRectToSourceCrs(self._transform)
        except QgsCsException:
            self._closed=True; return
        self._distance=None
        if request.spatialFilterType()==Qgis.SpatialFilterType.DistanceWithin:
            reference=QgsGeometry(request.referenceGeometry())
            if self._transform.isValid():
                reference.transform(self._transform,Qgis.TransformDirection.Reverse)
            self._distance=(reference,request.distanceWithin())
        flags=request.flags()
        self._exact=bool(flags&Qgis.FeatureRequestFlag.ExactIntersect) and not self._rect.isNull()
        self._want_geometry=not bool(flags&Qgis.FeatureRequestFlag.NoGeometry)
        self._need_geometry=self._want_geometry or self._exact or self._distance is not None
        count=len(source.fields)
        if flags&Qgis.FeatureRequestFlag.SubsetOfAttributes:
            self._attributes=sorted(i for i in request.subsetOfAttributes() if 0<=i<count)
        else:
            self._attributes=list(range(count))
        self._need_text=any(i>0 for i in self._attributes)
        self._fill()
        if not prepare_only:self._start()

    def _fill(self):
        """Load what this request needs into the cache (fid requests read back only uncached identities)."""
        loader=self._source.loader
        if self._closed or loader is None: return
        kind=self._request.filterType()
        feedback=self._request.feedback()
        try:
            if kind==Qgis.FeatureRequestFilterType.Fid:
                loader.ensure_fids([self._request.filterFid()],feedback); return
            if kind==Qgis.FeatureRequestFilterType.Fids:
                loader.ensure_fids(list(self._request.filterFids()),feedback); return
        except ReadCancelled:
            self._closed=True;return
        except (ServiceError,ValueError,sqlite3.Error) as error:
            self._closed=True
            read_failed(self._source,error)
            return
        rect=None if self._rect.isNull() else (self._rect.xMinimum(),self._rect.yMinimum(),self._rect.xMaximum(),self._rect.yMaximum())
        try:
            loader.ensure(rect,feedback)
        except ReadCancelled:
            self._closed=True;return
        except (ServiceError,ValueError,sqlite3.Error) as error:
            self._closed=True
            read_failed(self._source,error)

    def _start(self):
        if self._closed or not self._source.cache_path: self._closed=True; return
        try:
            if self._db is None: self._db=sqlite3.connect(Path(self._source.cache_path).as_uri()+'?mode=ro',uri=True,check_same_thread=False)
        except sqlite3.Error:
            self._closed=True; return
        columns='f.fid,f.dsg_id,'+('f.feature' if self._need_text else 'NULL')+','+('f.wkb' if self._need_geometry else 'NULL')
        sql='SELECT '+columns+' FROM features f'
        where=[]; parameters=[]
        if not self._rect.isNull():
            sql+=' JOIN extent_index r ON r.fid=f.fid'
            # The R*Tree keeps float32 bounds rounded outwards; the REAL
            # columns make the bounding-box test exact.
            box=[self._rect.xMaximum(),self._rect.xMinimum(),self._rect.yMaximum(),self._rect.yMinimum()]
            where.append('r.minx<=? AND r.maxx>=? AND r.miny<=? AND r.maxy>=?')
            where.append('f.minx<=? AND f.maxx>=? AND f.miny<=? AND f.maxy>=?')
            parameters+=box+box
        kind=self._request.filterType()
        if kind==Qgis.FeatureRequestFilterType.Fid:
            where.append('f.fid=?'); parameters.append(int(self._request.filterFid()))
        elif kind==Qgis.FeatureRequestFilterType.Fids:
            where.append('f.fid IN (SELECT value FROM json_each(?))')
            parameters.append('['+','.join(str(int(f)) for f in self._request.filterFids())+']')
        if where: sql+=' WHERE '+' AND '.join(where)
        sql+=' ORDER BY f.fid'
        try:
            self._cursor=self._db.execute(sql,parameters)
        except sqlite3.Error:
            self._closed=True

    def fetchFeature(self,feature):
        if self._request.feedback() is not None and self._request.feedback().isCanceled():self.close()
        if self._closed or self._cursor is None:
            feature.setValid(False); return False
        while True:
            try: row=self._cursor.fetchone()
            except sqlite3.Error: row=None
            if row is None:
                self.close(); feature.setValid(False); return False
            fid,dsg_id,text,wkb=row
            geometry=None
            if wkb is not None and self._need_geometry:
                geometry=QgsGeometry(); geometry.fromWkb(wkb)
                if self._exact and not geometry.intersects(self._rect): continue
                if self._distance and geometry.distance(self._distance[0])>self._distance[1]: continue
            elif self._exact or self._distance:
                continue
            feature.setFields(self._source.fields,True)
            feature.setId(fid)
            attributes=[None]*len(self._source.fields)
            if self._attributes and self._attributes[0]==0: attributes[0]=dsg_id
            if self._need_text:
                properties=values.loads(text)['properties']
                for index in self._attributes:
                    if index==0: continue
                    spec=self._source.specs[index-1]
                    attributes[index]=values.to_qgis(spec,properties.get(spec['name']))
            feature.setAttributes(attributes)
            if geometry is not None and self._want_geometry:
                if self._transform.isValid():
                    try: geometry.transform(self._transform)
                    except QgsCsException: continue
                feature.setGeometry(geometry)
            else:
                feature.clearGeometry()
            feature.setValid(True)
            return True

    def rewind(self):
        if self._closed and self._db is None: return False
        self._closed=False
        self._start()
        return not self._closed

    def close(self):
        self._closed=True
        if self._db is not None:
            try: self._db.close()
            except sqlite3.Error: pass
            self._db=None; self._cursor=None
        return True


# Saving --------------------------------------------------------------------------

@dataclass
class Operation:
    verb: str               # 'put' or 'delete'
    dsg_id: str
    feature: dict=None      # desired state for 'put'
    added_fid: int=None     # edit-buffer id of an added feature
    changed: tuple=()       # fields the buffer changed ('$geometry' for the geometry)


@dataclass
class SaveRecord:
    """What one save wrote; `undo_last_save` undoes it while the clone lives (D026)."""
    hooked: bool
    started: float=field(default_factory=time.time)
    actor: str=''
    generation_before: int=None
    generation_after: int=None
    written: list=field(default_factory=list)   # (verb, dsg_id, state before as text or None)
    skipped: list=field(default_factory=list)
    failed: list=field(default_factory=list)    # (dsg_id, message)
    # Batch save: the whole buffer was sent by the hook; the write methods
    # QGIS calls next only confirm. `revision` is the save's revision.
    sent: bool=False
    finished: bool=False
    revision: str=None


class LocalRefusal(ValueError):
    """A save refused by the provider; `announced` when the plugin was already
    told. `violations` lists what the repository model refused."""
    def __init__(self,message,announced=False,violations=None):
        super().__init__(message)
        self.announced=announced
        self.violations=list(violations or [])


# The provider ---------------------------------------------------------------------

class DsgVersioningProvider(QgsVectorDataProvider):

    @classmethod
    def providerKey(cls):
        return PROVIDER_KEY

    @classmethod
    def description(cls):
        return 'Versionamento do SAP: atividade editada pelo serviço'

    @classmethod
    def createProvider(cls,uri,providerOptions,flags=Qgis.DataProviderReadFlags()):
        return DsgVersioningProvider(uri,providerOptions,flags)

    def __init__(self,uri='',providerOptions=QgsDataProvider.ProviderOptions(),flags=Qgis.DataProviderReadFlags()):
        super().__init__(uri,providerOptions,flags)
        self._uri=uri; self._valid=False
        self._fields=QgsFields(); self._specs=[]; self._dataset=None
        self._wkb_type=Qgis.WkbType.NoGeometry; self._geometry_type=None; self._z=False
        self._crs=QgsCoordinateReferenceSystem(); self._extent=QgsRectangle()
        self._cache=None; self._loader=None; self._count=0
        self._id_index=1 if os.environ.get('DSG_QGIS_NATIVE_CACHE','1')=='1' else 0
        self._save_keys={}
        # Estado (texto) de cada feição na leitura em que o operador a editou
        # pela primeira vez neste buffer: a base para achar o campo que o
        # serviço também mudou depois de "Recarregar camada" (_overlaps).
        self._edit_bases={}
        self._refusal=None; self._save=None; self.save_log=[]; self._added_ids={}; self._writer=uuid4().hex
        self.open_stats={}; self._reloading=False
        # Rules of the class in the repository model (None without model), and
        # whether the buffer is checked against them before a save (a test
        # turns it off to see the refusal of the service).
        self.rules=None; self.model_check=True; self._violations=[]
        # Layer filter (setSubsetString), evaluated over the cache; the count
        # of what passes it is kept for the generation it was counted at.
        self._subset=''; self._counted=None
        # Camada só para ver (`somente_leitura=1` no endereço): sem edição.
        self._read_only=False
        try:
            self._parts=parse_uri(uri)
            self._read_only=bool(self._parts.get('read_only'))
            self._open()
            if self._parts['subset']:
                subset_expression(self._parts['subset'],self._fields)
                self._subset=self._parts['subset']
            self._valid=True
            # QgsVectorLayer.reload() reaches QgsDataProvider::reloadData, which
            # does not dispatch reloadProviderData to Python but emits
            # dataChanged: that signal is what brings the service state back.
            self.dataChanged.connect(self._data_changed)
        except (ServiceError,ValueError,KeyError,sqlite3.Error) as error:
            message=str(error) or type(error).__name__
            self.setError(QgsError('Versionamento do SAP: '+message,PROVIDER_KEY))
            self.open_error=message

    # Opening ---------------------------------------------------------------

    def _connection(self):
        connection=connection_for(self._parts['service'])
        if connection is None:
            raise ValueError('Sem conexão com o versionamento do SAP ('+self._parts['service']+') para abrir esta camada.'+NOT_CONNECTED)
        return connection

    def _path(self,suffix):
        return '/repos/'+self._parts['repo']+suffix

    def _open(self):
        started=time.perf_counter()
        connection=self._connection(); client=connection.client
        # Refuses a service without the capabilities this plugin needs.
        connection.capabilities()
        datasets=values.loads(client.request_text(self._path('/datasets')))['datasets']
        spec=next((d for d in datasets if d['name']==self._parts['dataset']),None)
        if spec is None:
            raise ValueError('Classe '+self._parts['dataset']+' ausente no repositório.')
        self._dataset=spec
        self._specs=[dict(f,precision=None if f.get('precision') is None else int(f['precision']),
                          scale=None if f.get('scale') is None else int(f['scale'])) for f in spec['fields']]
        try:
            self.rules=connection.rules(self._parts['repo'],spec)
        except (ServiceError,ValueError,KeyError,TypeError) as error:
            # The service enforces the model anyway; the layer opens without its help.
            self.rules=None
            QgsMessageLog.logMessage('Modelo do repositório não lido: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
        rules=self.rules
        fields=QgsFields()
        if self._id_index:
            fields.append(QgsField('fid',QMetaType.Type.LongLong,'integer',0,0,'identificador local do cache'))
        identity=QgsField(ID_FIELD,QMetaType.Type.QString,'text',0,0,'identidade persistente do DSG Versioning')
        constraints=QgsFieldConstraints()
        constraints.setConstraint(QgsFieldConstraints.Constraint.ConstraintNotNull,QgsFieldConstraints.ConstraintOrigin.ConstraintOriginProvider)
        constraints.setConstraint(QgsFieldConstraints.Constraint.ConstraintUnique,QgsFieldConstraints.ConstraintOrigin.ConstraintOriginProvider)
        identity.setConstraints(constraints)
        fields.append(identity)
        for item in self._specs:
            rule=rules.rule(item['name']) if rules else {}
            if rules is not None:
                if rules.single(item['name']): item['single']=True
                # NOT NULL of the class specification, as the model route reports it.
                if item['name'] in rules.required: item['nullable']=False
            kind,type_name,length,precision,comment=values.field_type(item)
            if item['kind']=='text' and rule.get('max_length') is not None: length=int(rule['max_length'])
            if rule.get('domain'): comment=(comment+'; ' if comment else '')+'domínio '+str(rule['domain'])
            qgs_field=QgsField(item['name'],kind,type_name,length,precision,comment)
            if item.get('nullable') is False:
                required=QgsFieldConstraints()
                required.setConstraint(QgsFieldConstraints.Constraint.ConstraintNotNull,QgsFieldConstraints.ConstraintOrigin.ConstraintOriginProvider)
                qgs_field.setConstraints(required)
            setup=widget_setup(item,rules)
            if setup is not None: qgs_field.setEditorWidgetSetup(setup)
            fields.append(qgs_field)
        self._fields=fields
        if spec.get('geometry_type'):
            self._geometry_type=spec['geometry_type']; self._z=bool(spec.get('z'))
            self._wkb_type=Qgis.WkbType(values.wkb_code(self._geometry_type,self._z))
            self._crs=QgsCoordinateReferenceSystem('EPSG:'+str(int(spec['srid'])))
        if self._id_index:
            from .native_cache import NativeCache
            self._cache=NativeCache(self._specs,self._geometry_type,self._z,int(spec.get('srid',4326)))
        else:self._cache=Cache()
        _open_caches.add(self._cache)
        weakref.finalize(self,self._cache.close)
        self._loader=Loader(self._parts,self._cache,self._z,self._writer)
        self._loader.resets=1
        self._fill_initial(client)
        self.open_stats['seconds']=time.perf_counter()-started

    def _fill_initial(self,client=None):
        """Opening or reload: the extent and the count of the class only."""
        client=client or self._connection().client
        extent=values.loads(client.request_text(self._path('/extent')+query(dataset=self._parts['dataset'])))
        self._loader.generation=int(extent['generation'])
        self._count=int(extent['count'])
        box=extent.get('extent')
        self._extent=QgsRectangle() if not box else QgsRectangle(*[float(v) for v in box])
        self.open_stats.update(pages=0,features=self._count,generation=self._loader.generation,mode='extensão')

    def _compute_extent(self):
        box=self._cache.extent() if self._cache else None
        self._extent=QgsRectangle() if not box or box[0] is None else QgsRectangle(box[0],box[1],box[2],box[3])

    # QgsDataProvider / QgsVectorDataProvider --------------------------------

    def name(self): return PROVIDER_KEY
    def isValid(self): return self._valid
    def crs(self): return QgsCoordinateReferenceSystem(self._crs)
    def extent(self): return QgsRectangle(self._extent)
    def updateExtents(self):
        if self._cache and self._loader.full: self._compute_extent()
    def wkbType(self): return self._wkb_type
    def fields(self): return QgsFields(self._fields)
    def featureCount(self):
        if not self._cache: return 0
        if self._subset: return self._subset_count()
        return self._cache.count() if self._loader.full else self._count
    def dataSourceUri(self,expandAuthConfig=False): return self._uri
    def storageType(self): return 'Versionamento do SAP (clone da atividade no servidor)'
    def supportsSubsetString(self): return True
    def subsetString(self): return self._subset

    def setSubsetString(self,subset,updateFeatureCount=True):
        """Filter of the layer, a QGIS expression over its fields (the SAP
        Operador filters the review layers by subphase). The service filters
        by rectangle and identity only: the reading stays the same and the
        expression is evaluated over what the cache returns (SubsetIterator).
        Refused, keeping the current filter, when it does not parse or names
        a missing field."""
        text=str(subset or '').strip()
        if text:
            try: subset_expression(text,self._fields)
            except ValueError as error:
                self.pushError(str(error)); return False
        self._subset=text; self._counted=None
        parts=self._parts
        self._uri=make_uri(parts['service'],parts['repo'],parts['dataset'],parts['schema'],parts['table'],text,
                           read_only=parts.get('read_only',False))
        self._parts=dict(parts,subset=text)
        return True

    def _subset_count(self):
        """Features that pass the filter: the class is read whole (once per
        generation) and the filter counted over the cache."""
        loader=self._loader
        def state(): return (self._subset,loader.generation,loader.resets,loader.full)
        if self._counted is not None and self._counted[0]==state():
            return self._counted[1]
        request=QgsFeatureRequest().setFlags(Qgis.FeatureRequestFlag.NoGeometry).setNoAttributes()
        found=0
        for _ in FeatureSource(self).getFeatures(request): found+=1
        self._counted=(state(),found)
        return found
    def pkAttributeIndexes(self): return [self._id_index]
    def featureSource(self): return FeatureSource(self)

    def getFeatures(self,request=QgsFeatureRequest()):
        return FeatureSource(self).getFeatures(request)

    def capabilities(self):
        c=Qgis.VectorProviderCapability
        if self._read_only:
            # Só para ver: o QGIS não oferece edição (supportsEditing falso, startEditing recusa).
            return c.SelectAtId|c.ReloadData
        return (c.AddFeatures|c.DeleteFeatures|c.ChangeAttributeValues|c.ChangeGeometries|c.ChangeFeatures|
                c.SelectAtId|c.ReloadData)

    @property
    def read_only(self):
        """Camada só para ver ("Abrir Atividade do Operador"): nada se grava por ela."""
        return self._read_only

    def needs_follow(self,generation):
        """Camada só para ver cujo cache ficou atrás da geração `generation` do repositório."""
        if not (self._read_only and self._valid and self._loader) or self._reloading: return False
        return self._loader.generation is None or int(generation)!=int(self._loader.generation)

    def defaultValue(self,fieldIndex):
        # A new feature gets its persistent identity when it is created, so a
        # retried save sends the same identity instead of a second feature.
        if fieldIndex==self._id_index: return str(uuid4())
        # The repository applies no default: the model's literal default is
        # pre-filled here (an expression default is ignored).
        if self.rules is not None and self._id_index<fieldIndex<=len(self._specs)+self._id_index:
            spec=self._specs[fieldIndex-1-self._id_index]
            found,value=self.rules.default(spec['name'])
            if found:
                try: return values.from_model(spec,value)
                except ValueError: return None
        return None

    def reloadProviderData(self):
        self.reload_from_service()

    def _data_changed(self):
        if self._reloading: return
        try:
            self.reload_from_service()
        except (ServiceError,ValueError,sqlite3.Error) as error:
            self.pushError('Recarga pelo serviço falhou: '+str(error))

    def reload_from_service(self):
        """Read the service state again (after a stale refusal or an undo, for instance)."""
        if not self._cache or self._reloading: return
        self._reloading=True
        try:
            self._loader.reset(None)
            self._fill_initial()
            self._refusal=None
        finally:
            self._reloading=False

    @property
    def loads(self):
        """Times the cache was (re)initialized from the service: opening, reloads, invalidations."""
        return self._loader.resets if self._loader else 0

    @property
    def read_stats(self):
        loader=self._loader
        return {'cache':'ogr' if getattr(self._cache,'native',False) else 'python',
                'full_reads':loader.full_reads,'region_reads':loader.region_reads,'pages':loader.pages,
                'resets':loader.resets,'regions':len(loader.regions),'full':loader.full} if loader else {}

    @property
    def generation(self): return self._loader.generation if self._loader else None

    def _effective_generation(self):
        """The generation this layer's cache is consistent with, past sibling layers' own writes."""
        return self._loader.follow()

    @property
    def source_uri(self): return self._uri

    @property
    def last_violations(self):
        """What the repository model refused in the last refused save, found
        here or by the service: `{dataset, id, field, code, detail}` each."""
        return [dict(item) for item in self._violations]

    def _check_model(self,dsg_id,properties):
        """Refuse a state the repository model does not accept (the codes and reasons of the service)."""
        if self.rules is None or not self.model_check: return
        found=self.rules.check(dsg_id,{name:values.plain(value) for name,value in properties.items()})
        if found:
            raise LocalRefusal(' '.join(model_rules.report(found)),violations=found)

    # Saving --------------------------------------------------------------------

    def prepare_save(self,layer):
        """Validate the whole edit buffer before QGIS calls the write methods.

        Connected to `beforeCommitChanges` by `attach_layer`. On any problem
        the save is refused as a whole: every write method then returns
        False and nothing reaches the service. The whole buffer is also sent
        here, in one request."""
        self._refusal=None; self._violations=[]
        self._save=SaveRecord(hooked=True,generation_before=self.generation); self._log_save()
        if self._read_only:
            self._refusal=('local',READ_ONLY_REFUSAL)
            events.saveReport.emit(self._uri,'local',READ_ONLY_REFUSAL)
            return
        buffer=layer.editBuffer()
        if buffer is None: return
        try:
            connection=self._connection(); self._save.actor=connection.actor()
            problems=[]; found=[]
            planned=[]
            def check(action):
                try: planned.append(action())
                except LocalRefusal as error: problems.append(str(error)); found.extend(error.violations)
                except ValueError as error: problems.append(str(error))
            geometries=buffer.changedGeometries(); attributes=buffer.changedAttributeValues()
            deleted={fid for fid in buffer.deletedFeatureIds() if fid>=0}
            for fid in sorted(set(geometries)|set(attributes)):
                if fid<0 or fid in deleted: continue
                check(lambda fid=fid:self._plan_change(fid,attributes.get(fid,{}),geometries.get(fid)))
            for fid,feature in sorted(buffer.addedFeatures().items()):
                check(lambda feature=feature:self._plan_add(feature))
            for fid in sorted(deleted):
                check(lambda fid=fid:self._plan_delete(fid))
            if problems:
                raise LocalRefusal('Salvamento recusado antes de enviar; nada foi gravado. '+' '.join(problems[:20])+
                                   (' E mais '+str(len(problems)-20)+' problema(s).' if len(problems)>20 else ''),violations=found)
            self._settle_overlaps(layer,planned)
            sent=self._send_batch(connection,self._save.actor,planned)
            self._save.sent=True
            # Salvamento gravado pelo gancho, o caminho de todo commit pela tela do QGIS: o
            # plugin pede de novo a divergência com o bloco (obra F4), como em `_send`.
            if sent is not None: events.saveReport.emit(self._uri,'saved','Salvamento gravado.')
            return
        except ServiceError as error:
            self._violations=list(error.violations)
            self._refusal=('stale' if self._is_stale(error) else 'refused',self._batch_failure(error))
        except ValueError as error:
            self._violations=list(getattr(error,'violations',None) or [])
            self._refusal=('local',str(error))
        if self._refusal:
            events.saveReport.emit(self._uri,self._refusal[0],self._refusal[1])

    def finish_save(self,layer=None):
        """End of a commit (afterCommitChanges/afterRollBack): later direct write calls are their own saves.
        The edit bases of features no longer in the buffer are forgotten."""
        if self._save is not None: self._save.finished=True
        self._prune_edit_bases(layer)

    # Edição sobre geração vencida ----------------------------------------------

    def remember_edit_base(self,fid):
        """Guarda o estado lido da feição `fid` na primeira edição dela neste buffer
        (ligado a attributeValueChanged e geometryChanged por `attach_layer`)."""
        try: fid=int(fid)
        except (TypeError,ValueError): return
        if fid<0 or not self._cache: return
        row=self._cache.by_fid(fid)
        if row is not None: self._edit_bases.setdefault(row[0],row[1])

    def _prune_edit_bases(self,layer):
        buffer=layer.editBuffer() if layer is not None and layer.isEditable() else None
        if buffer is None:
            self._edit_bases.clear(); return
        alive=set()
        for fid in set(buffer.changedAttributeValues())|set(buffer.changedGeometries()):
            row=self._cache.by_fid(fid) if fid>=0 and self._cache else None
            if row is not None: alive.add(row[0])
        for dsg_id in list(self._edit_bases):
            if dsg_id not in alive: del self._edit_bases[dsg_id]

    def _overlaps(self,planned):
        """Campos que o buffer mudou e que o serviço também mudou depois da leitura
        em que o operador editou: [{id, field, base, server, mine, operation}]."""
        found=[]
        for operation in planned:
            if operation.verb!='put' or not operation.changed or operation.added_fid is not None: continue
            base=self._edit_bases.get(operation.dsg_id)
            row=self._cache.by_id(operation.dsg_id)
            if base is None or row is None or base==row[1]: continue
            base=values.loads(base); current=values.loads(row[1])
            for name in operation.changed:
                was=state_value(base,name); now=state_value(current,name); mine=state_value(operation.feature,name)
                if not same_value(was,now) and not same_value(mine,now):
                    found.append({'id':operation.dsg_id,'field':name,'base':was,'server':now,'mine':mine,'operation':operation})
        return found

    def _settle_overlaps(self,layer,planned):
        """Decide as sobreposições antes do envio: manter o do operador, ficar com o do
        serviço (o campo volta ao valor relido) ou cancelar o salvamento."""
        found=self._overlaps(planned)
        if not found: return
        title=layer.name() if layer is not None else self._parts['dataset']
        decision=_overlap_decider(title,found) if _overlap_decider is not None else None
        if decision==OVERLAP_KEEP_MINE: return
        if decision==OVERLAP_TAKE_SERVER:
            for item in found:
                operation=item['operation']
                if item['field']==GEOMETRY_KEY: operation.feature['geometry']=item['server']
                else: operation.feature['properties'][item['field']]=item['server']
            return
        raise LocalRefusal('Salvamento não enviado: o serviço também mudou, depois da leitura em que você editou, '
                           'campos que você mudou ('+overlap_text(found)+'). Nada foi gravado; as edições continuam no '
                           'buffer. Decida, na tela de sobreposição, entre manter o seu valor e ficar com o do serviço.')

    def _stale_message(self,current=None):
        seen=str(self.generation)
        return ('A atividade mudou no serviço depois da leitura desta camada (geração vista '+seen+
                (', atual '+str(current) if current is not None else '')+'). Nada mais foi gravado. '
                'Use "Recarregar camada" para ler o estado atual; as edições pendentes continuam no buffer '
                'e podem ser salvas de novo sobre o estado recarregado.')

    @staticmethod
    def _is_stale(error):
        # D042: by the stable code, never by the wording of the message.
        return getattr(error,'code',None)=='stale_generation'

    @staticmethod
    def _service_message(error):
        status=getattr(error,'status',0)
        return str(error) if status else 'Serviço inacessível: '+str(error)

    def _batch_failure(self,error):
        text=self._batch_failure_text(error)
        partial=getattr(error,'partial',None)
        if partial:
            # Salvamento em partes (teto de vértices, 2026-12-05): as anteriores ficaram.
            done,total,count=partial
            text=('Salvamento dividido em '+str(total)+' partes pelo tamanho do pedido: '+str(done)+' parte(s), com '+
                  str(count)+' operação(ões), foram gravadas; a parte '+str(done+1)+' falhou e as seguintes não foram '
                  'enviadas. '+text.replace('Nada foi gravado neste salvamento','Nada foi gravado desta parte em diante')+
                  ' Ao salvar de novo, o que já foi gravado não volta a ser enviado.')
        return text

    def _batch_failure_text(self,error):
        if self._is_stale(error):
            return self._stale_message()
        if getattr(error,'code',None)==REQUEST_REUSED:
            # D042: pelo código. O identificador já foi esquecido (_send_batch):
            # salvar de novo manda outro, e o conteúdo é gravado uma vez só.
            return ('O serviço recusou este salvamento porque o identificador do pedido já tinha sido usado com outro '
                    'conteúdo (é a proteção contra gravar em dobro). Nada foi gravado; as edições continuam no buffer. '
                    'Salve de novo: o plugin manda um identificador novo.')
        if not getattr(error,'status',0):
            # No answer: the service may have written it. The same save sent
            # again carries the same request_id and is not written twice.
            return (self._service_message(error).rstrip().rstrip('.')+'. Sem resposta, não se sabe se o salvamento foi '
                    'gravado. Salve de novo sem mudar as edições: o mesmo pedido não é gravado duas vezes.')
        if getattr(error,'violations',None):
            # Refused by the repository model: one line per feature and field.
            return (model_rules.refusal_text(error.violations)+' As edições continuam no buffer e podem ser '
                    'corrigidas e salvas de novo.')
        message=self._service_message(error).rstrip()
        if not message.endswith(('.','!','?')): message+='.'
        return (message+' Nada foi gravado neste salvamento; as edições continuam no buffer e podem ser '
                'corrigidas e salvas de novo.')

    def _label(self,dsg_id):
        return 'Feição '+str(dsg_id)+' (classe '+self._parts['dataset']+')'

    def _current(self,fid):
        row=self._cache.by_fid(fid)
        if row is None and self._loader is not None:
            # Depois de "Recarregar camada" o cache começa vazio e só a região que
            # o mapa desenhar é relida: a feição editada fora dela volta por identidade.
            try: self._loader.ensure_fids([int(fid)])
            except (ServiceError,ValueError,sqlite3.Error) as error:
                QgsMessageLog.logMessage('Releitura da feição '+str(fid)+' falhou: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
            row=self._cache.by_fid(fid)
        if row is None:
            raise LocalRefusal('Feição de fid '+str(fid)+' não está na leitura atual da camada; recarregue a camada.')
        return row[0],values.loads(row[1])

    def api_feature(self,fid):
        """Identity and API state `{id, properties, geometry}` of a loaded feature (lineage actions of the panel)."""
        return self._current(fid)

    def geometry_to_api(self,geometry,label):
        """GeoJSON of a QGIS geometry for this class, with the checks of a save."""
        return self._geometry_to_api(geometry,label)

    def _plan_change(self,fid,attribute_changes,geometry):
        dsg_id,feature=self._current(fid)
        label=self._label(dsg_id)
        properties=dict(feature['properties'])
        for index,value in attribute_changes.items():
            index=int(index)
            if self._id_index and index==0:
                if not values.is_null(value) and int(value)!=fid:raise LocalRefusal(label+': identificador local não pode ser alterado.')
                continue
            if index==self._id_index:
                if values.is_null(value) or str(value)!=dsg_id:
                    raise LocalRefusal(label+': a identidade (dsg_id) não pode ser alterada.')
                continue
            if not self._id_index<index<=len(self._specs)+self._id_index:
                raise LocalRefusal(label+': campo '+str(index)+' inexistente.')
            spec=self._specs[index-1-self._id_index]
            try: properties[spec['name']]=values.to_api(spec,value)
            except ValueError as error: raise LocalRefusal(label+': '+str(error)) from None
        self._check_model(dsg_id,properties)
        desired={'id':dsg_id,'properties':properties,'geometry':feature['geometry']}
        changed=[name for name in properties if not same_value(properties[name],feature['properties'].get(name))]
        if geometry is not None:
            desired['geometry']=self._geometry_to_api(geometry,label)
            changed.append(GEOMETRY_KEY)
        return Operation('put',dsg_id,desired,changed=tuple(changed))

    def _plan_delete(self,fid):
        dsg_id,_=self._current(fid)
        return Operation('delete',dsg_id)

    def _plan_add(self,qgs_feature):
        attributes=qgs_feature.attributes()
        dsg_id=attributes[self._id_index] if len(attributes)>self._id_index else None
        if values.is_null(dsg_id) or not str(dsg_id).strip():
            dsg_id=self._added_ids.get(qgs_feature.id())
            if dsg_id is None:
                dsg_id=str(uuid4())
                self._added_ids[qgs_feature.id()]=dsg_id
        dsg_id=str(dsg_id)
        label=self._label(dsg_id)
        if not model_rules.is_canonical_uuid(dsg_id):
            detail='a identidade '+json.dumps(dsg_id,ensure_ascii=False)+' não é um UUID em texto canônico (36 caracteres, hexadecimal minúsculo, com hífens), como toda identidade persistente (D040)'
            raise LocalRefusal(label+': '+detail+' [identity_form].',
                               violations=[{'dataset':self._parts['dataset'],'id':dsg_id,'field':None,'code':'identity_form','detail':detail}])
        properties={}
        for index,spec in enumerate(self._specs,start=1+self._id_index):
            value=attributes[index] if index<len(attributes) else None
            try: properties[spec['name']]=values.to_api(spec,value)
            except ValueError as error: raise LocalRefusal(label+': '+str(error)) from None
        self._check_model(dsg_id,properties)
        geometry=None
        if qgs_feature.hasGeometry():
            geometry=self._geometry_to_api(qgs_feature.geometry(),label)
        elif self._geometry_type is None:
            geometry=None
        return Operation('put',dsg_id,{'id':dsg_id,'properties':properties,'geometry':geometry},added_fid=qgs_feature.id())

    def _geometry_to_api(self,geometry,label):
        if geometry is None or geometry.isNull():
            return None
        if self._geometry_type is None:
            raise LocalRefusal(label+': a classe não tem geometria.')
        if geometry.isEmpty():
            raise LocalRefusal(label+': geometria vazia: toda feição de classe espacial precisa de geometria (para tirar a feição, exclua-a).')
        candidate=QgsGeometry(geometry)
        if self._geometry_type.startswith('Multi') and not candidate.isMultipart():
            candidate.convertToMultiType()
        elif not self._geometry_type.startswith('Multi') and candidate.isMultipart():
            if not candidate.convertToSingleType():
                raise LocalRefusal(label+': geometria com várias partes numa classe '+self._geometry_type+'.')
        try:
            value,z=values.wkb_to_geojson(bytes(candidate.asWkb()))
        except ValueError as error:
            raise LocalRefusal(label+': '+str(error)) from None
        if value['type']!=self._geometry_type:
            raise LocalRefusal(label+': tipo geométrico '+value['type']+' difere do schema ('+self._geometry_type+').')
        if z!=self._z:
            raise LocalRefusal(label+': a classe '+('exige' if self._z else 'não aceita')+' coordenada Z.')
        if not candidate.isGeosValid():
            reasons='; '.join(e.what() for e in candidate.validateGeometry(Qgis.GeometryValidationEngine.Geos)[:3])
            raise LocalRefusal(label+': geometria inválida'+(' ('+reasons+')' if reasons else '')+'.')
        return value

    def _confirming(self):
        """The hook already sent this save in one batch: write calls only confirm."""
        return self._save is not None and self._save.hooked and self._save.sent and not self._save.finished

    def _begin_call(self):
        """Start or continue the save record; return (connection, actor) or raise."""
        if self._refusal:
            raise LocalRefusal(self._refusal[1],announced=True)
        if self._save is None or not self._save.hooked or self._save.finished:
            # Without the beforeCommitChanges hook each write call is its own save.
            self._save=SaveRecord(hooked=False,generation_before=self.generation); self._log_save()
            self._violations=[]
        elif self._save.failed:
            # A refusal already stopped this save: later steps of the same
            # commit (deletions, additions) are not sent.
            raise LocalRefusal('Salvamento interrompido pela recusa anterior; as demais alterações não foram enviadas e continuam no buffer.',announced=True)
        connection=self._connection()
        actor=connection.actor()
        self._save.actor=actor
        return connection,actor

    def _report(self,kind,message):
        self.pushError(message)
        events.saveReport.emit(self._uri,kind,message)

    def _send(self,operations):
        """Send the operations of one write call, in one batch."""
        connection,actor=self._begin_call()
        try:
            sent=self._send_batch(connection,actor,operations)
        except ServiceError as error:
            self._save.failed.append(('',self._service_message(error)))
            self._violations=list(error.violations)
            self._report('stale' if self._is_stale(error) else 'refused',self._batch_failure(error))
            return False
        # Salvamento gravado: o plugin pede de novo a divergência com o bloco (obra F4,
        # `conflitos.atividade.DivergenceWatch`); a barra de mensagens não mostra este aviso.
        if sent is not None: events.saveReport.emit(self._uri,'saved','Salvamento gravado.')
        return True

    def _send_batch(self,connection,actor,operations):
        """One POST /features for every operation: all written, or nothing (D026)."""
        record=self._save
        inserts=[]; updates=[]; deletes=[]; before={}
        for operation in operations:
            row=self._cache.by_id(operation.dsg_id)
            if operation.verb=='put' and row is not None and row[1]==values.dumps(operation.feature):
                record.skipped.append(operation.dsg_id); continue
            if operation.verb=='delete':
                if row is None: record.skipped.append(operation.dsg_id); continue
                deletes.append(operation.dsg_id)
            elif row is None:
                inserts.append(operation.feature)
            else:
                updates.append(operation.feature)
            before[operation.dsg_id]=(operation.verb,row[1] if row else None)
        if not before:
            return None
        # D044: the limit the service announces, checked before sending.
        limits=connection.limits()
        most=limits.get('batch_operations')
        operations_sent=len(inserts)+len(updates)+len(deletes)
        staged=SAVE_PARTS_CAPABILITY in connection.capabilities()
        if isinstance(most,int) and operations_sent>most and not staged:
            raise LocalRefusal('Salvamento com '+str(operations_sent)+' operações excede o limite do serviço ('+
                               str(most)+' por salvamento); salve as edições em partes menores.')
        # The states as planned (GeoJSON): the fallback of the read back.
        planned={str(f['id']):f for f in inserts+updates}
        parts=self._parts_by_bytes(connection,inserts,updates,deletes,most if staged and type(most) is int else None)
        if staged and len(parts)>1:
            # Decisão do chefe de 2026-12-05: tudo ou nada, com retomada.
            return self._send_parts(connection,actor,record,before,planned,parts)
        result=None; written=0
        for number,(part_inserts,part_updates,part_deletes) in enumerate(parts,start=1):
            try:
                result=self._send_part(connection,actor,record,before,planned,part_inserts,part_updates,part_deletes)
            except ServiceError as error:
                if number>1: error.partial=(number-1,len(parts),written)
                raise
            written+=len(part_inserts)+len(part_updates)+len(part_deletes)
        return result

    # Tamanho do salvamento (teto de vértices, 2026-12-05) -----------------------

    BODY_SLACK=64*1024

    def _wire(self,connection,feature):
        """A feição como vai no pedido: com a geometria em WKB base64 (`geometry_wkb`)
        quando o serviço anuncia `save_wkb`, em GeoJSON senão. A geometria acima do
        teto anunciado (`geometry_vertices`, `geometry_bytes`) é recusada aqui."""
        geometry=feature.get('geometry')
        if not geometry: return feature
        limits=connection.limits()
        most_vertices=limits.get('geometry_vertices'); most_bytes=limits.get('geometry_bytes')
        wkb=values.geojson_to_wkb(geometry,self._z)
        if type(most_vertices) is int or type(most_bytes) is int:
            vertices=geometry_vertices(geometry.get('coordinates'))
            if (type(most_vertices) is int and vertices>most_vertices) or (type(most_bytes) is int and len(wkb)>most_bytes):
                detail=('geometria com '+str(vertices)+' vértices e '+str(len(wkb))+' bytes de WKB, acima do teto de '+
                        str(most_vertices)+' vértices ou '+str((most_bytes or 0)>>20)+' MiB por geometria: divida a feição '
                        'em partes menores (por exemplo, pela moldura da folha) e salve as partes')
                raise LocalRefusal(self._label(feature['id'])+': '+detail+' [geometry_too_large].',
                                   violations=[{'dataset':self._parts['dataset'],'id':str(feature['id']),'field':GEOMETRY_KEY,
                                                'code':'geometry_too_large','detail':detail}])
        if 'save_wkb' not in connection.capabilities(): return feature
        return {'id':feature['id'],'properties':feature['properties'],'geometry_wkb':base64.b64encode(wkb).decode('ascii')}

    def _parts_by_bytes(self,connection,inserts,updates,deletes,most_operations=None):
        """[(inclusões, alterações, exclusões)] de pedidos dentro do corpo que o serviço
        aceita (`limits.body_bytes`) e, com `most_operations` (salvamento em partes,
        `save_parts`), de no máximo essas operações cada, na ordem; um só sem o anúncio
        ou quando cabe. Cada feição vai já na forma do pedido (`_wire`). Com
        `save_parts`, o salvamento acima do que o serviço aceita no conjunto
        (`save_parts`, `save_parts_bytes`, `save_parts_operations`) é recusado aqui."""
        inserts=[self._wire(connection,f) for f in inserts]; updates=[self._wire(connection,f) for f in updates]
        limits=connection.limits()
        body=limits.get('body_bytes')
        budget=max(body-self.BODY_SLACK,1) if type(body) is int else None
        sized=[(0,f,len(values.dumps(f))+1) for f in inserts]+[(1,f,len(values.dumps(f))+1) for f in updates]+\
              [(2,d,len(json.dumps(str(d)))+1) for d in deletes]
        total=sum(size for _,_,size in sized)
        if (budget is None or total<=budget) and (most_operations is None or len(sized)<=most_operations):
            return [(inserts,updates,list(deletes))]
        parts=[]; current=([],[],[]); used=0; count=0
        for kind,item,size in sized:
            if budget is not None and size>budget:
                raise LocalRefusal(self._label(item['id'] if kind<2 else item)+': a feição ocupa '+str(size)+
                                   ' bytes no pedido, acima do corpo que o serviço aceita ('+str(body)+' bytes); '
                                   'divida a feição em partes menores e salve as partes.')
            full=(budget is not None and used+size>budget) or (most_operations is not None and count>=most_operations)
            if full and any(current):
                parts.append(current); current=([],[],[]); used=0; count=0
            current[kind].append(item); used+=size; count+=1
        if any(current): parts.append(current)
        if most_operations is not None:
            most_parts=limits.get('save_parts'); most_bytes=limits.get('save_parts_bytes')
            most_total=limits.get('save_parts_operations')
            if (type(most_parts) is int and len(parts)>most_parts) or (type(most_bytes) is int and total>most_bytes) or \
               (type(most_total) is int and len(sized)>most_total):
                raise LocalRefusal('Salvamento com '+str(len(sized))+' operações e '+str(total>>20)+' MiB, em '+
                                   str(len(parts))+' partes, acima do que o serviço aceita num salvamento ('+
                                   str(most_total)+' operações, '+str((most_bytes or 0)>>20)+' MiB, '+str(most_parts)+
                                   ' partes); nada foi enviado. Salve as edições em salvamentos menores.')
        return parts

    def _send_parts(self,connection,actor,record,before,planned,parts):
        """Salvamento em partes (capability `save_parts`, decisão do chefe de 2026-12-05):
        tudo ou nada, com retomada. Cada parte é um POST /features com a MESMA chave
        (`request_id`) e `part: {index, count}`; o serviço guarda as partes numa área
        de espera e grava o salvamento inteiro, numa transação, quando chega a última.
        Antes da primeira, o corpo de cada parte vai ao perfil do QGIS com o registro
        do salvamento pendente: o QGIS que morrer no meio conclui o salvamento ao
        reabrir (`check_pending_saves`). A recusa de qualquer parte recusa o
        salvamento inteiro, com a mensagem de hoje: nada foi gravado."""
        expected=self._effective_generation()
        service=self._parts['service']; repo=self._parts['repo']; dataset=self._parts['dataset']
        count=len(parts); bodies=[]
        for index,(part_inserts,part_updates,part_deletes) in enumerate(parts,start=1):
            body={'dataset':dataset,'expected_generation':expected,'inserts':part_inserts,'updates':part_updates,
                  'deletes':part_deletes,'part':{'index':index,'count':count}}
            if actor: body['actor']=actor
            bodies.append(body)
        # The same save sent again (lost answer) keeps its key, also from
        # another provider instance (write_pending_parts).
        key=values.dumps([repo,bodies])
        digest=hashlib.sha256(key.encode('utf-8')).hexdigest()
        request_id=self._save_keys.get(key) or pending_request_id(service,repo,digest) or str(uuid4())
        self._save_keys[key]=request_id
        texts=[values.dumps(dict(body,request_id=request_id)) for body in bodies]
        inserts=[f for p in parts for f in p[0]]; updates=[f for p in parts for f in p[1]]; deletes=[d for p in parts for d in p[2]]
        write_pending_parts(service,repo,{'versao':2,'repo':repo,'dataset':dataset,'request_id':request_id,'digest':digest,
                                          'expected_generation':expected,'epoch':time.time(),'partes':count,
                                          'inserts':[str(f['id']) for f in inserts],'updates':[str(f['id']) for f in updates],
                                          'deletes':[str(i) for i in deletes]},texts)
        result=None
        try:
            for text in texts:
                answer=values.loads(connection.client.request_text(self._path('/features'),text,'POST'))
                if 'staged' not in answer:
                    result=answer; break
            if result is None:
                # Every part answered "kept" and the save is not written (an
                # area that expired meanwhile): the receipt says what is missing.
                result,_=finish_parts(connection.client,repo,request_id,texts)
        except ServiceError as error:
            # An answer from the service settles the key: the whole save was
            # refused and its area discarded. Only an unreachable service (no
            # status) leaves the parts to be finished by a new save or on reopening.
            if getattr(error,'status',0):
                self._save_keys.pop(key,None); drop_pending(service,repo,request_id)
            raise
        self._save_keys.pop(key,None); drop_pending(service,repo,request_id)
        self._after_save(connection,record,before,planned,expected,result,inserts,updates,deletes)
        return result

    def _send_part(self,connection,actor,record,before,planned,inserts,updates,deletes):
        """Um POST /features (D026: tudo ou nada) com a geração vista, e o registro dele."""
        expected=self._effective_generation()
        body={'dataset':self._parts['dataset'],'expected_generation':expected,
              'inserts':inserts,'updates':updates,'deletes':deletes}
        # SAP 3.0: the identity of the save is the login of the SAP token.
        if actor: body['actor']=actor
        # The same save sent again (lost response) keeps its key, also from
        # another provider instance: the key of a save left without answer is
        # kept on disk (write_pending) until an answer arrives.
        service=self._parts['service']; repo=self._parts['repo']
        key=values.dumps([repo,body])
        digest=hashlib.sha256(key.encode('utf-8')).hexdigest()
        request_id=self._save_keys.get(key) or pending_request_id(service,repo,digest) or str(uuid4())
        self._save_keys[key]=request_id
        body=dict(body,request_id=request_id)
        write_pending(service,repo,{'versao':1,'repo':repo,'dataset':self._parts['dataset'],'request_id':request_id,
                                    'digest':digest,'expected_generation':expected,'epoch':time.time(),
                                    'inserts':[str(f['id']) for f in inserts],'updates':[str(f['id']) for f in updates],
                                    'deletes':[str(i) for i in deletes]})
        try:
            result=values.loads(connection.client.request_text(self._path('/features'),values.dumps(body),'POST'))
        except ServiceError as error:
            # An answer from the service settles the key; only an unreachable
            # service (no status) may have written without answering.
            if getattr(error,'status',0):
                self._save_keys.pop(key,None); drop_pending(service,repo,request_id)
            raise
        self._save_keys.pop(key,None); drop_pending(service,repo,request_id)
        self._after_save(connection,record,before,planned,expected,result,inserts,updates,deletes)
        return result

    def _after_save(self,connection,record,before,planned,expected,result,inserts,updates,deletes):
        """What a written save changes here: the generation, the save record, the cache."""
        # Um salvamento novo (inteiro ou em partes): o próximo desfazer é o dele,
        # e não o de um desfazer sem resposta (undo_save).
        drop_pending_undo(self._parts['service'],self._parts['repo'])
        for dsg_id in [f['id'] for f in updates]+list(deletes): self._edit_bases.pop(str(dsg_id),None)
        generation=int(result['generation'])
        repository_state(self._parts['service'],self._parts['repo']).record(expected,generation,self._parts['dataset'],self._writer)
        with self._loader.lock:
            self._loader.generation=generation
        record.generation_after=generation; record.revision=result.get('revision')
        part={str(f['id']) for f in inserts+updates}|{str(d) for d in deletes}
        record.written.extend((verb,dsg_id,state) for dsg_id,(verb,state) in before.items() if str(dsg_id) in part)
        for dsg_id in deletes: self._cache.remove(dsg_id)
        self._count+=len(inserts)-len(deletes)
        self._refresh_many(connection,[planned.get(str(f['id']),f) for f in inserts+updates])

    def _refresh_many(self,connection,features):
        """Store the canonical states the service kept; the sent states if they cannot be read back,
        and then say so: the map shows what was sent, not what was stored, until the layer is reloaded.
        Read back by the feature page (DSGP/1 when the service has it), following its pages:
        a large feature comes alone in its page (decision of 2026-12-05)."""
        sent={str(f['id']):f for f in features}
        ids=sorted(sent)
        unread=0
        native=getattr(self._cache,'native',False)
        for start in range(0,len(ids),REFRESH_CHUNK):
            chunk=ids[start:start+REFRESH_CHUNK]
            stored={}
            try:
                after=''
                while True:
                    page=connection.client.feature_page(self._path('/features')+query(
                        dataset=self._parts['dataset'],ids=json.dumps(chunk),after=after,limit=500,map_geometry='false'),
                        materialize_geometry=not native)
                    for item in page['items']: stored[str(item['feature']['id'])]=item
                    following=page.get('next')
                    if following is None: break
                    if str(following)<=after: raise ServiceError('Paginação sem avanço; releitura interrompida.')
                    after=str(following)
            except (ServiceError,ValueError) as error:
                unread+=len([dsg_id for dsg_id in chunk if dsg_id not in stored])
                QgsMessageLog.logMessage('Releitura depois do salvamento falhou: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
            for dsg_id in chunk:
                item=stored.get(dsg_id)
                row=page_row(item,self._z) if item is not None else cache_row(sent[dsg_id],self._z)
                self._cache.put(*row)
                if row[3] and not self._extent.isNull():
                    self._extent.combineExtentWith(QgsRectangle(*row[3]))
                elif row[3]:
                    self._extent=QgsRectangle(*row[3])
        if unread:
            self.pushError('O salvamento foi gravado, mas a releitura do estado gravado falhou para '+str(unread)+
                           ' feição(ões): o mapa mostra o estado enviado, que pode diferir do gravado. Recarregue a camada.')

    def _run(self,build):
        if self._read_only:
            # Só para ver: nenhum pedido de escrita sai, chame quem chamar.
            self.pushError(READ_ONLY_REFUSAL); return False
        if self._confirming():
            return True
        if self._refusal:
            # The whole save was already refused (and announced) by the hook:
            # QGIS shows that message, with every problem, not the first one.
            self.pushError(self._refusal[1]); return False
        try:
            operations=build()
            return self._send(operations)
        except LocalRefusal as error:
            if getattr(error,'announced',False): self.pushError(str(error))
            else:
                self._violations=list(error.violations)
                self._report('local',str(error))
            return False
        except ServiceError as error:
            self._report('stale' if self._is_stale(error) else 'refused',self._service_message(error)); return False
        except ValueError as error:
            self._report('local',str(error)); return False

    def changeFeatures(self,attr_map,geometry_map):
        def build():
            operations=[]
            for fid in sorted(set(attr_map)|set(geometry_map)):
                operations.append(self._plan_change(fid,attr_map.get(fid,{}),geometry_map.get(fid)))
            return operations
        return self._run(build)

    def changeAttributeValues(self,attr_map):
        return self.changeFeatures(attr_map,{})

    def changeGeometryValues(self,geometry_map):
        return self.changeFeatures({},geometry_map)

    def deleteFeatures(self,ids):
        def build():
            operations=[]
            for fid in sorted(ids):
                row=self._cache.by_fid(fid)
                if row is not None: operations.append(Operation('delete',row[0]))
            return operations
        return self._run(build)

    def addFeatures(self,flist,flags=None):
        features=list(flist)
        if self._read_only:
            self.pushError(READ_ONLY_REFUSAL); return False,features
        if self._confirming():
            # Sent by the hook: give each added feature the fid of its identity.
            for feature in features:
                attributes=feature.attributes()
                dsg_id=attributes[self._id_index] if len(attributes)>self._id_index and not values.is_null(attributes[self._id_index]) else self._added_ids.get(feature.id())
                row=self._cache.by_id(str(dsg_id)) if dsg_id is not None else None
                if row is None:
                    self.pushError('Feição adicionada sem leitura de volta do serviço; recarregue a camada.')
                    return False,features
                feature.setId(row[0])
                if attributes: feature.setAttribute(self._id_index,str(dsg_id))
                if self._id_index:feature.setAttribute(0,row[0])
                self._added_ids.pop(feature.id(),None)
            return True,features
        planned=[]
        def build():
            planned.extend(self._plan_add(feature) for feature in features)
            return planned
        if not self._run(build):
            return False,features
        for feature,operation in zip(features,planned):
            row=self._cache.by_id(operation.dsg_id)
            if row is not None:
                feature.setId(row[0])
                if feature.attributes(): feature.setAttribute(self._id_index,operation.dsg_id)
                if self._id_index:feature.setAttribute(0,row[0])
            self._added_ids.pop(operation.added_fid,None)
        return True,features

    # D026 ------------------------------------------------------------------------

    def _log_save(self):
        self.save_log.append(self._save)
        del self.save_log[:-20]

    def last_save(self):
        return self._save

    def undo_last_save(self):
        """Undo the last save of the live clone (D026, "desfazer salvamento").

        The service restores the states every identity of its last save had
        before it, as a new save by the declared actor, and refuses after
        the merge or when there is nothing to undo; its message is raised as
        ServiceError. The cache is read again afterwards, so this layer shows
        the restored states. Other layers of the same activity see a foreign
        change and read again at their next access or save. The undo names
        the save it undoes (`undo_save`): repeated after a lost answer, it
        gets the first one's receipt (`replayed`)."""
        if self._read_only: raise ValueError(READ_ONLY_REFUSAL)
        connection=self._connection()
        body={'expected_generation':self._effective_generation()}
        if connection.actor(): body['actor']=connection.actor()
        result=undo_save(connection.client,self._parts['service'],self._parts['repo'],body)
        self.reload_from_service()
        return result


# Following the generation (read-only layers) -----------------------------------

class Follower(QObject):
    """Acompanha a geração das camadas só para ver.

    O cache de uma camada é uma cópia numa geração e só se confere quando uma
    região nova é lida: sem isto, a camada do gerente mostraria para sempre o
    estado da abertura. A cada FOLLOW_INTERVAL_MS, um GET /status por
    repositório (a geração é do repositório inteiro) e, na camada que ficou
    para trás, o mesmo `layer.reload()` do "Recarregar camada": o provedor
    relê extensão e contagem, o cache se esvazia e o mapa e a tabela de
    atributos se refazem pela geração nova. O timer só roda enquanto houver
    camada só para ver no projeto."""

    def __init__(self):
        super().__init__()
        self.ids=set(); self.ticks=0; self.reloads=0
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.tick)

    def add(self,layer):
        self.ids.add(layer.id())
        if not self.timer.isActive() or self.timer.interval()!=FOLLOW_INTERVAL_MS:
            self.timer.start(FOLLOW_INTERVAL_MS)

    def layers(self):
        """{(serviço, repositório): [camadas]} das camadas só para ver vivas no projeto."""
        project=QgsProject.instance(); groups={}
        for layer_id in list(self.ids):
            layer=project.mapLayer(layer_id)
            if layer is None or layer.providerType()!=PROVIDER_KEY:
                self.ids.discard(layer_id); continue
            provider=layer.dataProvider()
            # Camada inválida (projeto reaberto antes do login) espera a reconexão.
            if not layer.isValid() or not getattr(provider,'read_only',False): continue
            parts=provider._parts
            groups.setdefault((parts['service'],parts['repo']),[]).append(layer)
        return groups

    def tick(self):
        self.ticks+=1
        groups=self.layers()
        if not self.ids:
            self.timer.stop(); return 0
        reloaded=0
        for (service,repo),layers in groups.items():
            connection=connection_for(service)
            if connection is None: continue
            try:
                generation=int(connection.client.request('/repos/'+repo+'/status')['generation'])
            except (ServiceError,ValueError,KeyError,TypeError) as error:
                QgsMessageLog.logMessage('Acompanhamento da geração de '+repo+' falhou: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
                continue
            for layer in layers:
                if layer.isEditable() or not layer.dataProvider().needs_follow(generation): continue
                layer.reload(); layer.updateExtents(); layer.triggerRepaint()
                reloaded+=1
        self.reloads+=reloaded
        return reloaded


_follower=None


def follower():
    """O acompanhador único da sessão do QGIS (criado na primeira camada só para ver)."""
    global _follower
    if _follower is None: _follower=Follower()
    return _follower


# Registration -------------------------------------------------------------------

_metadata=None


def register_provider():
    """Register the provider once per QGIS session (QGIS has no unregister).

    The former DSG Versioning plugin is retired: when it (or an older copy of
    this module) already holds the key, nothing is registered again and the
    layers keep opening with the provider QGIS already has."""
    global _metadata
    registry=QgsProviderRegistry.instance()
    if PROVIDER_KEY in registry.providerList():
        if _metadata is None:
            QgsMessageLog.logMessage('O provedor '+PROVIDER_KEY+' já estava registrado por outro plugin; o plugin do SAP usa o registrado.',
                                     LOG_TAG,Qgis.MessageLevel.Warning)
        return False
    _metadata=QgsProviderMetadata(PROVIDER_KEY,DsgVersioningProvider.description(),DsgVersioningProvider.createProvider)
    return registry.registerProvider(_metadata)


def attach_layer(layer):
    """Validate (and, with batch writes, send) the whole buffer before QGIS writes it (see `prepare_save`)."""
    if layer.providerType()!=PROVIDER_KEY or layer.property('dsg_versioning_attached'):
        return
    if getattr(layer.dataProvider(),'read_only',False) and layer.isValid():
        # Só para ver: a camada fica só de leitura no QGIS e acompanha a geração.
        layer.setReadOnly(True)
        follower().add(layer)
    if getattr(layer.dataProvider()._cache,'native',False):
        layer.setEditorWidgetSetup(0,QgsEditorWidgetSetup('Hidden',{}))
        config=layer.editFormConfig();config.setReadOnly(0,True);layer.setEditFormConfig(config)
    def before(_stop_editing,layer=layer):
        provider=layer.dataProvider()
        if hasattr(provider,'prepare_save'): provider.prepare_save(layer)
    def after(*_args,layer=layer):
        provider=layer.dataProvider()
        if hasattr(provider,'finish_save'): provider.finish_save(layer)
    def edited(fid,*_args,layer=layer):
        # A base da edição: o estado lido quando o operador mexeu na feição.
        provider=layer.dataProvider()
        if hasattr(provider,'remember_edit_base'): provider.remember_edit_base(fid)
    layer.beforeCommitChanges.connect(before)
    layer.afterCommitChanges.connect(after)
    layer.afterRollBack.connect(after)
    layer.attributeValueChanged.connect(edited)
    layer.geometryChanged.connect(edited)
    layer.setProperty('dsg_versioning_attached',True)
