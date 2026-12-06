# -*- coding: utf-8 -*-
"""Sessão do ferramentas_edicao no SAP 3.0: login, token e novo login no 401.

Como o `modules/sap/api/sapHttp.py` do SAP Operador: `POST /api/login` com
`cliente: 'ferramentas_edicao'`, a versão do QGIS e a lista dos plugins (o
servidor recusa o cliente sem eles, `login/login_schema.js`), servidor 3.x, e o
token no cabeçalho `authorization` das rotas do SAP. Um 401 (token vencido)
refaz o login uma vez com a credencial guardada e repete o pedido; o 403 é
falta de perfil, e novo login não o resolve.

O token e a credencial ficam só na memória do processo: nada vai para o
projeto, para o QSettings ou para arquivo. O QSettings guarda só o endereço do
servidor e o usuário, para preencher a janela de login.

Quando o SAP Operador está carregado no mesmo QGIS e já registrou no provedor a
conexão do mesmo servidor, `SessaoSap.deConexao` usa a sessão dele: mesmo
usuário, mesmo token, sem segundo login (ver `provedor.sessaoDoOperador`).

No QGIS os pedidos saem das QgsTask da aba e da exportação (`tarefa.py`), em
linhas do gerenciador de tarefas: cada linha usa a sua `requests.Session`
(`requests` não garante uma sessão HTTP partilhada entre linhas). Nada aqui
toca widget.
"""
import os
import threading
from configparser import ConfigParser

import requests

CLIENTE = "ferramentas_edicao"
TIMEOUT = 60 * 3
CHAVE_SERVIDOR = "ferramentas_edicao/sap/servidor"
CHAVE_USUARIO = "ferramentas_edicao/sap/usuario"
# Onde o SAP Operador guarda o último servidor (`controllers/loginCtrl.py`).
CHAVE_SERVIDOR_OPERADOR = "productiontools:server"


class ErroSap(Exception):
    """Recusa ou falha do SAP, com o status HTTP (0 quando inacessível)."""

    def __init__(self, mensagem, status=0):
        super().__init__(mensagem)
        self.status = status


def normalizarServidor(servidor):
    """`http(s)://servidor[:porta]`, sem barra final e sem o `/api`."""
    texto = str(servidor or "").strip().rstrip("/")
    if texto.endswith("/api"):
        texto = texto[:-4]
    if not (texto.startswith("http://") or texto.startswith("https://")):
        raise ErroSap(
            "Endereço do SAP inválido: use http://servidor[:porta], sem o /api."
        )
    return texto


def versaoDoQgis():
    from qgis.core import Qgis

    return str(Qgis.QGIS_VERSION).split("-")[0]


def _versaoDoMetadata(pasta):
    caminho = os.path.join(pasta, "metadata.txt")
    try:
        with open(caminho, encoding="utf-8") as arquivo:
            leitor = ConfigParser()
            leitor.read_file(arquivo)
        return leitor.get("general", "version").split("-")[0]
    except Exception:
        # Pasta sem metadata.txt, ou metadata sem [general] version: não é plugin.
        return None


def versoesDosPlugins():
    """[{nome, versao}] dos plugins, como o SAP Operador manda no login.

    No QGIS com interface, os plugins carregados (`qgis.utils.plugins`). Sem
    interface (standalone, serviço de exportação), nenhum plugin é carregado
    pelo QGIS: valem os instalados na pasta de plugins do perfil, porque o
    servidor confere a lista contra os plugins exigidos e recusaria a lista
    vazia."""
    vistos = {}
    try:
        from qgis.utils import plugins

        for nome, plugin in plugins.items():
            versao = _versaoDoMetadata(getattr(plugin, "plugin_dir", "") or "")
            if versao:
                vistos[nome] = versao
    except ImportError:
        pass
    if not vistos:
        pastas = []
        try:
            from qgis.core import QgsApplication

            pastas.append(os.path.join(QgsApplication.qgisSettingsDirPath(), "python", "plugins"))
        except ImportError:
            pass
        # A pasta onde este plugin está instalado (o standalone a põe no sys.path).
        pastas.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
        for pasta in pastas:
            if not os.path.isdir(pasta):
                continue
            for nome in sorted(os.listdir(pasta)):
                if nome in vistos:
                    continue
                versao = _versaoDoMetadata(os.path.join(pasta, nome))
                if versao:
                    vistos[nome] = versao
    return [{"nome": nome, "versao": versao} for nome, versao in sorted(vistos.items())]


