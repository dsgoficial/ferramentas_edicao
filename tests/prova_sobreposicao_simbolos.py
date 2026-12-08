# -*- coding: utf-8 -*-
"""Prova do "Verifica Sobreposição de Símbolos" (verifysymboloverlap), no QGIS 4 real, sem interface.

Roda o algoritmo de verdade pelo provedor do plugin (`ferramentasedicao:verifysymboloverlap`),
com camadas de memória que imitam o banco de edição EDGV Topo 1.4 (id uuid em texto,
tipo, visivel e simb_rot), em EPSG:31982, moldura de 1 km x 1 km e escala 1:25.000. Na
escala, o marcador padrão de 2 mm vira um quadrado de 50 m; dois pontos a 30 m um do
outro sobrepõem 20 m x 50 m = 1.000 m2, acima da área mínima padrão de 40 m2.

Casos:
- a_carta_limpa: dois pontos longe um do outro, nenhuma sobreposição. Zero flags.
- b_dentro_da_moldura: uma sobreposição dentro da moldura. Uma flag, de 1.000 m2.
- c_fora_da_moldura: uma sobreposição fora da moldura, sem tocá-la. Zero flags: o
  algoritmo descarta a flag que não intersecta a moldura dissolvida.
- d_dentro_e_fora: uma dentro e uma fora. Só a de dentro sai.
- e_sem_camadas: nenhuma camada no projeto. O algoritmo devolve a saída com zero flags.
- f_moldura_vazia: a camada de moldura vem sem feição e a sobreposição fica onde seria
  a moldura. A moldura vazia não filtra, como a ausente: uma flag.

Como reprova o código antigo (qgis4 até 2.3.18, d7ff8bd8; sap3 até 2.5.1, 551980e0):
- a: `removeOutputFeatures` devolvia None quando não havia flag, e o processAlgorithm
  iterava o None (TypeError).
- c e d: o laço da moldura removia do set que iterava (RuntimeError "Set changed size
  during iteration").
- e: o processAlgorithm devolvia None em vez do dicionário de saída.
- f: o dissolve da moldura vazia devolve uma feição de geometria nula, nenhuma flag a
  intersecta, e o laço removia do set iterado (RuntimeError). Só trocar o laço pela
  compreensão descartaria todas as flags em silêncio; a moldura vazia passa a não
  filtrar.

Uso (Windows, QGIS 4):
    "<QGIS>\\bin\\python-qgis.bat" tests\\prova_sobreposicao_simbolos.py <saida.json> [--plugin-pai <pasta que contém ferramentas_edicao>] [--plugins-perfil <pasta que contém DsgTools>]

Sai com código 1 quando alguma conferência falha; o JSON de saída tem cada caso com o
detalhe medido.
"""
import argparse
import json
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

ALG = "ferramentasedicao:verifysymboloverlap"
CRS = "EPSG:31982"
X0, Y0 = 500000.0, 7500000.0  # canto inferior esquerdo da moldura
LADO = 1000.0

log = {"plugin": None, "casos": {}, "erros": []}


class Feedback(QgsProcessingFeedback):
    def __init__(self):
        super().__init__()
        self.erros = []

    def reportError(self, error, fatalError=False):
        self.erros.append(error)

    def pushInfo(self, info):
        if info.startswith("Error"):
            self.erros.append(info)


def camada(nome, geometria, pontos=()):
    """Camada de memória com os campos do banco de edição que o algoritmo lê."""
    lyr = QgsVectorLayer(f"{geometria}?crs={CRS}", nome, "memory")
    dp = lyr.dataProvider()
    dp.addAttributes([
        QgsField("id", QMetaType.Type.QString),
        QgsField("tipo", QMetaType.Type.Int),
        QgsField("visivel", QMetaType.Type.Int),
        QgsField("simb_rot", QMetaType.Type.Double),
    ])
    lyr.updateFields()
    feats = []
    for x, y in pontos:
        f = QgsFeature(lyr.fields())
        f.setAttributes([str(uuid.uuid4()), 9999, 1, 0.0])
        f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
        feats.append(f)
    dp.addFeatures(feats)
    lyr.updateExtents()
    return lyr


QUADRADO = f"POLYGON(({X0} {Y0},{X0 + LADO} {Y0},{X0 + LADO} {Y0 + LADO},{X0} {Y0 + LADO},{X0} {Y0}))"


def moldura(vazia=False):
    lyr = QgsVectorLayer(f"Polygon?crs={CRS}", "moldura", "memory")
    if not vazia:
        f = QgsFeature()
        f.setGeometry(QgsGeometry.fromWkt(QUADRADO))
        lyr.dataProvider().addFeatures([f])
    lyr.updateExtents()
    return lyr


