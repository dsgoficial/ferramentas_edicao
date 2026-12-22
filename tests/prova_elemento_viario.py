# -*- coding: utf-8 -*-
"""Prova do "Copiar feições para elemento viário" (copyfeaturesintoroadelement), no QGIS 4 real, sem interface.

Roda o algoritmo pelo provedor do plugin, sobre um GeoPackage com os campos da EDGV Topo 2.0
e o mesmo CHECK de infra_elemento_viario_l.tipo e .material_construcao, em EPSG:4674 e em
EPSG:31982. Cada caso mora a 1 km do outro.

Casos:
- tipos: ponte, viaduto, barragem, dique, corte, aterro, a preencher e não aplicável. Só as
  duas primeiras viram linha, a gravação passa, e o aviso conta cada tipo que ficou de fora.
- material: a ponte de material 23 (terra), que o elemento viário não aceita, vai com 9999.
- outras_classes: ferrovia (modal 5), vala e drenagem em galeria (tipo 501).
- de_novo: rodar outra vez, antes e depois de salvar, não acrescenta nada, e o nome e a
  largura que o operador pôs na linha ficam.
- sentido: a via invertida segue com a linha dela.
- mexeu_pouco: a via andou 3 m no vértice do meio. Nada nasce, a linha fica, e o aviso diz a via.
- mexeu_muito: a via foi para 60 m dali. A linha nova nasce, a velha fica e sai no aviso.
- emendada e ao_lado: a ponte nova que continua outra, e a que corre a 8 m dela, viram linha.
- outro_tipo: a via passou de ponte a viaduto. A linha fica, e o aviso diz.

Como reprova o código antigo (qgis4 até 2.3.28, sap3 até 2.7.8): em tipos o banco recusa a
gravação inteira, e nenhuma ponte se salva; em de_novo cada linha sai dobrada.

Uso (Windows, QGIS 4):
    "<QGIS>\\bin\\python-qgis.bat" tests\\prova_elemento_viario.py <saida.json> [--plugin-pai <pasta que contém ferramentas_edicao>] [--plugins-perfil <pasta que contém DsgTools>]

Sai com código 1 quando alguma conferência falha.
"""
import argparse
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

PLUGIN = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument("saida")
parser.add_argument("--plugin-pai", default=str(PLUGIN.parent))
parser.add_argument("--plugins-perfil", default=os.path.join(
    os.environ.get("APPDATA", ""), "QGIS", "QGIS4", "profiles", "default", "python", "plugins"))
ARGS = parser.parse_args()

