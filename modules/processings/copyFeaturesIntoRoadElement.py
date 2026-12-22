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
    QgsProcessingAlgorithm,
    QgsProcessingParameterVectorLayer,
    QgsFeatureRequest,
    QgsVectorLayerUtils,
    QgsProcessingMultiStepFeedback,
)
from qgis.PyQt.QtCore import QCoreApplication

from ...Help.algorithmHelpCreator import HTMLHelpCreator as help
from .processingUtils import optional_attribute


NOT_APPLICABLE = 97
TO_BE_FILLED = 9999
# O que o CHECK de infra_elemento_viario_l aceita na EDGV Topo 2.0. Um valor fora dele faz o
# banco recusar a gravação inteira. O 9999 do tipo também passa lá, mas não diz que obra é.
ROAD_ELEMENT_TYPES = (101, 102, 201, 202, 203, 204, 205, 301, 302, 401, 402, 501)
ROAD_ELEMENT_MATERIALS = (0, 1, 2, 3, 4, 5, 97, 98, TO_BE_FILLED)
LEFT_OUT_REASONS = {
    601: "barragem (601) não é elemento viário",
    602: "dique (602) não é elemento viário",
    701: "corte (701) não é elemento viário",
    702: "aterro (702) não é elemento viário",
}
# Até quanto a linha já criada pode estar do trecho, em metros, e ainda ser a dele. Só decide
# entre os trechos e as linhas que não têm par de geometria igual.
NEAR = 10.0
FIXED_ATTRIBUTES = {
    "situacao_fisica": 3,
    "visivel": 1,
    "justificativa_txt": 1,
    "exibir_lado_simbologia": 1,
    "exibir_ponta_simbologia": 1,
    "config_comprimento_simb": 2,
}


