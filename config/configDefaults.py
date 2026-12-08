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
from qgis.PyQt.QtGui import QFont, QColor
from dataclasses import dataclass, field
from pathlib import Path

# Os temas do quadro ATUALIDADE E CONFIABILIDADE da carta militar, um por
# produto. A lista é FIXA e sempre impressa por inteiro, para que duas folhas se
# comparem: tema que o JSON não traz sai com o marcador SEM_DADO, o que declara
# "não apurado" em vez de sumir da folha. A folha imprime em duas colunas, a
# primeira metade à esquerda e a segunda à direita, então a lista tem número par
# de temas.
TEMAS_CARTA_TOPO_MILITAR = (
    "Hidrografia",
    "Relevo",
    "Vegetação",
    "Sistema Rodoviário",
    "Sistema Ferroviário",
    "Sistema Aeroportuário",
    "Sistema Hidroviário",
    "Sistema Dutoviário",
    "Energia e Comunicações",
    "Estrutura Econômica",
    "Cultura e Lazer",
    "Edificações Públicas",
    "Edificações Privadas",
    "Elemento Fisiográfico",
    "Localidades",
    "Limites",
)

# A Carta Ortoimagem Militar tem 10 temas, não os 16 da topográfica. Desde
# 2026-12-07 a carta ortoimagem é editada num banco EDGV Topo 2.0, o mesmo
# modelo da topográfica, e o corte do produto (o mapa
# conversao_pg-edgv-topo20_pg-edgv-topo20-carta-orto.json do repositório de
# modelagens, aplicado pelo SAP 3.0) não traz as classes destes temas:
# Vegetação (cobter_vegetacao), Edificações Públicas e Privadas
# (constr_edificacao), Cultura e Lazer (constr_area_uso_especifico) e Sistema
# Dutoviário (infra_trecho_duto). Caem também, por decisão do chefe da DGEO em
# 2026-08-04, Obstáculo Vertical e Estrutura Econômica. Elemento Fisiográfico, na
# ortoimagem, sai só do elemnat_toponimo_fisiografico_natural: o nome se manteve
# igual ao da topográfica para que as duas cartas se comparem.
TEMAS_CARTA_ORTO_MILITAR = (
    "Hidrografia",
    "Relevo",
    "Sistema Rodoviário",
    "Sistema Ferroviário",
    "Sistema Aeroportuário",
    "Sistema Hidroviário",
    "Energia e Comunicações",
    "Elemento Fisiográfico",
    "Localidades",
    "Limites",
)

SEM_DADO = "-"

