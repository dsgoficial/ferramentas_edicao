"""Cliente do serviço de versionamento PELO SAP 3.0 (só biblioteca padrão).

Portado de `versionamento/qgis_plugin/dsg_versioning_qgis/client.py`. Muda só o
endereço e a credencial: o QGIS não fala mais com o serviço, fala com o repasse
do SAP (`<servidor SAP>/api/versionamento/servico`), que repassa para
`VERSIONAMENTO_URL/api/*` e põe ele mesmo o segredo do serviço e o `X-Dsg-Actor`
(o login do token). O cliente manda `Authorization: Bearer <token do SAP>`, o
mesmo token das outras chamadas do plugin, e nenhum `actor` próprio.

O token é lido a cada pedido (`token` pode ser uma função), porque o SAP o
renova no novo login; um 401 chama `reauth` uma vez e repete o pedido.
O JSON do Python preserva os inteiros de 64 bits com sinal.
"""
import json
import gzip
import io
import zlib
from urllib.error import HTTPError
from urllib.parse import urlencode,urlsplit
from urllib.request import Request,urlopen

# Rota do repasse no SAP (contrato-sap.md, seção 5).
SERVICE_ROUTE='/api/versionamento/servico'
# Código estável do 409 de um `request_id` já usado com outro conteúdo
# (controle_acervo versionamento/backend/service/src/save.rs, `replay`, e
# error.rs, `REQUEST_REUSED`): o serviço recusa para não gravar em dobro, e
# nada foi gravado. Repetir com o mesmo identificador daria a mesma recusa.
REQUEST_REUSED='request_reused'
# Teto de uma resposta JSON: uma geometria no teto do serviço (32 MiB de WKB)
# vem em base64 (42,7 MB) pela rota da geometria de um item, um lado por pedido;
# o repasse do SAP lê até 64 MiB de uma resposta nomeada.
RESPONSE_BYTES=64*1024*1024
# Tempo limite do cliente (D7, decisão do chefe da DGEO, 2026-12-05). O POST
# grava (salvamento, cada parte do salvamento em partes, desfazer, divisão,
# fusão, resolução de conflito) numa
# transação interativa do serviço com 5 s de trava e 30 s POR INSTRUÇÃO
# (controle_acervo versionamento/backend/storage-pg-conn/src/tx.rs,
# INTERACTIVE_STATEMENT_TIMEOUT), e o repasse do SAP não põe teto: com 30 s no
# cliente, o lote grande sob carga desistia antes de o serviço terminar e
# deixava o operador sem saber se gravou. A leitura continua em 30 s.
READ_TIMEOUT=30
WRITE_TIMEOUT=120
REQUEST_REUSED_TEXT=('O serviço recusou o pedido porque o identificador dele já tinha sido usado com outro conteúdo '
                     '(é a proteção contra gravar em dobro). Nada foi gravado. Repita a ação: o plugin manda um '
                     'identificador novo.')


def refusal_message(error):
    """Texto de uma recusa do serviço para o operador: o do `request_reused`
    tem frase própria, o resto vai como o serviço disse."""
    if getattr(error,'code',None)==REQUEST_REUSED: return REQUEST_REUSED_TEXT
    return str(error)


class ServiceError(ValueError):
    """Recusa ou falha do serviço, com o status HTTP (0 quando inacessível).

    `violations` lista o que o modelo do repositório (ou a permissão da etapa,
    código `permission`) recusou num salvamento (`{dataset, id, field, code,
    detail}` cada), vazia para outro erro. `code` é o código estável do
    serviço, sobre o qual o plugin decide; a mensagem só se mostra.
    `answer` é o corpo inteiro da resposta de erro (dict), ou None: o recibo
    de um salvamento em partes ainda incompleto (404 `save_staged`) traz em
    `staged` as partes que chegaram e as que faltam."""
    def __init__(self,message,status=0,violations=None,code=None,answer=None):
        super().__init__(message)
        self.status=status
        self.violations=list(violations or [])
        self.code=code
        self.answer=answer if isinstance(answer,dict) else None


def check_url(url):
    """Base do repasse: http(s)://servidor[:porta]/caminho, sem credencial, consulta ou fragmento."""
    parsed=urlsplit(str(url or ''))
    if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError('Use o endereço HTTP do repasse do SAP (http://servidor/api/versionamento/servico), sem credenciais.')
    return str(url).rstrip('/')


def service_base(sap_server):
    """Base do repasse a partir do servidor do SAP (com ou sem o `/api` final)."""
    server=str(sap_server or '').rstrip('/')
    if server.endswith('/api'): server=server[:-4]
    return check_url(server+SERVICE_ROUTE)


def _refusal(error,limit=1024*1024):
    """(mensagem, código, violações, corpo) de uma resposta de erro do serviço ou do SAP."""
    violations=None; code=None; answer=None
    try:
        answer=json.loads(error.read(limit))
        message=answer.get('error') or answer.get('message')
        if not isinstance(message,str): raise KeyError('error')
        code=answer.get('code') if isinstance(answer.get('code'),str) else None
        listed=answer.get('violations')
        if isinstance(listed,list): violations=[item for item in listed if isinstance(item,dict)]
    except (ValueError,KeyError,TypeError,AttributeError,RecursionError):
        message='Falha HTTP '+str(error.code)
    return message,code,violations,(answer if isinstance(answer,dict) else None)


