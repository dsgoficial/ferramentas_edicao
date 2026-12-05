"""Contrato da tabela `sap_campo`: o pacote da atividade DENTRO do GeoPackage de campo.

Desde o SAP Operador 4.5.0 e o SAP Gerente 2.5.0 o trabalho de campo da base
versionada usa só o GeoPackage clonado, sem PostgreSQL local (decisão do chefe
da DGEO, 2026-12-03). O pacote que morava em `public.sap_local` do banco local
mora numa tabela do próprio arquivo. ESTE módulo é o contrato, num lugar só:
vive no SAP Operador e vai igual para o SAP Gerente pela cópia de
`modules/versionamento/` (`.dev/copiar_versionamento.py`, manifesto SHA-256).
Quem mudar a tabela muda aqui, sobe `VERSAO_CONTRATO` e copia.

Quem escreve o quê:

- "Preparar campo" (SAP Gerente) baixa o arquivo do clone, cria a tabela com a
  linha da atividade (`criar`) e SÓ ENTÃO calcula o SHA-256 do arquivo, que
  grava ao lado em `<arquivo>.sha256` (`gravarSha256`, formato do `sha256sum`).
  O SHA-256 não cabe dentro do arquivo: gravá-lo mudaria os bytes que ele mede.
- "Abrir campo" (SAP Operador) lê a linha (`ler`) e confere o arquivo contra o
  `.sha256` antes da primeira abertura (`campo.conferirArquivo`).
- O quadro "Controle" (SAP Operador) grava `nome_usuario`, `usuario_uuid`,
  `data_inicio` e `data_fim` (`gravarControle`).
- "Devolver campo" (SAP Gerente) exige o controle preenchido e válido
  (`faltasDoControle`) ANTES de chamar o servidor, sobe o arquivo e, com a
  devolução aceita, grava as marcas `enviado_*` (`gravarEnvio`).

A tabela, uma linha por arquivo (a chave `k` só aceita 1):

    coluna              tipo     quem grava  conteúdo
    k                   INTEGER  Gerente     1 (uma linha por arquivo)
    versao_contrato     INTEGER  Gerente     VERSAO_CONTRATO
    atividade_id        INTEGER  Gerente     id da atividade no SAP
    pacote              TEXT     Gerente     JSON do pacote da atividade SEM
                                             segredo (`contrato.pacoteParaCampo`
                                             do Gerente), o mesmo que ia ao
                                             `public.sap_local.json_atividade`
    moldura             TEXT     Gerente     a geometria da unidade de trabalho
                                             em WKT, EPSG:4326 (era a coluna
                                             `geom` do `sap_local`)
    data_inicio         TEXT     Operador    instante ISO 8601 em UTC
    data_fim            TEXT     Operador    ('2026-12-03T11:00:00Z')
    nome_usuario        TEXT     Operador    nome de quem executou
    usuario_uuid        TEXT     Operador    UUID v4 de quem executou (o
                                             `usuario_uuid` do SAP 3.0)
    enviado_sha256      TEXT     Gerente     SHA-256 do arquivo que subiu
    enviado_repo_id     TEXT     Gerente     `dsg_meta.repo_id` do que subiu
    enviado_seq         INTEGER  Gerente     `dsg_seq.last` do que subiu
    enviado_divergente  TEXT     Gerente     motivo, quando a resposta da
                                             devolução não confere com o arquivo

Os nomes das colunas de controle são os do `public.sap_local` e os do corpo do
`PUT /api/gerencia_producao/finalizar_modo_local`; as marcas `enviado_*` saíram
de dentro do pacote (`versionamento.enviado_*`) para colunas. O pacote leva em
`versionamento.arquivo` o nome do arquivo baixado, e não leva mais o `sha256`.

A tabela NÃO entra em `gpkg_contents`: é tabela de controle, como as `dsg_*` do
serviço, que também não entram; registrada como `attributes` ela viraria
camada de dado do usuário no QGIS, convite a editá-la. E o nome não casa com
os objetos de controle que o serviço compara na devolução (`dsg_*`, `v_*` e
`*_dsg_*`, `CONTROL_SCHEMA` em `versionamento/backend/service/src/field_file.rs`
do `controle_acervo`), nem com tabela de classe (`f_<hash>`): o serviço não a
compara, e uma escrita nela depois do download não vira `field_tampered`.

Sem dependência do QGIS nem do pacote do plugin (só a biblioteca padrão): o
módulo é copiado igual para o SAP Gerente, e as provas o usam fora do QGIS.
"""
import calendar
import datetime
import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path

