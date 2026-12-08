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

from qgis.PyQt.QtCore import QCoreApplication
from qgis.PyQt.QtGui import QTransform
from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsDistanceArea,
    QgsFeatureRequest,
    QgsGeometry,
    QgsProcessing,
    QgsProcessingAlgorithm,
    QgsProcessingOutputNumber,
    QgsProcessingParameterBoolean,
    QgsProcessingParameterNumber,
    QgsProcessingParameterVectorLayer,
)
from qgis import core

from ...Help.algorithmHelpCreator import HTMLHelpCreator as help
from ..utmEpsg import cartaUtmEpsg


class DefineBuildingRotation(QgsProcessingAlgorithm):

    INPUT = "INPUT"
    # valor historico com typo, mantido por compatibilidade com modelos salvos
    ONLY_SELECTED = "ONLU_SELECTED"
    INPUT_MIN_DIST = "INPUT_MIN_DIST"
    INPUT_FIELD = "INPUT_FIELD"
    INPUT_ROADS = "INPUT_ROADS"
    INPUT_RAILWAYS = "INPUT_RAILWAYS"
    INPUT_DRAINAGES = "INPUT_DRAINAGES"
    INPUT_WATER_BODIES = "INPUT_WATER_BODIES"
    INPUT_BUILT_UP_AREAS = "INPUT_BUILT_UP_AREAS"
    ROTATED = "ROTATED"
    NO_REFERENCE = "NO_REFERENCE"

    def initAlgorithm(self, config=None):
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT,
                self.tr("Edificações"),
                [QgsProcessing.TypeVectorPoint],
                defaultValue="constr_edificacao_p",
            )
        )
        self.addParameter(
            QgsProcessingParameterBoolean(
                self.ONLY_SELECTED, self.tr("Executar somente nas feições selecionadas")
            )
        )

        self.addParameter(
            core.QgsProcessingParameterField(
                self.INPUT_FIELD,
                self.tr("Selecionar o atributo de rotação da camada"),
                type=core.QgsProcessingParameterField.Any,
                parentLayerParameterName=self.INPUT,
                allowMultiple=False,
                defaultValue="simb_rot",
            )
        )
        # Distância máxima até a feição de referência, em metros no terreno
        # (o parâmetro antigo era em unidades da camada e SEM default — nada
        # era rotacionado até o operador digitar um valor)
        self.addParameter(
            QgsProcessingParameterNumber(
                self.INPUT_MIN_DIST,
                self.tr("Tolerância da distância (em metros)"),
                type=QgsProcessingParameterNumber.Double,
                minValue=0.0,
                defaultValue=50.0,
            )
        )
        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_ROADS,
                self.tr("Rodovias"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="infra_via_deslocamento_l",
            )
        )

        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_RAILWAYS,
                self.tr("Ferrovias"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="infra_ferrovia_l",
            )
        )

        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_DRAINAGES,
                self.tr("Drenagens"),
                [QgsProcessing.TypeVectorLine],
                defaultValue="elemnat_trecho_drenagem_l",
            )
        )

        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_WATER_BODIES,
                self.tr("Massas D'água"),
                [QgsProcessing.TypeVectorPolygon],
                defaultValue="cobter_massa_dagua_a",
            )
        )

        self.addParameter(
            QgsProcessingParameterVectorLayer(
                self.INPUT_BUILT_UP_AREAS,
                self.tr("Áreas Edificadas"),
                [QgsProcessing.TypeVectorPolygon],
                defaultValue="cobter_area_edificada_a",
            )
        )
        self.addOutput(
            QgsProcessingOutputNumber(self.ROTATED, self.tr("Pontos rotacionados"))
        )
        self.addOutput(
            QgsProcessingOutputNumber(
                self.NO_REFERENCE,
                self.tr("Pontos sem referência dentro da tolerância"),
            )
        )

    def processAlgorithm(self, parameters, context, feedback):
        buildingsLyr = self.parameterAsVectorLayer(parameters, self.INPUT, context)
        onlySelected = self.parameterAsBool(parameters, self.ONLY_SELECTED, context)
        rotationField = self.parameterAsStrings(parameters, self.INPUT_FIELD, context)[0]
        toleranceMeters = self.parameterAsDouble(
            parameters, self.INPUT_MIN_DIST, context
        )

        # Em CRS geográfico a tolerância é medida em metros no elipsoide (ver
        # localMetricFrame e getNearestGeometry): o fator fixo de grau do
        # EPSG:3857 (111.319 m), medido em grau euclidiano, encurtava a
        # tolerância leste-oeste para cerca de 50 m x cos(latitude), 42,0 m a -33.
        # Em CRS geográfico o ângulo também não sai do plano lat/long: a carta
        # é desenhada no UTM do fuso e o estilo gira o símbolo pelo simb_rot a
        # partir do norte da quadrícula; o ângulo sai no UTM da carta (ver
        # cartaTransform). Em CRS projetado nada muda.
        self.ellipsoidMeasure = None
        self.buildingsCrs = buildingsLyr.crs()
        self.transformContext = context.transformContext()
        self.cartaTransforms = {}
        if buildingsLyr.crs().isGeographic():
            self.ellipsoidMeasure = QgsDistanceArea()
            self.ellipsoidMeasure.setSourceCrs(
                buildingsLyr.crs(), context.transformContext()
            )
            if not self.ellipsoidMeasure.setEllipsoid(
                buildingsLyr.crs().ellipsoidAcronym()
            ):
                self.ellipsoidMeasure.setEllipsoid("GRS80")
        # abaixo de 1 mm a edificação está sobre a referência (em metros: no
        # CRS projetado da camada ou no UTM da carta)
        onLine = 0.001
        distance = toleranceMeters

        # Ordem = PRIORIDADE cartográfica: a edificação orienta-se à rodovia
        # se houver uma na tolerância; senão ferrovia; e assim por diante.
        self.referenceLayers = []
        for paramName in (
            self.INPUT_ROADS,
            self.INPUT_RAILWAYS,
            self.INPUT_DRAINAGES,
            self.INPUT_WATER_BODIES,
            self.INPUT_BUILT_UP_AREAS,
        ):
            layer = self.parameterAsVectorLayer(parameters, paramName, context)
            if layer is None:
                continue
            transform = None
            if layer.crs() != buildingsLyr.crs():
                transform = QgsCoordinateTransform(
                    layer.crs(), buildingsLyr.crs(), context.transformContext()
                )
            self.referenceLayers.append((layer, transform))

        iterator = (
            buildingsLyr.getFeatures()
            if not onlySelected
            else buildingsLyr.getSelectedFeatures()
        )
        nFeats = (
            buildingsLyr.featureCount()
            if not onlySelected
            else buildingsLyr.selectedFeatureCount()
        )
        if nFeats == 0:
            return {self.ROTATED: 0, self.NO_REFERENCE: 0}
        stepSize = 100 / nFeats

        fieldIdx = buildingsLyr.fields().lookupField(rotationField)
        rotations = {}
        nNoReference = 0

        for current, pointFeature in enumerate(iterator):
            if feedback.isCanceled():
                return {self.ROTATED: 0, self.NO_REFERENCE: 0}
            pointGeometry = pointFeature.geometry()
            if pointGeometry is None or pointGeometry.isEmpty():
                continue
            vertex = pointGeometry.vertexAt(0)
            point = core.QgsPoint(vertex.x(), vertex.y())
            pointGeom = QgsGeometry.fromPointXY(core.QgsPointXY(vertex.x(), vertex.y()))

            nearestGeometry = self.getNearestGeometry(distance, pointGeom)
            if nearestGeometry is None:
                nNoReference += 1
                continue
            if self.ellipsoidMeasure is not None:
                # banco geográfico: o ângulo no UTM da carta
                toCarta = self.cartaTransform(vertex.x(), vertex.y())
                nearestGeometry = QgsGeometry(nearestGeometry)
                nearestGeometry.transform(toCarta)
                pointCarta = toCarta.transform(
                    core.QgsPointXY(vertex.x(), vertex.y())
                )
                point = core.QgsPoint(pointCarta.x(), pointCarta.y())
            angle = self.rotationAngle(nearestGeometry, point, onLine)
            if angle is None:
                nNoReference += 1
                continue
            rotations[pointFeature.id()] = angle
            feedback.setProgress(current * stepSize)

        buildingsLyr.startEditing()
        buildingsLyr.beginEditCommand("Rotacionando simbolos")
        for fid, angle in rotations.items():
            buildingsLyr.changeAttributeValue(fid, fieldIdx, angle)
        buildingsLyr.endEditCommand()

        feedback.pushInfo(
            self.tr(
                "Pontos rotacionados: {0} | sem referência a menos de {1} m: {2}"
            ).format(len(rotations), toleranceMeters, nNoReference)
        )
        return {self.ROTATED: len(rotations), self.NO_REFERENCE: nNoReference}

    def cartaTransform(self, lon, lat):
        """Transformação do CRS geográfico da camada para o UTM SIRGAS 2000
        em que a carta da edificação é desenhada: o fuso e o hemisfério da
        longitude e da latitude, pela mesma tabela do getEpsg da exportação
        (modules/utmEpsg.py). Uma por EPSG, guardada."""
        epsg = cartaUtmEpsg(lon, lat)
        if epsg not in self.cartaTransforms:
            self.cartaTransforms[epsg] = QgsCoordinateTransform(
                self.buildingsCrs,
                QgsCoordinateReferenceSystem(f"EPSG:{epsg}"),
                self.transformContext,
            )
        return self.cartaTransforms[epsg]

    def rotationAngle(self, geometry, point, onLine):
        """Azimute do ponto da referência mais próximo até a edificação, em
        (0, 360]: a normal da referência apontando para o lado da edificação.
        É o simb_rot: o estilo da carta gira o símbolo por ele, em graus no
        sentido horário a partir do norte do mapa. O plano é o do CRS da
        camada quando ele é projetado, e o UTM da carta quando a camada é
        geográfica (o chamador transforma a geometria e o ponto antes).

        O ponto mais próximo sai do closestSegmentWithContext com épsilon 0. O
        QgsGeometryUtils.closestPoint, usado antes, chama o closestSegment com o
        épsilon padrão (Qgis.DEFAULT_SEGMENT_EPSILON, 1e-8), que o sqrDistToLine
        compara com a distância AO QUADRADO: abaixo de 1e-4 unidade do CRS ele
        devolve o próprio ponto. Em graus isso é cerca de 11 m, o azimute do
        ponto até ele mesmo dava 0, e a edificação perto da via gravava 180
        qualquer que fosse a direção da via.

        A menos de onLine (1 mm) a edificação está sobre a referência e a
        direção até o ponto mais próximo não existe: vale a normal do segmento
        mais próximo, para o lado em que a edificação está, ou a da direita se
        ela está exatamente em cima. Devolve None se a busca falha."""
        pointXY = core.QgsPointXY(point.x(), point.y())
        sqrDist, closest, afterVertex, leftOf = geometry.closestSegmentWithContext(
            pointXY, 0.0
        )
        if sqrDist < 0:
            return None
        if sqrDist > onLine * onLine:
            return point.azimuth(core.QgsPoint(closest.x(), closest.y())) + 180
        before = geometry.vertexAt(afterVertex - 1)
        after = geometry.vertexAt(afterVertex)
        angle = (before.azimuth(after) + (-90 if leftOf < 0 else 90)) % 360
        return angle if angle > 0 else 360.0

    def localMetricFrame(self, point):
        """Em CRS geográfico, a transformação afim do grau para metros no
        elipsoide em torno do ponto (origem no ponto, eixo x para leste e y
        para norte, com os metros por grau de longitude e de latitude
        medidos no elipsoide da camada naquela latitude), e esses dois
        fatores. Até a tolerância (dezenas de metros) o erro é desprezível."""
        step = 1e-3
        x, y = point.x(), point.y()
        kx = (
            self.ellipsoidMeasure.measureLine(
                core.QgsPointXY(x - step / 2, y), core.QgsPointXY(x + step / 2, y)
            )
            / step
        )
        ky = (
            self.ellipsoidMeasure.measureLine(
                core.QgsPointXY(x, y - step / 2), core.QgsPointXY(x, y + step / 2)
            )
            / step
        )
        return QTransform(kx, 0.0, 0.0, ky, -kx * x, -ky * y), kx, ky

    def getNearestGeometry(self, distance, pointGeometry):
        """Geometria mais próxima dentro da tolerância, respeitando a ordem
        de prioridade das camadas de referência. Dentro de uma camada, a
        menor distância vence. Em CRS geográfico, a distância e a tolerância
        são em metros no elipsoide (localMetricFrame); a geometria devolvida
        fica no CRS da camada de edificações."""
        rect = pointGeometry.boundingBox()
        toMeters = None
        if self.ellipsoidMeasure is not None:
            toMeters, kx, ky = self.localMetricFrame(pointGeometry.asPoint())
            # a caixa de busca cresce em grau, por eixo, com 1% de folga
            rect = core.QgsRectangle(
                rect.xMinimum() - 1.01 * distance / kx,
                rect.yMinimum() - 1.01 * distance / ky,
                rect.xMaximum() + 1.01 * distance / kx,
                rect.yMaximum() + 1.01 * distance / ky,
            )
            origin = QgsGeometry.fromPointXY(core.QgsPointXY(0.0, 0.0))
        else:
            rect.grow(distance)
        for layer, transform in self.referenceLayers:
            searchRect = rect
            if transform is not None:
                searchRect = transform.transformBoundingBox(
                    rect, Qgis.TransformDirection.Reverse
                )
            nearestGeometry = None
            shortestDistance = None
            request = QgsFeatureRequest().setFilterRect(searchRect)
            for feature in layer.getFeatures(request):
                geom = QgsGeometry(feature.geometry())
                if geom is None or geom.isEmpty():
                    continue
                if transform is not None:
                    geom.transform(transform)
                if toMeters is not None:
                    geomMeters = QgsGeometry(geom)
                    geomMeters.transform(toMeters)
                    distanceFound = origin.distance(geomMeters)
                else:
                    distanceFound = pointGeometry.distance(geom)
                if distanceFound > distance:
                    continue
                if shortestDistance is None or distanceFound < shortestDistance:
                    nearestGeometry = geom
                    shortestDistance = distanceFound
            if nearestGeometry is not None:
                return nearestGeometry
        return None

    def tr(self, string):
        return QCoreApplication.translate("Processing", string)

    def createInstance(self):
        return DefineBuildingRotation()

    def name(self):
        return "definebuildingrotation"

    def displayName(self):
        return self.tr("Definir rotação de edificações")

    def group(self):
        return self.tr("Edição")

    def groupId(self):
        return "edicao"

    def shortHelpString(self):
        return help().shortHelpString(self.name())

    def helpUrl(self):
        return help().helpUrl(self.name())
