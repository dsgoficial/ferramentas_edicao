# -*- coding: utf-8 -*-
"""A moldura da folha no CRS da camada e o filtro de camada da carta.

Antes (PostGIS) o filtro era SQL no banco:
`st_relate(geom, st_geomfromewkt('SRID=...;<moldura>'), 'T********')`, com a
moldura de 4 vértices em EPSG:4674 transformada para o CRS da camada. O
provedor `dsgversioning` filtra pelo serviço só por retângulo e identidade, e
avalia o filtro como EXPRESSÃO do QGIS sobre o que lê
(`provider.SubsetIterator`): o filtro vira
`relate($geometry, geom_from_wkt('<moldura>'), 'T********')`, o mesmo padrão
DE-9IM (interiores que se cruzam).

A moldura é DENSIFICADA em graus antes de ir para o CRS da camada. A borda da
folha é meridiano e paralelo; em UTM o paralelo é curvo (curvatura de cerca de
tg(latitude)/R), e a corda entre dois cantos SAI da folha na borda do lado do
polo e CORTA a folha na borda do lado do equador. Na 1:50.000 (15') a 25° S a
flecha da corda é de quase 6 m: a feição até 6 m fora da borda sul entrava na
carta, e a feição até 6 m dentro da borda norte saía. Com um vértice a cada
1e-4 grau (cerca de 11 m) a flecha cai abaixo de um micrômetro.
"""
from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsGeometry,
    QgsProject,
)

CRS_DA_MOLDURA = "EPSG:4674"
PASSO_DENSIFICACAO_GRAUS = 1e-4
PADRAO_RELATE = "T********"


def molduraNoCrs(geometria4674, crs):
    """Moldura (QgsGeometry em EPSG:4674) densificada e levada ao `crs`."""
    moldura = QgsGeometry(geometria4674).densifyByDistance(PASSO_DENSIFICACAO_GRAUS)
    destino = QgsCoordinateReferenceSystem(crs) if not isinstance(crs, QgsCoordinateReferenceSystem) else crs
    origem = QgsCoordinateReferenceSystem(CRS_DA_MOLDURA)
    if destino.isValid() and destino != origem:
        moldura.transform(QgsCoordinateTransform(origem, destino, QgsProject.instance()))
    return moldura


def _wkt(geometria, crs):
    """WKT com o milímetro no CRS projetado e cerca de 0,1 mm no geográfico."""
    geografico = not crs.isValid() or crs.isGeographic()
    return geometria.asWkt(9 if geografico else 3)


def filtroDaFolha(geometria4674, crs):
    """Expressão QGIS que deixa na camada só o que cruza o interior da folha."""
    destino = crs if isinstance(crs, QgsCoordinateReferenceSystem) else QgsCoordinateReferenceSystem(crs)
    if not destino.isValid():
        destino = QgsCoordinateReferenceSystem(CRS_DA_MOLDURA)
    moldura = molduraNoCrs(geometria4674, destino)
    return "relate($geometry, geom_from_wkt('{0}'), '{1}')".format(
        _wkt(moldura, destino), PADRAO_RELATE
    )


def retanguloNoCrs(geometria4674, crs):
    """Retângulo envolvente da moldura densificada no `crs` (o pedido por área)."""
    return molduraNoCrs(geometria4674, crs).boundingBox()