TABELA='sap_campo'
VERSAO_CONTRATO=1
SUFIXO_SHA256='.sha256'
COLUNAS_CONTROLE=('data_inicio','data_fim','nome_usuario','usuario_uuid')
COLUNAS_ENVIO=('enviado_sha256','enviado_repo_id','enviado_seq','enviado_divergente')
COLUNAS=('k','versao_contrato','atividade_id','pacote','moldura')+COLUNAS_CONTROLE+COLUNAS_ENVIO
DDL='''CREATE TABLE sap_campo (
  k INTEGER PRIMARY KEY CHECK (k = 1),
  versao_contrato INTEGER NOT NULL,
  atividade_id INTEGER NOT NULL,
  pacote TEXT NOT NULL,
  moldura TEXT NOT NULL,
  data_inicio TEXT,
  data_fim TEXT,
  nome_usuario TEXT,
  usuario_uuid TEXT,
  enviado_sha256 TEXT,
  enviado_repo_id TEXT,
  enviado_seq INTEGER,
  enviado_divergente TEXT
)'''
# Os padrões dos objetos de controle que o serviço compara na devolução
# (`field_file.rs`, CONTROL_SCHEMA). A tabela não pode casar com nenhum.
PADROES_DE_CONTROLE_DO_SERVICO=('dsg_*','v_*','*_dsg_*')
# O `usuarioUuid()` do Joi do `finalizar_modo_local` é `guid({ version: 'uuidv4' })`.
_UUID_V4=re.compile('[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}',re.IGNORECASE)
_HEX64=re.compile('[0-9a-f]{64}')
_ROTULOS={'data_inicio':'a data de início','data_fim':'a data de fim','nome_usuario':'o nome do usuário',
          'usuario_uuid':'o UUID do usuário'}


class SapCampoError(ValueError):
    """A tabela `sap_campo` do arquivo não pode ser usada: a mensagem diz por quê e o que fazer."""


def _nome(caminho):
    return os.path.basename(str(caminho))


def _leitura(caminho):
    """Leitura que não muda os bytes do arquivo (o SHA-256 dele é conferido depois)
    nem deixa arquivo ao lado dele.

    Sem `-wal`, `-shm` nem `-journal` ao lado, tudo o que foi gravado está no
    arquivo principal e ninguém o tem aberto em WAL: a leitura é `immutable`. A
    conexão `mode=ro` num GeoPackage em modo WAL (o do serviço) CRIA o `-wal` e o
    `-shm` e, só de leitura, não os apaga ao fechar: o "Preparar campo", que relê
    a `sap_campo` como prova da escrita, entregava a pasta com os dois ao lado."""
    uri=Path(caminho).resolve().as_uri()
    if not any(os.path.exists(str(caminho)+sufixo) for sufixo in ('-wal','-shm','-journal')):
        return sqlite3.connect(uri+'?immutable=1',uri=True)
    try:
        db=sqlite3.connect(uri+'?mode=ro',uri=True,timeout=5)
        db.execute('SELECT 1 FROM sqlite_master LIMIT 1')
        return db
    except sqlite3.Error:
        return sqlite3.connect(uri+'?immutable=1',uri=True)


def _escrita(caminho):
    if not os.path.isfile(str(caminho)):
        raise SapCampoError('GeoPackage de campo não encontrado: '+_nome(caminho)+'.')
    return sqlite3.connect(str(caminho),timeout=10,isolation_level=None)


def consolidar(caminho):
    """Leva o `-wal` para o arquivo principal (checkpoint TRUNCATE). Devolve True
    quando não sobrou nada no `-wal`; False quando outro programa segura o arquivo."""
    wal=str(caminho)+'-wal'
    if not (os.path.exists(wal) or os.path.exists(str(caminho)+'-shm')):
        return True
    db=sqlite3.connect(str(caminho),timeout=10)
    try:
        ocupado=db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()[0]
    finally:
        db.close()
    return not ocupado and not (os.path.exists(wal) and os.path.getsize(wal)>0)