from qgis.core import (  # noqa: E402
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransformContext,
    QgsFeature,
    QgsField,
    QgsFields,
    QgsGeometry,
    QgsPointXY,
    QgsProcessingFeedback,
    QgsProject,
    QgsVectorFileWriter,
    QgsVectorLayer,
    QgsWkbTypes,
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
from ferramentas_edicao.modules.processings import copyFeaturesIntoRoadElement as modulo  # noqa: E402
from ferramentas_edicao.modules.processings.provider import Provider  # noqa: E402

assert Path(modulo.__file__).resolve().is_relative_to(Path(ARGS.plugin_pai).resolve()), modulo.__file__
provedor = Provider()
QgsApplication.processingRegistry().addProvider(provedor)

VIA, FERROVIA, VALA, RIO, OBRA = (
    "infra_via_deslocamento_l", "infra_ferrovia_l", "infra_vala_l",
    "elemnat_trecho_drenagem_l", "infra_elemento_viario_l")
INTEIRO, TEXTO, REAL = QMetaType.Type.Int, QMetaType.Type.QString, QMetaType.Type.Double
TRECHO = [("id", TEXTO), ("tipo_elemento_viario", INTEIRO), ("nome_elemento_viario", TEXTO),
          ("posicao_pista_elemento_viario", INTEIRO), ("material_construcao_elemento_viario", INTEIRO)]
AGUA = [("id", TEXTO), ("em_galeria_bueiro", INTEIRO)]
CAMPOS = {
    VIA: TRECHO, FERROVIA: TRECHO, VALA: AGUA, RIO: AGUA,
    OBRA: [("id", TEXTO), ("nome", TEXTO), ("largura_simbologia", REAL)] + [(n, INTEIRO) for n in (
        "tipo", "material_construcao", "modal_uso", "posicao_pista", "situacao_fisica",
        "config_comprimento_simb", "visivel", "justificativa_txt", "exibir_lado_simbologia",
        "exibir_ponta_simbologia")],
}
CHECKS = (", CHECK (tipo in (101,102,201,202,203,204,205,301,302,401,402,501,9999))"
          ", CHECK (material_construcao in (0,1,2,3,4,5,97,98,9999)))")
PASSOS = ["tipos", "material", "outras_classes", "de_novo", "sentido", "mexeu_pouco",
          "mexeu_muito", "emendada", "ao_lado", "outro_tipo"]


class Escuta(QgsProcessingFeedback):
    def __init__(self):
        super().__init__()
        self.avisos, self.erros = [], []

    def pushWarning(self, w):
        self.avisos.append(w)

    def reportError(self, e, fatalError=False):
        self.erros.append(e)


class Banco:
    def __init__(self, pasta, epsg):
        self.arq = str(Path(pasta) / f"edicao_{epsg}.gpkg")
        self.crs = QgsCoordinateReferenceSystem(f"EPSG:{epsg}")
        self.metro = 1 / 111320 if self.crs.isGeographic() else 1.0
        self.origem = (-51.0, -29.0) if self.crs.isGeographic() else (500000.0, 6790000.0)
        for nome, campos in CAMPOS.items():
            self.cria(nome, campos)
        db = sqlite3.connect(self.arq)
        sql = db.execute("select sql from sqlite_master where name=?", (OBRA,)).fetchone()[0].rstrip()
        assert sql.endswith(")")
        db.execute(f"drop table {OBRA}")
        db.execute(sql[:-1] + CHECKS)
        db.commit()
        db.close()
        QgsProject.instance().clear()
        self.c = {n: QgsVectorLayer(f"{self.arq}|layername={n}", n) for n in CAMPOS}
        assert all(c.isValid() for c in self.c.values())
        QgsProject.instance().addMapLayers(list(self.c.values()))

    def cria(self, nome, campos):
        fs = QgsFields()
        for n, t in campos:
            fs.append(QgsField(n, t))
        o = QgsVectorFileWriter.SaveVectorOptions()
        o.layerName, o.driverName, o.layerOptions = nome, "GPKG", ["SPATIAL_INDEX=NO"]
        o.actionOnExistingFile = (QgsVectorFileWriter.CreateOrOverwriteLayer if os.path.exists(self.arq)
                                  else QgsVectorFileWriter.CreateOrOverwriteFile)
        w = QgsVectorFileWriter.create(self.arq, fs, QgsWkbTypes.MultiLineString, self.crs,
                                       QgsCoordinateTransformContext(), o)
        assert w.hasError() == 0, w.errorMessage()
        del w

    def linha(self, pontos):
        x, y = self.origem
        return QgsGeometry.fromMultiPolylineXY([[QgsPointXY(x + a * self.metro, y + b * self.metro) for a, b in pontos]])

    def poe(self, camada, ident, pontos, *valores):
        c = self.c[camada]
        f = QgsFeature(c.fields())
        for (n, _), v in zip(CAMPOS[camada], (ident, *valores)):
            f[n] = v
        f.setGeometry(self.linha(pontos))
        assert c.dataProvider().addFeatures([f])[0]

    def move(self, ident, pontos=None, **campos):
        c = self.c[VIA]
        f = next(f for f in c.getFeatures() if f["id"] == ident)
        if pontos:
            assert c.dataProvider().changeGeometryValues({f.id(): self.linha(pontos)})
        if campos:
            assert c.dataProvider().changeAttributeValues({f.id(): {c.fields().lookupField(k): v for k, v in campos.items()}})

    def roda(self, salva=True):
        ouve = Escuta()
        processing.run("ferramentasedicao:copyfeaturesintoroadelement", {
            "INPUT_ROADS": self.c[VIA], "INPUT_RAILWAYS": self.c[FERROVIA], "INPUT_DITCHES": self.c[VALA],
            "INPUT_DRAINAGE": self.c[RIO], "OUTPUT_ROAD_ELEMENT": self.c[OBRA]}, feedback=ouve)
        if salva:
            ouve.salvou = self.c[OBRA].commitChanges()
            if not ouve.salvou:
                self.c[OBRA].rollBack()
        return ouve

    def obras(self, y):
        """As linhas da faixa do caso, por ordem de quem nasceu."""
        faixa = [self.origem[1] + (y + d) * self.metro for d in (-300, 300)]
        achadas = [f for f in self.c[OBRA].getFeatures() if faixa[0] < f.geometry().boundingBox().center().y() < faixa[1]]
        return sorted(achadas, key=lambda f: (f.id() < 0, abs(f.id())))


def tipos(fs):
    return sorted(f["tipo"] for f in fs)


def prova(epsg, pasta):
    b, ok = Banco(pasta, epsg), {}
    reta = lambda y, x=0: [(x, y), (x + 20, y + 1), (x + 40, y)]  # noqa: E731
    ponte = (203, "Ponte do Rio Um", 2, 2)

    def confere(caso, *condicoes):
        ok[caso] = ok.get(caso, True) and all(condicoes)
        if not all(condicoes):
            print(f"  {epsg} {caso}: {condicoes}")

    for k, t in enumerate((203, 302, 601, 602, 701, 702, 9999, 97)):
        b.poe(VIA, f"via-{t}", reta(0, k * 100), t, None, 2, 2)
    r = b.roda()
    confere("tipos", r.salvou, tipos(b.obras(0)) == [203, 302],
            all(any(f"1 trechos não copiados, {q} ({t})" in a and f"via-{t}" in a for a in r.avisos)
                for t, q in ((601, "barragem"), (602, "dique"), (701, "corte"), (702, "aterro"))),
            any("1 trechos não copiados, com tipo_elemento_viario a ser preenchido" in a for a in r.avisos), not any("via-97" in a for a in r.avisos))

    b.poe(VIA, "de-terra", reta(1000), 203, None, 2, 23)
    b.poe(FERROVIA, "trem", reta(2000), 202, "Ponte do Trem", 2, 3)
    b.poe(VALA, "vala", reta(2100), 1)
    b.poe(RIO, "rio", reta(2200), 1)
    b.poe(RIO, "rio-aberto", reta(2250), 2)
    b.poe(VIA, "de-novo", reta(3000), *ponte)
    b.poe(VIA, "virada", reta(4000), *ponte)
    b.poe(VIA, "pouco", reta(5000), *ponte)
    b.poe(VIA, "muito", reta(6000), *ponte)
    b.poe(VIA, "primeira", reta(7000), *ponte)
    b.poe(VIA, "muda", reta(9000), *ponte)
    r = b.roda(salva=False)
    antes = b.c[OBRA].featureCount()
    r = b.roda()
    confere("de_novo", b.c[OBRA].featureCount() == antes, r.salvou)
    confere("material", [f["material_construcao"] for f in b.obras(1000)] == [9999], bool(r.avisos) and any("de-terra" in a for a in r.avisos))
    confere("outras_classes", sorted((f["tipo"], f["modal_uso"]) for f in b.obras(2100)) == [(202, 5), (501, 4), (501, 4)])

    c = b.c[OBRA]
    campo = c.fields().lookupField
    f = b.obras(3000)[0]
    assert c.dataProvider().changeAttributeValues({f.id(): {campo("nome"): "Ponte Velha", campo("largura_simbologia"): 1.5}})
    b.move("virada", reta(4000)[::-1])
    b.move("pouco", [(0, 5000), (20, 5004), (40, 5000)])
    b.move("muito", reta(6060))
    b.move("muda", tipo_elemento_viario=302)
    b.poe(VIA, "continua", reta(7000, 40), *ponte)
    b.poe(VIA, "irma", reta(7008), *ponte)
    pouco = b.obras(5000)[0].geometry().asWkt()
    r = b.roda()
    f = b.obras(3000)
    confere("de_novo", r.salvou, len(f) == 1, f[0]["nome"] == "Ponte Velha", f[0]["largura_simbologia"] == 1.5)
    confere("sentido", len(b.obras(4000)) == 1, not any("virada" in a for a in r.avisos))
    f = b.obras(5000)
    confere("mexeu_pouco", len(f) == 1, f[0].geometry().asWkt() == pouco,
            any("quase no mesmo lugar" in a and "pouco (linha" in a for a in r.avisos))
    f = b.obras(6000)
    confere("mexeu_muito", len(f) == 2, any(f"sem trecho marcado embaixo. Ficaram como estavam: {f[0].id()}" in a for a in r.avisos))
    confere("emendada", len(b.obras(7000)) == 3)
    confere("ao_lado", not any("irma" in a or "continua" in a for a in r.avisos))
    confere("outro_tipo", tipos(b.obras(9000)) == [203], any("outro tipo" in a and "muda (linha" in a for a in r.avisos))
    ultima = b.c[OBRA].featureCount()
    b.roda()
    confere("de_novo", b.c[OBRA].featureCount() == ultima)
    return {p: ok.get(p, False) for p in PASSOS}


log = {"modulo": modulo.__file__, "casos": {}}
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as pasta:
    for epsg in (4674, 31982):
        try:
            log["casos"][str(epsg)] = prova(epsg, pasta)
        except Exception as e:
            log["casos"][str(epsg)] = {"erro": repr(e), "passou": False}
    QgsProject.instance().clear()
Path(ARGS.saida).write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(log, ensure_ascii=False, indent=1))
passou = all(v is True for c in log["casos"].values() for v in c.values())
print("PASSOU" if passou else "REPROVOU")
sys.stdout.flush()
os._exit(0 if passou else 1)
