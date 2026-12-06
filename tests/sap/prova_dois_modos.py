# -*- coding: utf-8 -*-
"""Prova dos dois modos da exportação (2.5.0), no QGIS 4 real, sem interface.

Decisões do chefe da DGEO de 2026-12-05: o modo BANCO (JSON de edição em arquivo
com o bloco `banco`, PostGIS com o login digitado, como na branch qgis4) e o modo
SAP 3.0 (sem arquivo: projeto, lote e folhas escolhidos na aba "Produtos do SAP
3.0", ou --sap --uuid/--lote no standalone) convivem no mesmo plugin.

Roda o código de verdade do plugin (`config/jsonStructure.py`,
`factories/connectionSingleton.py`, `factories/mapBuilderUtils.py`,
`controllers/mapBuilderController.py`, `modules/sap/`) contra o servidor FALSO
do SAP Operador (`SAP_Operador/tests/versionamento/servidor_falso.py`, pelo
caminho), estendido AQUI com as rotas de produtos do SAP 3.0 na forma do
servidor (controle_acervo, `metadado_ctrl.js` listarFolhasJsonEdicaoLote e o
teste `json_edicao_folhas.test.js`). Sobe no loopback, em porta livre, só
durante a prova. Nenhum sistema real é tocado: o "banco" do modo banco é uma
porta FECHADA do loopback, e o construtor da carta e o exportador são dublês
(a montagem do layout e o PDF não são o que se prova aqui).

Uso (Windows, QGIS 4):
    set QT_QPA_PLATFORM=offscreen
    "<QGIS>\\bin\\python-qgis.bat" tests\\sap\\prova_dois_modos.py <saida.json> [--operador <pasta SAP_Operador>] [--plugin-pai <pasta que contém ferramentas_edicao>] [--git-plugin <clone com a branch qgis4>]

Sai com código 1 quando alguma conferência falha; o JSON de saída tem cada
conferência com o detalhe medido.

Como cada bloco reprova o código antigo (sap3 em 019f0b0e, `git archive
019f0b0e` numa pasta `ferramentas_edicao` passada em --plugin-pai): o 019f0b0e
não tem `modules/sap/produtos.py`, `modules/sap/abaProdutos.py` nem
`factories/connectionSingleton.py`, e a prova para no import. Os blocos medem
também o comportamento, para a reprovação não depender só do import:

- `validador_*`: o JSON de ARQUIVO com `banco` passa e o com `fonte` é recusado
  com a frase que manda para a aba "Produtos do SAP 3.0". No 019f0b0e o schema
  exigia `fonte`: o JSON com `banco` era recusado e o com `fonte` passava.
- `banco_uri_*` e `banco_filtro_*`: o ConnectionSingleton monta a URI do bloco
  banco com o login digitado, e o getLayersFromDB com essa URI aplica o filtro
  SQL st_relate da qgis4 (texto igual ao montado aqui pela mesma regra). No
  019f0b0e o getLayersFromDB trata a URI como FonteSap (`uri.camada`) e cai.
- `banco_codigo_*`: o código do modo banco é o da qgis4 byte a byte
  (getLayerFromPostgres, o getLayersFromDB renomeado getLayersFromPostgres, o
  connectionSingleton.py sem a linha de origem), lido por `git show qgis4:...`.
- `banco_grid_*`: o grid numérico do modo banco é o featureCount da qgis4; no
  019f0b0e o validate_numeric_grid chama `temFeicaoNaFolha` na URI e cai.
- `sap_rotas_*`: projetos e lotes (lote filtrado pelo NOME do projeto, como a
  rota devolve), folhas do lote com a falta, o JSON por uuid, o 400 da folha
  sem metadado e o 403 com a frase do perfil (operador e gerente da produção).
- `aba_*`: a aba "Produtos do SAP 3.0" lista projeto, lote e folhas (MI, INOM,
  nome, escala 1:25.000, fase, subfase, situação e o aviso com a falta no
  tooltip), busca por MI/INOM/nome, "Marcar todas" só nas visíveis, e o 403
  aparece com a frase do perfil. O diálogo tem as duas abas e diz o modo.
- `clone_*`: a folha só sai do clone da atividade quando o dado de produção é o
  da fonte E a UT cobre a folha; a folha que passa da UT sai da base. No
  019f0b0e não há `escolherRepositorio` e o clone valia para qualquer folha do
  mesmo dado (o clone só tem o recorte da UT).
- `export_*`: exportação de três folhas de um lote, sem arquivo: a com
  metadado sai, a sem metadado (400 do SAP) e a sem grid numérico na folha
  ficam no relatório com o motivo, e as outras seguem; o relatório diz de onde
  cada folha foi lida. No 019f0b0e o run só lê `dlg.json` e, sem arquivo,
  para em "Não foi inserido um arquivo", sem relatório.
- `sessao_*`: os dois modos na mesma sessão do QGIS: a camada do PostGIS e a do
  dsgversioning dão a tabela por `tabelaDaCamada`, o getLayersFromDB despacha
  por tipo, e o modo banco não derruba a sessão do SAP nem o inverso.
- `banco_json_fonte_*`: no modo banco, o arquivo com `fonte` é recusado antes
  de pedir o construtor da carta.
- `fundo_*` (pendência do lançamento decidida em 2026-12-05): a aba, o login e a
  exportação em lote pelo SAP rodam em segundo plano. Com o servidor falso LENTO
  (atraso por rota), um relógio de 20 ms na linha principal mede o maior vão do
  laço de eventos enquanto o pedido corre: a chamada volta na hora e o vão fica
  abaixo do atraso. O cancelamento (aba, login e lote) devolve a interface antes
  de o servidor responder, e a resposta atrasada é ignorada. Cada pedido ao SAP
  é registrado com a linha em que rodou (fora da principal) e cada passo que mexe
  em widget ou monta a carta também (na principal). No lote, a folha com erro
  inesperado (KeyError na moldura) fica no relatório e as outras seguem, o
  progresso diz "Folha i de N", e o relatório só aparece depois de a janela de
  progresso fechar.

  Como reprova o código anterior (sap3 em 95970000, `git archive 95970000` numa
  pasta `ferramentas_edicao` passada em --plugin-pai): lá a aba, o login e o run
  do modo SAP pedem na linha principal com o cursor de espera, então a chamada
  leva o atraso inteiro, o laço de eventos fica parado o atraso inteiro, os
  pedidos rodam na linha principal, não há cancelamento, e o KeyError de uma
  folha derruba o lote.
"""
import argparse
import ast
import copy
import importlib
import importlib.util
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from argparse import Namespace
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

AQUI = Path(__file__).resolve().parent
PLUGIN = AQUI.parents[1]

parser = argparse.ArgumentParser()
parser.add_argument("saida")
parser.add_argument("--operador", default=str(PLUGIN.parent / "SAP_Operador"))
parser.add_argument("--plugin-pai", default=str(PLUGIN.parent))
parser.add_argument("--git-plugin", default=str(PLUGIN))
ARGS = parser.parse_args()

from qgis.core import (  # noqa: E402
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsDataSourceUri,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsProject,
    QgsRectangle,
    QgsVectorLayer,
)

app = QgsApplication([], True)
app.initQgis()
# `config/jsonStructure.py` importa `qgis.processing`, que mora nos plugins do QGIS.
sys.path.append(os.path.join(QgsApplication.prefixPath(), "python", "plugins"))
sys.path.insert(0, ARGS.plugin_pai)

log = {"checks": {}, "pulados": {}, "erros": []}


def check(nome, condicao, detalhe=None):
    log["checks"][nome] = {"ok": bool(condicao), "detalhe": detalhe}
    print(("OK    " if condicao else "FALHA ") + nome + ("" if detalhe is None else ": " + str(detalhe)))


def pular(nome, motivo):
    log["pulados"][nome] = motivo
    print("PULADO " + nome + ": " + motivo)


