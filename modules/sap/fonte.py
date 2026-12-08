# -*- coding: utf-8 -*-
"""A fonte da carta: o bloco `fonte` do JSON de edição, lido pelo provedor.

`fonte = {tipo: 'sap', repo_id, dado_producao_id, srid, modelo: {nome, versao}}`
(SAP 3.56.0, `metadado_ctrl.js`, `resolveFonteEdicao`): `repo_id` é a base viva
do dado de produção das unidades de trabalho da fase de Edição da folha, e o
modelo é o da base, lido do serviço.

QUAL REPOSITÓRIO SE LÊ (decisões do chefe da DGEO de 2026-12-03 e 2026-12-05):
- dentro de uma atividade em execução do usuário cujo dado de produção é o da
  fonte E cuja unidade de trabalho cobre a folha, o CLONE da atividade (o
  repositório que o pacote do SAP Operador traz em `versionamento.repo_id`): a
  carta mostra o que o operador editou e ainda não integrou;
- fora dela (standalone, outro dado de produção, folha que a UT da atividade não
  cobre, ou a pessoa sem atividade), a BASE, só leitura.
A cobertura da folha pela UT só se confere quando a moldura é dada
(`moldura4674`): na exportação de várias folhas do lote pela aba "Produtos do
SAP 3.0", só a folha da atividade sai do clone, porque o clone traz só o recorte
da UT e a outra folha sairia sem as feições de fora dele.
O pacote da atividade (`GET /api/distribuicao/verifica`) tem de dizer o dado de
produção em `versionamento.dado_producao_id`; sem ele não há como saber se o
clone é desta fonte, e a carta lê a base (o motivo vai para o log).

Toda camada abre só leitura (`somente_leitura=1`): a carta nunca grava.
"""
from urllib.parse import quote

from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsFeatureRequest,
    QgsGeometry,
    QgsMessageLog,
    QgsProject,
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


