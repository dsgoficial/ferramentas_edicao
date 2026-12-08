# -*- coding: utf-8 -*-
"""Prova do "Definir rotação de edificações" (definebuildingrotation), no QGIS 4 real, sem interface.

Roda o algoritmo de verdade pelo provedor do plugin (`ferramentasedicao:definebuildingrotation`),
com camadas de memória que imitam o banco de edição EDGV Topo 1.4 (MultiPoint,
MultiLineString e MultiPolygon em EPSG:4674, simb_rot real e nulo de partida), tolerância
de 50 m. Depois do algoritmo, salva a camada de edificações e relê o simb_rot do provedor.

Convenção do algoritmo: o simb_rot gravado é o azimute cartesiano, no CRS da camada, do
ponto da via mais próximo da edificação até a edificação (perpendicular à via, apontando
para o lado da edificação), em (0, 360]. A conferência compara módulo 360, com folga de
0,01 grau.

Casos, em cada latitude (-15,8, Brasília; -33,0, sul; -2,0, perto do equador) e em cada
direção de via (0, 45, 90 e 135 graus, no plano do CRS):
- edificações a 1, 3, 8, 10, 12, 15 e 40 m da via (distância no elipsoide), alternando o
  lado da via: rotação = normal da via apontando para a edificação;
- edificação sobre a via (0 m): rotação = uma das duas normais da via;
- edificações além da ponta da via, a 5 e a 20 m, na diagonal: o ponto mais próximo é a
  ponta, e a rotação é o azimute da ponta até a edificação;
- edificação a 60 m, fora da tolerância: não rotaciona (o simb_rot fica nulo).
Conta também as saídas ROTATED e NO_REFERENCE de cada rodada.

Casos de tolerância (2.3.21), em cada latitude: edificações a 40, 45, 49, 51 e 55 m a leste
de uma via norte-sul e a norte de uma via leste-oeste (distância perpendicular no
elipsoide). As de 40 a 49 m rotacionam (90 e 360); as de 51 e 55 m ficam nulas. E, a -33,
a edificação com uma via norte-sul a 30 m a oeste e uma via leste-oeste a 34 m ao sul, na
mesma camada: vence a mais próxima em metros, a de 30 m (rotação 90).

Como reprova o código antigo (qgis4 até 2.3.19, 2c7df5e9; sap3 até 2.5.2, faa730f5): o
ponto mais próximo vinha de QgsGeometryUtils.closestPoint, que chama o closestSegment com
o épsilon padrão Qgis.DEFAULT_SEGMENT_EPSILON (1e-8). O sqrDistToLine trata a distância
ao quadrado menor ou igual a esse épsilon como ponto sobre o segmento e devolve o próprio
ponto. Em graus, 1e-8 grau ao quadrado é 1e-4 grau, cerca de 11 m: abaixo disso o
azimute do ponto até ele mesmo dava 0 e toda edificação gravava 180, qualquer que fosse a
direção da via. O código antigo falha em 59 das 132 conferências: as edificações a 0, 1, 3,
8 e 10 m e as de 5 m além da ponta, menos onde a normal esperada coincide com 180 e a de
10 m ao lado da via norte-sul a -33, onde o grau de longitude é mais curto e 10 m passam
de 1e-4 grau. As de 12 m em diante e a de 20 m além da ponta saem iguais antes e depois.

Como os casos de tolerância reprovam o código antigo (qgis4 até 2.3.20, 516a7913; sap3 até
2.5.3, 886df5fa): a tolerância de 50 m virava grau pelo fator fixo do EPSG:3857 (50 /
111.319 = 4,49e-4 grau) e era medida em grau euclidiano. A leste, o grau de longitude tem
111.319 x cos(latitude) m, e a tolerância real caía para 42,0 m a -33 e 48,1 m a -15,8:
as edificações a 45 e 49 m da via norte-sul a -33 e a de 49 m a -15,8 não rotacionavam.
Na via de 30 m a oeste contra a de 34 m ao sul, a -33, a de 34 m é a menor em grau (3,07e-4
contra 3,21e-4) e vencia: a rotação saía 360 em vez de 90.

Uso (Windows, QGIS 4):
    "<QGIS>\\bin\\python-qgis.bat" tests\\prova_rotacao_edificacoes.py <saida.json> [--plugin-pai <pasta que contém ferramentas_edicao>] [--plugins-perfil <pasta que contém DsgTools>]

Sai com código 1 quando alguma conferência falha; o JSON de saída tem cada edificação com
o esperado e o obtido.
"""
import argparse
import json
import math
import os
import sys
import traceback
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