def domainCode(value):
    """O código do domínio, que no arquivo convertido pode vir como texto. Vazio é a preencher."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return TO_BE_FILLED


class CopyFeaturesIntoRoadElement(QgsProcessingAlgorithm):

    INPUT_ROADS = "INPUT_ROADS"
    INPUT_RAILWAYS = "INPUT_RAILWAYS"
    INPUT_DITCHES = "INPUT_DITCHES"
    INPUT_DRAINAGE = "INPUT_DRAINAGE"
    OUTPUT_ROAD_ELEMENT = "OUTPUT_ROAD_ELEMENT"

    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_ROADS,
                self.tr("Selecionar camada de rodovias"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="infra_via_deslocamento_l",
            )
        )

        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_RAILWAYS,
                self.tr("Selecionar camada de ferrovias"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="infra_ferrovia_l",
            )
        )

        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_DITCHES,
                self.tr("Selecionar camada de vala"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="infra_vala_l",
            )
        )

        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_DRAINAGE,
                self.tr("Selecionar camada de trecho de drenagem"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="elemnat_trecho_drenagem_l",
            )
        )

        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.OUTPUT_ROAD_ELEMENT,
                self.tr("Selecionar camada de elemento viário"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="infra_elemento_viario_l",
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        # Criar feedback de múltiplas etapas
        multiStepFeedback = QgsProcessingMultiStepFeedback(4, feedback)

        # Obtém as camadas de entrada
        roads_layer = self.parameterAsVectorLayer(parameters, self.INPUT_ROADS, context)
        railways_layer = self.parameterAsVectorLayer(
            parameters, self.INPUT_RAILWAYS, context
        )
        ditches_layer = self.parameterAsVectorLayer(
            parameters, self.INPUT_DITCHES, context
        )
        drainage_layer = self.parameterAsVectorLayer(
            parameters, self.INPUT_DRAINAGE, context
        )
        road_element_layer = self.parameterAsVectorLayer(
            parameters, self.OUTPUT_ROAD_ELEMENT, context
        )

        # Inicia a edição da camada de destino sem fazer commit das alterações
        road_element_layer.startEditing()

        steps = [
            ("rodovias", roads_layer, self.markedSegments, 4),
            ("ferrovias", railways_layer, self.markedSegments, 5),
            ("valas", ditches_layer, self.culverts, 4),
            ("trechos de drenagem", drainage_layer, self.culverts, 4),
        ]
        found = []
        for currentStep, (name, layer, reader, modalUso) in enumerate(steps):
            if feedback.isCanceled():
                return {}
            multiStepFeedback.setCurrentStep(currentStep)
            try:
                segments = reader(name, layer, modalUso, multiStepFeedback)
            except Exception as e:
                feedback.reportError(self.tr(f"Erro ao processar {name}: {str(e)}"))
                continue
            multiStepFeedback.pushInfo(
                self.tr(
                    f"{name.capitalize()}: {len(segments)} trechos com obra de arte."
                )
            )
            found += segments

        newFeatures = [
            self.newRoadElement(road_element_layer, geometry, attributes)
            for _, geometry, attributes in self.withoutLine(
                found, road_element_layer, feedback
            )
        ]
        if newFeatures and not road_element_layer.addFeatures(newFeatures):
            feedback.reportError(
                self.tr("A camada de elemento viário não aceitou as feições novas.")
            )
            return {}
        feedback.pushInfo(
            self.tr(f"Adicionadas {len(newFeatures)} feições de elemento viário.")
        )

        return {}

    def markedSegments(self, name, layer, modalUso, feedback):
        """Trechos de via ou ferrovia marcados como obra de arte, com os atributos da linha."""
        found, leftOut, toBeFilled, badMaterial = [], {}, 0, []
        for feature in layer.getFeatures():
            tipo = domainCode(feature["tipo_elemento_viario"])
            if tipo == NOT_APPLICABLE:
                continue
            if tipo == TO_BE_FILLED:
                toBeFilled += 1
                continue
            if tipo not in ROAD_ELEMENT_TYPES:
                leftOut.setdefault(tipo, []).append(self.featureName(feature))
                continue
            attributes = {
                "tipo": tipo,
                "nome": optional_attribute(feature, "nome_elemento_viario"),
                "posicao_pista": optional_attribute(
                    feature, "posicao_pista_elemento_viario", TO_BE_FILLED
                ),
                "material_construcao": optional_attribute(
                    feature, "material_construcao_elemento_viario", TO_BE_FILLED
                ),
                "modal_uso": modalUso,
            }
            if domainCode(attributes["material_construcao"]) not in ROAD_ELEMENT_MATERIALS:
                attributes["material_construcao"] = TO_BE_FILLED
                badMaterial.append(self.featureName(feature))
            found.append((self.featureName(feature), feature.geometry(), attributes))

        if toBeFilled:
            feedback.pushWarning(
                self.tr(
                    f"{name.capitalize()}: {toBeFilled} trechos não copiados, com "
                    "tipo_elemento_viario a ser preenchido (9999)."
                )
            )
        for tipo, names in leftOut.items():
            reason = LEFT_OUT_REASONS.get(tipo, f"o tipo {tipo} não vai a elemento viário")
            feedback.pushWarning(
                self.tr(
                    f"{name.capitalize()}: {len(names)} trechos não copiados, {reason}: "
                    + ", ".join(names)
                )
            )
        if badMaterial:
            feedback.pushWarning(
                self.tr(
                    f"{name.capitalize()}: {len(badMaterial)} trechos com material que o "
                    "elemento viário não aceita, copiados com o material a ser "
                    "preenchido (9999): " + ", ".join(badMaterial)
                )
            )
        return found

    def culverts(self, name, layer, modalUso, feedback):
        """Trechos de água em galeria ou bueiro."""
        request = QgsFeatureRequest().setFilterExpression('"em_galeria_bueiro" = 1')
        attributes = {
            "tipo": 501,
            "material_construcao": 0,
            "modal_uso": modalUso,
            "posicao_pista": NOT_APPLICABLE,
        }
        return [
            (self.featureName(f), f.geometry(), attributes)
            for f in layer.getFeatures(request)
        ]

    def withoutLine(self, segments, layer, feedback):
        """Os trechos que ainda não têm linha. A linha que já existe nunca muda nem sai: a
        edição do operador está nela. Trecho com linha igual está pronto. Trecho com linha
        quase no mesmo lugar, porque um dos dois mudou de geometria, não é copiado e sai no
        aviso, para o operador decidir qual vale."""
        places = {}
        for line in layer.getFeatures():
            places.setdefault(self.place(line.geometry(), layer), []).append(line)
        missing, ready, otherType = [], 0, []
        for segment in segments:
            same = places.get(self.place(segment[1], layer))
            if not same:
                missing.append(segment)
                continue
            tipo = segment[2]["tipo"]
            line = next((s for s in same if domainCode(s["tipo"]) == tipo), same[0])
            same.remove(line)
            ready += 1
            if domainCode(line["tipo"]) != tipo:
                otherType.append(f"{segment[0]} (linha {self.featureName(line)})")

        loose = [line for same in places.values() for line in same]
        tolerance = NEAR / 111320 if layer.crs().isGeographic() else NEAR
        new, moved, near = [], [], set()
        for segment in missing:
            lines = [s for s in loose if self.isNear(s.geometry(), segment[1], tolerance)]
            if not lines:
                new.append(segment)
                continue
            names = [self.featureName(line) for line in lines]
            near.update(names)
            moved.append(f"{segment[0]} (linha {', '.join(names)})")

        if ready:
            feedback.pushInfo(self.tr(f"{ready} trechos já tinham a linha."))
        orphans = [n for n in map(self.featureName, loose) if n not in near]
        for items, reason in (
            (
                moved,
                "trechos não copiados, porque já há linha quase no mesmo lugar e a "
                "geometria não é a mesma. Ajuste a linha ao trecho, ou apague a linha e "
                "rode de novo",
            ),
            (
                otherType,
                "trechos cuja linha tem outro tipo. A linha ficou como estava",
            ),
            (
                orphans,
                "linhas de elemento viário sem trecho marcado embaixo. Ficaram como estavam",
            ),
        ):
            if items:
                feedback.pushWarning(
                    self.tr(f"{len(items)} {reason}: " + "; ".join(items))
                )
        return new

    def place(self, geometry, layer):
        """A geometria sem sentido, sem ordem de partes e sem ruído de casa decimal."""
        digits = 8 if layer.crs().isGeographic() else 3
        parts = (
            geometry.asMultiPolyline()
            if geometry.isMultipart()
            else [geometry.asPolyline()]
        )
        rounded = [
            tuple((round(p.x(), digits), round(p.y(), digits)) for p in part)
            for part in parts
        ]
        return tuple(sorted(min(part, part[::-1]) for part in rounded))

    def isNear(self, line, segment, tolerance):
        """Correm juntas por metade da mais curta? As que só se tocam ou se cruzam, não."""
        if not line.boundingBox().buffered(tolerance).intersects(segment.boundingBox()):
            return False
        shared = line.intersection(segment.buffer(tolerance, 8)).length()
        return shared >= min(line.length(), segment.length()) / 2

    def newRoadElement(self, layer, geometry, attributes):
        feature = QgsVectorLayerUtils.createFeature(layer, geometry)
        for field, value in {**attributes, **FIXED_ATTRIBUTES}.items():
            feature[field] = value
        return feature

    def featureName(self, feature):
        """O que o operador procura na tabela: o id do banco, ou o da feição sem ele."""
        return str(optional_attribute(feature, "id") or feature.id())

    def tr(self, string):
        return QCoreApplication.translate("Processing", string)

    def createInstance(self):
        return CopyFeaturesIntoRoadElement()

    def name(self):
        return "copyfeaturesintoroadelement"

    def displayName(self):
        return self.tr("Copiar feições para elemento viário")

    def group(self):
        return self.tr("Edição")

    def groupId(self):
        return "edicao"

    def shortHelpString(self):
        return help().shortHelpString(self.name())

    def helpUrl(self):
        return help().helpUrl(self.name())
