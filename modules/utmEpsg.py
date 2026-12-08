# -*- coding: utf-8 -*-
"""EPSG do UTM SIRGAS 2000 em que a carta é desenhada.

A exportação da carta põe o mapa no EPSG que o controlador tira do INOM
(MapBuildController.getEpsg(inom[0], int(inom[3:5])): a letra do hemisfério e
o número do fuso). Os algoritmos que medem "na carta" sem ter o INOM (a
rotação das edificações, a sobreposição de símbolos) usam a mesma tabela, com
o fuso e o hemisfério tirados da longitude e da latitude: a folha de
1:1.000.000 tem 6 graus de longitude alinhados aos fusos e começa no equador,
então todo ponto dentro da folha cai no fuso e no hemisfério do INOM dela.
"""
import math

# Mesma tabela do getEpsg do controlador (fuso + hemisfério -> EPSG); a prova
# tests/prova_rotacao_edificacoes.py confere as duas, fuso a fuso
SIRGAS_UTM_EPSG = {
    "11N": 31965,
    "12N": 31966,
    "13N": 31967,
    "14N": 31968,
    "15N": 31969,
    "16N": 31970,
    "17N": 31971,
    "18N": 31972,
    "19N": 31973,
    "20N": 31974,
    "21N": 31975,
    "22N": 31976,
    "17S": 31977,
    "18S": 31978,
    "19S": 31979,
    "20S": 31980,
    "21S": 31981,
    "22S": 31982,
    "23S": 31983,
    "24S": 31984,
    "25S": 31985,
    "26S": 5396,
}


def sirgasUtmEpsg(hemisphere: str, zone: int) -> int:
    """EPSG do UTM SIRGAS 2000 do fuso e hemisfério ("N" ou "S"); 0 fora da
    tabela (o mesmo retorno do getEpsg)."""
    return SIRGAS_UTM_EPSG.get(f"{int(zone)}{hemisphere}", 0)


def utmZoneHemisphere(lon: float, lat: float):
    """Fuso UTM (1 a 60) e hemisfério ("N" a partir do equador, como o INOM)
    de um ponto em graus."""
    zone = int(math.floor((lon + 180.0) / 6.0)) + 1
    zone = min(max(zone, 1), 60)
    return zone, ("S" if lat < 0 else "N")


def cartaUtmEpsg(lon: float, lat: float) -> int:
    """EPSG do UTM da carta para um ponto em graus: o SIRGAS 2000 da tabela do
    getEpsg; fora dela, o UTM WGS 84 do mesmo fuso (326xx ou 327xx), para o
    algoritmo não ficar sem CRS."""
    zone, hemisphere = utmZoneHemisphere(lon, lat)
    epsg = sirgasUtmEpsg(hemisphere, zone)
    if epsg:
        return epsg
    return (32700 if hemisphere == "S" else 32600) + zone