def atividadeEmExecucao(sessao):
    """{'versionamento': dict, 'atividade': dict} da atividade em execução do
    usuário, ou None.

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
    if not isinstance(atividade, dict):
        atividade = {}
    versionamento = dados.get("versionamento") or atividade.get("versionamento")
    if not isinstance(versionamento, dict):
        return None
    return {"versionamento": versionamento, "atividade": atividade}


def versionamentoDaAtividade(sessao):
    """Seção `versionamento` da atividade em execução do usuário, ou None."""
    emExecucao = atividadeEmExecucao(sessao)
    return emExecucao["versionamento"] if emExecucao else None


def geometriaDaUt4674(atividade):
    """A geometria da UT da atividade (`atividade.geom`, EWKT no EPSG da UT, como
    `retorna_dados_producao.sql` a manda) em EPSG:4674, ou None."""
    texto = str((atividade or {}).get("geom") or "").strip()
    if not texto:
        return None
    srid = 4674
    if texto.upper().startswith("SRID="):
        cabeca, _, texto = texto.partition(";")
        srid = _inteiro(cabeca.split("=", 1)[1]) or 4674
    geometria = QgsGeometry.fromWkt(texto)
    if geometria is None or geometria.isNull() or geometria.isEmpty():
        return None
    if srid != 4674:
        geometria.transform(
            QgsCoordinateTransform(
                QgsCoordinateReferenceSystem("EPSG:{0}".format(srid)),
                QgsCoordinateReferenceSystem("EPSG:4674"),
                QgsProject.instance(),
            )
        )
    return geometria


# Folga da cobertura da folha pela UT, em grau (cerca de 1 cm): a UT e a folha
# vêm da mesma moldura, mas a UT passa pelo EPSG do fuso e volta.
FOLGA_COBERTURA_GRAUS = 1e-7


def escolherRepositorio(fonte, emExecucao, moldura4674=None):
    """(repo, origem, atividade) de UMA folha: o clone da atividade em execução
    ('atividade') ou a base ('base'). `atividade` é {id, nome, unidade_trabalho}
    quando sai do clone, senão None. Ver o cabeçalho do módulo."""
    base = str(fonte["repo_id"])
    if not emExecucao:
        return base, "base", None
    versionamento = emExecucao.get("versionamento") or {}
    atividade = emExecucao.get("atividade") or {}
    if not versionamento.get("repo_id"):
        return base, "base", None
    doPacote = _inteiro(versionamento.get("dado_producao_id"))
    daFonte = _inteiro(fonte.get("dado_producao_id"))
    if doPacote is None:
        _log(
            "A atividade em execução não diz o dado de produção do clone "
            "(versionamento.dado_producao_id ausente no pacote do SAP): a carta lê a base "
            "{0}, sem as edições não integradas da atividade.".format(base),
            Qgis.MessageLevel.Warning,
        )
        return base, "base", None
    if doPacote != daFonte:
        return base, "base", None
    if moldura4674 is not None:
        ut = geometriaDaUt4674(atividade)
        if ut is None:
            _log(
                "A atividade em execução não diz a geometria da UT: a folha lê a base {0}, "
                "sem as edições não integradas da atividade.".format(base),
                Qgis.MessageLevel.Warning,
            )
            return base, "base", None
        if not ut.buffer(FOLGA_COBERTURA_GRAUS, 2).contains(QgsGeometry(moldura4674)):
            return base, "base", None
    resumo = {
        "id": atividade.get("id"),
        "nome": atividade.get("nome"),
        "unidade_trabalho": atividade.get("unidade_trabalho"),
    }
    return str(versionamento["repo_id"]), "atividade", resumo


_LER = object()


class FonteSap:
    """Leitura das camadas de UMA carta pelo provedor `dsgversioning`.

    `moldura4674` (QgsGeometry da folha em EPSG:4674) liga a conferência da
    cobertura da folha pela UT da atividade; `emExecucao` é o que
    `atividadeEmExecucao` devolveu, para o lote de folhas perguntar ao SAP uma vez
    só (sem ele, a FonteSap pergunta)."""

    def __init__(self, sessao, fonte, usarAtividade=True, moldura4674=None, emExecucao=_LER):
        self.sessao = sessao
        self.fonte = dict(fonte or {})
        self.dono, self.servico = provedor.conectar(sessao)
        # {id, nome, unidade_trabalho} da atividade cujo clone se lê, ou None.
        self.atividade = None
        self.repo, self.origem = self._repositorio(usarAtividade, moldura4674, emExecucao)
        self._datasets = None
        # [(tabela, motivo)] das camadas que não abriram.
        self.faltantes = []

    # Repositório -----------------------------------------------------------------

    def _repositorio(self, usarAtividade, moldura4674=None, emExecucao=_LER):
        if not usarAtividade:
            return str(self.fonte["repo_id"]), "base"
        if emExecucao is _LER:
            emExecucao = atividadeEmExecucao(self.sessao)
        repo, origem, self.atividade = escolherRepositorio(self.fonte, emExecucao, moldura4674)
        return repo, origem

    def descricaoDaOrigem(self):
        """De onde a carta se leu, para o relatório: o clone da atividade X ou a base."""
        if self.origem == "atividade":
            atividade = self.atividade or {}
            rotulo = "clone da atividade {0}".format(atividade.get("id"))
            if atividade.get("unidade_trabalho"):
                rotulo += " ({0})".format(atividade.get("unidade_trabalho"))
            return rotulo
        return "base (só leitura)"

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
        # Desde 2026-12-07 a carta ortoimagem é editada num banco EDGV Topo 2.0,
        # o mesmo modelo da topográfica (a EDGV Orto 3.0 deixou de existir):
        # a carta ortoimagem sobre outra modelagem é recusada.
        if "orto" in str(tipoProduto or "").lower() and "topo" not in nome.lower():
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
