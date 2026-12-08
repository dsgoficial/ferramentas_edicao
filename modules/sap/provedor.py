# -*- coding: utf-8 -*-
"""O provedor `dsgversioning` no QGIS, seja qual for o plugin que o registrou.

O registro de conexões do provedor (`_connections`, em `provider.py`) é uma
variável do MÓDULO, e `register_provider` não registra de novo uma chave que o
QGIS já tem: quando o SAP Operador carrega antes, o QGIS abre toda camada
`dsgversioning` pela classe do módulo DELE, e uma conexão registrada na cópia
deste plugin (`modules/versionamento/`) fica invisível para a camada, que não
abre ("Sem conexão com o versionamento do SAP"). O SAP Gerente, a terceira
cópia, tem o mesmo módulo.

Por isso a conexão vai para o módulo DONO do provedor registrado, achado pela
classe do provedor que o QGIS instancia (uma camada sonda sem endereço, que não
fala com a rede) e, se isso falhar, pelo módulo carregado cujo `_metadata` (o
registro que ele fez) não é nulo. Sem ninguém registrado, a cópia deste plugin
registra e é a dona.

A conexão de outro plugin para o mesmo servidor não é substituída: trocá-la
poria o token deste plugin nas camadas do SAP Operador, que gravam com a
identidade do token. Quando ela existe, a sessão deste plugin é a dela
(`sessaoDoOperador`). A sessão que o Operador ENTREGA pela integração da 2.6.0
(`integracao.py`) registra a conexão só quando ele ainda não registrou a sua.
"""
import sys

from qgis.core import Qgis, QgsMessageLog, QgsVectorLayer

from ..versionamento import provider as copia
from ..versionamento.client import service_base

LOG_TAG = "Ferramentas de Edição"
_ATRIBUTOS = ("register_connection", "connection_for", "make_uri", "parse_uri", "PROVIDER_KEY")
# Conexões que ESTE plugin registrou, por base do repasse.
_nossas = {}


def _ehModuloDoProvedor(modulo):
    return modulo is not None and all(hasattr(modulo, nome) for nome in _ATRIBUTOS)


def _moduloDaClasse():
    """O módulo da classe que o QGIS instancia para a chave do provedor.

    O endereço da sonda não é vazio (com endereço vazio o QgsVectorLayer não
    cria provedor) e não tem `service`, `repo` nem `dataset`: o provedor recusa
    em `parse_uri`, antes de qualquer pedido, e fica inválido."""
    sonda = QgsVectorLayer("sonda=1", "sonda_dsgversioning", copia.PROVIDER_KEY)
    provedor = sonda.dataProvider()
    if provedor is None:
        return None
    modulo = sys.modules.get(type(provedor).__module__)
    return modulo if _ehModuloDoProvedor(modulo) else None


def _moduloComRegistro():
    """O módulo carregado que guardou o registro do provedor (`_metadata`)."""
    for modulo in list(sys.modules.values()):
        if _ehModuloDoProvedor(modulo) and getattr(modulo, "_metadata", None) is not None:
            if getattr(modulo, "PROVIDER_KEY", None) == copia.PROVIDER_KEY:
                return modulo
    return None


def moduloDono():
    """O módulo `provider` que o QGIS usa para abrir camadas `dsgversioning`.

    Registra a cópia deste plugin quando ninguém registrou (idempotente: com a
    chave já no QGIS, `register_provider` não faz nada)."""
    copia.register_provider()
    dono = _moduloDaClasse() or _moduloComRegistro()
    if dono is None:
        raise RuntimeError(
            "O provedor dsgversioning está registrado no QGIS, mas o módulo que o registrou "
            "não foi encontrado: reinicie o QGIS."
        )
    return dono


def baseDoServico(servidor):
    """A base do repasse do SAP (`<servidor>/api/versionamento/servico`)."""
    return service_base(servidor)


def conexaoExistente(servidor):
    """A conexão já registrada no provedor dono para o servidor, ou None."""
    dono = moduloDono()
    return dono.connection_for(baseDoServico(servidor))


def sessaoDoOperador(servidor):
    """SessaoSap sobre a conexão que outro plugin (o SAP Operador) registrou
    para este servidor, ou None quando não há."""
    from .sessao import SessaoSap

    if not servidor:
        return None
    try:
        conexao = conexaoExistente(servidor)
    except (ValueError, RuntimeError):
        return None
    if conexao is None or _nossas.get(baseDoServico(servidor)) is conexao:
        return None
    return SessaoSap.deConexao(servidor, conexao)


def conectar(sessao):
    """Registra a conexão da sessão no provedor DONO e devolve (dono, base).

    A conexão que outro plugin registrou para o mesmo servidor fica: a camada
    lê com o token dela (ver o cabeçalho)."""
    dono = moduloDono()
    base = baseDoServico(sessao.servidor)
    existente = dono.connection_for(base)
    if existente is not None and _nossas.get(base) is not existente and sessao.origem != "operador":
        QgsMessageLog.logMessage(
            "O provedor dsgversioning já tem a conexão de outro plugin (o SAP Operador) para este "
            "servidor; as camadas da carta usam a sessão dele.",
            LOG_TAG,
            Qgis.MessageLevel.Info,
        )
        return dono, base
    if sessao.origem == "operador":
        # A sessão é a do SAP Operador (a que ele registrou, ou a que ele entregou
        # pela integração da 2.6.0, `integracao.ativarSessao`). Sem conexão no dono
        # (o Operador ainda não abriu camada da atividade), ou com a conexão de um
        # login anterior DESTE plugin (outro usuário, talvez), registra a do
        # Operador: o token e o novo login dele são a mesma identidade das camadas
        # dele. A conexão que o próprio Operador registrou fica.
        if existente is None or _nossas.get(base) is existente:
            _nossas[base] = dono.register_connection(base, sessao.token, None, sessao.reautenticar)
        return dono, base
    _nossas[base] = dono.register_connection(base, sessao.token, None, sessao.reautenticar)
    return dono, base