@dataclass
class ConfigDefaults:
    header: Path = (
        Path(__file__).parent.parent
        / "modules"
        / "mapBuilder"
        / "resources"
        / "products"
        / "common"
        / "header.qpt"
    )
    project: Path = (
        Path(__file__).parent.parent
        / "modules"
        / "mapBuilder"
        / "resources"
        / "products"
        / "common"
        / "creditsDSG.qpt"
    )
    bdgexAcessInfo: Path = (
        Path(__file__).parent.parent
        / "modules"
        / "mapBuilder"
        / "resources"
        / "products"
        / "common"
        / "bdgexAcessInfo.qpt"
    )
    reproductionRights: Path = (
        Path(__file__).parent.parent
        / "modules"
        / "mapBuilder"
        / "resources"
        / "products"
        / "common"
        / "reproductionRights.qpt"
    )
    orthoMandatoryClasses: set = field(
        default_factory=lambda: set(
            [
                "edicao_grid_numerico_p",
                "edicao_grid_edicao_l",
                "llp_localidade_p",
                "infra_via_deslocamento_l",
                "edicao_identificador_trecho_rod_p",
                "infra_ferrovia_l",
                "cobter_massa_dagua_a",
                "elemnat_trecho_drenagem_l",
                "llp_area_sem_dados_a",
                "edicao_texto_generico_p",
                "edicao_texto_generico_l",
                "elemnat_ponto_cotado_p",
            ]
        )
    )
    orthoOptionalClasses: set = field(
        default_factory=lambda: set(
            [
                "infra_elemento_energia_l",
                "infra_elemento_energia_p",
                "infra_elemento_energia_a",
                "constr_extracao_mineral_a",
                "constr_extracao_mineral_p",
                "llp_unidade_federacao_a",
                "elemnat_curva_nivel_l",
                "infra_pista_pouso_p",
                "infra_pista_pouso_l",
                "infra_pista_pouso_a",
                "infra_elemento_infraestrutura_p",
                "infra_elemento_infraestrutura_l",
                "infra_elemento_infraestrutura_a",
                "elemnat_elemento_hidrografico_p",
                "elemnat_elemento_hidrografico_l",
                "elemnat_elemento_hidrografico_a",
                "elemnat_toponimo_fisiografico_natural_p",
                "elemnat_toponimo_fisiografico_natural_l",
                "elemnat_ilha_p",
                "elemnat_ilha_a",
                # Topo 2.0: terra indígena (2), território quilombola (3),
                # assentamento rural (4), unidade de conservação (5, 24 a 35)
                # e área militar (36) numa classe só, separados por tipo.
                "llp_limite_especial_a",
            ]
        )
    )
    # Nomes de classe da EDGV Orto 3.0 que o SAP 3.0 ainda manda em
    # classes_complementares (o catálogo "Padrão DSG" de
    # metadado.classes_complementares_orto), traduzidos para a classe da Topo
    # 2.0. Nome local e aglomerado rural são tipos de llp_localidade_p, que já é
    # obrigatória; as três áreas especiais são tipos de llp_limite_especial_a.
    # O terreno sujeito a inundação saiu do produto e não tem tradução.
    orthoLegacyClassAliases: dict = field(
        default_factory=lambda: {
            "llp_nome_local_p": "llp_localidade_p",
            "llp_aglomerado_rural_p": "llp_localidade_p",
            "llp_area_pub_militar_a": "llp_limite_especial_a",
            "llp_terra_indigena_a": "llp_limite_especial_a",
            "llp_unidade_conservacao_a": "llp_limite_especial_a",
        }
    )

    def orthoClassesToDisplay(self, complementaryClasses) -> set:
        """Classes da carta ortoimagem: as obrigatórias e as opcionais pedidas
        em classes_complementares, com os nomes da Orto 3.0 traduzidos."""
        pedidas = {
            self.orthoLegacyClassAliases.get(c, c) for c in (complementaryClasses or [])
        }
        return self.orthoMandatoryClasses.union(
            self.orthoOptionalClasses.intersection(pedidas)
        )
    scaleBasedStyleTopo: set = field(
        default_factory=lambda: set(
            [
                "llp_localidade_p",
                "cobter_area_edificada_a",
                "constr_area_uso_especifico_a",
                "constr_edificacao_a",
                "constr_edificacao_p",
                "constr_ocupacao_solo_a",
                "infra_via_deslocamento_l",
                "elemnat_curva_nivel_l",
                "elemnat_ponto_cotado_p",
            ]
        )
    )
    scaleBasedStyleOrtho: set = field(default_factory=lambda: set(["llp_localidade_p"]))

    topoMap: dict = field(
        default_factory=lambda: {
            "name": "Carta Topográfica",
            "grid": {
                "crossX": 4,
                "crossY": 4,
                "fontSize": 1.9,
                "font": QFont("Noto Sans"),
                "fontLL": QFont("Noto Sans"),
                "llcolor": QColor("black"),
                "linwidth_geo": 0.07,
                "linwidth_utm": 0.0,
                "linwidth_buffer_geo": 0,
                "linwidth_buffer_utm": 0,
                "geo_grid_color": QColor(36, 31, 33),
                "utm_grid_color": QColor(0, 0, 0, 0),
                "geo_grid_buffer_color": QColor(36, 31, 33),
                "utm_grid_buffer_color": QColor(36, 31, 33),
                "masks_check": True,
            },
            "qpt": {
                25: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 175, "width": 110, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                50: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 175, "width": 110, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                100: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                250: {
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "project": {
                        "x_0": 721,
                        "y_0": 478.56,
                        "width": 110,
                        "height": 70,
                    },
                    "reproductionRights": {
                        "x_0": 721,
                        "y_0": 550,
                        "width": 110,
                        "height": 20,
                    },
                },
                # 1:10.000: folha 690 x 524 mm, sem bloco de créditos (project); os
                # direitos de reprodução descem com a base da folha (555 + (524 - 594)).
                10: {
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 175, "width": 110, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 485,
                        "width": 110,
                        "height": 20,
                    },
                },
                # 1:2.000: folha 841 x 618 mm (24 mm mais alta que a A1); créditos e
                # direitos de reprodução descem com a base da folha.
                2: {
                    "project": {
                        "x_0": 7,
                        "y_0": 511,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 175, "width": 110, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 579,
                        "width": 110,
                        "height": 20,
                    },
                },
            },
        }
    )

    orthoMap: dict = field(
        default_factory=lambda: {
            "name": "Carta Ortoimagem",
            "qpt": {
                25: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 727,
                        "y_0": 450,
                        "width": 105,
                        "height": 100,
                    },
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                50: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 727,
                        "y_0": 450,
                        "width": 105,
                        "height": 100,
                    },
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                100: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 727,
                        "y_0": 450,
                        "width": 105,
                        "height": 100,
                    },
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                250: {
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 852,
                        "y_0": 380,
                        "width": 105,
                        "height": 100,
                    },
                    "project": {
                        "x_0": 721,
                        "y_0": 478.56,
                        "width": 110,
                        "height": 70,
                    },
                    "reproductionRights": {
                        "x_0": 721,
                        "y_0": 552,
                        "width": 110,
                        "height": 20,
                    },
                },
            },
            "grid": {
                "crossX": 4,
                "crossY": 4,
                "fontSize": 1.9,
                "font": QFont("Noto Sans"),
                "fontLL": QFont("Noto Sans"),
                "llcolor": QColor("black"),
                "linwidth_geo": 0.3,
                "linwidth_utm": 0.0,
                "linwidth_buffer_geo": 0.1,
                "linwidth_buffer_utm": 0.0,
                "geo_grid_color": QColor(0, 0, 0, 0),
                "utm_grid_color": QColor(0, 0, 0, 0),
                "geo_grid_buffer_color": QColor(0, 0, 0, 0),
                "utm_grid_buffer_color": QColor(0, 0, 0, 0),
                "masks_check": True,
            },
            "html": {
                "info_tecnica": "",
            },
        }
    )

    omMap: dict = field(
        default_factory=lambda: {
            "name": "Carta Especial",
            "qpt": {
                1: {
                    #'headerPath': Path(__file__).parent.parent / 'modules' / 'mapBuilder' / 'resources' / 'products' / 'omMap' / 'qpts' / 'header.qpt',
                    #'projectPath': Path(__file__).parent.parent / 'modules' / 'mapBuilder' / 'resources' / 'products' / 'omMap' / 'qpts' / 'project.qpt',
                    # 'reproductionRightsPath': Path(__file__).parent.parent / 'modules' / 'mapBuilder' / 'resources' / 'products' / 'omMap' / 'qpts' / 'reproductionRights.qpt',
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 165,
                        "height": 40,
                    },
                    "classified": {"x_0": 7, "y_0": 440, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 10,
                        "y_0": 640,
                        "width": 105,
                        "height": 100,
                    },
                    "project": {
                        "x_0": 7,
                        "y_0": 790,
                        "width": 110,
                        "height": 70,
                    },
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 880,
                        "width": 110,
                        "height": 20,
                    },
                },
                2: {
                    #'headerPath': Path(__file__).parent.parent / 'modules' / 'mapBuilder' / 'resources' / 'products' / 'omMap' / 'qpts' / 'header.qpt',
                    #'projectPath': Path(__file__).parent.parent / 'modules' / 'mapBuilder' / 'resources' / 'products' / 'omMap' / 'qpts' / 'project.qpt',
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "project": {
                        "x_0": 7,
                        "y_0": 450,
                        "width": 110,
                        "height": 70,
                    },
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 580,
                        "width": 110,
                        "height": 20,
                    },
                    "bdgexAcessInfo": {
                        "x_0": 723,
                        "y_0": 175,
                        "width": 105,
                        "height": 100,
                    },
                },
                "html": {
                    "info_tecnica": "",
                },
            },
        }
    )

    militaryOrthoMap: dict = field(
        default_factory=lambda: {
            "name": "Carta Ortoimagem Militar",
            "projectPath": Path(__file__).parent.parent
            / "modules"
            / "mapBuilder"
            / "resources"
            / "products"
            / "common"
            / "creditsDSG.qpt",
            "qpt": {
                25: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 727,
                        "y_0": 450,
                        "width": 105,
                        "height": 100,
                    },
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                50: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 727,
                        "y_0": 450,
                        "width": 105,
                        "height": 100,
                    },
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                100: {
                    "project": {
                        "x_0": 7,
                        "y_0": 487,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 727,
                        "y_0": 450,
                        "width": 105,
                        "height": 100,
                    },
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                250: {
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "bdgexAcessInfo": {
                        "x_0": 852,
                        "y_0": 380,
                        "width": 105,
                        "height": 100,
                    },
                    "project": {
                        "x_0": 721,
                        "y_0": 482,
                        "width": 110,
                        "height": 70,
                    },
                    "reproductionRights": {
                        "x_0": 721,
                        "y_0": 561,
                        "width": 110,
                        "height": 20,
                    },
                },
            },
            "grid": {
                "crossX": 4,
                "crossY": 4,
                "fontSize": 1.9,
                "font": QFont("Noto Sans"),
                "fontLL": QFont("Noto Sans"),
                "llcolor": QColor("black"),
                "linwidth_geo": 0.3,
                "linwidth_utm": 0.2,
                "linwidth_buffer_geo": 0.1,
                "linwidth_buffer_utm": 0.1,
                "geo_grid_color": QColor(227, 227, 227),
                "utm_grid_color": QColor(227, 227, 227),
                "geo_grid_buffer_color": QColor(36, 31, 33),
                "utm_grid_buffer_color": QColor(36, 31, 33),
                "masks_check": True,
            },
            "html": {
                "info_tecnica": "",
            },
        }
    )

    militaryTopoMap: dict = field(
        default_factory=lambda: {
            "name": "Carta Topográfica Militar",
            # A carta militar é o estado expedito da carta topográfica: a área de
            # projetos dá lugar ao aviso de maturidade e de completude. A chave
            # "projeto" do JSON continua tendo precedência sobre este default.
            "projectPath": Path(__file__).parent.parent
            / "modules"
            / "mapBuilder"
            / "resources"
            / "products"
            / "common"
            / "usoMilitarExpedito.qpt",
            "grid": {
                "crossX": 4,
                "crossY": 4,
                "fontSize": 1.9,
                "font": QFont("Noto Sans"),
                "fontLL": QFont("Noto Sans"),
                "llcolor": QColor("black"),
                "linwidth_geo": 0.07,
                "linwidth_utm": 0.05,
                "linwidth_buffer_geo": 0,
                "linwidth_buffer_utm": 0,
                "geo_grid_color": QColor(36, 31, 33),
                "utm_grid_color": QColor(36, 31, 33),
                "geo_grid_buffer_color": QColor(36, 31, 33),
                "utm_grid_buffer_color": QColor(36, 31, 33),
                "masks_check": True,
            },
            "qpt": {
                25: {
                    "project": {
                        "x_0": 7,
                        "y_0": 508,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 175, "width": 110, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                50: {
                    "project": {
                        "x_0": 7,
                        "y_0": 508,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 175, "width": 110, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                100: {
                    "project": {
                        "x_0": 7,
                        "y_0": 508,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 555,
                        "width": 110,
                        "height": 20,
                    },
                },
                250: {
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 180, "width": 120, "height": 20},
                    "project": {
                        "x_0": 721,
                        "y_0": 482,
                        "width": 110,
                        "height": 70,
                    },
                    "reproductionRights": {
                        "x_0": 721,
                        "y_0": 556,
                        "width": 110,
                        "height": 20,
                    },
                },
                # 1:10.000 e 1:2.000: iguais à civil, só com o card "SOMENTE PARA USO
                # MILITAR" do próprio QPT; o aviso de uso militar provisório
                # (usoMilitarExpedito) não entra nessas escalas.
                10: {
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 175, "width": 110, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 485,
                        "width": 110,
                        "height": 20,
                    },
                },
                2: {
                    "projectPath": Path(__file__).parent.parent
                    / "modules"
                    / "mapBuilder"
                    / "resources"
                    / "products"
                    / "common"
                    / "creditsDSG.qpt",
                    "project": {
                        "x_0": 7,
                        "y_0": 511,
                        "width": 110,
                        "height": 70,
                    },
                    "header": {
                        "x_0": 7,
                        "y_0": 7,
                        "width": 110,
                        "height": 22,
                    },
                    "classified": {"x_0": 7, "y_0": 175, "width": 110, "height": 20},
                    "reproductionRights": {
                        "x_0": 7,
                        "y_0": 579,
                        "width": 110,
                        "height": 20,
                    },
                },
            },
        }
    )
