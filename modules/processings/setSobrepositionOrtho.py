# -*- coding: utf-8 -*-
from qgis.core import (
    QgsFeature,
    QgsProcessing,
    QgsProcessingMultiStepFeedback,
    QgsProcessingOutputNumber,
    QgsProcessingParameterVectorLayer,
)

from .baseSobreposition import BaseSobreposition


class SetSobrepositionOrtho(BaseSobreposition):
    """Sobreposição das linhas de limite especial da carta ortoimagem.

    Desde 2026-12-07 a carta ortoimagem é editada na EDGV Topo 2.0: terra
    indígena (2), território quilombola (3), assentamento rural (4), unidade de
    conservação (5, 24 a 35) e área militar (36) são tipos de
    llp_limite_especial_a, e a linha de cada um vai para edicao_limite_especial_l
    com o mesmo tipo, que escolhe o símbolo no estilo da carta.
    """

    INPUT_MOLDURA = "INPUT_MOLDURA"
    INPUT_LAYER_SOBREPOSITION = "INPUT_LAYER_SOBREPOSITION"
    INPUT_POLYGON = "INPUT_POLYGON"
    INPUT_LAYER_TO_CHECK_DRE = "INPUT_LAYER_TO_CHECK_DRE"
    INPUT_LAYER_TO_CHECK_VIA = "INPUT_LAYER_TO_CHECK_VIA"
    INPUT_LAYER_TO_CHECK_FER = "INPUT_LAYER_TO_CHECK_FER"
    SOBREPOSTOS = "SOBREPOSTOS"
    NAO_SOBREPOSTOS = "NAO_SOBREPOSTOS"

    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_MOLDURA,
                self.tr("Selecionar camada de moldura"),
                [QgsProcessing.TypeVectorPolygon],
                defaultValue="aux_moldura_a",
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_LAYER_SOBREPOSITION,
                self.tr("Selecionar camada de edição de limite especial linha"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="edicao_limite_especial_l",
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_POLYGON,
                self.tr("Selecionar camada de limite especial área"),
                [QgsProcessing.TypeVectorPolygon],
                defaultValue="llp_limite_especial_a",
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_LAYER_TO_CHECK_DRE,
                self.tr("Selecione a camada de trecho de drenagem linha."),
                [QgsProcessing.TypeVectorLine],
                defaultValue="elemnat_trecho_drenagem_l",
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_LAYER_TO_CHECK_VIA,
                self.tr("Selecione a a camada via deslocamento linha."),
                [QgsProcessing.TypeVectorLine],
                defaultValue="infra_via_deslocamento_l",
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_LAYER_TO_CHECK_FER,
                self.tr("Selecione a camada infra ferrovia linha."),
                [QgsProcessing.TypeVectorLine],
                defaultValue="infra_ferrovia_l",
            )
        )
        self.addOutput(
            QgsProcessingOutputNumber(
                self.SOBREPOSTOS, self.tr("Trechos sobrepostos (1)")
            )
        )
        self.addOutput(
            QgsProcessingOutputNumber(
                self.NAO_SOBREPOSTOS, self.tr("Trechos não sobrepostos (2)")
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        layer_moldura = self.parameterAsVectorLayer(
            parameters, self.INPUT_MOLDURA, context
        )
        edit_layer = self.parameterAsVectorLayer(
            parameters, self.INPUT_LAYER_SOBREPOSITION, context
        )
        polygon_layer = self.parameterAsVectorLayer(
            parameters, self.INPUT_POLYGON, context
        )
        layer_dre = self.parameterAsVectorLayer(
            parameters, self.INPUT_LAYER_TO_CHECK_DRE, context
        )
        layer_via = self.parameterAsVectorLayer(
            parameters, self.INPUT_LAYER_TO_CHECK_VIA, context
        )
        layer_fer = self.parameterAsVectorLayer(
            parameters, self.INPUT_LAYER_TO_CHECK_FER, context
        )

        multiStepFeedback = QgsProcessingMultiStepFeedback(3, feedback)
        multiStepFeedback.setCurrentStep(0)
        multiStepFeedback.pushInfo(self.tr("Preparando referências"))
        # Só a referência visível conta: a drenagem e a via que o corte do
        # produto trouxe só por carregar limite chegam ocultas (visivel = 2) e
        # não se desenham, então o limite sobre elas não é sobreposto.
        merged = self.filterAndMergeLayers(
            layer_dre, layer_via, layer_fer, context, multiStepFeedback
        )
        self.runCreateSpatialIndex(merged, context, multiStepFeedback)
        moldura_linha = self.prepareMolduraLine(
            layer_moldura, context, multiStepFeedback
        )
        if multiStepFeedback.isCanceled():
            return {self.SOBREPOSTOS: 0, self.NAO_SOBREPOSTOS: 0}

        multiStepFeedback.setCurrentStep(1)
        multiStepFeedback.pushInfo(
            self.tr("Processando {0}").format(polygon_layer.name())
        )
        # Dissolve por tipo e nome: cada tipo vira linha própria, como cada
        # classe da Orto 3.0 virava, e o tipo da linha é o do polígono.
        dissolved_polygon_layer = self.runDissolve(
            polygon_layer,
            fields=["tipo", "nome"],
            context=context,
            feedback=multiStepFeedback,
        )
        line_layer = self.runPolyToLine(
            dissolved_polygon_layer, context, multiStepFeedback
        )
        line_layer_diff = self.runDifference(
            line_layer, moldura_linha, context, multiStepFeedback
        )
        intersect = self.runIntersect(
            line_layer_diff, merged, context, multiStepFeedback
        )
        difference = self.runDifference(
            line_layer_diff, merged, context, multiStepFeedback
        )
        if multiStepFeedback.isCanceled():
            return {self.SOBREPOSTOS: 0, self.NAO_SOBREPOSTOS: 0}

        multiStepFeedback.setCurrentStep(2)
        multiStepFeedback.pushInfo(self.tr("Gravando saída"))
        newFeats = self.buildNewFeaturesFromLayer(edit_layer, intersect, sobreposto=1)
        nSobrepostos = len(newFeats)
        newFeats += self.buildNewFeaturesFromLayer(
            edit_layer, difference, sobreposto=2
        )
        # Reescreve a camada de edição (reexecutar não duplica as linhas)
        self.rewriteLayer(edit_layer, newFeats, "Configurando sobreposição")
        multiStepFeedback.pushInfo(
            self.tr("{0}: sobrepostos {1} | não sobrepostos {2}").format(
                edit_layer.name(), nSobrepostos, len(newFeats) - nSobrepostos
            )
        )
        return {
            self.SOBREPOSTOS: nSobrepostos,
            self.NAO_SOBREPOSTOS: len(newFeats) - nSobrepostos,
        }

    def buildNewFeaturesFromLayer(self, edit_layer, layer, sobreposto):
        return [
            self.createNewFeat(edit_layer, feature, sobreposto=sobreposto)
            for feature in layer.getFeatures()
        ]

    def createNewFeat(self, edit_layer, feature, sobreposto=1):
        feat = QgsFeature(edit_layer.fields())
        feat["sobreposto"] = sobreposto
        feat.setGeometry(feature.geometry())
        feat["tipo"] = feature["tipo"]
        feat["geometria_aproximada"] = feature["geometria_aproximada"]
        feat["nome"] = feature["nome"]
        feat["exibir_rotulo_aproximado"] = 1
        feat["visivel"] = 1
        return feat

    def createInstance(self):
        return SetSobrepositionOrtho()

    def name(self):
        return "setsobrepositionortho"

    def displayName(self):
        return self.tr("Configura Sobreposição de Linhas Carta Orto")