def carregarPacote(nome, pasta):
    """Carrega `pasta` como o pacote `nome` (import relativo funciona)."""
    spec = importlib.util.spec_from_file_location(
        nome, os.path.join(pasta, "__init__.py"), submodule_search_locations=[pasta]
    )
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def exemplo(schema):
    """Um JSON com as chaves obrigatórias do schema, valores de mentira."""
    saida = {}
    for item in schema:
        if not item.get("required"):
            continue
        tipo, filhos = item["type"], item["children"]
        if tipo is dict:
            saida[item["key"]] = exemplo(filhos or [])
        elif tipo is list:
            saida[item["key"]] = [exemplo(filhos)] if filhos else []
        elif tipo is int:
            saida[item["key"]] = 1
        elif tipo is float:
            saida[item["key"]] = 1.0
        elif tipo is bool:
            saida[item["key"]] = True
        else:
            saida[item["key"]] = "x"
    return saida


def esperar(condicao, segundos=10.0, aoGirar=None):
    """Gira o laço de eventos (as QgsTask entregam o resultado nele) até a condição
    valer ou o tempo acabar; devolve a condição."""
    from qgis.PyQt.QtCore import QCoreApplication

    limite = time.perf_counter() + segundos
    while time.perf_counter() < limite:
        QCoreApplication.processEvents()
        if aoGirar is not None:
            aoGirar()
        if condicao():
            return True
        time.sleep(0.005)
    QCoreApplication.processEvents()
    return bool(condicao())


def ocupada(objeto):
    """O objeto tem pedido em voo? (o código anterior não tinha `ocupada`: pedia na
    linha principal e já voltava com a resposta)."""
    funcao = getattr(objeto, "ocupada", None)
    return bool(funcao()) if callable(funcao) else False


class Batimento:
    """Relógio de 20 ms na linha principal: o maior vão entre dois toques é o tempo
    em que o laço de eventos ficou parado (a interface congelada)."""

    def __init__(self):
        from qgis.PyQt.QtCore import QTimer

        self.marcas = []
        self.relogio = QTimer()
        self.relogio.setInterval(20)
        self.relogio.timeout.connect(lambda: self.marcas.append(time.perf_counter()))

    def medir(self, acao, condicao, segundos=10.0, aoGirar=None):
        """Roda `acao()` e espera `condicao`; devolve o tempo da chamada, o maior vão
        do laço e o total, em segundos."""
        self.marcas = []
        self.relogio.start()
        t0 = time.perf_counter()
        acao()
        chamada = time.perf_counter() - t0
        chegou = esperar(condicao, segundos, aoGirar)
        t1 = time.perf_counter()
        self.relogio.stop()
        pontos = [t0] + [m for m in self.marcas if t0 <= m <= t1] + [t1]
        vao = max(b - a for a, b in zip(pontos, pontos[1:]))
        return {"chamada_s": round(chamada, 3), "maior_vao_s": round(vao, 3), "total_s": round(t1 - t0, 3),
                "chegou": chegou}


def naPrincipal():
    return threading.current_thread() is threading.main_thread()


def portaFechada():
    """Uma porta do loopback sem ninguém ouvindo: a conexão é recusada na hora."""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    porta = s.getsockname()[1]
    s.close()
    return porta


def fonteDoMetodo(texto, classe, metodo):
    """O texto da definição de `classe.metodo` no código-fonte `texto`."""
    arvore = ast.parse(texto)
    for no in ast.walk(arvore):
        if isinstance(no, ast.ClassDef) and no.name == classe:
            for filho in no.body:
                if isinstance(filho, ast.FunctionDef) and filho.name == metodo:
                    return ast.get_source_segment(texto, filho)
    return None


# Servidor falso com as rotas de produtos do SAP 3.0 ------------------------------------

PROJETOS = [
    {"projeto_id": 1, "projeto": "Projeto de Foz", "descricao": None, "status": "Em execução", "lotes": 1, "versoes": 3},
    {"projeto_id": 2, "projeto": "Projeto alheio", "descricao": None, "status": "Em execução", "lotes": 1, "versoes": 1},
]
LOTES = [
    {"id": 7, "nome": "Lote de Foz", "pit": 2026, "projeto": "Projeto de Foz"},
    {"id": 8, "nome": "Lote alheio", "pit": 2026, "projeto": "Projeto alheio"},
]
FALTA = "A versão não tem informacoes_edicao: cadastre os metadados de edição no SAP 3.0"


def iniciarComProdutos(falso):
    """O servidor falso do SAP Operador com as rotas de projetos, lotes, folhas do lote
    e JSON por uuid. Devolve (servidor, estado, url)."""
    estado = falso.Estado()
    estado.semPerfil = False
    estado.folhas = []
    estado.jsons = {}
    # {prefixo do caminho: segundos}: o servidor LENTO do bloco `fundo_*`.
    estado.atrasos = {}

    def envelope(dados):
        return {"version": "3.32.0", "success": True, "message": "ok", "dados": dados}

    def produtos(path):
        if path == "/api/acompanhamento/projetos":
            return 200, envelope(copy.deepcopy(PROJETOS))
        if path == "/api/acompanhamento/lotes":
            return 200, envelope(copy.deepcopy(LOTES))
        prefixoLote = "/api/metadados/json_edicao/lote/"
        if path.startswith(prefixoLote) and path.endswith("/folhas"):
            if estado.semPerfil:
                return 403, {"version": "3.32.0", "success": False, "message": "Sem permissão"}
            loteId = path[len(prefixoLote):-len("/folhas")]
            if not loteId.isdigit():
                return 400, {"version": "3.32.0", "success": False, "message": "loteId inválido"}
            if int(loteId) != 7:
                return 404, {"version": "3.32.0", "success": False, "message": "Lote não encontrado"}
            return 200, envelope({
                "lote": {"id": 7, "nome": "Lote de Foz", "projeto_id": 1, "projeto_nome": "Projeto de Foz"},
                "folhas": copy.deepcopy(estado.folhas),
            })
        prefixoJson = "/api/metadados/json_edicao/produto/"
        if path.startswith(prefixoJson):
            uuid = path[len(prefixoJson):]
            if uuid not in estado.jsons:
                return 404, {"version": "3.32.0", "success": False, "message": "Versão não encontrada"}
            resposta = estado.jsons[uuid]
            if isinstance(resposta, str):
                return 400, {"version": "3.32.0", "success": False, "message": resposta}
            return 200, envelope({"json": copy.deepcopy(resposta), "erros": []})
        return None

    original = falso.Handler._route

    class Handler(falso.Handler):
        pass

    Handler.estado = estado

    def _route(self, method):
        path = urlsplit(self.path).path
        for prefixo, segundos in list(estado.atrasos.items()):
            if path.startswith(prefixo):
                time.sleep(segundos)
                break
        if method == "GET":
            with estado.lock:
                resposta = produtos(path)
                if resposta is not None:
                    estado.pedidos.append({"method": method, "path": path, "query": {}, "body": None,
                                           "authorization": self.headers.get("Authorization"),
                                           "actor_header": None})
                    auth = self.headers.get("Authorization") or ""
                    if auth.replace("Bearer ", "") != estado.token:
                        return self._send(401, {"version": "3.32.0", "success": False, "message": "Token inválido"})
                    return self._send(*resposta)
        return original(self, method)

    Handler._route = _route
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor, estado, "http://127.0.0.1:" + str(servidor.server_address[1])


# Molduras das folhas, em EPSG:4674. A UT da atividade do servidor falso é
# (-51.02 -30.02, -50.9 -29.95): A e C dentro dela, FORA passa da borda leste.
MOLDURA = {
    "A": QgsRectangle(-51.0, -30.0, -50.95, -29.97),
    "B": QgsRectangle(-50.95, -30.0, -50.93, -29.97),
    "C": QgsRectangle(-50.93, -29.99, -50.91, -29.96),
    "FORA": QgsRectangle(-50.92, -30.0, -50.85, -29.97),
}


