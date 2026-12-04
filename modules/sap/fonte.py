# -*- coding: utf-8 -*-
"""A fonte da carta: o bloco `fonte` do JSON de edição, lido pelo provedor.

`fonte = {tipo: 'sap', repo_id, dado_producao_id, srid, modelo: {nome, versao}}`
(SAP 3.56.0, `metadado_ctrl.js`, `resolveFonteEdicao`): `repo_id` é a base viva
do dado de produção das unidades de trabalho da fase de Edição da folha, e o
modelo é o da base, lido do serviço.

QUAL REPOSITÓRIO SE LÊ (decisão do chefe da DGEO de 2026-12-03):
- dentro de uma atividade em execução do usuário cujo dado de produção é o da
  fonte, o CLONE da atividade (o repositório que o pacote do SAP Operador traz
  em `versionamento.repo_id`): a carta mostra o que o operador editou e ainda
  não integrou;
- fora dela (standalone, exportação remota, outro dado de produção, ou a pessoa
  sem atividade), a BASE, só leitura.
O pacote da atividade (`GET /api/distribuicao/verifica`) tem de dizer o dado de
produção em `versionamento.dado_producao_id`; sem ele não há como saber se o
clone é desta fonte, e a carta lê a base (o motivo vai para o log).

Toda camada abre só leitura (`somente_leitura=1`): a carta nunca grava.
"""
from urllib.parse import quote

from qgis.core import (
    Qgis,
    QgsFeatureRequest,
    QgsMessageLog,
    QgsVectorLayer,
)

from . import folha, provedor
from .sessao import ErroSap

LOG_TAG = provedor.LOG_TAG
CHAVES_DA_FONTE = ("tipo", "repo_id", "dado_producao_id", "srid", "modelo")


class ErroFonte(Exception):
    """A fonte do JSON não serve a esta carta (mensagem para o usuário)."""


def _log(mensagem, nivel=Qgis.MessageLevel.Info):
    QgsMessageLog.logMessage(mensagem, LOG_TAG, nivel)


def _normalizar(texto):
    return " ".join(str(texto or "").split()).casefold()