def criar(caminho,atividade_id,pacote,moldura):
    """Cria a tabela no GeoPackage baixado, com a linha da atividade (SAP Gerente, "Preparar campo").

    O arquivo acabou de vir do servidor: uma `sap_campo` que ele já traga é de
    uma devolução anterior do mesmo clone, e é trocada pela desta preparação,
    na mesma transação. O `-wal` é consolidado no fim, para o SHA-256 que se
    calcula depois medir tudo."""
    if not isinstance(pacote,dict):
        raise SapCampoError('O pacote da atividade não é um objeto JSON.')
    if not (isinstance(moldura,str) and moldura.strip()):
        raise SapCampoError('A atividade '+str(atividade_id)+' não tem a geometria da unidade de trabalho (moldura).')
    db=_escrita(caminho)
    try:
        db.execute('BEGIN IMMEDIATE')
        try:
            db.execute('DROP TABLE IF EXISTS '+TABELA)
            db.execute(DDL)
            db.execute('INSERT INTO '+TABELA+' (k, versao_contrato, atividade_id, pacote, moldura) VALUES (1, ?, ?, ?, ?)',
                       (VERSAO_CONTRATO,int(atividade_id),json.dumps(pacote,ensure_ascii=False),moldura.strip()))
            db.execute('COMMIT')
        except BaseException:
            db.execute('ROLLBACK')
            raise
    except sqlite3.Error as erro:
        raise SapCampoError('Não foi possível gravar a tabela '+TABELA+' no arquivo '+_nome(caminho)+': '+str(erro)) from None
    finally:
        db.close()
    if not consolidar(caminho):
        raise SapCampoError('O arquivo '+_nome(caminho)+' ficou com gravação no -wal, em uso por outro programa.')


def ler(caminho):
    """A linha da `sap_campo` do arquivo, com o `pacote` já lido do JSON. Não muda os bytes."""
    nome=_nome(caminho)
    if not os.path.isfile(str(caminho)):
        raise SapCampoError('GeoPackage de campo não encontrado: '+nome+'.')
    try:
        db=_leitura(caminho)
    except sqlite3.Error as erro:
        raise SapCampoError('O arquivo '+nome+' não abre como GeoPackage: '+str(erro)) from None
    try:
        try:
            linha=db.execute('SELECT '+', '.join(COLUNAS)+' FROM '+TABELA).fetchall()
        except sqlite3.Error:
            raise SapCampoError('O arquivo '+nome+' não tem a tabela '+TABELA+' com as colunas do contrato: não é um '
                                'arquivo de campo preparado pelo SAP Gerente 2.5.0 ou posterior ("Preparar campo").') from None
    finally:
        db.close()
    if len(linha)!=1:
        raise SapCampoError('A tabela '+TABELA+' do arquivo '+nome+' tem '+str(len(linha))+' linhas, e o contrato diz uma.')
    registro=dict(zip(COLUNAS,linha[0]))
    if registro['versao_contrato']!=VERSAO_CONTRATO:
        raise SapCampoError('A tabela '+TABELA+' do arquivo '+nome+' é da versão '+str(registro['versao_contrato'])+
                            ' do contrato, e este plugin lê a versão '+str(VERSAO_CONTRATO)+'. Atualize o plugin.')
    try:
        pacote=json.loads(registro['pacote'])
    except (TypeError,ValueError):
        pacote=None
    if not isinstance(pacote,dict):
        raise SapCampoError('O pacote da tabela '+TABELA+' do arquivo '+nome+' não é JSON legível.')
    registro['pacote']=pacote
    return registro


def _atualizar(caminho,valores):
    db=_escrita(caminho)
    try:
        cursor=db.execute('UPDATE '+TABELA+' SET '+', '.join(c+' = ?' for c in valores)+' WHERE k = 1',tuple(valores.values()))
        if cursor.rowcount!=1:
            raise SapCampoError('O arquivo '+_nome(caminho)+' não tem a linha da tabela '+TABELA+'.')
    except sqlite3.Error as erro:
        raise SapCampoError('Não foi possível gravar na tabela '+TABELA+' do arquivo '+_nome(caminho)+': '+str(erro)) from None
    finally:
        db.close()