def principal():
    operador = Path(ARGS.operador)
    sys.path.insert(0, str(operador / "tests" / "versionamento"))
    falso = importlib.import_module("servidor_falso")
    # O SAP Operador carrega PRIMEIRO e registra o provedor (o dono, como no QGIS).
    carregarPacote("operador_versionamento", str(operador / "modules" / "versionamento"))
    importlib.import_module("operador_versionamento.provider").register_provider()

    from ferramentas_edicao.config import jsonStructure
    from ferramentas_edicao.config.configDefaults import ConfigDefaults
    from ferramentas_edicao.controllers import mapBuilderController as controllerMod
    from ferramentas_edicao.factories.connectionSingleton import ConnectionSingleton
    from ferramentas_edicao.factories.mapBuilderUtils import MapBuilderUtils
    from ferramentas_edicao.modules.sap import fonte as fonteMod
    from ferramentas_edicao.modules.sap import produtos
    from ferramentas_edicao.modules.sap import sessao as sessaoSap
    from ferramentas_edicao.modules.sap.camadas import tabelaDaCamada
    from ferramentas_edicao.modules.sap.sessao import ErroSap, SessaoSap

    if (PLUGIN / ".env").exists():
        log["erros"].append("há um .env na raiz do plugin: o debugMode pula a validação do JSON")

    produtoTopo = "Carta Topográfica"
    productPath = PLUGIN / "modules" / "mapBuilder" / "resources" / "products" / "topoMap" / "2_0"

    # 1. Validador: banco em arquivo, fonte só do SAP ----------------------------------------
    arquivo = exemplo(jsonStructure.data_structure[produtoTopo])
    check("validador_arquivo_com_banco_passa",
          "banco" in arquivo and "fonte" not in arquivo and jsonStructure.validate_dict(arquivo, produtoTopo),
          sorted(arquivo))
    comFonte = dict(arquivo, fonte={"tipo": "sap", "repo_id": "r", "dado_producao_id": 1, "srid": 4674,
                                    "modelo": {"nome": "EDGV Topo 2.0", "versao": "0.20.0"}})
    mensagem = jsonStructure.validate_arquivo(comFonte)
    check("validador_arquivo_com_fonte_recusado",
          not jsonStructure.validate_dict(comFonte, produtoTopo) and "Produtos do SAP 3.0" in mensagem, mensagem)
    doSap = exemplo(jsonStructure.schema_for(produtoTopo, jsonStructure.ORIGEM_SAP))
    doSap["fonte"]["tipo"] = "sap"
    check("validador_sap_com_fonte_passa",
          jsonStructure.validate_dict(doSap, produtoTopo, origem=jsonStructure.ORIGEM_SAP), sorted(doSap))
    check("validador_sap_com_banco_recusado",
          not jsonStructure.validate_dict(dict(doSap, banco=arquivo["banco"]), produtoTopo,
                                          origem=jsonStructure.ORIGEM_SAP), None)

    # 2. O código do modo banco é o da qgis4, byte a byte -------------------------------------
    def daQgis4(caminho):
        try:
            return subprocess.run(["git", "-C", ARGS.git_plugin, "show", "qgis4:" + caminho],
                                  capture_output=True, check=True).stdout.decode("utf-8")
        except Exception as erro:  # sem git ou sem a branch
            pular("banco_codigo_" + Path(caminho).stem, "git show qgis4:{0}: {1}".format(caminho, type(erro).__name__))
            return None

    mbuQgis4 = daQgis4("factories/mapBuilderUtils.py")
    if mbuQgis4 is not None:
        atual = (PLUGIN / "factories" / "mapBuilderUtils.py").read_text(encoding="utf-8").replace("\r\n", "\n")
        mbuQgis4 = mbuQgis4.replace("\r\n", "\n")
        check("banco_codigo_getLayerFromPostgres_igual",
              fonteDoMetodo(atual, "MapBuilderUtils", "getLayerFromPostgres")
              == fonteDoMetodo(mbuQgis4, "MapBuilderUtils", "getLayerFromPostgres"), None)
        antigo = fonteDoMetodo(mbuQgis4, "MapBuilderUtils", "getLayersFromDB") or ""
        check("banco_codigo_getLayersFromPostgres_igual",
              fonteDoMetodo(atual, "MapBuilderUtils", "getLayersFromPostgres")
              == antigo.replace("def getLayersFromDB(", "def getLayersFromPostgres(", 1), None)
    csQgis4 = daQgis4("factories/connectionSingleton.py")
    if csQgis4 is not None:
        atual = (PLUGIN / "factories" / "connectionSingleton.py").read_text(encoding="utf-8").replace("\r\n", "\n")
        semOrigem = "\n".join(l for l in atual.split("\n") if not l.startswith("# origem: branch qgis4"))
        check("banco_codigo_connectionSingleton_igual", semOrigem == csQgis4.replace("\r\n", "\n"), None)

    # 3. Modo banco: URI, filtro st_relate e grid ---------------------------------------------
    porta = str(portaFechada())
    bancoJson = {"servidor": "127.0.0.1", "porta": porta, "nome": "edgv_prova"}
    conexao = ConnectionSingleton()
    uri = conexao.getConnection(bancoJson, "usuario_prova", "senha-ficticia")
    check("banco_uri_do_bloco_banco",
          isinstance(uri, QgsDataSourceUri) and (uri.host(), uri.port(), uri.database(), uri.username())
          == ("127.0.0.1", porta, "edgv_prova", "usuario_prova"),
          {"host": uri.host(), "database": uri.database(), "username": uri.username()})
    check("banco_uri_singleton_reaproveita", ConnectionSingleton().getConnection(
        bancoJson, "usuario_prova", "senha-ficticia") is uri and ConnectionSingleton() is conexao, None)

    camadaBanco = MapBuilderUtils().getLayerFromPostgres(
        QgsDataSourceUri(uri), {"schema": "edgv", "table": "edicao_grid_numerico_p"})
    camadaBanco.setName("Camada do banco")
    check("banco_camada_postgres_com_a_tabela",
          camadaBanco.providerType() == "postgres" and '"edgv"."edicao_grid_numerico_p"' in camadaBanco.source(),
          camadaBanco.providerType())

    subsets = []

    class CamadaEspia(QgsVectorLayer):
        def setSubsetString(self, texto):
            subsets.append(texto)
            return True

    class UtilsEspia(MapBuilderUtils):
        def getLayerFromPostgres(self, uri, data):
            camada = CamadaEspia("Point?crs=EPSG:31982", data.get("table"), "memory")
            return camada

    featA = QgsFeature()
    featA.setGeometry(QgsGeometry.fromRect(MOLDURA["A"]))
    dadosBanco = {"scale": 25, "equidistancia": 10, "exibirAuxiliar": 0, "productType": "topoMap"}
    soGrid = lambda camadas: [c for c in camadas if c.get("table") == "edicao_grid_numerico_p"]  # noqa: E731
    try:
        camadas, _ = UtilsEspia().getLayersFromDB(QgsDataSourceUri(uri), dadosBanco, ConfigDefaults(),
                                                  productPath, "map", soGrid, featA)
        geometria = UtilsEspia().transformGeometryIfNecessary(QgsFeature(featA).geometry(), "EPSG:4674", "EPSG:31982")
        esperado = f"st_relate(geom,st_geomfromewkt('SRID=31982;{geometria.asWkt()}'),'T********')"
        check("banco_filtro_st_relate_da_qgis4", len(camadas) == 1 and subsets == [esperado],
              {"subsets": [s[:60] for s in subsets]})
    except Exception as erro:
        check("banco_filtro_st_relate_da_qgis4", False, "{0}: {1}".format(type(erro).__name__, erro))

    controlador = controllerMod.MapBuildController(Namespace(), None, ConfigDefaults())
    original = MapBuilderUtils.getLayerFromPostgres
    try:
        MapBuilderUtils.getLayerFromPostgres = lambda self, u, d: QgsVectorLayer("Point?crs=EPSG:31982", d["table"], "memory")
        vazio = controlador.validate_numeric_grid(QgsDataSourceUri(uri), featA)

        def comUmPonto(self, u, d):
            camada = QgsVectorLayer("Point?crs=EPSG:31982", d["table"], "memory")
            f = QgsFeature()
            f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(1, 1)))
            camada.dataProvider().addFeatures([f])
            return camada

        MapBuilderUtils.getLayerFromPostgres = comUmPonto
        cheio = controlador.validate_numeric_grid(QgsDataSourceUri(uri), featA)
        check("banco_grid_featureCount_da_qgis4", vazio is False and cheio is True, {"vazio": vazio, "cheio": cheio})
    except Exception as erro:
        check("banco_grid_featureCount_da_qgis4", False, "{0}: {1}".format(type(erro).__name__, erro))
    finally:
        MapBuilderUtils.getLayerFromPostgres = original

    # 4. Modo SAP: o servidor falso com as rotas de produtos ------------------------------------
    servidor, estado, url = iniciarComProdutos(falso)
    estado.model = lambda: {"digest": "e" * 64, "name": "EDGV Topo 2.0", "version": "0.20.0",
                            "domains": {}, "classes": {}}
    estado.specs["edgv.edicao_grid_numerico_p"] = {
        "name": "edgv.edicao_grid_numerico_p", "geometry_type": "Point", "srid": 4674, "z": False,
        "fields": [{"name": "nome", "kind": "text", "nullable": True}]}
    identidade = falso._id()
    estado.features["edgv.edicao_grid_numerico_p"] = {identidade: {
        "id": identidade, "properties": {"nome": "na folha A"},
        "geometry": {"type": "Point", "coordinates": [-50.975, -29.985]}}}

    pasta = Path(tempfile.mkdtemp(prefix="prova_dois_modos_"))
    if " " in str(pasta):
        log["erros"].append("a pasta temporária tem espaço: o MDE da prova é recusado pelo validador")
    mde = pasta / "mde.tif"
    from osgeo import gdal, osr

    raster = gdal.GetDriverByName("GTiff").Create(str(mde), 20, 10, 1, gdal.GDT_Byte)
    raster.SetGeoTransform([-51.1, 0.015, 0, -29.9, 0, -0.015])
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(4674)
    raster.SetProjection(srs.ExportToWkt())
    raster.GetRasterBand(1).Fill(1)
    raster = None

    fonteSap = {"tipo": "sap", "repo_id": estado.atividade, "dado_producao_id": 7, "srid": 4674,
                "modelo": {"nome": "EDGV Topo 2.0", "versao": "0.20.0"}}

    def jsonDaFolha(mi, inom, nome):
        dados = exemplo(jsonStructure.schema_for(produtoTopo, jsonStructure.ORIGEM_SAP))
        dados.update({"tipo_produto": produtoTopo, "versao_produto": "2.0", "inom": inom, "nome": nome,
                      "mde_diagrama_elevacao": {"caminho_mde": str(mde), "epsg": "4674"},
                      "fonte": copy.deepcopy(fonteSap)})
        return dados

    def folha(letra, mi, inom, nome, fase, subfase, situacao, faltas):
        return {"uuid_versao": "uuid-" + letra, "versao_id": ord(letra), "produto_id": 100 + ord(letra),
                "mi": mi, "inom": inom, "nome": nome, "escala": 25000,
                "subtipo_produto": {"id": 2, "nome": "Carta Topográfica - T34-700"},
                "fase": fase, "subfase": subfase, "situacao": situacao, "faltas": faltas}

    edicao = ({"id": 4, "nome": "Edição"}, {"id": 40, "nome": "Edição da carta"})
    estado.folhas = [
        folha("A", "2833-1", "SG-22-V-C-II-1", "Foz Oeste", *edicao, "em_execucao", []),
        folha("B", "2833-2", "SG-22-V-C-II-2", "Foz Leste", None, None, "nao_iniciada", [FALTA]),
        folha("C", "2833-3", "SG-22-V-C-II-3", "Foz Sul", *edicao, "concluida", []),
    ]
    estado.jsons = {
        "uuid-A": jsonDaFolha("2833-1", "SG-22-V-C-II-1", "Foz Oeste"),
        "uuid-B": FALTA,
        "uuid-C": jsonDaFolha("2833-3", "SG-22-V-C-II-3", "Foz Sul"),
    }

    sessaoSap.encerrar()
    sessao = sessaoSap.definir(SessaoSap.entrar(url, "usuario.teste", "senha-ficticia"))

    projetos = produtos.listarProjetos(sessao)
    check("sap_rotas_projetos", [p["nome"] for p in projetos] == ["Projeto alheio", "Projeto de Foz"]
          and projetos[1]["id"] == 1, projetos)
    foz = projetos[1]
    lotes = produtos.listarLotes(sessao, foz)
    check("sap_rotas_lotes_pelo_nome_do_projeto", [l["id"] for l in lotes] == [7], lotes)
    lista = produtos.listarFolhas(sessao, 7)
    check("sap_rotas_folhas_com_a_falta",
          [f["uuid_versao"] for f in lista["folhas"]] == ["uuid-A", "uuid-B", "uuid-C"]
          and lista["folhas"][1]["faltas"] == [FALTA] and lista["lote"]["projeto_nome"] == "Projeto de Foz",
          [f["faltas"] for f in lista["folhas"]])
    check("sap_rotas_json_por_uuid", produtos.jsonDaFolha(sessao, "uuid-A")["inom"] == "SG-22-V-C-II-1", None)
    try:
        produtos.jsonDaFolha(sessao, "uuid-B")
        check("sap_rotas_json_sem_metadado_recusado", False, "não levantou")
    except produtos.ErroProduto as erro:
        check("sap_rotas_json_sem_metadado_recusado", erro.mensagens == [FALTA], erro.mensagens)
    try:
        produtos.listarFolhas(sessao, 999)
        check("sap_rotas_lote_inexistente_404", False, "não levantou")
    except ErroSap as erro:
        check("sap_rotas_lote_inexistente_404", erro.status == 404 and "Lote não encontrado" in str(erro), str(erro))
    estado.semPerfil = True
    try:
        produtos.listarFolhas(sessao, 7)
        check("sap_rotas_403_frase_do_perfil", False, "não levantou")
    except ErroSap as erro:
        check("sap_rotas_403_frase_do_perfil",
              erro.status == 403 and "operador e gerente da produção" in str(erro), str(erro))
    estado.semPerfil = False
    check("sap_rotas_caminhos_do_servidor", {p["path"] for p in estado.pedidos} >= {
        "/api/acompanhamento/projetos", "/api/acompanhamento/lotes",
        "/api/metadados/json_edicao/lote/7/folhas", "/api/metadados/json_edicao/produto/uuid-A"}, None)

    # 5. A aba "Produtos do SAP 3.0" e o diálogo --------------------------------------------------
    from qgis.PyQt import QtCore, QtWidgets
    from ferramentas_edicao.modules.sap import abaProdutos as abaMod

    avisos = []
    QtWidgets.QMessageBox.warning = staticmethod(lambda parent, titulo, texto, *a, **k: avisos.append(texto))
    aba = abaMod.AbaProdutosSap()
    aba.carregarProjetos()
    esperar(lambda: not ocupada(aba))
    aba.comboProjeto.setCurrentIndex(aba.comboProjeto.findText("Projeto de Foz"))
    check("aba_lote_do_projeto", [aba.comboLote.itemText(i) for i in range(aba.comboLote.count())]
          == ["Escolha o lote", "Lote de Foz"], None)
    aba.comboLote.setCurrentIndex(1)
    esperar(lambda: not ocupada(aba))
    tabela = aba.tabela

    def celula(linha, coluna):
        return tabela.item(linha, coluna).text()

    check("aba_tres_folhas", tabela.rowCount() == 3, tabela.rowCount())
    check("aba_colunas", [tabela.horizontalHeaderItem(c).text() for c in range(tabela.columnCount())]
          == ["MI", "INOM", "Nome", "Escala", "Fase", "Subfase", "Situação", "Aviso"], None)
    check("aba_linha_da_folha_a", [celula(0, c) for c in range(7)]
          == ["2833-1", "SG-22-V-C-II-1", "Foz Oeste", "1:25.000", "Edição", "Edição da carta", "em execução"],
          [celula(0, c) for c in range(7)])
    avisoB = tabela.item(1, abaMod.COL_AVISO)
    check("aba_aviso_com_a_falta_no_tooltip", avisoB.text().startswith("Falta metadado") and FALTA in avisoB.toolTip()
          and celula(0, abaMod.COL_AVISO) == "", avisoB.toolTip())
    check("aba_folha_sem_atividade_sem_fase", celula(1, 4) == "" and celula(1, 6) == "não iniciada", None)
    aba.busca.setText("2833-3")
    visiveis = [l for l in range(3) if not tabela.isRowHidden(l)]
    check("aba_busca_por_mi", visiveis == [2], visiveis)
    aba.marcarTodas.click()
    check("aba_marcar_todas_so_as_visiveis", [f["uuid_versao"] for f in aba.folhasMarcadas()] == ["uuid-C"],
          [f["uuid_versao"] for f in aba.folhasMarcadas()])
    aba.busca.setText("foz")
    check("aba_busca_por_nome_sem_caixa", [l for l in range(3) if not tabela.isRowHidden(l)] == [0, 1, 2], None)
    tabela.item(0, abaMod.COL_MI).setCheckState(QtCore.Qt.CheckState.Checked)
    check("aba_folhas_marcadas_sao_os_dicts_da_rota",
          [f["uuid_versao"] for f in aba.folhasMarcadas()] == ["uuid-A", "uuid-C"]
          and aba.folhasMarcadas()[0]["faltas"] == [], None)
    estado.semPerfil = True
    aba.carregarFolhas()
    esperar(lambda: not ocupada(aba))
    check("aba_403_frase_do_perfil", avisos and "operador e gerente da produção" in avisos[-1]
          and tabela.rowCount() == 0, avisos[-1:] if avisos else None)
    estado.semPerfil = False
    try:
        from ferramentas_edicao.resources.dialogs.editionPluginDialog import EditionPluginDialog

        dialogo = EditionPluginDialog()
        abas = [dialogo.tabsModo.tabText(i) for i in range(dialogo.tabsModo.count())]
        modoBanco = dialogo.modoAtual()
        dialogo.tabsModo.setCurrentWidget(dialogo.tabSap)
        check("aba_dialogo_com_as_duas_abas",
              abas == ["Arquivos JSON (banco)", "Produtos do SAP 3.0"] and modoBanco == "banco"
              and dialogo.modoAtual() == "sap" and hasattr(dialogo, "username") and hasattr(dialogo, "password"),
              abas)
    except Exception as erro:
        check("aba_dialogo_com_as_duas_abas", False, "{0}: {1}".format(type(erro).__name__, erro))

    # 6. Clone da atividade só com a UT cobrindo a folha -----------------------------------------
    emExecucao = {"versionamento": {"repo_id": "clone-da-atividade", "dado_producao_id": 7},
                  "atividade": {"id": 101, "nome": "Edição", "unidade_trabalho": "UT-TESTE-1",
                                "geom": "SRID=4674;POLYGON((-51.02 -30.02,-50.9 -30.02,-50.9 -29.95,"
                                        "-51.02 -29.95,-51.02 -30.02))"}}
    dentro = fonteMod.escolherRepositorio(fonteSap, emExecucao, QgsGeometry.fromRect(MOLDURA["A"]))
    passa = fonteMod.escolherRepositorio(fonteSap, emExecucao, QgsGeometry.fromRect(MOLDURA["FORA"]))
    outroDado = fonteMod.escolherRepositorio(dict(fonteSap, dado_producao_id=8), emExecucao,
                                             QgsGeometry.fromRect(MOLDURA["A"]))
    check("clone_ut_cobre_le_o_clone", dentro[:2] == ("clone-da-atividade", "atividade") and dentro[2]["id"] == 101,
          dentro[:2])
    check("clone_folha_passa_da_ut_le_a_base", passa[:2] == (estado.atividade, "base"), passa[:2])
    check("clone_outro_dado_le_a_base", outroDado[:2] == (estado.atividade, "base"), outroDado[:2])

    # 7. Exportação de três folhas pelo SAP, sem arquivo ----------------------------------------
    exportadas = []
    lidas = []
    # (passo, rodou na linha principal?) da montagem e da exportação da carta.
    linhasDaCarta = []

    class Composicao:
        def clone(self):
            return self

    class Composicoes:
        def getComposition(self, dados):
            return Composicao()

    class Exportador:
        dados = None

        def export(self, composicao):
            linhasDaCarta.append(("export", naPrincipal()))
            nome = self.dados["inom"] + ".pdf"
            (saidaExport / nome).write_bytes(b"%PDF-prova")
            exportadas.append(nome)
            return True, ""

    class Construtor:
        disableAdditionalMasks = False

        def setParams(self, dados, defaults, conexao, composicao, feicao, camada):
            self.dados, self.defaults, self.conexao, self.feicao = dados, defaults, conexao, feicao

        def run(self, debugMode):
            linhasDaCarta.append(("run", naPrincipal()))
            # Lê as camadas como o construtor de verdade (getLayersFromDB), pela fonte da folha.
            camadas, _ = MapBuilderUtils().getLayersFromDB(
                self.conexao, self.dados, self.defaults, productPath, "map", soGrid, self.feicao)
            lidas.append((self.dados["inom"], type(self.conexao).__name__,
                          [(tabelaDaCamada(c), c.providerType(), len(list(c.getFeatures()))) for c in camadas]))

        def removeLayers(self, debugMode):
            pass

        def cleanProject(self, debugMode):
            pass

    pedidosDeConstrutor = []

    class Controlador(controllerMod.MapBuildController):
        def setColorPalette(self):
            pass

        def getComplementaryData(self, dados):
            letra = {"SG-22-V-C-II-1": "A", "SG-22-V-C-II-2": "B", "SG-22-V-C-II-3": "C"}[dados["inom"]]
            camada = QgsVectorLayer("Polygon?crs=EPSG:4674", "moldura", "memory")
            feicao = QgsFeature()
            feicao.setGeometry(QgsGeometry.fromRect(MOLDURA[letra]))
            camada.dataProvider().addFeatures([feicao])
            camada.updateExtents()
            dados.update({"mi": dados.get("mi", letra), "scale": 25, "epsg": "4674", "hemisphere": "S",
                          "timeZone": 22, "equidistancia": 10, "exibirAuxiliar": 0})
            return camada, feicao

        def getProductBuilder(self, productType, versionFolder):
            pedidosDeConstrutor.append(productType)
            return Construtor()

        def getExporter(self, dlg, dados, debugMode):
            exportador = Exportador()
            exportador.dados = dados
            return exportador

    saidaExport = pasta / "saida"
    saidaExport.mkdir()
    sessaoSap.encerrar()
    argumentos = Namespace(tipo="Carta Topográfica 2.0", json=[], exportFolder=str(saidaExport),
                           username=None, password=None, sap=url, sapUsername="usuario.teste",
                           sapPassword="senha-ficticia", token=None, uuid=[], lote=7,
                           exportTiff=False, exportTiffWithoutGrid=False, disableAdditionalMasks=False)
    controladorSap = Controlador(argumentos, None, ConfigDefaults())
    controladorSap.compositions = Composicoes()
    try:
        relatorio = controladorSap.run()
    except Exception as erro:
        relatorio = None
        log["erros"].append("run no modo SAP: {0}: {1}".format(type(erro).__name__, erro))
    porFolha = {item["uuid"]: item for item in (relatorio or [])}
    check("export_relatorio_uma_linha_por_folha", sorted(porFolha) == ["uuid-A", "uuid-B", "uuid-C"],
          sorted(porFolha))
    a, b, c = (porFolha.get(u, {}) for u in ("uuid-A", "uuid-B", "uuid-C"))
    check("export_folha_com_metadado_sai", a.get("ok") is True and exportadas[:1] == ["SG-22-V-C-II-1.pdf"]
          and (saidaExport / "SG-22-V-C-II-1.pdf").exists(), {"exportadas": exportadas, "a": a})
    check("export_folha_sem_metadado_no_relatorio", b.get("ok") is False
          and any(FALTA in m for m in b.get("mensagens", [])), b)
    check("export_folha_sem_grid_no_relatorio", c.get("ok") is False
          and any("edicao_grid_numerico_p" in m for m in c.get("mensagens", [])), c)
    check("export_falha_nao_derruba_as_outras", c.get("origem") is not None and len(exportadas) == 1, None)
    check("export_relatorio_diz_a_origem", a.get("origem") == "base (só leitura)", a.get("origem"))
    resumo, linhas = controladorSap.textoDoRelatorioSap()
    check("export_texto_do_relatorio", resumo.startswith("Exportação pelo SAP 3.0: 1 de 3")
          and "lida de: base (só leitura)" in linhas[0] and "NÃO exportada" in linhas[1], linhas)
    check("export_camadas_pelo_dsgversioning", bool(lidas) and lidas[0][1] == "FonteSap"
          and lidas[0][2] == [("edicao_grid_numerico_p", "dsgversioning", 1)], lidas)

    # --uuid: só as folhas pedidas.
    exportadas.clear()
    argumentosUuid = Namespace(**dict(vars(argumentos), lote=None, uuid=["uuid-A"]))
    controladorUuid = Controlador(argumentosUuid, None, ConfigDefaults())
    controladorUuid.compositions = Composicoes()
    relatorioUuid = controladorUuid.run() or []
    check("export_por_uuid", [i["uuid"] for i in relatorioUuid] == ["uuid-A"] and relatorioUuid[0]["ok"],
          relatorioUuid)

    # 8. Os dois modos na mesma sessão ----------------------------------------------------------
    camadaSap = fonteMod.FonteSap(sessaoSap.atual(), fonteSap, usarAtividade=False).camada(
        "edgv", "edicao_grid_numerico_p")
    camadaSap.setName("Camada do SAP")
    check("sessao_tabela_da_camada_postgres", tabelaDaCamada(camadaBanco) == "edicao_grid_numerico_p",
          tabelaDaCamada(camadaBanco))
    check("sessao_tabela_da_camada_dsgversioning",
          camadaSap is not None and camadaSap.providerType() == "dsgversioning"
          and tabelaDaCamada(camadaSap) == "edicao_grid_numerico_p", tabelaDaCamada(camadaSap) if camadaSap else None)
    subsets.clear()
    camadasBanco, _ = UtilsEspia().getLayersFromDB(QgsDataSourceUri(ConnectionSingleton().getConnection(
        bancoJson, "usuario_prova", "senha-ficticia")), dadosBanco, ConfigDefaults(), productPath, "map", soGrid, featA)
    check("sessao_banco_depois_do_sap_ainda_monta_o_filtro_sql",
          len(subsets) == 1 and subsets[0].startswith("st_relate(geom,st_geomfromewkt('SRID=31982;"), None)
    check("sessao_sap_segue_aberta_depois_do_banco", sessaoSap.atual() is not None
          and produtos.listarFolhas(sessaoSap.atual(), 7)["folhas"][0]["uuid_versao"] == "uuid-A", None)

    # 9. Modo banco: arquivo com fonte recusado antes do construtor ------------------------------
    arquivoFonte = pasta / "folha_com_fonte.json"
    arquivoFonte.write_text(json.dumps(jsonDaFolha("2833-1", "SG-22-V-C-II-1", "Foz Oeste"), ensure_ascii=False),
                            encoding="utf-8")
    pedidosDeConstrutor.clear()
    argumentosBanco = Namespace(tipo="Carta Topográfica 2.0", json=[str(arquivoFonte)], exportFolder=str(saidaExport),
                                username="usuario_prova", password="senha-ficticia", sap=None, uuid=[], lote=None,
                                exportTiff=False, exportTiffWithoutGrid=False, disableAdditionalMasks=False)
    controladorBanco = Controlador(argumentosBanco, None, ConfigDefaults())
    controladorBanco.compositions = Composicoes()
    retorno = controladorBanco.run()
    check("banco_json_fonte_recusado_antes_do_construtor",
          retorno is None and pedidosDeConstrutor == [] and controladorBanco.relatorioSap is None,
          {"construtor": pedidosDeConstrutor})

    segundoPlano(locals())
    esperar(lambda: QgsApplication.taskManager().countActiveTasks() == 0, 15)
    servidor.shutdown()


