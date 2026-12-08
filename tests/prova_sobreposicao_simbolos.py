# -*- coding: utf-8 -*-
"""Prova do "Verifica Sobreposição de Símbolos" (verifysymboloverlap), no QGIS 4 real, sem interface.

Roda o algoritmo de verdade pelo provedor do plugin (`ferramentasedicao:verifysymboloverlap`),
com camadas de memória que imitam o banco de edição EDGV Topo 1.4 (id uuid em texto,
tipo, visivel e simb_rot), em EPSG:31982, moldura de 1 km x 1 km e escala 1:25.000. Na
escala, o marcador padrão de 2 mm vira um quadrado de 50 m; dois pontos a 30 m um do
outro sobrepõem 20 m x 50 m = 1.000 m2, acima da área mínima padrão de 40 m2. A linha
padrão (0,26 mm) vira uma faixa de 6,5 m.

Casos no CRS projetado:
- a_carta_limpa: dois pontos longe um do outro, nenhuma sobreposição. Zero flags.
- b_dentro_da_moldura: uma sobreposição dentro da moldura. Uma flag, de 1.000 m2.
- c_fora_da_moldura: uma sobreposição fora da moldura, sem tocá-la. Zero flags: o
  algoritmo descarta a flag que não intersecta a moldura dissolvida.
- d_dentro_e_fora: uma dentro e uma fora. Só a de dentro sai.
- e_sem_camadas: nenhuma camada no projeto. O algoritmo devolve a saída com zero flags.
- f_moldura_vazia: a camada de moldura vem sem feição e a sobreposição fica onde seria
  a moldura. A moldura vazia não filtra, como a ausente: uma flag.
- p_excecao_projetada: via e drenagem paralelas a 2 m, par da lista de exceções. Zero
  flags (a referência do caso g).

Casos em coordenadas geográficas (EPSG:4674, perto de Brasília; o algoritmo reprojeta para
o EPSG:3857):
- g_geo_excecao: o mesmo par de exceção do p. Zero flags.
- h_geo_sem_excecao: edificação e elemento de infraestrutura a 30 m. Uma flag, com o
  nome das camadas de origem em camada_1 e camada_2.
- i_geo_estilo: a edificação com marcador de 4 mm (100 m na escala) e o elemento de
  infraestrutura a 60 m. Uma flag: o quadrado de 100 m da edificação alcança o outro.
- O aviso de reprojeção sai uma vez por rodada nos casos geográficos.

Casos de id (EPSG:31982):
- j_id_inteiro: id inteiro, 1 e 2. Uma flag, de id "1_2".
- k_id_inteiro_igual: id inteiro, 1 nas duas camadas. Uma flag.
- l_id_inteiro_cruzado: edificações 1 e 2, elementos 2 e 1, a sobreposição de 1 com 2 e
  a de 2 com 1. Duas flags.
- m_id_uuid: a flag sai com o id "<uuid da edificação>_<uuid do elemento>".
  A ordem das duas metades do id (e de camada_1 e camada_2) segue a ordem em que o
  algoritmo tira as camadas do par, que vem de um set e varia entre rodadas: a
  conferência dos ids não olha a ordem das metades.
- n_mesma_camada_uuid e o_mesma_camada_inteiro: duas edificações a 30 m na mesma camada.
  Uma flag (o par simétrico conta uma vez).
- q_cancelamento: o polygonLayer de uma camada de pontos com o feedback cancelado no
  meio devolve None, sem exceção.

Como reprova o código antigo:
- qgis4 até 2.3.18 (d7ff8bd8) e sap3 até 2.5.1 (551980e0), nos casos a a f:
  `removeOutputFeatures` devolvia None sem flag (TypeError no a); o laço da moldura
  removia do set que iterava (RuntimeError no c, d e f); o processAlgorithm devolvia None
  sem camadas (e).
- qgis4 até 2.3.20 (516a7913) e sap3 até 2.5.3 (886df5fa), nos casos g a q:
  g: a lista de exceções comparava as camadas originais, e o par a verificar sai das
  camadas reprojetadas; nenhum par geográfico casava com a exceção, e a via com a
  drenagem dava flag. h: a camada reprojetada se chama "output", e a flag saía com
  esse nome nas duas colunas. i: a camada reprojetada vem com o estilo padrão, e o
  símbolo medido era o marcador de 2 mm, não o do estilo. O aviso de reprojeção saía
  duas vezes. j a l e o: `id1 + "_" + id2` com id inteiro dava TypeError, o par de
  camadas inteiro caía no except e nenhuma flag saía; e o descarte por id igual e por par
  já visto comparava o id de camadas diferentes (k e l perdiam flag mesmo com o str()).
  q: o getBufferedLayerWithAttributes devolvia None no cancelamento e o polygonLayer
  chamava o updateGeometries com None (AttributeError).

Uso (Windows, QGIS 4):
    "<QGIS>\\bin\\python-qgis.bat" tests\\prova_sobreposicao_simbolos.py <saida.json> [--plugin-pai <pasta que contém ferramentas_edicao>] [--plugins-perfil <pasta que contém DsgTools>]

Sai com código 1 quando alguma conferência falha; o JSON de saída tem cada caso com o
detalhe medido.
"""
import argparse
import json
import math
import os
import sys
import traceback
import uuid
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