GEOMETRIA = {0: "Point", 1: "LineString", 2: "Polygon"}  # QgsProcessing.TypeVector*


def rodar(nome, edif, infra, esperado, molduraVazia=False):
    """Monta o projeto como o banco de edição carregado: as 26 camadas que o algoritmo
    lê, com os nomes dos defaults, vazias menos constr_edificacao_p e
    infra_elemento_infraestrutura_p. Roda pelo processing.run (o caminho do modelo e do
    diálogo), com a moldura e a escala por parâmetro.

    Com edif e infra None, roda o caso sem camadas. O processing.run recusa esse caso
    antes do algoritmo ("Incorrect parameter value for INPUT_VIA"), porque o default de
    cada entrada é o nome de uma camada que não existe; então o caso chama o alg.run,
    que não confere os parâmetros, e o parameterAsVectorLayer devolve None em todas.
    """
    projeto = QgsProject.instance()
    projeto.removeAllMapLayers()
    frame = moldura(molduraVazia)
    projeto.addMapLayer(frame)
    alg = QgsApplication.processingRegistry().algorithmById(ALG)
    params = {"FRAME_LAYER": frame, "SCALE": 3, "MIN_AREA": 40, "OUTPUT": "memory:"}
    semCamadas = edif is None and infra is None
    for definicao in alg.parameterDefinitions():
        if not definicao.name().startswith("INPUT_"):
            continue
        if semCamadas:
            params[definicao.name()] = None
            continue
        nomeCamada = definicao.defaultValue()
        pontos = {"constr_edificacao_p": edif, "infra_elemento_infraestrutura_p": infra}.get(nomeCamada) or ()
        lyr = camada(nomeCamada, GEOMETRIA[definicao.dataTypes()[0]], pontos)
        projeto.addMapLayer(lyr)
        params[definicao.name()] = lyr
    context = QgsProcessingContext()
    context.setProject(projeto)
    fb = Feedback()
    context.setFeedback(fb)
    caso = {"esperado_flags": esperado, "via": "alg.run" if semCamadas else "processing.run"}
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
                {"camadas": sorted([f["camada_1"], f["camada_2"]]),
                 "area_m2": round(f.geometry().area(), 1),
                 "dentro_da_moldura": f.geometry().intersects(QgsGeometry.fromWkt(QUADRADO))}
                for f in flags
            ]
            caso["resultado"] = "ok"
    except Exception as e:  # o processing embrulha a exceção do algoritmo
        caso["flags"] = None
        caso["resultado"] = f"{type(e).__name__}: {e}"
    caso["erros_do_algoritmo"] = [linha for err in fb.erros for linha in err.splitlines()
                                  if "Error" in linha or "TypeError" in linha or "RuntimeError" in linha][-3:]
    caso["ok"] = caso["flags"] == esperado
    log["casos"][nome] = caso
    print(("OK    " if caso["ok"] else "FALHA ") + f"{nome}: esperado {esperado} flag(s), "
          f"obtido {caso['flags']} ({caso['resultado']})"
          + ("" if not caso["erros_do_algoritmo"] else " | " + " ; ".join(caso["erros_do_algoritmo"])))
    return caso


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

    meio = (X0 + LADO / 2, Y0 + LADO / 2)
    fora = (X0 + LADO + 1000, Y0 + LADO / 2)  # 1 km a leste da moldura
    rodar("a_carta_limpa", [(X0 + 200, Y0 + 200)], [(X0 + 700, Y0 + 700)], 0)
    rodar("b_dentro_da_moldura", [meio], [(meio[0] + 30, meio[1])], 1)
    rodar("c_fora_da_moldura", [fora], [(fora[0] + 30, fora[1])], 0)
    rodar("d_dentro_e_fora", [meio, fora], [(meio[0] + 30, meio[1]), (fora[0] + 30, fora[1])], 1)
    rodar("e_sem_camadas", None, None, 0)
    rodar("f_moldura_vazia", [meio], [(meio[0] + 30, meio[1])], 1, molduraVazia=True)


try:
    principal()
except Exception:
    log["erros"].append(traceback.format_exc())
    print(traceback.format_exc())

Path(ARGS.saida).write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
falhou = bool(log["erros"]) or not log["casos"] or not all(c["ok"] for c in log["casos"].values())
print("RESULTADO:", "FALHA" if falhou else "OK")
app.exitQgis()
sys.exit(1 if falhou else 0)
