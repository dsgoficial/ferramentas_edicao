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
from qgis.core import (
    QgsProcessing,
    QgsProcessingParameterMultipleLayers,
    QgsProcessingAlgorithm,
    QgsProcessingParameterEnum,
    NULL,
    QgsProcessingMultiStepFeedback,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import QCoreApplication
from .processingUtils import ProcessingUtils

from ...Help.algorithmHelpCreator import HTMLHelpCreator as help
from ..sap.camadas import tabelaDaCamada


class ChangeAttributeOrtho(QgsProcessingAlgorithm):

    INPUT_LAYER_LIST = "INPUT_LAYER"
    SCALE = "SCALE"

    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterMultipleLayers(
                self.INPUT_LAYER_LIST,
                self.tr("Selecione as camadas a serem alteradas."),
                QgsProcessing.TypeVectorAnyGeometry,
            )
        )
        self.addParameter(
            QgsProcessingParameterEnum(
                self.SCALE,
                self.tr("Selecione a escala de edição"),
                options=[
                    self.tr("1:2.000"),
                    self.tr("1:5.000"),
                    self.tr("1:10.000"),
                    self.tr("1:25.000"),
                    self.tr("1:50.000"),
                    self.tr("1:100.000"),
                    self.tr("1:250.000"),
                ],
                defaultValue=3,
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        layer_list = self.parameterAsLayerList(
            parameters, self.INPUT_LAYER_LIST, context
        )
        gridScaleParam = self.parameterAsInt(parameters, self.SCALE, context)
        self.gridScaleDict = {
            0: 2000,
            1: 5000,
            2: 10000,
            3: 25000,
            4: 50000,
            5: 100000,
            6: 250000,
        }
        self.scale = self.gridScaleDict[gridScaleParam]

        if not layer_list:
            return {}
        stepSize = 100 / len(layer_list)

        for current, layer in enumerate(layer_list):
            if feedback.isCanceled():
                return {}
            processed = self.process_layer(layer, feedback)
            if processed is None:
                feedback.pushInfo(
                    self.tr("Camada sem regra de edição, ignorada: {0}").format(
                        layer.name()
                    )
                )
            else:
                feedback.pushInfo(
                    self.tr("{0}: {1} feições configuradas").format(
                        layer.name(), processed
                    )
                )
            feedback.setProgress(current * stepSize)

        return {}

    @staticmethod
    def _hasManualText(feature):
        """texto_edicao preenchido manualmente e preservado."""
        if "texto_edicao" not in feature.fields().names():
            return False
        value = feature["texto_edicao"]
        if value == NULL:
            return False
        if not isinstance(value, str):
            return True
        return value.strip() != ""

    @staticmethod
    def _isBlank(value):
        """NULL ou string vazia/espacos."""
        return value == NULL or str(value).strip() == ""

    def process_layer(self, layer: QgsVectorLayer, feedback=None):
        """Retorna o numero de feições configuradas, ou None se a camada nao
        tem regra de edição."""
        # fallback para o nome da camada: fontes nao-PostGIS (gpkg, memory)
        # nao expõem table() no uri
        table_name = tabelaDaCamada(layer)

        if table_name in ["constr_extracao_mineral_p", "constr_extracao_mineral_a"]:
            processing_function = self.defaultExtMineral
        elif table_name in [
            "elemnat_elemento_hidrografico_p",
            "elemnat_elemento_hidrografico_l",
        ]:
            processing_function = self.defaultElemnatElemHidPL
        elif table_name in ["elemnat_elemento_hidrografico_a"]:
            processing_function = self.defaultElemnatElemHidA
        elif table_name in ["elemnat_ilha_p"]:
            processing_function = self.defaultIlhaP
        elif table_name in ["elemnat_ilha_a"]:
            processing_function = self.defaultIlhaA
        elif table_name in ["elemnat_ponto_cotado_p"]:
            processing_function = self.defaultPtoCotado
        elif table_name in ["elemnat_toponimo_fisiografico_natural_p"]:
            processing_function = self.defaultElemnatTopoFisioP
        elif table_name in ["elemnat_toponimo_fisiografico_natural_l"]:
            processing_function = self.defaultElemnatTopoFisioL
        elif table_name in ["elemnat_toponimo_fisiografico_natural_a"]:
            processing_function = self.defaultElemnatTopoFisioA
        elif table_name in ["infra_elemento_energia_p", "infra_elemento_energia_a"]:
            processing_function = self.defaultInfraElemEnergPA
        elif table_name in ["infra_elemento_energia_l"]:
            processing_function = self.defaultInfraElemEnergL
        elif table_name in [
            "infra_elemento_infraestrutura_p",
            "infra_elemento_infraestrutura_l",
            "infra_elemento_infraestrutura_a",
        ]:
            processing_function = self.defaultInfraElemInfra
        elif table_name in ["llp_limite_legal_l"]:
            processing_function = self.defaultEdicao
        elif table_name in ["elemnat_curva_nivel_l"]:
            processing_function = self.defaultCurvaNivel
        elif table_name in ["infra_ferrovia_l"]:
            processing_function = self.defaultFerrovia
        elif table_name in ["infra_via_deslocamento_l"]:
            processing_function = self.defaultViaDesloc
        elif table_name in ["cobter_massa_dagua_a"]:
            processing_function = self.defaultMassaDagua
        elif table_name in [
            "infra_pista_pouso_p",
            "infra_pista_pouso_l",
            "infra_pista_pouso_a",
        ]:
            processing_function = self.defaultPistaPouso
        elif table_name in ["llp_limite_especial_a"]:
            # Topo 2.0: terra indígena, quilombola, assentamento, unidade de
            # conservação e área militar são tipos da mesma classe.
            processing_function = self.defaultllp
        elif table_name in ["llp_area_sem_dados_a"]:
            processing_function = self.defaultAreaSemDados
        elif table_name in ["elemnat_trecho_drenagem_l"]:
            processing_function = self.defaultTrechoDrenagem
        elif table_name in ["llp_localidade_p"]:
            # Topo 2.0: aglomerado rural (5 a 7) e nome local (8) são tipos de
            # llp_localidade_p, como a aldeia indígena (9) e a comunidade
            # quilombola (10).
            processing_function = self.defaultllpLocalidade
        else:
            return None

        layer.startEditing()
        layer.beginEditCommand("Atualizando atributos")
        lyrCrs = layer.dataProvider().crs()
        nFeats = 0
        for feature in layer.getFeatures():
            if feedback is not None and feedback.isCanceled():
                break
            layer.updateFeature(processing_function(feature, lyrCrs))
            nFeats += 1
        layer.endEditCommand()
        return nFeats

    # Tamanho por tipo de toponimo fisiografico (anexo H; minimo 7 na orto)
    FISIO_SIZES = {1: 12, 3: 8, 17: 8, 2: 7, 4: 7, 5: 7, 6: 7, 7: 7, 12: 7}

    # Texto por tipo de elemento de energia (a versao antiga rotulava TUDO
    # que nao era torre como "Subestação" — aerogerador e usinas saiam errados)
    ENERGY_TEXT = {
        1801: "Subestação",
        1802: "Subestação",
        1701: "Aerogerador",
        1702: "Aerogeradores",
        501: "Casa de Força",
        405: "Usina Eólica",
        406: "Usina Solar",
        407: "Usina Maré-motriz",
        408: "Usina Hidrelétrica",
        409: "Usina Termelétrica",
        410: "Usina Nuclear",
        411: "Usina de Biomassa",
        498: "Usina",
    }

    def defaultExtMineral(self, feature, lyrCrs):
        feature["justificativa_txt"] = 1
        feature["visivel"] = 1
        if self._hasManualText(feature):
            return feature
        if feature["tipo"] == 1:
            feature["texto_edicao"] = "Poço"
        elif feature["tipo"] == 4:
            feature["texto_edicao"] = "Pedreira"
        elif feature["tipo"] == 5:
            feature["texto_edicao"] = "Garimpo"
        elif feature["tipo"] == 6:
            feature["texto_edicao"] = "Salina"
        elif feature["tipo"] == 8:
            feature["texto_edicao"] = "Petróleo"
        return feature

    def defaultElemnatElemHidPL(self, feature, lyrCrs):
        feature["justificativa_txt"] = 1
        if self._hasManualText(feature):
            return feature
        if self._isBlank(feature["nome"]):
            if feature["tipo"] == 1:
                feature["texto_edicao"] = "Poço"
            elif feature["tipo"] == 2:
                feature["texto_edicao"] = "Poço artesiano"
            elif feature["tipo"] in (3, 4):
                feature["texto_edicao"] = "Olho d'água"
            elif feature["tipo"] == 8:
                feature["texto_edicao"] = "Rocha"
            elif feature["tipo"] in (14, 15, 16, 17):
                feature["texto_edicao"] = "Areia"
            elif feature["tipo"] in (18, 19):
                feature["texto_edicao"] = "Recife"
            elif feature["tipo"] == 9:
                feature["texto_edicao"] = "Cachoeira"
            elif feature["tipo"] == 10:
                feature["texto_edicao"] = "Salto"
            elif feature["tipo"] == 11:
                feature["texto_edicao"] = "Catarata"
            elif feature["tipo"] == 12:
                feature["texto_edicao"] = "Corredeira"
        else:
            feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultElemnatElemHidA(self, feature, lyrCrs):
        feature["justificativa_txt"] = 1
        if self._hasManualText(feature):
            return feature
        if self._isBlank(feature["nome"]):
            feature["texto_edicao"] = "Corredeira"
        else:
            feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultIlhaP(self, feature, lyrCrs):
        feature["tamanho_txt"] = 7
        feature["justificativa_txt"] = 2
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultIlhaA(self, feature, lyrCrs):
        feature["justificativa_txt"] = 2
        size = ProcessingUtils.getWaterPolyLabelFontSize(feature, self.scale, lyrCrs)
        if size > 16:
            size = 16  # na MTM o tamanho maximo da fonte é 16
        feature["tamanho_txt"] = size if size > 6 else 7
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultPtoCotado(self, feature, lyrCrs):
        feature["visivel"] = 1
        feature["ancora_vertical"] = 1
        feature["ancora_horizontal"] = 1
        return feature

    def defaultElemnatTopoFisioP(self, feature, lyrCrs):
        feature["visivel"] = 1
        if feature["nome"] != NULL:
            size = self.FISIO_SIZES.get(feature["tipo"])
            if size is not None:
                feature["tamanho_txt"] = size
        feature["justificativa_txt"] = 1
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultElemnatTopoFisioL(self, feature, lyrCrs):
        feature["visivel"] = 1
        if feature["nome"] != NULL:
            size = self.FISIO_SIZES.get(feature["tipo"])
            if size is not None:
                feature["tamanho_txt"] = size
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultElemnatTopoFisioA(self, feature, lyrCrs):
        size = ProcessingUtils.getEditPolyLabelFontSize(feature, self.scale, lyrCrs)
        feature["tamanho_txt"] = size if size > 6 else 7
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultInfraElemEnergPA(self, feature, lyrCrs):
        feature["visivel"] = 1
        feature["justificativa_txt"] = 1
        if self._hasManualText(feature):
            return feature
        if feature["tipo"] == 1401:
            feature["texto_edicao"] = NULL
        elif feature["tipo"] in self.ENERGY_TEXT:
            feature["texto_edicao"] = self.ENERGY_TEXT[feature["tipo"]]
        return feature

    def defaultInfraElemEnergL(self, feature, lyrCrs):
        feature["visivel"] = 1
        return feature

    def defaultInfraElemInfra(self, feature, lyrCrs):
        feature["justificativa_txt"] = 1
        feature["visivel"] = 1
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = "Atracadouro"
        return feature

    def defaultEdicao(self, feature, lyrCrs):
        if "visivel" in feature.fields().names():
            feature["visivel"] = 1  # a Topo 2.0 não tem visivel nesta classe
        feature["exibir_rotulo_aproximado"] = 1
        return feature

    def defaultCurvaNivel(self, feature, lyrCrs):
        feature["visivel"] = 1
        if self._hasManualText(feature):
            return feature
        if feature["cota"] == 0:
            feature["texto_edicao"] = "ZERO"
        elif feature["cota"] < 0:
            feature["texto_edicao"] = "MENOS " + str(abs(feature["cota"]))
        else:
            feature["texto_edicao"] = feature["cota"]
        return feature

    def defaultFerrovia(self, feature, lyrCrs):
        feature["visivel"] = 1
        return feature

    def defaultViaDesloc(self, feature, lyrCrs):
        # O corte do produto (mapa conversao_pg-edgv-topo20_pg-edgv-topo20-carta-orto
        # das modelagens) traz a via federal e a estadual, e a municipal ou
        # particular só quando carrega limite, oculta (visivel = 2): ela é linha
        # de construção do limite e não se desenha na carta.
        feature["visivel"] = 1 if feature["jurisdicao"] in (1, 2) else 2
        return feature

    def defaultMassaDagua(self, feature, lyrCrs):
        feature["justificativa_txt"] = 2
        if "apresentar_simbologia" in feature.fields().names():
            feature["apresentar_simbologia"] = 2  # a Topo 2.0 não tem este campo
        size = ProcessingUtils.getWaterPolyLabelFontSize(feature, self.scale, lyrCrs)
        if feature["tipo"] == 3:
            # oceano: 8 a 18 pt (anexo H)
            size = min(max(size, 8), 18)
        elif size > 16:
            size = 16  # na MTM o tamanho maximo da fonte é 16
        feature["tamanho_txt"] = size if size > 6 else 7
        if self._hasManualText(feature):
            return feature
        if feature["tipo"] in [3, 4, 5, 6, 7, 9, 10, 11]:
            feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultPistaPouso(self, feature, lyrCrs):
        situacao_fisica_map = {
            0: "Desconhecida",
            1: "Abandonada",
            2: "Destruída",
            3: "Construída",
            4: "Em construção",
        }

        feature["justificativa_txt"] = 2
        if feature["tipo"] != 10:
            feature["visivel"] = 1
            if self._hasManualText(feature):
                return feature
            texto_edicao = []
            if feature["nome"] != NULL:
                texto_edicao.append(feature["nome"])
            if feature["situacao_fisica"] != 3:
                situacao = situacao_fisica_map.get(
                    feature["situacao_fisica"], "Desconhecida"
                )
                texto_edicao.append("(" + situacao.lower() + ")")

            if feature["revestimento"] == 1:
                texto_edicao.append("Rev nat")
            elif feature["revestimento"] == 2:
                texto_edicao.append("Rev prim")
            elif feature["revestimento"] in [0, 9999]:
                texto_edicao.append("Rev desc")

            if feature["altitude"] != NULL:
                texto_edicao.append(round(feature["altitude"]))

            feature["texto_edicao"] = "|".join(map(str, texto_edicao))
        else:
            feature["visivel"] = 2
        return feature

    def defaultllp(self, feature, lyrCrs):
        feature["visivel"] = 1
        feature["justificativa_txt"] = 2
        size = ProcessingUtils.getEditPolyLabelFontSize(feature, self.scale, lyrCrs)
        feature["tamanho_txt"] = size if size > 6 else 7
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultAreaSemDados(self, feature, lyrCrs):
        feature["justificativa_txt"] = 2
        size = ProcessingUtils.getEditPolyLabelFontSize(feature, self.scale, lyrCrs)
        feature["tamanho_txt"] = size if size > 6 else 7
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = "DADOS INCOMPLETOS"
        return feature

    def defaultTrechoDrenagem(self, feature, lyrCrs):
        # O corte do produto traz a drenagem com nome, e a sem nome só quando
        # carrega limite, oculta (visivel = 2): linha de construção do limite,
        # que não se desenha na carta nem entra na sobreposição de linhas.
        feature["visivel"] = 2 if self._isBlank(feature["nome"]) else 1

        if feature["situacao_em_poligono"] in [2, 3]:
            feature["posicao_rotulo"] = 1
        elif feature["situacao_em_poligono"] in [1]:
            feature["posicao_rotulo"] = 2
        if self._hasManualText(feature):
            return feature
        if feature["situacao_em_poligono"] not in (3, 4):
            feature["texto_edicao"] = feature["nome"]
        return feature

    def defaultllpLocalidade(self, feature, lyrCrs):
        feature["justificativa_txt"] = 2
        feature["visivel"] = 1
        if self._hasManualText(feature):
            return feature
        feature["texto_edicao"] = feature["nome"]
        return feature

    def tr(self, string):
        return QCoreApplication.translate("Processing", string)

    def createInstance(self):
        return ChangeAttributeOrtho()

    def name(self):
        return "changeattributeortho"

    def displayName(self):
        return self.tr("Configura os Atributos de Edição de Carta Ortoimagem")

    def group(self):
        return self.tr("Edição")

    def groupId(self):
        return "edicao"

    def shortHelpString(self):
        return help().shortHelpString(self.name())

    def helpUrl(self):
        return help().helpUrl(self.name())