AQUI = Path(__file__).resolve().parent
PLUGIN = AQUI.parent

parser = argparse.ArgumentParser()
parser.add_argument("saida")
parser.add_argument("--plugin-pai", default=str(PLUGIN.parent))
# O algoritmo importa o DsgTools (AlgRunner): a pasta de plugins do perfil padrão do
# QGIS 4, ou outra que contenha a pasta DsgTools.
parser.add_argument("--plugins-perfil", default=os.path.join(
    os.environ.get("APPDATA", ""), "QGIS", "QGIS4", "profiles", "default", "python", "plugins"))
ARGS = parser.parse_args()

from qgis.core import (  # noqa: E402
    QgsApplication,
    QgsFeature,
    QgsField,
    QgsGeometry,
    QgsMarkerSymbol,
    QgsProcessingContext,
    QgsProcessingFeedback,
    QgsProject,
    QgsSingleSymbolRenderer,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import QMetaType  # noqa: E402

app = QgsApplication([], True)
app.initQgis()
sys.path.append(os.path.join(QgsApplication.prefixPath(), "python", "plugins"))
sys.path.append(ARGS.plugins_perfil)
sys.path.insert(0, ARGS.plugin_pai)

import processing  # noqa: E402
from processing.core.Processing import Processing  # noqa: E402

Processing.initialize()

ALG = "ferramentasedicao:verifysymboloverlap"
CRS = "EPSG:31982"
X0, Y0 = 500000.0, 7500000.0  # canto inferior esquerdo da moldura
LADO = 1000.0
# Caso geográfico: canto inferior esquerdo da moldura perto de Brasília, e o metro em grau
GEO = "EPSG:4674"
LON0, LAT0 = -47.9, -15.8
M_LON = 1.0 / (111320.0 * math.cos(math.radians(LAT0)))
M_LAT = 1.0 / 110574.0
AVISO = "Algumas camadas estavam em coordenadas geográficas"

log = {"plugin": None, "casos": {}, "erros": []}


class Feedback(QgsProcessingFeedback):
    def __init__(self):
        super().__init__()
        self.erros = []
        self.avisos = 0

    def reportError(self, error, fatalError=False):
        self.erros.append(error)

    def pushInfo(self, info):
        if info.startswith("Error"):
            self.erros.append(info)
        if AVISO in info:
            self.avisos += 1


def xy(crs, dx, dy):
    """Ponto a dx, dy metros do canto inferior esquerdo da moldura, no CRS do caso."""
    if crs == GEO:
        return LON0 + dx * M_LON, LAT0 + dy * M_LAT
    return X0 + dx, Y0 + dy


def camada(nome, geometria, crs, feicoes=(), tipoId="uuid"):
    """Camada de memória com os campos do banco de edição que o algoritmo lê. feicoes é uma
    lista de (wkt, id); id None sorteia um uuid."""
    lyr = QgsVectorLayer(f"{geometria}?crs={crs}", nome, "memory")
    dp = lyr.dataProvider()
    dp.addAttributes([
        QgsField("id", QMetaType.Type.Int if tipoId == "int" else QMetaType.Type.QString),
        QgsField("tipo", QMetaType.Type.Int),
        QgsField("visivel", QMetaType.Type.Int),
        QgsField("simb_rot", QMetaType.Type.Double),
    ])
    lyr.updateFields()
    feats = []
    for wkt, ident in feicoes:
        f = QgsFeature(lyr.fields())
        f.setAttributes([str(uuid.uuid4()) if ident is None else ident, 9999, 1, 0.0])
        f.setGeometry(QgsGeometry.fromWkt(wkt))
        feats.append(f)
    dp.addFeatures(feats)
    lyr.updateExtents()
    return lyr


def ponto(crs, dx, dy):
    x, y = xy(crs, dx, dy)
    return f"POINT({x!r} {y!r})"


def linha(crs, dx1, dy1, dx2, dy2):
    (x1, y1), (x2, y2) = xy(crs, dx1, dy1), xy(crs, dx2, dy2)
    return f"LINESTRING({x1!r} {y1!r},{x2!r} {y2!r})"


def quadrado(crs):
    cantos = [xy(crs, 0, 0), xy(crs, LADO, 0), xy(crs, LADO, LADO), xy(crs, 0, LADO), xy(crs, 0, 0)]
    return "POLYGON((" + ",".join(f"{x!r} {y!r}" for x, y in cantos) + "))"


def moldura(crs, vazia=False):
    lyr = QgsVectorLayer(f"Polygon?crs={crs}", "moldura", "memory")
    if not vazia:
        f = QgsFeature()
        f.setGeometry(QgsGeometry.fromWkt(quadrado(crs)))
        lyr.dataProvider().addFeatures([f])
    lyr.updateExtents()
    return lyr


GEOMETRIA = {0: "Point", 1: "LineString", 2: "Polygon"}  # QgsProcessing.TypeVector*


def pontos(crs, lista, ids=None):
    """(dx, dy) em metros -> feições (wkt, id)."""
    ids = ids or [None] * len(lista)
    return [(ponto(crs, dx, dy), i) for (dx, dy), i in zip(lista, ids)]


def rodar(nome, feicoes, esperado, molduraVazia=False, crs=CRS, tipoId="uuid", estilo=None,
          camadasEsperadas=None, idsEsperados=None, semCamadas=False):
    """Monta o projeto como o banco de edição carregado: as 26 camadas que o algoritmo
    lê, com os nomes dos defaults, vazias menos as de `feicoes` (nome da camada -> lista
    de (wkt, id)). `estilo` (nome da camada -> tamanho do marcador em mm) troca o
    renderizador padrão. Roda pelo processing.run (o caminho do modelo e do diálogo), com
    a moldura e a escala por parâmetro.

    Com semCamadas, roda o caso sem camadas. O processing.run recusa esse caso antes do
    algoritmo ("Incorrect parameter value for INPUT_VIA"), porque o default de cada
    entrada é o nome de uma camada que não existe; então o caso chama o alg.run, que não
    confere os parâmetros, e o parameterAsVectorLayer devolve None em todas.
    """
    projeto = QgsProject.instance()
    projeto.removeAllMapLayers()
    frame = moldura(crs, molduraVazia)
    projeto.addMapLayer(frame)
    alg = QgsApplication.processingRegistry().algorithmById(ALG)
    params = {"FRAME_LAYER": frame, "SCALE": 3, "MIN_AREA": 40, "OUTPUT": "memory:"}
    for definicao in alg.parameterDefinitions():
        if not definicao.name().startswith("INPUT_"):
            continue
        if semCamadas:
            params[definicao.name()] = None
            continue
        nomeCamada = definicao.defaultValue()
        lyr = camada(nomeCamada, GEOMETRIA[definicao.dataTypes()[0]], crs,
                     feicoes.get(nomeCamada) or (), tipoId)
        if estilo and nomeCamada in estilo:
            simbolo = QgsMarkerSymbol.createSimple({"name": "square", "size": str(estilo[nomeCamada])})
            lyr.setRenderer(QgsSingleSymbolRenderer(simbolo))
        projeto.addMapLayer(lyr)
        params[definicao.name()] = lyr
    context = QgsProcessingContext()
    context.setProject(projeto)
    fb = Feedback()
    context.setFeedback(fb)
    caso = {"esperado_flags": esperado, "crs": crs, "via": "alg.run" if semCamadas else "processing.run"}
    try:
        if semCamadas:
            res, ok = alg.run(params, context, fb)
            caso["alg_run_ok"] = ok
        else:
            res = processing.run(ALG, params, context=context, feedback=fb)
        saida = res.get("OUTPUT") if isinstance(res, dict) else None
        if isinstance(saida, str):
            saida = context.getMapLayer(saida)
        if saida is None:
            caso["resultado"] = f"sem camada de saída (retorno {res!r})"
            caso["flags"] = None
        else:
            flags = list(saida.getFeatures())
            caso["flags"] = len(flags)
            caso["detalhe"] = [
                {"id": f["id"],
                 "camadas": sorted([str(f["camada_1"]), str(f["camada_2"])]),
                 "area": round(f.geometry().area(), 1),
                 "dentro_da_moldura": (f.geometry().intersects(QgsGeometry.fromWkt(quadrado(crs)))
                                       if crs == CRS else None)}
                for f in flags
            ]
            caso["resultado"] = "ok"
    except Exception as e:  # o processing embrulha a exceção do algoritmo
        caso["flags"] = None
        caso["resultado"] = f"{type(e).__name__}: {e}"
    caso["erros_do_algoritmo"] = [linha_ for err in fb.erros for linha_ in err.splitlines()
                                  if "Error" in linha_ or "TypeError" in linha_ or "RuntimeError" in linha_][-3:]
    conferencias = {"flags": caso["flags"] == esperado}
    if crs == GEO:
        caso["avisos_reprojecao"] = fb.avisos
        conferencias["aviso_uma_vez"] = fb.avisos == 1
    if camadasEsperadas is not None:
        obtidas = [d["camadas"] for d in caso.get("detalhe", [])]
        conferencias["camadas"] = bool(obtidas) and all(c == sorted(camadasEsperadas) for c in obtidas)
    if idsEsperados is not None:
        def semOrdem(ident):
            return "_".join(sorted(str(ident).split("_")))
        caso["ids_esperados"] = idsEsperados
        conferencias["ids"] = (sorted(semOrdem(d["id"]) for d in caso.get("detalhe", []))
                               == sorted(semOrdem(i) for i in idsEsperados))
    caso["conferencias"] = conferencias
    caso["ok"] = all(conferencias.values())
    log["casos"][nome] = caso
    falhas = [k for k, v in conferencias.items() if not v]
    detalhe = [(d["id"], d["camadas"]) for d in caso.get("detalhe", [])]
    print(("OK    " if caso["ok"] else "FALHA ") + f"{nome}: esperado {esperado} flag(s), "
          f"obtido {caso['flags']} ({caso['resultado']})"
          + (f" | falhou em {falhas}; avisos {caso.get('avisos_reprojecao')}; flags {detalhe}" if falhas else "")
          + ("" if not caso["erros_do_algoritmo"] else " | " + " ; ".join(caso["erros_do_algoritmo"])))
    return caso


def cancelamento():
    """q_cancelamento: polygonLayer de uma camada de pontos com o feedback cancelado depois
    do primeiro passo (o progresso do pai dispara o cancel, e o filho do
    QgsProcessingMultiStepFeedback herda o cancelamento), como o operador que aperta
    Cancelar no meio."""
    from ferramentas_edicao.modules.processings.verifySymbolOverlap import VerifySymbolOverlap
    from DsgTools.core.DSGToolsProcessingAlgs.algRunner import AlgRunner

    projeto = QgsProject.instance()
    projeto.removeAllMapLayers()
    lyr = camada("constr_edificacao_p", "Point", CRS, pontos(CRS, [(100, 100), (300, 300)]))
    projeto.addMapLayer(lyr)
    context = QgsProcessingContext()
    context.setProject(projeto)
    alg = VerifySymbolOverlap()
    alg.algRunner = AlgRunner()
    caso = {"esperado": "None, sem exceção"}
    try:
        pre = alg.prepareInputLayer(lyr, context, None)
        fb = QgsProcessingFeedback()
        fb.progressChanged.connect(lambda _p: fb.cancel())
        res = alg.polygonLayer(pre, lyr, 25000, context, feedback=fb)
        caso["cancelado"] = fb.isCanceled()
        caso["resultado"] = repr(res)
        caso["ok"] = res is None and fb.isCanceled()
    except Exception as e:
        caso["resultado"] = f"{type(e).__name__}: {e}"
        caso["ok"] = False
    log["casos"]["q_cancelamento"] = caso
    print(("OK    " if caso["ok"] else "FALHA ") + f"q_cancelamento: esperado {caso['esperado']}, obtido {caso['resultado']}")


def principal():
    import ferramentas_edicao
    from ferramentas_edicao.modules.processings.provider import Provider

    log["plugin"] = str(Path(ferramentas_edicao.__file__).resolve().parent)
    print("plugin carregado de:", log["plugin"])
    provider = Provider()
    QgsApplication.processingRegistry().addProvider(provider)
    if QgsApplication.processingRegistry().algorithmById(ALG) is None:
        log["erros"].append(f"{ALG} não registrado")
        return

    EDIF, INFRA = "constr_edificacao_p", "infra_elemento_infraestrutura_p"
    VIA, DREN = "infra_via_deslocamento_l", "elemnat_trecho_drenagem_l"
    meio = (LADO / 2, LADO / 2)
    fora = (LADO + 1000, LADO / 2)  # 1 km a leste da moldura

    def par(crs, a, b, ids=(None, None)):
        return {EDIF: pontos(crs, [a], [ids[0]]), INFRA: pontos(crs, [b], [ids[1]])}

    rodar("a_carta_limpa", par(CRS, (200, 200), (700, 700)), 0)
    rodar("b_dentro_da_moldura", par(CRS, meio, (meio[0] + 30, meio[1])), 1)
    rodar("c_fora_da_moldura", par(CRS, fora, (fora[0] + 30, fora[1])), 0)
    rodar("d_dentro_e_fora", {EDIF: pontos(CRS, [meio, fora]),
                              INFRA: pontos(CRS, [(meio[0] + 30, meio[1]), (fora[0] + 30, fora[1])])}, 1)
    rodar("e_sem_camadas", {}, 0, semCamadas=True)
    rodar("f_moldura_vazia", par(CRS, meio, (meio[0] + 30, meio[1])), 1, molduraVazia=True)

    # Exceção: via e drenagem paralelas a 2 m (faixas de 6,5 m sobrepostas em 4,5 m x 800 m)
    def viaDren(crs):
        return {VIA: [(linha(crs, 100, 500, 900, 500), None)],
                DREN: [(linha(crs, 100, 502, 900, 502), None)]}

    rodar("p_excecao_projetada", viaDren(CRS), 0)
    rodar("g_geo_excecao", viaDren(GEO), 0, crs=GEO)
    rodar("h_geo_sem_excecao", par(GEO, meio, (meio[0] + 30, meio[1])), 1, crs=GEO,
          camadasEsperadas=[EDIF, INFRA])
    rodar("i_geo_estilo", par(GEO, meio, (meio[0] + 60, meio[1])), 1, crs=GEO, estilo={EDIF: 4},
          camadasEsperadas=[EDIF, INFRA])

    rodar("j_id_inteiro", par(CRS, meio, (meio[0] + 30, meio[1]), ids=(1, 2)), 1, tipoId="int",
          idsEsperados=["1_2"])
    rodar("k_id_inteiro_igual", par(CRS, meio, (meio[0] + 30, meio[1]), ids=(1, 1)), 1, tipoId="int",
          idsEsperados=["1_1"])
    rodar("l_id_inteiro_cruzado", {EDIF: pontos(CRS, [(300, 300), (700, 700)], [1, 2]),
                                   INFRA: pontos(CRS, [(330, 300), (730, 700)], [2, 1])}, 2, tipoId="int",
          idsEsperados=["1_2", "2_1"])
    u1, u2 = str(uuid.uuid4()), str(uuid.uuid4())
    rodar("m_id_uuid", par(CRS, meio, (meio[0] + 30, meio[1]), ids=(u1, u2)), 1, idsEsperados=[f"{u1}_{u2}"])
    rodar("n_mesma_camada_uuid", {EDIF: pontos(CRS, [meio, (meio[0] + 30, meio[1])])}, 1,
          camadasEsperadas=[EDIF, EDIF])
    rodar("o_mesma_camada_inteiro", {EDIF: pontos(CRS, [meio, (meio[0] + 30, meio[1])], [1, 2])}, 1,
          tipoId="int", camadasEsperadas=[EDIF, EDIF])
    cancelamento()


try:
    principal()
except Exception:
    log["erros"].append(traceback.format_exc())
    print(traceback.format_exc())

Path(ARGS.saida).write_text(json.dumps(log, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
falhou = bool(log["erros"]) or not log["casos"] or not all(c["ok"] for c in log["casos"].values())
print("RESULTADO:", "FALHA" if falhou else "OK")
app.exitQgis()
sys.exit(1 if falhou else 0)