class SessaoSap:
    """Servidor, token (texto ou função lida a cada pedido) e o novo login."""

    def __init__(self, servidor, token=None, credenciais=None, reautenticar=None, origem="login"):
        self.servidor = normalizarServidor(servidor)
        self._token = token
        self._credenciais = credenciais
        self._reautenticarExterno = reautenticar
        self._reautenticando = False
        # 'login' (esta sessão entrou), 'token' (token recebido pronto, sem
        # credencial) ou 'operador' (a sessão do SAP Operador reaproveitada).
        self.origem = origem
        self.usuario = (credenciais or {}).get("usuario")
        # Uma requests.Session por linha (a principal e as das QgsTask).
        self._local = threading.local()

    def _http(self):
        http = getattr(self._local, "http", None)
        if http is None:
            http = requests.Session()
            http.trust_env = False
            self._local.http = http
        return http

    # Construção --------------------------------------------------------------

    @classmethod
    def entrar(cls, servidor, usuario, senha):
        """Login no SAP; ErroSap com a mensagem do servidor quando recusa."""
        sessao = cls(servidor, credenciais={"usuario": usuario, "senha": senha})
        sessao._login()
        return sessao

    @classmethod
    def deToken(cls, servidor, token):
        """Sessão de um token já emitido (FERRAMENTAS_EDICAO_SAP_TOKEN no
        standalone): sem credencial, o 401 não tem novo login e vira erro."""
        if not str(token or "").strip():
            raise ErroSap("Token do SAP vazio.")
        return cls(servidor, token=str(token).strip(), origem="token")

    @classmethod
    def deConexao(cls, servidor, conexao):
        """A sessão do SAP Operador, pela conexão que ele registrou no provedor:
        o token é lido dela a cada pedido, e o novo login é o dela."""
        cliente = conexao.client
        return cls(
            servidor,
            token=lambda: cliente.token,
            reautenticar=getattr(cliente, "_reauth", None),
            origem="operador",
        )

    # Token ---------------------------------------------------------------------

    def token(self):
        valor = self._token() if callable(self._token) else self._token
        return str(valor or "").strip()

    def reautenticar(self):
        """Refaz o login (401); True quando há token novo. Nunca levanta."""
        if self._reautenticando:
            return False
        if callable(self._reautenticarExterno):
            try:
                return bool(self._reautenticarExterno())
            except Exception:
                return False
        if not self._credenciais:
            return False
        try:
            self._login()
            return True
        except Exception:
            return False

    def _login(self):
        self._reautenticando = True
        try:
            corpo = {
                "usuario": self._credenciais["usuario"],
                "senha": self._credenciais["senha"],
                "plugins": versoesDosPlugins(),
                "qgis": versaoDoQgis(),
                "cliente": CLIENTE,
            }
            resposta = self._enviar("post", "/login", corpo, comToken=False)
            if not str(resposta.get("version") or "").startswith("3."):
                raise ErroSap(
                    "Versão do servidor SAP incompatível: este plugin exige o SAP 3.x."
                )
            token = (resposta.get("dados") or {}).get("token")
            if not token:
                raise ErroSap("O SAP não devolveu o token do login.")
            self._token = token
        finally:
            self._reautenticando = False

    # Pedidos às rotas do SAP ------------------------------------------------------

    def _enviar(self, metodo, caminho, corpo=None, comToken=True):
        url = self.servidor + "/api" + caminho
        for tentativa in (0, 1):
            cabecalhos = {"content-type": "application/json"}
            if comToken and self.token():
                cabecalhos["authorization"] = self.token()
            try:
                resposta = getattr(self._http(), metodo)(
                    url, json=corpo, headers=cabecalhos, timeout=TIMEOUT
                )
            except requests.RequestException as erro:
                raise ErroSap("Servidor SAP inacessível: {0}".format(type(erro).__name__)) from None
            if (
                resposta.status_code == 401
                and comToken
                and tentativa == 0
                and self.reautenticar()
            ):
                continue
            return self._conferir(resposta)

    @staticmethod
    def _conferir(resposta):
        try:
            dados = resposta.json()
        except ValueError:
            dados = None
        if resposta.ok and isinstance(dados, dict):
            return dados
        mensagem = dados.get("message") if isinstance(dados, dict) else None
        if resposta.status_code == 401:
            mensagem = "Sessão do SAP expirada: entre de novo."
        raise ErroSap(
            mensagem or "Erro {0} no servidor SAP.".format(resposta.status_code),
            resposta.status_code,
        )

    def get(self, caminho):
        return self._enviar("get", caminho)

    def post(self, caminho, corpo):
        return self._enviar("post", caminho, corpo)


# A sessão do plugin, uma por processo -------------------------------------------

_atual = {"sessao": None}


def atual():
    """A sessão em uso, ou None antes do login."""
    return _atual["sessao"]


def definir(sessao):
    _atual["sessao"] = sessao
    return sessao


def encerrar():
    _atual["sessao"] = None


def servidorLembrado():
    """O último servidor do SAP deste plugin, ou o do SAP Operador."""
    try:
        from qgis.PyQt.QtCore import QSettings
    except ImportError:
        return ""
    ajustes = QSettings()
    return str(
        ajustes.value(CHAVE_SERVIDOR) or ajustes.value(CHAVE_SERVIDOR_OPERADOR) or ""
    )


def lembrar(servidor, usuario):
    """Guarda servidor e usuário (nunca a senha) para a próxima janela de login."""
    try:
        from qgis.PyQt.QtCore import QSettings
    except ImportError:
        return
    ajustes = QSettings()
    ajustes.setValue(CHAVE_SERVIDOR, servidor)
    ajustes.setValue(CHAVE_USUARIO, usuario)