def instante(texto):
    """Instante ISO 8601 com fuso, normalizado em UTC ('2026-12-03T11:00:00Z'); SapCampoError sem fuso ou ilegível."""
    bruto=str(texto or '').strip()
    if not bruto:
        raise SapCampoError('instante vazio')
    legivel=bruto[:-1]+'+00:00' if bruto.endswith(('Z','z')) else bruto
    try:
        valor=datetime.datetime.fromisoformat(legivel)
    except ValueError:
        raise SapCampoError('instante ilegível: '+bruto) from None
    if valor.tzinfo is None:
        raise SapCampoError('instante sem fuso horário: '+bruto)
    return valor.astimezone(datetime.timezone.utc).replace(microsecond=0).strftime('%Y-%m-%dT%H:%M:%SZ')


def segundos(texto):
    """Segundos desde 1970 de um instante do contrato, ou None (o quadro "Controle" lê assim)."""
    try:
        normal=instante(texto)
    except SapCampoError:
        return None
    return calendar.timegm(datetime.datetime.strptime(normal,'%Y-%m-%dT%H:%M:%SZ').timetuple())


def gravarControle(caminho,nome_usuario,usuario_uuid,data_inicio,data_fim):
    """Quadro "Controle" do SAP Operador: quem executou e quando, em UTC."""
    _atualizar(caminho,{'nome_usuario':str(nome_usuario or '').strip() or None,
                        'usuario_uuid':str(usuario_uuid or '').strip().lower() or None,
                        'data_inicio':instante(data_inicio),'data_fim':instante(data_fim)})


def faltasDoControle(registro):
    """O que impede a devolução no controle da linha: lista vazia quando tudo está
    preenchido e válido para o `finalizar_modo_local` (o Joi do servidor)."""
    faltas=[]
    for coluna in COLUNAS_CONTROLE:
        if not str(registro.get(coluna) or '').strip():
            faltas.append(_ROTULOS[coluna]+' ('+coluna+') está vazio')
    datas={}
    for coluna in ('data_inicio','data_fim'):
        if str(registro.get(coluna) or '').strip():
            try:
                datas[coluna]=instante(registro[coluna])
            except SapCampoError as erro:
                faltas.append(_ROTULOS[coluna]+' ('+coluna+'): '+str(erro))
    if len(datas)==2 and datas['data_fim']<datas['data_inicio']:
        faltas.append('a data de fim ('+datas['data_fim']+') é anterior à de início ('+datas['data_inicio']+')')
    uuid=str(registro.get('usuario_uuid') or '').strip()
    if uuid and not _UUID_V4.fullmatch(uuid):
        faltas.append('o UUID do usuário (usuario_uuid) não é um UUID v4: '+uuid)
    return faltas


def corpoDaFinalizacao(registro):
    """O corpo do `PUT /api/gerencia_producao/finalizar_modo_local`, da linha já conferida."""
    return {'atividade_id':int(registro['atividade_id']),'data_inicio':instante(registro['data_inicio']),
            'data_fim':instante(registro['data_fim']),'usuario_uuid':str(registro['usuario_uuid']).strip().lower()}


def gravarEnvio(caminho,enviado_sha256,enviado_repo_id=None,enviado_seq=None,enviado_divergente=None):
    """Marcas da devolução aceita (SAP Gerente, "Devolver campo")."""
    _atualizar(caminho,{'enviado_sha256':enviado_sha256,'enviado_repo_id':enviado_repo_id,
                        'enviado_seq':None if enviado_seq is None else int(enviado_seq),
                        'enviado_divergente':enviado_divergente})


def sha256(caminho,bloco=1<<20):
    digest=hashlib.sha256()
    with open(str(caminho),'rb') as arquivo:
        for parte in iter(lambda:arquivo.read(bloco),b''):
            digest.update(parte)
    return digest.hexdigest()


def caminhoSha256(caminho):
    return str(caminho)+SUFIXO_SHA256


def gravarSha256(caminho,valor):
    """`<arquivo>.sha256` ao lado do arquivo, no formato do `sha256sum` (confere com `sha256sum -c`)."""
    with open(caminhoSha256(caminho),'w',encoding='utf-8',newline='\n') as arquivo:
        arquivo.write(valor+'  '+_nome(caminho)+'\n')


def lerSha256(caminho):
    """O SHA-256 do `<arquivo>.sha256` ao lado, ou None quando ele não existe ou não é legível."""
    try:
        with open(caminhoSha256(caminho),encoding='utf-8') as arquivo:
            texto=arquivo.read().strip()
    except OSError:
        return None
    valor=(texto.split() or [''])[0].lower()
    return valor if _HEX64.fullmatch(valor) else None
