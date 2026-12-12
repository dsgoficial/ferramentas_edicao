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
from functools import partial
from pathlib import Path
from typing import Dict, List
from qgis.core import QgsProject

from ..config.configDefaults import ConfigDefaults
from ..config.logging_setup import get_logger
from ..factories.mapBuilderUtils import MapBuilderUtils
from ..interfaces.iMapBuilder import IMapBuilder
from ..modules.mapBuilder.components.buildContext import BuildContext
from ..modules.mapBuilder.factories.componentFactory import ComponentFactory

logger = get_logger(__name__)


class OrthoMapBuilder(IMapBuilder, MapBuilderUtils):
    def __init__(self, componentFactory: ComponentFactory, versionFolder) -> None:
        super().__init__()
        self.componentFactory = componentFactory
        self.productPath = (
            Path(__file__).parent.parent
            / "modules"
            / "mapBuilder"
            / "resources"
            / "products"
            / "orthoMap"
            / versionFolder
        )
        self.components = dict()
        self.components.update(
            {"map": self.componentFactory.getComponent("Map", "orthoMap")}
        )
        self.components.update(
            {"elevationDiagram": self.componentFactory.getComponent("ElevationDiagram")}
        )
        self.components.update(
            {
                "imageArticulation": self.componentFactory.getComponent(
                    "ImageArticulation"
                )
            }
        )
        self.components.update(
            {
                "localization": self.componentFactory.getComponent(
                    "Localization", "orthoMap"
                )
            }
        )
        self.components.update(
            {
                "articulation": self.componentFactory.getComponent(
                    "Articulation", "orthoMap"
                )
            }
        )
        self.components.update(
            {"division": self.componentFactory.getComponent("Division")}
        )
        self.components.update(
            {"subtitle": self.componentFactory.getComponent("Subtitle")}
        )
        self.components.update(
            {
                "legend": self.componentFactory.getComponent(
                    "Legend", versionFolder=versionFolder
                )
            }
        )
        self.components.update(
            {"anglesHandler": self.componentFactory.getComponent("AnglesHandler")}
        )
        self.components.update(
            {"mapScale": self.componentFactory.getComponent("MapScale")}
        )
        self.components.update({"table": self.componentFactory.getComponent("Table")})
        self.components.update({"qrcode": self.componentFactory.getComponent("Qrcode")})

    def filterLayers(
        self,
        mapType: str,
        jsonData: Dict,
        defaults: ConfigDefaults,
        mapLayers: List[Dict],
    ):
        """Filters displayed classes by the fixed class set of ConfigDefaults
        (orthoClasses, plus orthoAuxiliaryLayers on the map); jsonData no longer
        changes the result.
        Args:
            mapType: map
            jsonData: dict with json data + other parameters
            defaults: instance of configuration defaults
            mapLayers: Dict with available layers
        """
        if mapType == "imageArticulation":
            return [
                x for x in mapLayers if x.get("table") == "edicao_articulacao_imagem_a"
            ]
        # Padrão único (2.7.0): o conjunto fixo de ConfigDefaults.orthoClasses,
        # mais, no mapa, as camadas auxiliares de símbolo e de linha. A chave
        # classes_complementares do JSON não muda nada (avisada em warnIgnoredKeys).
        _toDisplay = set(defaults.orthoClasses)
        if mapType == "map":
            _toDisplay.update(defaults.orthoAuxiliaryLayers)
        # A ordem é a do camadas.json (mapLayers): as camadas saem filtradas dele,
        # então llp_limite_legal_l e edicao_limite_especial_l ficam abaixo do grid.
        return [x for x in mapLayers if x.get("table") in _toDisplay]

    @staticmethod
    def warnIgnoredKeys(jsonData: Dict) -> None:
        """A chave classes_complementares (JSON antigo e o SAP 3.0 até a 3.60)
        é aceita e ignorada: a carta usa o padrão único de classes."""
        if "classes_complementares" in jsonData:
            logger.warning(
                "Carta Ortoimagem: a chave classes_complementares do JSON foi "
                "ignorada. Desde a 2.7.0 a carta desenha o padrão único de classes "
                "da EDGV Topo 2.0, sem classe complementar."
            )

    def run(self, debugMode: bool = False):
        """Creates the necessary components for the OrthoMap product and populates the composition.
        Args:
            debugMode: Boolean value holding the debugMode status
        """
        self.layersIdsToBeRemoved = []
        self.groupsToBeRemoved = []
        self.warnIgnoredKeys(self.data)
        getLayersFromDbLambda = lambda x: self.getLayersFromDB(
            uri=self.conn,
            data=self.data,
            defaults=self.defaults,
            productPath=self.productPath,
            group=x,
            filterF=partial(self.filterLayers, x, self.data, self.defaults),
            mapAreaFeature=self.mapAreaFeature,
        )
        mapLayers, mapLayersIds = getLayersFromDbLambda("map")
        elevationDiagramLayers, elevationDiagramLayersIds = getLayersFromDbLambda(
            "elevationDiagram"
        )
        imageArticulationLayers, imageArticulationIds = getLayersFromDbLambda(
            "imageArticulation"
        )
        imgLayers, imgLayersIds = self.createRasterLayers(
            self.data.get("imagens", tuple())
        )
        mapLayers = [*mapLayers, *imgLayers]
        mapLayersIds = [*mapLayersIds, *imgLayersIds]
        self.instance.addMapLayer(self.mapAreaLayer, False)
        if debugMode:
            manager = self.instance.layoutManager()
            manager.addLayout(self.composition)
            self.composition.setName(self.data.get("productName"))

        layersByGroup = {
            "map": mapLayers,
            "elevationDiagram": elevationDiagramLayers,
            "imageArticulation": imageArticulationLayers,
        }
        context = BuildContext(
            composition=self.composition,
            data=self.data,
            defaults=self.defaults,
            mapAreaFeature=self.mapAreaFeature,
            mapAreaLayer=self.mapAreaLayer,
            showLayers=debugMode,
        )
        allLayerIds = self.buildAllComponents(context, layersByGroup)

        auxLayerIds = [
            lyr.id()
            for lyr in QgsProject.instance().mapLayers().values()
            if lyr.name() in ("convexhull", "auxiliar_moldura_outside")
        ]

        self.layersIdsToBeRemoved.extend(
            [self.mapAreaLayer.id(), *allLayerIds, *auxLayerIds]
        )
        self.groupsToBeRemoved.extend(
            [
                "map",
                "elevationDiagram",
                "imageArticulation",
                "localization",
                "articulation",
                "division",
            ]
        )
        self.classifiedMapHandler(self.composition, self.data)
        self.setupMasks(self.productPath, mapLayers)