AQUI = Path(__file__).resolve().parent
PLUGIN = AQUI.parent

parser = argparse.ArgumentParser()
parser.add_argument("saida")
parser.add_argument("--plugin-pai", default=str(PLUGIN.parent))
# O provedor importa algoritmos que usam o DsgTools: a pasta de plugins do perfil padrão
# do QGIS 4, ou outra que contenha a pasta DsgTools.
parser.add_argument("--plugins-perfil", default=os.path.join(
    os.environ.get("APPDATA", ""), "QGIS", "QGIS4", "profiles", "default", "python", "plugins"))
ARGS = parser.parse_args()

from qgis.core import (  # noqa: E402
    NULL,
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsDistanceArea,
    QgsFeature,
    QgsField,
    QgsGeometry,
    QgsPointXY,
    QgsProcessingContext,
    QgsProcessingFeedback,
    QgsProject,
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

ALG = "ferramentasedicao:definebuildingrotation"
CRS = "EPSG:4674"
TOLERANCIA = 50.0
LATITUDES = {"brasilia": (-47.9, -15.8), "sul": (-53.0, -33.0), "equador": (-60.0, -2.0)}
DIRECOES = (0.0, 45.0, 90.0, 135.0)
DISTANCIAS = (1, 3, 8, 10, 12, 15, 40)
FOLGA = 0.01  # grau

medidor = QgsDistanceArea()
medidor.setSourceCrs(QgsCoordinateReferenceSystem(CRS), QgsProject.instance().transformContext())
medidor.setEllipsoid("GRS80")

log = {"plugin": None, "rodadas": {}, "erros": []}


class Feedback(QgsProcessingFeedback):
    def __init__(self):
        super().__init__()
        self.erros = []

    def reportError(self, error, fatalError=False):
        self.erros.append(error)


def unitario(az):
    """Vetor unitário (dx, dy) no plano do CRS para o azimute az (graus, horário a partir
    do norte)."""
    r = math.radians(az)
    return math.sin(r), math.cos(r)


def desloca(p, az, metros):
    """Ponto a `metros` no elipsoide de p, na direção az do plano do CRS."""
    dx, dy = unitario(az)
    passo = 1e-3
    por_grau = medidor.measureLine(QgsPointXY(*p), QgsPointXY(p[0] + dx * passo, p[1] + dy * passo)) / passo
    s = metros / por_grau
    return p[0] + dx * s, p[1] + dy * s


def normaliza(a):
    a = a % 360.0
    return 360.0 if a == 0 else a


def difAngular(a, b):
    d = abs((a - b) % 360.0)
    return min(d, 360.0 - d)


def camada(nome, geometria, campos=False):
    lyr = QgsVectorLayer(f"{geometria}?crs={CRS}", nome, "memory")
    if campos:
        lyr.dataProvider().addAttributes([
            QgsField("id", QMetaType.Type.QString),
            QgsField("simb_rot", QMetaType.Type.Double),
        ])
        lyr.updateFields()
    return lyr


def rodar(nomeLat, centro, direcao):
    """Uma via reta de cerca de 2,2 km pelo centro na direção dada, e as edificações ao
    longo dela, separadas por cerca de 200 m (cada uma só enxerga a via)."""
    nome = f"{nomeLat}_{int(direcao):03d}"
    meia = 1100.0
    a = desloca(centro, direcao + 180, meia)
    b = desloca(centro, direcao, meia)
    casos = []  # (rótulo, ponto, esperado, aceita_as_duas_normais, deve_rotacionar)
    pes = [desloca(centro, direcao, -800 + 200 * i) for i in range(9)]
    for i, d in enumerate(DISTANCIAS):
        lado = direcao + 90 if i % 2 == 0 else direcao - 90
        casos.append((f"{d} m", desloca(pes[i], lado, d), normaliza(lado), False, True))
    casos.append(("0 m (sobre a via)", pes[7], normaliza(direcao + 90), True, True))
    casos.append(("60 m (fora)", desloca(pes[8], direcao + 90, 60), None, False, False))
    for d in (5, 20):
        diag = direcao + 45
        casos.append((f"ponta + {d} m", desloca(b, diag, d), normaliza(diag), False, True))

    projeto = QgsProject.instance()
    projeto.removeAllMapLayers()
    edif = camada("constr_edificacao_p", "MultiPoint", campos=True)
    feats = []
    for rotulo, p, *_ in casos:
        f = QgsFeature(edif.fields())
        f.setAttributes([rotulo, NULL])
        f.setGeometry(QgsGeometry.fromWkt(f"MULTIPOINT(({p[0]!r} {p[1]!r}))"))
        feats.append(f)
    edif.dataProvider().addFeatures(feats)
    edif.updateExtents()
    vias = camada("infra_via_deslocamento_l", "MultiLineString", campos=True)
    fv = QgsFeature(vias.fields())
    fv.setGeometry(QgsGeometry.fromWkt(f"MULTILINESTRING(({a[0]!r} {a[1]!r},{b[0]!r} {b[1]!r}))"))
    vias.dataProvider().addFeatures([fv])
    vias.updateExtents()
    outras = [camada("infra_ferrovia_l", "MultiLineString"), camada("elemnat_trecho_drenagem_l", "MultiLineString"),
              camada("cobter_massa_dagua_a", "MultiPolygon"), camada("cobter_area_edificada_a", "MultiPolygon")]
    for lyr in [edif, vias] + outras:
        projeto.addMapLayer(lyr)

    params = {
        "INPUT": edif, "ONLU_SELECTED": False, "INPUT_FIELD": "simb_rot", "INPUT_MIN_DIST": TOLERANCIA,
        "INPUT_ROADS": vias, "INPUT_RAILWAYS": outras[0], "INPUT_DRAINAGES": outras[1],
        "INPUT_WATER_BODIES": outras[2], "INPUT_BUILT_UP_AREAS": outras[3],
    }
    context = QgsProcessingContext()
    context.setProject(projeto)
    fb = Feedback()
    context.setFeedback(fb)
    rodada = {"via_azimute": direcao, "casos": []}
    try:
        res = processing.run(ALG, params, context=context, feedback=fb)
        rodada["ROTATED"] = res.get("ROTATED")
        rodada["NO_REFERENCE"] = res.get("NO_REFERENCE")
    except Exception as e:
        rodada["excecao"] = f"{type(e).__name__}: {e}"
    # o algoritmo deixa a camada em edição, como o operador a recebe; salva e relê do provedor
    if edif.isEditable() and not edif.commitChanges():
        rodada["commit"] = edif.commitErrors()
    gravado = {f["id"]: f["simb_rot"] for f in edif.dataProvider().getFeatures()}
    esperadoRot = sum(1 for c in casos if c[4])
    rodada["ok_contagem"] = rodada.get("ROTATED") == esperadoRot and rodada.get("NO_REFERENCE") == 1
    via = QgsGeometry.fromWkt(f"LINESTRING({a[0]!r} {a[1]!r},{b[0]!r} {b[1]!r})")
    for rotulo, p, esperado, duasNormais, deveRotacionar in casos:
        obtido = gravado.get(rotulo)
        obtido = None if obtido is None or obtido == NULL else float(obtido)
        pg = QgsGeometry.fromPointXY(QgsPointXY(*p))
        perto = via.nearestPoint(pg).asPoint()
        caso = {"caso": rotulo, "dist_m": round(medidor.measureLine(QgsPointXY(*p), perto), 2),
                "esperado": None if esperado is None else round(esperado, 4),
                "obtido": None if obtido is None else round(obtido, 4)}
        if not deveRotacionar:
            caso["ok"] = obtido is None
        elif obtido is None:
            caso["ok"] = False
        elif duasNormais:
            caso["esperado"] = f"{round(normaliza(direcao + 90), 4)} ou {round(normaliza(direcao - 90), 4)}"
            caso["ok"] = min(difAngular(obtido, direcao + 90), difAngular(obtido, direcao - 90)) <= FOLGA
        else:
            caso["ok"] = difAngular(obtido, esperado) <= FOLGA
        rodada["casos"].append(caso)
    rodada["ok"] = rodada["ok_contagem"] and all(c["ok"] for c in rodada["casos"])
    log["rodadas"][nome] = rodada
    falhas = [c for c in rodada["casos"] if not c["ok"]]
    print(("OK    " if rodada["ok"] else "FALHA ") + f"{nome}: ROTATED={rodada.get('ROTATED')} "
          f"NO_REFERENCE={rodada.get('NO_REFERENCE')}" + (f" | {rodada['excecao']}" if "excecao" in rodada else "")
          + "".join(f"\n        {c['caso']} ({c['dist_m']} m): esperado {c['esperado']}, obtido {c['obtido']}"
                    for c in falhas))


def executar(nome, edificacoes, vias):
    """Roda o algoritmo com as edificações [(rótulo, ponto, esperado ou None)] e as vias
    [lista de pontos], e confere o simb_rot relido do provedor e as contagens."""
    projeto = QgsProject.instance()
    projeto.removeAllMapLayers()
    edif = camada("constr_edificacao_p", "MultiPoint", campos=True)
    feats = []
    for rotulo, p, _ in edificacoes:
        f = QgsFeature(edif.fields())
        f.setAttributes([rotulo, NULL])
        f.setGeometry(QgsGeometry.fromWkt(f"MULTIPOINT(({p[0]!r} {p[1]!r}))"))
        feats.append(f)
    edif.dataProvider().addFeatures(feats)
    edif.updateExtents()
    lyrVias = camada("infra_via_deslocamento_l", "MultiLineString", campos=True)
    fvs = []
    for pts in vias:
        fv = QgsFeature(lyrVias.fields())
        fv.setGeometry(QgsGeometry.fromWkt(
            "MULTILINESTRING((" + ",".join(f"{x!r} {y!r}" for x, y in pts) + "))"))
        fvs.append(fv)
    lyrVias.dataProvider().addFeatures(fvs)
    lyrVias.updateExtents()
    outras = [camada("infra_ferrovia_l", "MultiLineString"), camada("elemnat_trecho_drenagem_l", "MultiLineString"),
              camada("cobter_massa_dagua_a", "MultiPolygon"), camada("cobter_area_edificada_a", "MultiPolygon")]
    for lyr in [edif, lyrVias] + outras:
        projeto.addMapLayer(lyr)
    params = {
        "INPUT": edif, "ONLU_SELECTED": False, "INPUT_FIELD": "simb_rot", "INPUT_MIN_DIST": TOLERANCIA,
        "INPUT_ROADS": lyrVias, "INPUT_RAILWAYS": outras[0], "INPUT_DRAINAGES": outras[1],
        "INPUT_WATER_BODIES": outras[2], "INPUT_BUILT_UP_AREAS": outras[3],
    }
    context = QgsProcessingContext()
    context.setProject(projeto)
    fb = Feedback()
    context.setFeedback(fb)
    rodada = {"casos": []}
    try:
        res = processing.run(ALG, params, context=context, feedback=fb)
        rodada["ROTATED"] = res.get("ROTATED")
        rodada["NO_REFERENCE"] = res.get("NO_REFERENCE")
    except Exception as e:
        rodada["excecao"] = f"{type(e).__name__}: {e}"
    if edif.isEditable() and not edif.commitChanges():
        rodada["commit"] = edif.commitErrors()
    gravado = {f["id"]: f["simb_rot"] for f in edif.dataProvider().getFeatures()}
    nRot = sum(1 for e in edificacoes if e[2] is not None)
    rodada["ok_contagem"] = (rodada.get("ROTATED") == nRot
                             and rodada.get("NO_REFERENCE") == len(edificacoes) - nRot)
    for rotulo, p, esperado in edificacoes:
        obtido = gravado.get(rotulo)
        obtido = None if obtido is None or obtido == NULL else round(float(obtido), 4)
        ok = obtido is None if esperado is None else (obtido is not None and difAngular(obtido, esperado) <= FOLGA)
        rodada["casos"].append({"caso": rotulo, "esperado": esperado, "obtido": obtido, "ok": ok})
    rodada["ok"] = rodada["ok_contagem"] and all(c["ok"] for c in rodada["casos"])
    log["rodadas"][nome] = rodada
    falhas = [c for c in rodada["casos"] if not c["ok"]]
    print(("OK    " if rodada["ok"] else "FALHA ") + f"{nome}: ROTATED={rodada.get('ROTATED')} "
          f"NO_REFERENCE={rodada.get('NO_REFERENCE')}" + (f" | {rodada['excecao']}" if "excecao" in rodada else "")
          + "".join(f"\n        {c['caso']}: esperado {c['esperado']}, obtido {c['obtido']}" for c in falhas))


TOLERANCIA_DIST = (40, 45, 49, 51, 55)


def rodarTolerancia(nomeLat, centro):
    """Via norte-sul com edificações a leste, e via leste-oeste com edificações a norte,
    a 40, 45, 49, 51 e 55 m (perpendicular, no elipsoide), espaçadas de 200 m ao longo da
    via. Rotação esperada: 90 (leste) e 360 (norte) até 49 m; nula a 51 e 55 m."""
    for direcao, lado, nomeVia in ((0.0, 90.0, "via_norte_sul"), (90.0, 0.0, "via_leste_oeste")):
        a = desloca(centro, direcao + 180, 700)
        b = desloca(centro, direcao, 700)
        edificacoes = []
        for i, d in enumerate(TOLERANCIA_DIST):
            pe = desloca(centro, direcao, -400 + 200 * i)
            edificacoes.append((f"{d} m", desloca(pe, lado, d), normaliza(lado) if d < TOLERANCIA else None))
        executar(f"tolerancia_{nomeLat}_{nomeVia}", edificacoes, [[a, b]])


def rodarMaisProxima():
    """A -33: via norte-sul a 30 m a oeste e via leste-oeste a 34 m ao sul da edificação,
    na mesma camada. Vence a de 30 m: rotação 90."""
    centro = LATITUDES["sul"]
    oeste = desloca(centro, 270, 30)
    sul = desloca(centro, 180, 34)
    viaNS = [desloca(oeste, 180, 500), desloca(oeste, 0, 500)]
    viaLO = [desloca(sul, 270, 500), desloca(sul, 90, 500)]
    executar("mais_proxima_em_metros_sul", [("30 m O x 34 m S", centro, 90.0)], [viaNS, viaLO])


def principal():
    import ferramentas_edicao
    from ferramentas_edicao.modules.processings.provider import Provider

    log["plugin"] = str(Path(ferramentas_edicao.__file__).resolve().parent)
    print("plugin carregado de:", log["plugin"])
    # a referência ao provedor fica viva até o fim: sem ela o Python recolhe os
    # algoritmos e o processing.run falha no createInstance
    provider = Provider()
    QgsApplication.processingRegistry().addProvider(provider)
    if QgsApplication.processingRegistry().algorithmById(ALG) is None:
        log["erros"].append(f"{ALG} não registrado")
        return
    for nomeLat, centro in LATITUDES.items():
        for direcao in DIRECOES:
            rodar(nomeLat, centro, direcao)
    for nomeLat, centro in LATITUDES.items():
        rodarTolerancia(nomeLat, centro)
    rodarMaisProxima()


try:
    principal()
except Exception:
    log["erros"].append(traceback.format_exc())
    print(traceback.format_exc())

Path(ARGS.saida).write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
falhou = bool(log["erros"]) or not log["rodadas"] or not all(r["ok"] for r in log["rodadas"].values())
print("RESULTADO:", "FALHA" if falhou else "OK")
app.exitQgis()
sys.exit(1 if falhou else 0)