def segundoPlano(ambiente):
    """10. A aba, o login e a exportação em lote em segundo plano (bloco `fundo_*`)."""
    from qgis.PyQt import QtCore, QtWidgets
    from ferramentas_edicao.modules.sap import abaProdutos as abaMod
    from ferramentas_edicao.modules.sap import fonte as fonteMod
    from ferramentas_edicao.modules.sap import loginDialog as loginMod
    from ferramentas_edicao.modules.sap import sessao as sessaoSap
    from ferramentas_edicao.modules.sap.sessao import SessaoSap
    from ferramentas_edicao.config.configDefaults import ConfigDefaults

    estado, url = ambiente["estado"], ambiente["url"]
    Controlador, exportadas = ambiente["Controlador"], ambiente["exportadas"]
    Composicoes, linhasDaCarta = ambiente["Composicoes"], ambiente["linhasDaCarta"]
    jsonDaFolha, saidaExport = ambiente["jsonDaFolha"], ambiente["saidaExport"]
    avisos = ambiente["avisos"]
    batimento = Batimento()
    ATRASO = 1.5
    LIMITE_CHAMADA = 0.3
    LIMITE_VAO = 0.6

    # Cada pedido ao SAP com a linha em que rodou.
    pedidosSap = []
    enviarOriginal = SessaoSap._enviar

    def enviarEspiao(self, metodo, caminho, corpo=None, comToken=True):
        pedidosSap.append((caminho, naPrincipal()))
        return enviarOriginal(self, metodo, caminho, corpo, comToken)

    SessaoSap._enviar = enviarEspiao
    linhasDaFonte = []
    originaisDaFonte = {n: fonteMod.FonteSap.__dict__[n] for n in ("conferirModelo", "temFeicaoNaFolha")}
    for nome in ("conferirModelo", "temFeicaoNaFolha"):
        original = getattr(fonteMod.FonteSap, nome)

        def espiao(self, *a, _original=original, _nome=nome, **k):
            linhasDaFonte.append((_nome, naPrincipal()))
            return _original(self, *a, **k)

        setattr(fonteMod.FonteSap, nome, espiao)

    def foraDaPrincipal(registros, prefixo):
        alvo = [r for r in registros if r[0].startswith(prefixo)]
        return bool(alvo) and not any(principal for _, principal in alvo), alvo

    try:
        # 10.1 A aba: projetos e folhas com o servidor lento -----------------------------
        aba = abaMod.AbaProdutosSap()
        linhasDaAba = []
        for nome in ("_preencher", "_erro"):
            original = getattr(aba, nome)

            def espiao(*a, _original=original, _nome=nome, **k):
                linhasDaAba.append((_nome, naPrincipal()))
                return _original(*a, **k)

            setattr(aba, nome, espiao)
        estado.atrasos = {"/api/acompanhamento/": ATRASO}
        del pedidosSap[:]
        medida = batimento.medir(aba.carregarProjetos, lambda: aba.comboProjeto.count() > 1, ATRASO + 5)
        check("fundo_aba_projetos_sem_congelar",
              medida["chegou"] and medida["chamada_s"] < LIMITE_CHAMADA and medida["maior_vao_s"] < LIMITE_VAO,
              medida)
        ok, alvo = foraDaPrincipal(pedidosSap, "/acompanhamento/")
        check("fundo_aba_projetos_rede_fora_da_principal", ok, alvo)
        aba.comboProjeto.setCurrentIndex(aba.comboProjeto.findText("Projeto de Foz"))
        estado.atrasos = {"/api/metadados/json_edicao/lote/": ATRASO}
        del pedidosSap[:]
        medida = batimento.medir(lambda: aba.comboLote.setCurrentIndex(1), lambda: aba.tabela.rowCount() == 3,
                                 ATRASO + 5)
        check("fundo_aba_folhas_sem_congelar",
              medida["chegou"] and medida["chamada_s"] < LIMITE_CHAMADA and medida["maior_vao_s"] < LIMITE_VAO,
              medida)
        ok, alvo = foraDaPrincipal(pedidosSap, "/metadados/json_edicao/lote/")
        check("fundo_aba_folhas_rede_fora_da_principal", ok, alvo)
        check("fundo_aba_widgets_na_principal",
              any(n == "_preencher" for n, _ in linhasDaAba) and all(p for _, p in linhasDaAba), linhasDaAba)

        # Cancelar: a aba volta antes do servidor, e a resposta atrasada é ignorada.
        aba.carregarFolhas()
        visivelDurante = aba.botaoCancelar.isVisibleTo(aba) if hasattr(aba, "botaoCancelar") else False
        esperar(lambda: False, 0.2)
        aba.tabela.setRowCount(0)
        aba.folhas = []
        t0 = time.perf_counter()
        cancelar = getattr(aba, "cancelarPedido", None)
        if callable(cancelar):
            cancelar()
        livreEm = time.perf_counter() - t0
        livre = not ocupada(aba) and callable(cancelar)
        esperar(lambda: False, ATRASO + 0.5)
        check("fundo_aba_cancelar_devolve_na_hora_e_ignora_a_resposta",
              livre and visivelDurante and livreEm < LIMITE_CHAMADA and aba.tabela.rowCount() == 0
              and not aba.botaoCancelar.isVisibleTo(aba) and "cancelado" in aba.situacaoPedido.text(),
              {"botao_cancelar_visivel_durante": visivelDurante, "livre_em_s": round(livreEm, 3),
               "linhas_depois_da_resposta": aba.tabela.rowCount()})
        estado.atrasos = {}

        # 10.2 O login: em segundo plano, e o cancelar desiste --------------------------
        lembrados = []
        lembrarOriginal = sessaoSap.lembrar
        sessaoSap.lembrar = lambda servidor, usuario: lembrados.append((servidor, usuario, naPrincipal()))
        try:
            estado.atrasos = {"/api/login": ATRASO}
            janela = loginMod.LoginSapDialog(None, url, "usuario.teste")
            janela.senhaLe.setText("senha-ficticia")
            del pedidosSap[:]
            medida = batimento.medir(janela.entrar, lambda: janela.sessao is not None, ATRASO + 5)
            check("fundo_login_sem_congelar",
                  medida["chegou"] and medida["chamada_s"] < LIMITE_CHAMADA and medida["maior_vao_s"] < LIMITE_VAO
                  and janela.result() == QtWidgets.QDialog.DialogCode.Accepted,
                  medida)
            ok, alvo = foraDaPrincipal(pedidosSap, "/login")
            check("fundo_login_rede_fora_da_principal_e_lembrar_na_principal",
                  ok and lembrados and all(p for *_, p in lembrados), {"pedidos": alvo, "lembrar": lembrados})

            outra = loginMod.LoginSapDialog(None, url, "usuario.teste")
            outra.senhaLe.setText("senha-ficticia")
            t0 = time.perf_counter()
            outra.entrar()
            ocupadaDurante = not outra.senhaLe.isEnabled()
            outra.reject()
            livreEm = time.perf_counter() - t0
            esperar(lambda: False, ATRASO + 0.5)
            check("fundo_login_cancelar_desiste",
                  ocupadaDurante and livreEm < LIMITE_CHAMADA and outra.sessao is None
                  and outra.result() == QtWidgets.QDialog.DialogCode.Rejected,
                  {"campos_travados_durante": ocupadaDurante, "livre_em_s": round(livreEm, 3),
                   "sessao": None if outra.sessao is None else "aberta"})
        finally:
            sessaoSap.lembrar = lembrarOriginal
            estado.atrasos = {}

        # 10.3 A exportação em lote no QGIS --------------------------------------------
        folhas = {f["uuid_versao"]: f for f in estado.folhas}
        folhas["uuid-D"] = dict(folhas["uuid-A"], uuid_versao="uuid-D", mi="2833-4", inom="SG-22-V-C-II-4",
                                nome="Foz Norte")
        estado.jsons["uuid-D"] = jsonDaFolha("2833-4", "SG-22-V-C-II-4", "Foz Norte")

        class DialogoSap(QtWidgets.QDialog):
            """O diálogo "Exportar produtos" na aba do SAP, com as folhas marcadas."""

            def __init__(self, marcadas):
                super().__init__()
                self.productType = QtWidgets.QComboBox()
                self.productType.addItem("Carta Topográfica 2.0")
                self.jsonConfigs = Namespace(filePath=lambda: "", splitFilePaths=lambda texto: [])
                self.exportFolder = Namespace(filePath=lambda: str(saidaExport))
                self.username, self.password = QtWidgets.QLineEdit(), QtWidgets.QLineEdit()
                self.checkBoxExportGeotiff = QtWidgets.QCheckBox()
                self.checkBoxExportGeotiffWithoutGrid = QtWidgets.QCheckBox()
                self.checkBoxDisableAdditionalMasks = QtWidgets.QCheckBox()
                self._marcadas = [folhas[u] for u in marcadas]

            def modoAtual(self):
                return "sap"

            def folhasMarcadas(self):
                return [dict(f) for f in self._marcadas]

        relatoriosMostrados = []

        class ControladorNoQgis(Controlador):
            def mostrarRelatorioSap(self, is_headless):
                conducao = getattr(self, "_conducao", None)
                janelaAberta = bool(conducao is not None and conducao.janela.isVisible())
                relatoriosMostrados.append((is_headless, janelaAberta, self.textoDoRelatorioSap()))

        informacoes = []
        informacaoOriginal = QtWidgets.QMessageBox.information
        QtWidgets.QMessageBox.information = staticmethod(lambda parent, titulo, texto, *a, **k: informacoes.append(texto))

        def conducaoDe(controlador):
            return getattr(controlador, "_conducao", None)

        def terminou(controlador):
            conducao = conducaoDe(controlador)
            return conducao is not None and conducao.terminado

        progresso = []

        def anotarProgresso(controlador):
            conducao = conducaoDe(controlador)
            if conducao is not None and not conducao.terminado:
                janela = conducao.janela
                rotulo = janela.labelText()
                if not progresso or progresso[-1][0] != rotulo:
                    progresso.append((rotulo, janela.value(), janela.maximum(), janela.isVisible()))

        try:
            sessaoSap.definir(SessaoSap.entrar(url, "usuario.teste", "senha-ficticia"))
            controlador = ControladorNoQgis(DialogoSap(["uuid-A", "uuid-D", "uuid-B", "uuid-C"]), None, ConfigDefaults())
            controlador.compositions = Composicoes()
            estado.atrasos = {"/api/metadados/json_edicao/produto/": ATRASO / 3}
            exportadas.clear()
            del pedidosSap[:], linhasDaFonte[:], linhasDaCarta[:], relatoriosMostrados[:]
            retorno = {}

            def rodar():
                try:
                    retorno["valor"] = controlador.run()
                except Exception as erro:  # o código anterior: o KeyError da folha D derruba o lote
                    retorno["erro"] = "{0}: {1}".format(type(erro).__name__, erro)

            # No código anterior o run é síncrono (sem `_conducao`): a espera acaba logo.
            medida = batimento.medir(
                rodar,
                lambda: "erro" in retorno or conducaoDe(controlador) is None
                or (terminou(controlador) and bool(relatoriosMostrados)),
                20, aoGirar=lambda: anotarProgresso(controlador))
            segunda = None
            check("fundo_export_run_volta_na_hora_sem_congelar",
                  "erro" not in retorno and retorno.get("valor") is None and medida["chamada_s"] < LIMITE_CHAMADA
                  and medida["maior_vao_s"] < LIMITE_VAO and medida["chegou"],
                  dict(medida, retorno=retorno))
            relatorio = controlador.relatorioSap or []
            porFolha = {item["uuid"]: item for item in relatorio}
            a, d, b, c = (porFolha.get(u, {}) for u in ("uuid-A", "uuid-D", "uuid-B", "uuid-C"))
            check("fundo_export_erro_por_folha_sem_derrubar_o_lote",
                  [i["uuid"] for i in relatorio] == ["uuid-A", "uuid-D", "uuid-B", "uuid-C"]
                  and a.get("ok") is True and d.get("ok") is False
                  and any("Erro inesperado" in m and "KeyError" in m for m in d.get("mensagens", []))
                  and b.get("ok") is False and any(FALTA in m for m in b.get("mensagens", []))
                  and c.get("ok") is False and any("edicao_grid_numerico_p" in m for m in c.get("mensagens", []))
                  and exportadas == ["SG-22-V-C-II-1.pdf"],
                  {"relatorio": relatorio, "exportadas": exportadas, "retorno": retorno})
            check("fundo_export_relatorio_depois_da_janela_de_progresso",
                  len(relatoriosMostrados) == 1 and relatoriosMostrados[0][:2] == (False, False)
                  and relatoriosMostrados[0][2][0].startswith("Exportação pelo SAP 3.0: 1 de 4"),
                  [r[:2] for r in relatoriosMostrados])
            porFolhaNoProgresso = [r for r in progresso if r[0].startswith("Folha")]
            rotulos = [r[0] for r in porFolhaNoProgresso]
            check("fundo_export_progresso_por_folha",
                  any(r.startswith("Folha 1 de 4") for r in rotulos) and any(r.startswith("Folha 4 de 4") for r in rotulos)
                  and any("Lendo o JSON" in r for r in rotulos) and any("Montando" in r for r in rotulos)
                  and all(r[2] == 4 for r in porFolhaNoProgresso) and all(r[3] for r in porFolhaNoProgresso),
                  rotulos)
            ok, alvo = foraDaPrincipal(pedidosSap, "/metadados/json_edicao/produto/")
            ok2, alvo2 = foraDaPrincipal(pedidosSap, "/distribuicao/verifica")
            check("fundo_export_rede_fora_da_principal",
                  ok and ok2 and bool(linhasDaFonte) and not any(p for _, p in linhasDaFonte),
                  {"json": alvo, "atividade": alvo2, "fonte": linhasDaFonte})
            check("fundo_export_carta_na_principal",
                  bool(linhasDaCarta) and all(p for _, p in linhasDaCarta), linhasDaCarta)

            # Uma exportação por vez: o segundo clique com o lote correndo não abre outro.
            estado.atrasos = {"/api/metadados/json_edicao/produto/": ATRASO}
            controladorDuplo = ControladorNoQgis(DialogoSap(["uuid-A"]), None, ConfigDefaults())
            controladorDuplo.compositions = Composicoes()
            del informacoes[:]
            controladorDuplo.run()
            primeira = conducaoDe(controladorDuplo)
            t0 = time.perf_counter()
            controladorDuplo.run()
            segunda = conducaoDe(controladorDuplo)
            duplo = time.perf_counter() - t0
            esperar(lambda: terminou(controladorDuplo), ATRASO + 5)
            check("fundo_export_uma_por_vez",
                  primeira is not None and segunda is primeira and duplo < LIMITE_CHAMADA
                  and any("em andamento" in i for i in informacoes),
                  {"informacoes": informacoes, "segundo_clique_s": round(duplo, 3)})

            # 10.4 Cancelar o lote no meio: a folha em curso e as que faltam ficam no
            # relatório como canceladas, e a resposta atrasada é ignorada.
            controladorCancela = ControladorNoQgis(DialogoSap(["uuid-A", "uuid-C", "uuid-B"]), None, ConfigDefaults())
            controladorCancela.compositions = Composicoes()
            exportadas.clear()
            del relatoriosMostrados[:], progresso[:]
            antes = len(estado.pedidos)
            controladorCancela.run()
            naSegunda = esperar(
                lambda: (conducaoDe(controladorCancela) is not None
                         and conducaoDe(controladorCancela).janela.labelText().startswith("Folha 2 de 3")
                         and "Lendo o JSON" in conducaoDe(controladorCancela).janela.labelText()),
                ATRASO * 3 + 5, aoGirar=lambda: anotarProgresso(controladorCancela))
            t0 = time.perf_counter()
            conducao = conducaoDe(controladorCancela)
            if conducao is not None:
                # O clique no botão "Cancelar" da janela de progresso (o slot
                # QProgressDialog.cancel() não emite `canceled`; o botão emite).
                conducao.janela.findChild(QtWidgets.QPushButton).click()
            fechou = esperar(lambda: terminou(controladorCancela) and bool(relatoriosMostrados), ATRASO + 5)
            fechouEm = time.perf_counter() - t0
            esperar(lambda: False, ATRASO + 0.5)
            relatorio = controladorCancela.relatorioSap or []
            porFolha = {item["uuid"]: item for item in relatorio}
            pedidosB = [p for p in estado.pedidos[antes:] if p["path"].endswith("/produto/uuid-B")]
            check("fundo_export_cancelar_no_meio",
                  naSegunda and fechou and fechouEm < ATRASO * 0.5
                  and [i["uuid"] for i in relatorio] == ["uuid-A", "uuid-C", "uuid-B"]
                  and porFolha["uuid-A"]["ok"] is True
                  and porFolha["uuid-C"]["ok"] is False
                  and any("cancelada" in m for m in porFolha["uuid-C"]["mensagens"])
                  and porFolha["uuid-B"]["ok"] is False
                  and any("cancelada" in m for m in porFolha["uuid-B"]["mensagens"])
                  and not pedidosB and exportadas == ["SG-22-V-C-II-1.pdf"]
                  and relatoriosMostrados and "Cancelada pelo usuário" in relatoriosMostrados[0][2][0],
                  {"na_segunda_folha": naSegunda, "fechou_em_s": round(fechouEm, 3), "relatorio": relatorio,
                   "pedidos_da_folha_b": len(pedidosB), "exportadas": exportadas,
                   "resumo": relatoriosMostrados[0][2][0] if relatoriosMostrados else None})
        finally:
            QtWidgets.QMessageBox.information = informacaoOriginal
            estado.atrasos = {}
    except Exception:
        log["erros"].append("segundo plano: " + traceback.format_exc())
        print(traceback.format_exc())
        for nome in ("fundo_aba_projetos_sem_congelar", "fundo_aba_folhas_sem_congelar",
                     "fundo_login_sem_congelar", "fundo_export_run_volta_na_hora_sem_congelar",
                     "fundo_export_cancelar_no_meio"):
            if nome not in log["checks"]:
                check(nome, False, "o bloco caiu antes desta conferência")
    finally:
        SessaoSap._enviar = enviarOriginal
        for nome, original in originaisDaFonte.items():
            setattr(fonteMod.FonteSap, nome, original)


try:
    principal()
except Exception:
    log["erros"].append(traceback.format_exc())
    print(traceback.format_exc())

falhas = [n for n, c in log["checks"].items() if not c["ok"]]
log["resumo"] = {"conferencias": len(log["checks"]), "falhas": falhas, "pulados": sorted(log["pulados"])}
Path(ARGS.saida).write_text(json.dumps(log, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
print("{0} conferências, {1} falha(s), {2} pulada(s), {3} erro(s)".format(
    len(log["checks"]), len(falhas), len(log["pulados"]), len(log["erros"])))
app.exitQgis()
sys.exit(1 if falhas or log["erros"] else 0)