def _inteiro(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def versionamentoDaAtividade(sessao):
    """Seção `versionamento` da atividade em execução do usuário, ou None.

    403 (sem o perfil de operador na produção) e "sem atividade" são None; outra
    falha do SAP sobe, porque decidir sem a resposta poderia ler a base com a
    atividade aberta."""
    try:
        resposta = sessao.get("/distribuicao/verifica")
    except ErroSap as erro:
        if erro.status == 403:
            return None
        raise
    dados = resposta.get("dados") or {}
    if not isinstance(dados, dict):
        return None
    atividade = dados.get("atividade") or {}
    versionamento = dados.get("versionamento") or atividade.get("versionamento")
    return versionamento if isinstance(versionamento, dict) else None


class FonteSap:
    """Leitura das camadas de UMA carta pelo provedor `dsgversioning`."""

    def __init__(self, sessao, fonte, usarAtividade=True):
        self.sessao = sessao
        self.fonte = dict(fonte or {})
        self.dono, self.servico = provedor.conectar(sessao)
        self.repo, self.origem = self._repositorio(usarAtividade)
        self._datasets = None
        # [(tabela, motivo)] das camadas que não abriram.
        self.faltantes = []

    # Repositório -----------------------------------------------------------------

    def _repositorio(self, usarAtividade):
        base = str(self.fonte["repo_id"])
        if not usarAtividade:
            return base, "base"
        versionamento = versionamentoDaAtividade(self.sessao)
        if not versionamento or not versionamento.get("repo_id"):
            return base, "base"
        doPacote = _inteiro(versionamento.get("dado_producao_id"))
        daFonte = _inteiro(self.fonte.get("dado_producao_id"))
        if doPacote is None:
            _log(
                "A atividade em execução não diz o dado de produção do clone "
                "(versionamento.dado_producao_id ausente no pacote do SAP): a carta lê a base "
                "{0}, sem as edições não integradas da atividade.".format(base),
                Qgis.MessageLevel.Warning,
            )
            return base, "base"
        if doPacote != daFonte:
            return base, "base"
        return str(versionamento["repo_id"]), "atividade"

    def _cliente(self):
        conexao = self.dono.connection_for(self.servico)
        if conexao is None:
            raise ErroFonte("Sem conexão com o versionamento do SAP: entre no SAP de novo.")
        return conexao.client

    def _pedir(self, sufixo):
        return self._cliente().request("/repos/" + quote(self.repo, safe="") + sufixo)

    # Modelo ------------------------------------------------------------------------

    def conferirModelo(self, tipoProduto):
        """'' quando o modelo do repositório casa com a fonte e com o produto;
        senão, a mensagem do porquê."""
        try:
            resposta = self._pedir("/model")
        except Exception as erro:
            return "O modelo do repositório {0} não foi lido do SAP: {1}".format(self.repo, erro)
        modelo = resposta.get("model") if isinstance(resposta, dict) else None
        if not isinstance(modelo, dict) or not modelo.get("name") or not modelo.get("version"):
            return (
                "O repositório {0} não declara o modelo (nome e versão) no versionamento, e a "
                "carta não confere o produto contra a modelagem.".format(self.repo)
            )
        nome, versao = str(modelo["name"]), str(modelo["version"])
        esperado = self.fonte.get("modelo") or {}
        if _normalizar(nome) != _normalizar(esperado.get("nome")) or _normalizar(versao) != _normalizar(
            esperado.get("versao")
        ):
            return (
                "O modelo do repositório ({0} {1}) não é o da fonte do JSON ({2} {3}): gere o JSON "
                "de novo no SAP.".format(nome, versao, esperado.get("nome"), esperado.get("versao"))
            )
        if "orto" in str(tipoProduto or "").lower() and "orto" not in nome.lower():
            return (
                "O tipo de produto em exportação ({0}) não corresponde à modelagem da base "
                "({1} {2}).".format(tipoProduto, nome, versao)
            )
        return ""

    # Classes e camadas -----------------------------------------------------------------

    def datasets(self):
        """Nomes das classes do repositório (lidos uma vez)."""
        if self._datasets is None:
            resposta = self._pedir("/datasets")
            self._datasets = {
                d.get("name") for d in (resposta.get("datasets") or []) if isinstance(d, dict)
            }
        return self._datasets

    def dataset(self, schema, tabela):
        """O dataset da tabela: `schema.tabela` (o nome que o importador dá,
        `permissoes.dataset` no SAP) ou, numa base antiga, só a tabela."""
        nomes = self.datasets()
        for candidato in ("{0}.{1}".format(schema, tabela) if schema else None, tabela):
            if candidato and candidato in nomes:
                return candidato
        return None

    def camada(self, schema, tabela):
        """QgsVectorLayer só leitura da tabela, ou None (o motivo em `faltantes`)."""
        dataset = self.dataset(schema, tabela)
        if dataset is None:
            self._faltou(tabela, "classe ausente no repositório {0}".format(self.repo))
            return None
        uri = self.dono.make_uri(self.servico, self.repo, dataset, schema or "", tabela, read_only=True)
        layer = QgsVectorLayer(uri, tabela, self.dono.PROVIDER_KEY)
        if not layer.isValid():
            motivo = getattr(layer.dataProvider(), "open_error", None) or layer.error().summary() or "camada inválida"
            self._faltou(tabela, motivo)
            return None
        return layer

    def _faltou(self, tabela, motivo):
        self.faltantes.append((tabela, motivo))
        _log("Camada {0} da carta não abriu: {1}".format(tabela, motivo), Qgis.MessageLevel.Warning)

    # Conferências da folha -------------------------------------------------------------

    def temFeicaoNaFolha(self, schema, tabela, geometria4674):
        """Há feição da tabela no retângulo da folha? Lê no máximo UMA feição
        (pedido por área com `setLimit(1)`), e não a classe inteira."""
        layer = self.camada(schema, tabela)
        if layer is None:
            return False
        pedido = (
            QgsFeatureRequest()
            .setFilterRect(folha.retanguloNoCrs(geometria4674, layer.crs()))
            .setNoAttributes()
            .setLimit(1)
        )
        for _ in layer.getFeatures(pedido):
            return True
        return False
