# -*- coding: utf-8 -*-
"""Prova do lado do rótulo de fronteira (borderLabelLine.sideSignForPoint), no QGIS 4 real, sem interface.

O sideSignForPoint decide de que lado da linha do limite fica um ponto: o clique do
operador na ferramenta "Rótulo Fronteira" (createBorderLabel) e a sonda do processing
"Insere Rótulo de Fronteira" (insertBorderLabel). Ele escolhe o segmento mais próximo pelo
closestSegmentWithContext e testa o lado com o leftOfLine desse segmento: +1 à esquerda do
sentido de digitalização, -1 à direita.

Casos, em EPSG:4674 (o banco geográfico), a -15,8 e a -33 de latitude, numa linha com uma
dobra de 90 graus (100 m para leste e 100 m para norte, ou para sul), com o ponto perto da
dobra, por fora:
- dobra_esquerda: leste e depois norte; ponto 6 m a leste e 3 m a norte do vértice. O
  segmento mais próximo é o segundo (6 m; o primeiro fica a 6,7 m, no vértice), e o ponto
  está à direita dele: -1.
- dobra_direita: leste e depois sul; ponto 6 m a leste e 3 m a sul do vértice. O mais
  próximo é o segundo, e o ponto está à esquerda dele: +1.
- longe_esquerda e longe_direita: os mesmos, com o ponto a 15 m e 10 m do vértice, fora do
  alcance do épsilon (controle: o código antigo já acertava).
- meio: ponto 5 m a norte do meio do primeiro segmento (só ele está a menos de 11 m): +1.
A verdade sai da construção e é conferida no UTM (EPSG:31983 e 31982), em metros, onde o
épsilon não alcança.

Como reprova o código antigo (qgis4 até 2.3.20, 516a7913; sap3 até 2.5.3, 886df5fa): o
closestSegmentWithContext com o épsilon padrão (Qgis.DEFAULT_SEGMENT_EPSILON, 1e-8)
compara-o com a distância AO QUADRADO, e abaixo dele dá distância 0. Em grau isso é 1e-4
grau, cerca de 11 m: o ponto a menos de 11 m dos dois segmentos zera os dois, e o primeiro
vence o empate. Nos casos dobra_*, o primeiro segmento põe o ponto do lado oposto: o
código antigo devolve +1 na dobra_esquerda e -1 na dobra_direita, e o rótulo sai do lado
errado do limite.

Uso (Windows, QGIS 4):
    "<QGIS>\\bin\\python-qgis.bat" tests\\prova_lado_rotulo_fronteira.py <saida.json> [--plugin-pai <pasta que contém ferramentas_edicao>] [--plugins-perfil <pasta que contém DsgTools>]

Sai com código 1 quando alguma conferência falha.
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
parser.add_argument("--plugins-perfil", default=os.path.join(
    os.environ.get("APPDATA", ""), "QGIS", "QGIS4", "profiles", "default", "python", "plugins"))
ARGS = parser.parse_args()

from qgis.core import (  # noqa: E402
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsDistanceArea,
    QgsGeometry,
    QgsGeometryUtils,
    QgsPointXY,
    QgsProject,
)

app = QgsApplication([], True)
app.initQgis()
sys.path.append(os.path.join(QgsApplication.prefixPath(), "python", "plugins"))
sys.path.append(ARGS.plugins_perfil)
sys.path.insert(0, ARGS.plugin_pai)

GEO = QgsCoordinateReferenceSystem("EPSG:4674")
LUGARES = {"brasilia": ((-47.9, -15.8), "EPSG:31983"), "sul": ((-51.0, -33.0), "EPSG:31982")}

medidor = QgsDistanceArea()
medidor.setSourceCrs(GEO, QgsProject.instance().transformContext())
medidor.setEllipsoid("GRS80")

log = {"plugin": None, "casos": [], "erros": []}


def metrosPorGrau(p):
    passo = 1e-3
    kx = medidor.measureLine(QgsPointXY(p[0], p[1]), QgsPointXY(p[0] + passo, p[1])) / passo
    ky = medidor.measureLine(QgsPointXY(p[0], p[1]), QgsPointXY(p[0], p[1] + passo)) / passo
    return kx, ky


def em(p, dx, dy):
    """Ponto a dx m a leste e dy m a norte de p, em grau."""
    kx, ky = metrosPorGrau(p)
    return p[0] + dx / kx, p[1] + dy / ky


def ladoUtm(linhaGeo, pontoGeo, utm):
    """Lado pelo segmento mais próximo em metros, no UTM (a conferência da verdade)."""
    tr = QgsCoordinateTransform(GEO, QgsCoordinateReferenceSystem(utm), QgsProject.instance())
    linha = QgsGeometry(linhaGeo)
    linha.transform(tr)
    p = tr.transform(pontoGeo)
    _d, _c, depois, _l = linha.closestSegmentWithContext(p, 0.0)
    pts = linha.asPolyline()
    p1, p2 = pts[depois - 1], pts[depois]
    return 1 if QgsGeometryUtils.leftOfLine(p.x(), p.y(), p1.x(), p1.y(), p2.x(), p2.y()) < 0 else -1


def principal():
    import ferramentas_edicao
    from ferramentas_edicao.modules.labelTools import borderLabelLine

    log["plugin"] = str(Path(ferramentas_edicao.__file__).resolve().parent)
    print("plugin carregado de:", log["plugin"])
    for nomeLugar, (origem, utm) in LUGARES.items():
        a = origem
        b = em(a, 100, 0)
        for curva, sentido, esperadoPerto in (("esquerda", 1, -1), ("direita", -1, 1)):
            c = em(b, 0, 100 * sentido)
            linha = QgsGeometry.fromPolylineXY([QgsPointXY(*a), QgsPointXY(*b), QgsPointXY(*c)])
            casos = [
                (f"dobra_{curva}", em(b, 6, 3 * sentido), esperadoPerto),
                (f"longe_{curva}", em(b, 15, 10 * sentido), esperadoPerto),
                ("meio", em(a, 50, 5), 1),
            ]
            for nome, p, esperado in casos:
                pxy = QgsPointXY(*p)
                caso = {"lugar": nomeLugar, "caso": nome, "curva": curva, "esperado": esperado}
                try:
                    caso["obtido"] = borderLabelLine.sideSignForPoint(linha, pxy)
                    caso["verdade_utm"] = ladoUtm(linha, pxy, utm)
                    caso["ok"] = caso["obtido"] == esperado and caso["verdade_utm"] == esperado
                except Exception as e:
                    caso["obtido"] = f"{type(e).__name__}: {e}"
                    caso["ok"] = False
                log["casos"].append(caso)
                print(("OK    " if caso["ok"] else "FALHA ") + f"{nomeLugar} {nome} (curva à {curva}): "
                      f"esperado {esperado}, obtido {caso['obtido']}, verdade no UTM {caso.get('verdade_utm')}")


try:
    principal()
except Exception:
    log["erros"].append(traceback.format_exc())
    print(traceback.format_exc())

Path(ARGS.saida).write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
falhou = bool(log["erros"]) or not log["casos"] or not all(c["ok"] for c in log["casos"])
print("RESULTADO:", "FALHA" if falhou else "OK")
app.exitQgis()
sys.exit(1 if falhou else 0)
