# -*- coding: utf-8 -*-
"""
/***************************************************************************
 ferramentas_edicao
                                 A QGIS plugin
 Brazilian Army Cartographic Finishing Tools
                              -------------------
 ***************************************************************************/
/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""
import os
import time
from typing import List, Dict, Tuple
from ..factories.mapBuilderUtils import MapBuilderUtils
from qgis.core import (
    QgsFileUtils,
    QgsRasterLayer,
    QgsVectorLayer,
    QgsCoordinateTransform,
    QgsCoordinateReferenceSystem,
    QgsProject,
    QgsRectangle,
)

# origem: branch qgis4, config/jsonStructure.py (o data_structure com o bloco banco,
# o do JSON de edição em ARQUIVO; o do SAP sai de schema_for, abaixo)
#
# 2.7.0: a chave classes_complementares saiu do schema da Carta Ortoimagem e da
# Ortoimagem Militar. A carta tem padrão único de classes da EDGV Topo 2.0
# (ConfigDefaults.orthoClasses); o JSON antigo e o SAP 3.0 até a 3.60 ainda a
# mandam, e ela é aceita e ignorada, com aviso (OrthoMapBuilder.warnIgnoredKeys).
data_structure = {
    "Carta Ortoimagem": [
        {"key": "tipo_produto", "type": str, "children": None, "required": True},
        {"key": "versao_produto", "type": str, "children": None, "required": True},
        {"key": "inom", "type": str, "children": None, "required": True},
        {"key": "edicao_produto", "type": str, "children": None, "required": False},
        {"key": "escala", "type": str, "children": None, "required": False},
        {
            "key": "mde_diagrama_elevacao",
            "type": dict,
            "children": [
                {"key": "caminho_mde", "type": str, "children": None, "required": True},
                {"key": "epsg", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "param_diagrama_elevacao",
            "type": dict,
            "children": [
                {
                    "key": "min_pixel_group_size",
                    "type": int,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "smoothing_parameter",
                    "type": float,
                    "children": None,
                    "required": False,
                },
            ],
            "required": False,
        },
        {
            "key": "center",
            "type": dict,
            "children": [
                {"key": "latitude", "type": float, "children": None, "required": True},
                {"key": "longitude", "type": float, "children": None, "required": True},
            ],
            "required": False,
        },
        {"key": "nome", "type": str, "children": None, "required": True},
        {"key": "cabecalho", "type": str, "children": None, "required": False},
        {"key": "projeto", "type": str, "children": None, "required": False},
        {
            "key": "direitos_reproducao",
            "type": str,
            "children": None,
            "required": False,
        },
        {
            "key": "licenca_produto",
            "type": str,
            "children": None,
            "required": False,
        },
        {"key": "acesso_informacao", "type": str, "children": None, "required": False},
        {
            "key": "territorio_internacional",
            "type": bool,
            "children": None,
            "required": False,
        },
        {
            "key": "imagens",
            "type": list,
            "children": [
                {
                    "key": "caminho_imagem",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "caminho_estilo",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {"key": "epsg", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {"key": "dpi", "type": int, "children": None, "required": False},
        {
            "key": "banco",
            "type": dict,
            "children": [
                {"key": "servidor", "type": str, "children": None, "required": True},
                {"key": "porta", "type": int, "children": None, "required": True},
                {"key": "nome", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "fases",
            "type": list,
            "children": [
                {"key": "nome", "type": str, "children": None, "required": True},
                {
                    "key": "executantes",
                    "type": list,
                    "children": [
                        {
                            "key": "nome",
                            "type": str,
                            "children": None,
                            "required": True,
                        },
                        {"key": "ano", "type": str, "children": None, "required": True},
                    ],
                    "required": True,
                },
            ],
            "required": True,
        },
        {
            "key": "sensores",
            "type": list,
            "children": [
                {"key": "tipo", "type": str, "children": None, "required": True},
                {"key": "plataforma", "type": str, "children": None, "required": True},
                {"key": "nome", "type": str, "children": None, "required": True},
                {"key": "resolucao", "type": str, "children": None, "required": True},
                {"key": "bandas", "type": str, "children": None, "required": True},
                {
                    "key": "nivel_produto",
                    "type": str,
                    "children": None,
                    "required": True,
                },
            ],
            "required": True,
        },
        {
            "key": "info_tecnica",
            "type": dict,
            "children": [
                {
                    "key": "data_criacao",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "pec_planimetrico",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "pec_altimetrico",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "datum_vertical",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "origem_dados_altimetricos",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "especificacao_representacao",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "dados_terceiros",
                    "type": list,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "observacao_homologacao",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "exibir_curva_auxiliar",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "equidistancia_personalizada",
                    "type": str,
                    "children": None,
                    "required": False,
                },
            ],
            "required": True,
        },
    ],
    "Carta Topográfica": [
        {"key": "tipo_produto", "type": str, "children": None, "required": True},
        {"key": "versao_produto", "type": str, "children": None, "required": True},
        {"key": "inom", "type": str, "children": None, "required": True},
        {"key": "edicao_produto", "type": str, "children": None, "required": False},
        {"key": "escala", "type": str, "children": None, "required": False},
        {
            "key": "mde_diagrama_elevacao",
            "type": dict,
            "children": [
                {"key": "caminho_mde", "type": str, "children": None, "required": True},
                {"key": "epsg", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "param_diagrama_elevacao",
            "type": dict,
            "children": [
                {
                    "key": "min_pixel_group_size",
                    "type": int,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "smoothing_parameter",
                    "type": float,
                    "children": None,
                    "required": False,
                },
            ],
            "required": False,
        },
        {
            "key": "center",
            "type": dict,
            "children": [
                {"key": "latitude", "type": float, "children": None, "required": True},
                {"key": "longitude", "type": float, "children": None, "required": True},
            ],
            "required": False,
        },
        {"key": "nome", "type": str, "children": None, "required": True},
        {"key": "cabecalho", "type": str, "children": None, "required": False},
        {"key": "projeto", "type": str, "children": None, "required": False},
        {
            "key": "direitos_reproducao",
            "type": str,
            "children": None,
            "required": False,
        },
        {
            "key": "licenca_produto",
            "type": str,
            "children": None,
            "required": False,
        },
        {
            "key": "territorio_internacional",
            "type": bool,
            "children": None,
            "required": False,
        },
        {"key": "dpi", "type": int, "children": None, "required": False},
        {
            "key": "banco",
            "type": dict,
            "children": [
                {"key": "servidor", "type": str, "children": None, "required": True},
                {"key": "porta", "type": int, "children": None, "required": True},
                {"key": "nome", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "fases",
            "type": list,
            "children": [
                {"key": "nome", "type": str, "children": None, "required": True},
                {
                    "key": "executantes",
                    "type": list,
                    "children": [
                        {
                            "key": "nome",
                            "type": str,
                            "children": None,
                            "required": True,
                        },
                        {"key": "ano", "type": str, "children": None, "required": True},
                    ],
                    "required": True,
                },
            ],
            "required": True,
        },
        {
            "key": "info_tecnica",
            "type": dict,
            "children": [
                {
                    "key": "data_criacao",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "pec_planimetrico",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "pec_altimetrico",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "datum_vertical",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "origem_dados_altimetricos",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "especificacao_representacao",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "dados_terceiros",
                    "type": list,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "observacao_homologacao",
                    "type": str,
                    "children": None,
                    "required": False,
                },
            ],
            "required": True,
        },
    ],
    "Carta Ortoimagem SARP": [
        {"key": "tipo_produto", "type": str, "children": None, "required": True},
        {"key": "versao_produto", "type": str, "children": None, "required": False},
        {"key": "configuracao_carta", "type": str, "children": None, "required": False},
        {"key": "poligono", "type": str, "children": None, "required": True},
        {"key": "nome", "type": str, "children": None, "required": True},
        {"key": "imagemOM", "type": str, "children": None, "required": False},
        {"key": "imagemSubordinacao", "type": str, "children": None, "required": False},
        {"key": "subordinacao1", "type": str, "children": None, "required": False},
        {"key": "subordinacao2", "type": str, "children": None, "required": False},
        {"key": "endereco", "type": str, "children": None, "required": True},
        {"key": "altitude", "type": str, "children": None, "required": True},
        {
            "key": "fases",
            "type": list,
            "children": [
                {"key": "nome", "type": str, "children": None, "required": True},
                {
                    "key": "executantes",
                    "type": list,
                    "children": [
                        {
                            "key": "nome",
                            "type": str,
                            "children": None,
                            "required": True,
                        },
                        {"key": "ano", "type": str, "children": None, "required": True},
                    ],
                    "required": True,
                },
            ],
            "required": True,
        },
        {
            "key": "imagens",
            "type": list,
            "children": [
                {
                    "key": "caminho_imagem",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "caminho_estilo",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {"key": "epsg", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "info_tecnica",
            "type": dict,
            "children": [
                {
                    "key": "data_criacao",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "pec_planimetrico",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "pec_altimetrico",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "datum_vertical",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "origem_dados_altimetricos",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "dados_terceiros",
                    "type": list,
                    "children": None,
                    "required": False,
                },
            ],
            "required": True,
        },
        {
            "key": "sensores",
            "type": list,
            "children": [
                {"key": "tipo", "type": str, "children": None, "required": True},
                {"key": "plataforma", "type": str, "children": None, "required": True},
                {"key": "nome", "type": str, "children": None, "required": True},
                {"key": "resolucao", "type": str, "children": None, "required": True},
                {"key": "bandas", "type": str, "children": None, "required": True},
                {
                    "key": "nivel_produto",
                    "type": str,
                    "children": None,
                    "required": True,
                },
            ],
            "required": True,
        },
    ],
    "Carta Ortoimagem Militar": [
        {"key": "tipo_produto", "type": str, "children": None, "required": True},
        {"key": "versao_produto", "type": str, "children": None, "required": True},
        {"key": "inom", "type": str, "children": None, "required": True},
        {"key": "edicao_produto", "type": str, "children": None, "required": False},
        {"key": "escala", "type": str, "children": None, "required": False},
        {
            "key": "mde_diagrama_elevacao",
            "type": dict,
            "children": [
                {"key": "caminho_mde", "type": str, "children": None, "required": True},
                {"key": "epsg", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "param_diagrama_elevacao",
            "type": dict,
            "children": [
                {
                    "key": "min_pixel_group_size",
                    "type": int,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "smoothing_parameter",
                    "type": float,
                    "children": None,
                    "required": False,
                },
            ],
            "required": False,
        },
        {
            "key": "center",
            "type": dict,
            "children": [
                {"key": "latitude", "type": float, "children": None, "required": True},
                {"key": "longitude", "type": float, "children": None, "required": True},
            ],
            "required": False,
        },
        {"key": "nome", "type": str, "children": None, "required": True},
        {"key": "cabecalho", "type": str, "children": None, "required": False},
        {"key": "projeto", "type": str, "children": None, "required": False},
        {
            "key": "direitos_reproducao",
            "type": str,
            "children": None,
            "required": False,
        },
        {"key": "acesso_informacao", "type": str, "children": None, "required": False},
        {
            "key": "territorio_internacional",
            "type": bool,
            "children": None,
            "required": False,
        },
        {
            "key": "imagens",
            "type": list,
            "children": [
                {
                    "key": "caminho_imagem",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "caminho_estilo",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {"key": "epsg", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {"key": "dpi", "type": int, "children": None, "required": False},
        {
            "key": "banco",
            "type": dict,
            "children": [
                {"key": "servidor", "type": str, "children": None, "required": True},
                {"key": "porta", "type": int, "children": None, "required": True},
                {"key": "nome", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "fases",
            "type": list,
            "children": [
                {"key": "nome", "type": str, "children": None, "required": True},
                {
                    "key": "executantes",
                    "type": list,
                    "children": [
                        {
                            "key": "nome",
                            "type": str,
                            "children": None,
                            "required": True,
                        },
                        {"key": "ano", "type": str, "children": None, "required": True},
                    ],
                    "required": True,
                },
            ],
            "required": False,
        },
        {
            "key": "atualidade_confiabilidade",
            "type": list,
            "children": [
                {"key": "tema", "type": str, "children": None, "required": True},
                {
                    "key": "ano_predominante",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "confiabilidade",
                    "type": str,
                    "children": None,
                    "required": True,
                },
            ],
            "required": False,
        },
        {
            "key": "sensores",
            "type": list,
            "children": [
                {"key": "tipo", "type": str, "children": None, "required": True},
                {"key": "plataforma", "type": str, "children": None, "required": True},
                {"key": "nome", "type": str, "children": None, "required": True},
                {"key": "resolucao", "type": str, "children": None, "required": True},
                {"key": "bandas", "type": str, "children": None, "required": True},
                {
                    "key": "nivel_produto",
                    "type": str,
                    "children": None,
                    "required": True,
                },
            ],
            "required": True,
        },
        {
            "key": "info_tecnica",
            "type": dict,
            "children": [
                {
                    "key": "data_criacao",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "pec_planimetrico",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "pec_altimetrico",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "datum_vertical",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "origem_dados_altimetricos",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "especificacao_representacao",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "dados_terceiros",
                    "type": list,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "observacao_homologacao",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "exibir_curva_auxiliar",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "equidistancia_personalizada",
                    "type": str,
                    "children": None,
                    "required": False,
                },
            ],
            "required": True,
        },
    ],
    "Carta Topográfica Militar": [
        {"key": "tipo_produto", "type": str, "children": None, "required": True},
        {"key": "versao_produto", "type": str, "children": None, "required": True},
        {"key": "inom", "type": str, "children": None, "required": True},
        {"key": "edicao_produto", "type": str, "children": None, "required": False},
        {"key": "escala", "type": str, "children": None, "required": False},
        {
            "key": "mde_diagrama_elevacao",
            "type": dict,
            "children": [
                {"key": "caminho_mde", "type": str, "children": None, "required": True},
                {"key": "epsg", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "param_diagrama_elevacao",
            "type": dict,
            "children": [
                {
                    "key": "min_pixel_group_size",
                    "type": int,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "smoothing_parameter",
                    "type": float,
                    "children": None,
                    "required": False,
                },
            ],
            "required": False,
        },
        {
            "key": "center",
            "type": dict,
            "children": [
                {"key": "latitude", "type": float, "children": None, "required": True},
                {"key": "longitude", "type": float, "children": None, "required": True},
            ],
            "required": False,
        },
        {"key": "nome", "type": str, "children": None, "required": True},
        {"key": "cabecalho", "type": str, "children": None, "required": False},
        {"key": "projeto", "type": str, "children": None, "required": False},
        {
            "key": "direitos_reproducao",
            "type": str,
            "children": None,
            "required": False,
        },
        {
            "key": "territorio_internacional",
            "type": bool,
            "children": None,
            "required": False,
        },
        {"key": "dpi", "type": int, "children": None, "required": False},
        {
            "key": "banco",
            "type": dict,
            "children": [
                {"key": "servidor", "type": str, "children": None, "required": True},
                {"key": "porta", "type": int, "children": None, "required": True},
                {"key": "nome", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
        {
            "key": "fases",
            "type": list,
            "children": [
                {"key": "nome", "type": str, "children": None, "required": True},
                {
                    "key": "executantes",
                    "type": list,
                    "children": [
                        {
                            "key": "nome",
                            "type": str,
                            "children": None,
                            "required": True,
                        },
                        {"key": "ano", "type": str, "children": None, "required": True},
                    ],
                    "required": True,
                },
            ],
            "required": False,
        },
        {
            "key": "atualidade_confiabilidade",
            "type": list,
            "children": [
                {"key": "tema", "type": str, "children": None, "required": True},
                {
                    "key": "ano_predominante",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "confiabilidade",
                    "type": str,
                    "children": None,
                    "required": True,
                },
            ],
            "required": False,
        },
        {
            "key": "info_tecnica",
            "type": dict,
            "children": [
                {
                    "key": "data_criacao",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "pec_planimetrico",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "pec_altimetrico",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "datum_vertical",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "origem_dados_altimetricos",
                    "type": str,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "especificacao_representacao",
                    "type": str,
                    "children": None,
                    "required": False,
                },
                {
                    "key": "dados_terceiros",
                    "type": list,
                    "children": None,
                    "required": True,
                },
                {
                    "key": "observacao_homologacao",
                    "type": str,
                    "children": None,
                    "required": False,
                },
            ],
            "required": True,
        },
    ],
}

SARP_PRODUCT_TYPE = "Carta Ortoimagem SARP"
#SARP_CONFIGURATIONS = {"om", "default"}

def get_sarp_configuration(input_dict: dict) -> str:

    value = str(input_dict.get("configuracao_carta", "default")).strip().lower()
    return "om" if value == "om" else "default"

def find_missing_sarp_configuration_keys(input_dict: dict) -> set:
    """Valida campos condicionais específicos da Carta Ortoimagem SARP."""
    missing = set()

    configuration = get_sarp_configuration(input_dict)

    #if configuration not in SARP_CONFIGURATIONS:
     #   missing.add("configuracao_carta")
      #  return missing

    if configuration == "om":
        if not input_dict.get("imagemOM"):
            missing.add("imagemOM")

        if not input_dict.get("imagemSubordinacao"):
            missing.add("imagemSubordinacao")

    return missing


# Os dois modos do plugin (2.5.0, decisão do chefe da DGEO de 2026-12-05) ------------
#
# - ARQUIVO (modo banco, aba "Arquivos JSON (banco)"): o JSON de edição do SAP 2.3.5,
#   com o bloco `banco` {servidor, porta, nome}; o plugin conecta no PostGIS com o
#   usuário e a senha digitados no diálogo. É o `data_structure` acima, o da qgis4.
#   O bloco `fonte` em ARQUIVO é recusado: o JSON com fonte só vem do SAP 3.0, em
#   memória, pela aba "Produtos do SAP 3.0".
# - SAP (aba "Produtos do SAP 3.0", standalone --sap): o JSON vem de
#   GET /api/metadados/json_edicao/produto/:uuid, com o bloco `fonte`
#   {tipo: 'sap', repo_id, dado_producao_id, srid, modelo: {nome, versao}} no lugar
#   de `banco`, e nunca passa por arquivo.

ORIGEM_ARQUIVO = "arquivo"
ORIGEM_SAP = "sap"
FONTE_TIPO_SAP = "sap"

FONTE_SCHEMA = {
    "key": "fonte",
    "type": dict,
    "children": [
        {"key": "tipo", "type": str, "children": None, "required": True},
        {"key": "repo_id", "type": str, "children": None, "required": True},
        {"key": "dado_producao_id", "type": int, "children": None, "required": True},
        {"key": "srid", "type": int, "children": None, "required": True},
        {
            "key": "modelo",
            "type": dict,
            "children": [
                {"key": "nome", "type": str, "children": None, "required": True},
                {"key": "versao", "type": str, "children": None, "required": True},
            ],
            "required": True,
        },
    ],
    "required": True,
}

FONTE_EM_ARQUIVO_RECUSADA = (
    "O arquivo traz o bloco fonte (base versionada do SAP 3.0), que só vale no modo logado: "
    "JSON com fonte não se usa em arquivo. Para exportar pelo SAP 3.0, entre na aba "
    "\"Produtos do SAP 3.0\" e marque a folha (o JSON vem do SAP, sem arquivo); "
    "para o modo banco, use o JSON de edição com o bloco banco {servidor, porta, nome}."
)
BANCO_NO_SAP_RECUSADO = (
    "O JSON de edição que o SAP 3.0 devolveu traz o bloco banco, que só vale em arquivo "
    "(modo banco): no modo logado a carta se lê da base versionada, pelo bloco fonte."
)


def schema_for(product_type: str, origem: str = ORIGEM_ARQUIVO) -> list:
    """O schema do produto para a origem do JSON: em ARQUIVO o `data_structure` (com
    `banco`); do SAP, o mesmo com `fonte` no lugar de `banco`."""
    schema = data_structure[product_type]
    if origem != ORIGEM_SAP:
        return schema
    return [FONTE_SCHEMA if item.get("key") == "banco" else item for item in schema]


def validate_arquivo(input_dict: dict) -> str:
    """'' quando o JSON de ARQUIVO não traz `fonte`; senão, a mensagem que manda
    usar a aba "Produtos do SAP 3.0"."""
    if "fonte" in input_dict:
        return FONTE_EM_ARQUIVO_RECUSADA
    return ""


def validate_fonte(input_dict: dict) -> str:
    """'' quando o JSON que veio do SAP não traz `banco` e, se traz `fonte`, ela é
    do SAP; senão, a mensagem. A falta de `fonte` fica com validate_dict (a Carta
    Ortoimagem SARP não tem camadas vetoriais e não leva fonte)."""
    if "banco" in input_dict:
        return BANCO_NO_SAP_RECUSADO
    fonte = input_dict.get("fonte")
    if fonte is None:
        return ""
    if not isinstance(fonte, dict):
        return "O bloco fonte do JSON tem de ser um objeto {tipo, repo_id, dado_producao_id, srid, modelo}."
    if fonte.get("tipo") != FONTE_TIPO_SAP:
        return f"Fonte de tipo {fonte.get('tipo')!r} não suportada: a carta só se lê do SAP (tipo 'sap')."
    return ""


# As licenças que a carta sabe imprimir: cada uma tem o seu quadro de direitos de
# reprodução em factories/compositionSingleton.py (licenseDict), o "CC-BY-SA 4.0" no
# reproductionRights.qpt e o "CC-BY-NC-SA 4.0" no reproductionRights_CC-BY-NC-SA_4_0.qpt
# (o texto e o selo NãoComercial). Qualquer outro valor cai no quadro padrão em
# silêncio e sai com a licença errada na folha. O controle_acervo (SAP 3.0) aceita os
# mesmos dois valores (metadado_schema.js e metadado_ctrl.js, LICENCAS_VALIDAS).
LICENCAS_ACEITAS = ("CC-BY-SA 4.0", "CC-BY-NC-SA 4.0")


def validate_licenca(input_dict: dict) -> str:
    """'' quando `licenca_produto` está ausente (ou nula) ou é uma de
    LICENCAS_ACEITAS, comparada exatamente; senão, a mensagem com o valor recebido
    e os aceitos. Vale nos dois modos: o JSON de arquivo e o que vem do SAP 3.0."""
    licenca = input_dict.get("licenca_produto")
    if licenca is None or licenca in LICENCAS_ACEITAS:
        return ""
    aceitas = " ou ".join(f'"{valor}"' for valor in LICENCAS_ACEITAS)
    return (
        f"Licença inválida no JSON de edição: licenca_produto veio {licenca!r}, "
        f"e os únicos valores aceitos são {aceitas}. Corrija a licença e tente novamente."
    )


def validate_dict(input_dict: dict, product_type: str, origem: str = ORIGEM_ARQUIVO) -> bool:
    if origem == ORIGEM_SAP:
        if validate_fonte(input_dict):
            return False
    elif validate_arquivo(input_dict):
        return False
    # A licença é opcional, mas quando vem tem de ser uma das que a carta imprime.
    if validate_licenca(input_dict):
        return False
    # Validação das chaves obrigatórias gerais
    if not validate_keys(
        input_dict=input_dict,
        required=True,
        reference_schema=schema_for(product_type, origem),
    ):
        return False

    # Regras condicionais específicas da Carta Ortoimagem SARP
    if product_type == SARP_PRODUCT_TYPE:
        if find_missing_sarp_configuration_keys(input_dict):
            return False

    return True


def find_missing_required_keys_on_dict(
    input_dict: dict, product_type: str, origem: str = ORIGEM_ARQUIVO
):
    missing = find_missing_required_keys(
        input_dict=input_dict,
        reference_schema=schema_for(product_type, origem),
    )

    if product_type == SARP_PRODUCT_TYPE:
        missing.update(
            find_missing_sarp_configuration_keys(input_dict)
        )

    return missing


def find_missing_required_keys(
    input_dict: dict, reference_schema=None, parent_key=None
):
    reference_schema = data_structure if reference_schema is None else reference_schema
    missing_key_set = set()
    for item in filter(lambda x: x.get("required", None) is True, reference_schema):
        key = item["key"]
        if key not in input_dict:
            missing_key = key if parent_key is None else f"{parent_key}/{key}"
            missing_key_set.add(missing_key)
        if item["type"] == dict:
            missing_children_set = find_missing_required_keys(
                input_dict=input_dict[key] if key in input_dict else {},
                reference_schema=item["children"],
                parent_key=key,
            )
            missing_key_set.update(missing_children_set)
        elif item["type"] == list and item["children"] is not None:
            for i in input_dict[key]:
                missing_children_set = find_missing_required_keys(
                    input_dict=i, reference_schema=item["children"], parent_key=key
                )
                missing_key_set.update(missing_children_set)
    if "center" in input_dict and "inom" in missing_key_set:
        missing_key_set.remove("inom")
    return missing_key_set


def validate_keys(input_dict: dict, required=True, reference_schema=None) -> bool:
    reference_schema = data_structure if reference_schema is None else reference_schema
    for item in filter(
        lambda x: isinstance(x, dict) and x.get("required", None) is required,
        reference_schema,
    ):
        key = item["key"]
        if key == "inom" and "center" in input_dict:
            continue
        if key not in input_dict:
            return False
        if item["type"] not in (dict, list):
            continue
        dict_item = next(filter(lambda x: x[0] == key, input_dict.items()), None)
        if dict_item is None:
            return False
        if item["type"] == dict:
            children_validation = validate_keys(
                input_dict=input_dict[key],
                required=required,
                reference_schema=item["children"],
            )
            if not children_validation:
                return False
        elif item["type"] == list:
            if not all(validate_keys(v) for v in input_dict[key]):
                return False
    return True


def file_exists(path: str, timeout=5) -> bool:
    start = time.time()
    f_exists = os.path.exists(path)
    while not f_exists:
        time.sleep(1)
        f_exists = os.path.exists(path)
        if f_exists:
            return True
        elapsed = time.time() - start
        if elapsed >= timeout:
            break
    return f_exists


# Produtos do SCN que, por doutrina, são sempre de território nacional.
# Só as versões Militares podem englobar território internacional.
PRODUCTS_NATIONAL_ONLY = ("Carta Topográfica", "Carta Ortoimagem")


def validate_international_territory(input_dict: dict) -> str:
    """Aplica a regra de doutrina do território internacional.

    Produto normal (Carta Topográfica e Carta Ortoimagem) é sempre nacional, ou seja,
    territorio_internacional deve ser ausente ou false. Apenas as versões Militares
    (Carta Topográfica Militar e Carta Ortoimagem Militar) podem ser internacionais.
    Retorna uma string de erro (vazia quando válido).
    """
    product_type = input_dict.get("tipo_produto")
    if product_type in PRODUCTS_NATIONAL_ONLY and bool(
        input_dict.get("territorio_internacional", False)
    ):
        return (
            f'O produto "{product_type}" não pode ter territorio_internacional = true. '
            "Apenas a Carta Topográfica Militar e a Carta Ortoimagem Militar podem englobar "
            "território internacional. Corrija o json (use a versão Militar ou defina "
            "territorio_internacional = false) e tente novamente."
        )
    return ""


def validate_file_paths(input_dict: dict) -> str:
    if "mde_diagrama_elevacao" not in input_dict:
        return ""
    if not file_exists(input_dict["mde_diagrama_elevacao"]["caminho_mde"]):
        return f'O arquivo {input_dict["mde_diagrama_elevacao"]["caminho_mde"]} não foi encontrado. \nCorrija o json ou coloque o arquivo em um caminho acessível (verifique a localização do arquivo ou sua conexão de rede) e tente novamente.'
    if " " in input_dict["mde_diagrama_elevacao"]["caminho_mde"]:
        return f'Há espaços no caminho do arquivo {input_dict["mde_diagrama_elevacao"]["caminho_mde"]}. \nInforme outro caminho sem espaços e tente novamente.'
    return ""


def validate_rasters_against_extents(frameLyr: QgsVectorLayer, input_dict: dict) -> str:
    mbUtils = MapBuilderUtils()
    elevationDiagramImage = (
        mbUtils.getRasterLayerByType(input_dict["mde_diagrama_elevacao"]["caminho_mde"])
        if "mde_diagrama_elevacao" in input_dict
        else None
    )
    frameExtent = frameLyr.extent()
    if elevationDiagramImage is not None and not elevationDiagramImage.isValid():
        return f'A imagem do diagrama de elevação não existe ou não está acessível no caminho {input_dict["mde_diagrama_elevacao"]["caminho_mde"]}.\n'
    if elevationDiagramImage is not None:
        # O MDE pode vir em UTM (31982) e a moldura em coordenada geográfica:
        # a extensão se compara no CRS da moldura, como já se faz com as imagens.
        mdeEpsg = input_dict["mde_diagrama_elevacao"].get("epsg", None)
        if not elevationDiagramImage.crs().isValid() and mdeEpsg is not None:
            elevationDiagramImage.setCrs(QgsCoordinateReferenceSystem(f"EPSG:{mdeEpsg}"))
        mdeExtent = elevationDiagramImage.extent()
        if elevationDiagramImage.crs() != frameLyr.crs():
            mdeExtent = reproject_extent(
                mdeExtent, elevationDiagramImage.crs(), frameLyr.crs()
            )
        if not frameExtent.intersects(mdeExtent):
            return f"A imagem do diagrama de elevação não intersecta a região de moldura informada. Verifique a moldura e o arquivo do diagrama.\n"
    for image_item in input_dict.get("imagens", []):
        file_path = image_item.get("caminho_imagem", None)
        if file_path is None:
            continue
        rasterLyr: QgsRasterLayer = mbUtils.getRasterLayerByType(file_path)
        epsg = image_item.get("epsg", None)
        if not rasterLyr.crs().isValid() and epsg is not None:
            epsgId = QgsCoordinateReferenceSystem(f"EPSG:{epsg}")
            rasterLyr.setCrs(epsgId)
        if not rasterLyr.isValid():
            return f"A imagem {file_path} não existe ou não está acessível\n"
        rasterExtent = rasterLyr.extent()
        if rasterLyr.crs() != frameLyr.crs():
            rasterExtent = reproject_extent(
                rasterExtent, rasterLyr.crs(), frameLyr.crs()
            )
        if not frameExtent.intersects(rasterExtent):
            return f"A imagem {file_path} não intersecta a região da moldura informada. Verifique a moldura e a imagem.\n"
    return ""


def reproject_extent(extent, source_crs, target_crs):
    # Create a coordinate transform
    transform = QgsCoordinateTransform(
        QgsCoordinateReferenceSystem(source_crs),
        QgsCoordinateReferenceSystem(target_crs),
        QgsProject.instance(),
    )

    # Create a QgsRectangle from the extent
    rect = QgsRectangle(
        extent.xMinimum(), extent.yMinimum(), extent.xMaximum(), extent.yMaximum()
    )

    # Transform the rectangle
    transformed_extent = transform.transformBoundingBox(rect)

    return transformed_extent