class Client:
    def __init__(self,url,token='',reauth=None):
        self.url=check_url(url)
        self._token=token
        self._reauth=reauth
        self.binary_features=False
        # Orçamento da página binária (decisão de 2026-12-05): a de várias
        # feições e a de uma feição só, no teto de uma geometria, como o
        # `/info` anuncia; sem anúncio (serviço anterior), 2 MiB nas duas.
        self.page_bytes=self.feature_page_bytes=2097152
        self.feature_vertices=None

    @property
    def token(self):
        value=self._token() if callable(self._token) else self._token
        return (value or '').strip()

    def _headers(self,extra=None):
        headers=dict(extra or {})
        token=self.token
        if token: headers['Authorization']='Bearer '+token
        return headers

    def _retry(self,error):
        """Um 401 com renovação de login disponível: renova e diz se vale repetir."""
        if error.code!=401 or not callable(self._reauth): return False
        try: return bool(self._reauth())
        except Exception: return False

    def request_text(self,path,body_text=None,method=None,timeout=None):
        """Manda `body_text` (JSON já serializado) e devolve o texto da resposta.
        Sem `timeout`, o POST espera WRITE_TIMEOUT e o resto, READ_TIMEOUT (D7)."""
        data=None if body_text is None else body_text.encode('utf-8')
        verb=method or ('GET' if data is None else 'POST')
        if timeout is None: timeout=WRITE_TIMEOUT if verb.upper()=='POST' else READ_TIMEOUT
        for attempt in (0,1):
            request=Request(self.url+path,data=data,method=verb,
                            headers=self._headers({'Content-Type':'application/json'}))
            try:
                with urlopen(request,timeout=timeout) as response:
                    content=response.read(RESPONSE_BYTES+1)
                    if len(content)>RESPONSE_BYTES:
                        raise ServiceError('Resposta excede orçamento do cliente; reduza a página.')
                    return content.decode('utf-8')
            except HTTPError as error:
                if attempt==0 and self._retry(error): continue
                message,code,violations,answer=_refusal(error)
                raise ServiceError(message,error.code,violations,code,answer) from None
            except OSError as error:
                raise ServiceError('Servidor SAP inacessível: '+str(getattr(error,'reason',error))) from None

    def request(self,path,body=None,method=None):
        text=None if body is None else json.dumps(body,ensure_ascii=False,allow_nan=False)
        result=json.loads(self.request_text(path,text,method))
        if path=='/info':
            self.binary_features='features_dsgp1' in result.get('capabilities',[])
            limits=result.get('limits') if isinstance(result.get('limits'),dict) else {}
            def positive(key,default):
                value=limits.get(key)
                return value if type(value) is int and value>0 else default
            self.page_bytes=positive('binary_page_bytes',2097152)
            self.feature_page_bytes=max(self.page_bytes,positive('binary_feature_bytes',self.page_bytes))
            self.feature_vertices=positive('geometry_vertices',None)
        return result

    def feature_page(self,path,materialize_geometry=True):
        from . import values
        if not self.binary_features:
            try:return values.loads(self.request_text(path))
            except ServiceError:raise
            except (ValueError,RecursionError) as error:
                raise ServiceError('Página JSON recebida inválida ou incompleta: '+str(error)) from None
        from .feature_page import decode,MEDIA_TYPE
        for attempt in (0,1):
            request=Request(self.url+path+('&' if '?' in path else '?')+'format=dsgp1',
                            headers=self._headers({'Accept':MEDIA_TYPE,'Accept-Encoding':'gzip'}))
            try:
                with urlopen(request,timeout=READ_TIMEOUT) as response:
                    if response.headers.get_content_type()!=MEDIA_TYPE:
                        raise ServiceError('Tipo de página incompatível com o serviço.')
                    # Uma feição acima do orçamento da página vem sozinha, até o teto anunciado.
                    budget=self.feature_page_bytes
                    content=response.read(budget+1)
                    if len(content)>budget: raise ServiceError('Página binária excede orçamento do cliente.')
                    coding=response.headers.get('Content-Encoding','identity')
                    if coding=='gzip':
                        with gzip.GzipFile(fileobj=io.BytesIO(content)) as stream: content=stream.read(budget+1)
                    elif coding!='identity': raise ServiceError('Codificação HTTP não suportada pelo cliente.')
                    if len(content)>budget: raise ServiceError('Página descomprimida excede orçamento do cliente.')
                    return decode(content,values.loads,materialize_geometry,self.page_bytes,
                                  self.feature_page_bytes,self.feature_vertices)
            except HTTPError as error:
                if attempt==0 and self._retry(error): continue
                message,code,_,_=_refusal(error)
                raise ServiceError(message,error.code,None,code) from None
            except ServiceError:
                raise
            except (EOFError,gzip.BadGzipFile,zlib.error,ValueError) as error:
                raise ServiceError('Página recebida inválida ou incompleta: '+str(error)) from None
            except OSError as error:
                raise ServiceError('Servidor SAP inacessível: '+str(getattr(error,'reason',error))) from None


def query(**values):
    return '?'+urlencode(values)
