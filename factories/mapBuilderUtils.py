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
import json
import re
from pathlib import Path
from typing import Callable, Union, Dict, Tuple, List

from qgis import processing
from qgis.core import (
    QgsDataSourceUri,
    QgsPrintLayout,
    QgsProject,
    QgsFeature,
    QgsGeometry,
    QgsVectorLayer,
    QgsCoordinateReferenceSystem,
    QgsRasterLayer,
    QgsCoordinateTransform,
    QgsCoordinateTransformContext,
    QgsExpressionContextUtils,
)

from ..config.configDefaults import ConfigDefaults
from ..modules.mapBuilder.components.buildContext import BuildContext
from ..modules.sap.camadas import tabelaDaCamada
from ..modules.sap.folha import filtroDaFolha
from qgis.utils import iface


class MapBuilderUtils:
    """Utility functions for MapBuilders"""

    instance = QgsProject.instance()

    def setParams(
        self,
        jsonData: Dict,
        defaults: ConfigDefaults,
        connection,
        composition: QgsPrintLayout,
        mapAreaFeature: QgsFeature,
        mapAreaLayer: QgsVectorLayer,
    ):
        """Sets necessary parameters to create the map.
        Args:
            jsonData: dict with json data + other parameters
            defaults: default settings
            connection: no modo banco, o QgsDataSourceUri do PostGIS do bloco `banco`
                (factories/connectionSingleton.py); no modo SAP, a FonteSap
                (modules/sap/fonte.py) que lê as camadas pelo provedor dsgversioning;
                None no produto sem camadas vetoriais (SARP)
            composition: QgsPrintLayout which will hold the map components
            mapAreaFeature: QgsFeature which covers the map area
            mapAreaLayer: QgsVectorLayer that contains a mapAreaFeature
        Returns:
            None
        """
        self.data = jsonData
        self.conn = connection
        self.defaults = defaults
        self.composition = composition
        self.mapAreaFeature = mapAreaFeature
        self.mapAreaLayer = mapAreaLayer

    def getLayersFromDB(
        self,
        uri,
        data: Dict,
        defaults: ConfigDefaults,
        productPath: Path,
        group: str,
        filterF: Callable,
        mapAreaFeature: Union[QgsFeature, None] = None,
    ) -> Tuple[List[QgsVectorLayer], List[str]]:
        """Reads the layers of the map from its source, in either of the two modes:
        - banco (QgsDataSourceUri): from PostGIS, with the SQL st_relate filter of the qgis4 branch
          (getLayersFromPostgres, unchanged);
        - SAP (FonteSap): through the SAP (provider dsgversioning), filtered by the sheet with
          modules/sap/folha.filtroDaFolha (a QGIS expression).
        The layers to be read are defined by "productType" and "group" and filtered by "filterF",
        which is callable. Returns a tuple of two lists containing QgsMapLayers and its ids, respectively.
        Args:
            uri: QgsDataSourceUri (modo banco) or FonteSap (modules/sap/fonte.py, modo SAP)
            data: Dict holding the map info
            defaults: Dataclass holding default plugin info
            productPath: Path instance pointing to the product path
            group: map
            filterF: filter function that receives available layers and return the filtered ones
            mapAreaFeature (QgsFeature): feature holding the map area
        Returns:
            Tuple of two lists: [QgsMapLayers] and [QgsMapLayers ids]
        """
        if isinstance(uri, QgsDataSourceUri):
            return self.getLayersFromPostgres(
                uri, data, defaults, productPath, group, filterF, mapAreaFeature
            )
        layersList = []
        layersIDsList = []
        scale = data.get("scale")
        equidistancia = data.get("equidistancia")
        exibirAuxiliar = data.get("exibirAuxiliar")
        productType = data.get("productType")
        useLayerFilter = data.get("useLayerFilter", True)
        stylesFolder = productPath / "styles" / group
        availableLayers = self.readJsonFromPath(productPath / "camadas.json").get(group)
        availableLayers = filterF(availableLayers)
        if availableLayers and uri is None:
            raise RuntimeError(
                "Carta sem fonte: não há a conexão do banco (modo banco) nem a base "
                "versionada do SAP (modo SAP 3.0) de onde ler as camadas."
            )
        for lyr in availableLayers:
            layer = self.getLayerFromSap(uri, lyr)
            if layer is None or not layer.isValid():
                # O motivo fica no log e em uri.faltantes (FonteSap.camada).
                continue
            self.instance.addMapLayer(layer, False)
            layerName = tabelaDaCamada(layer)
            if layerName == "elemnat_curva_nivel_l":
                QgsExpressionContextUtils.setLayerVariable(
                    layer, "equidistancia", equidistancia
                )
                QgsExpressionContextUtils.setLayerVariable(
                    layer, "exibir_auxiliar", exibirAuxiliar
                )
            if useLayerFilter and mapAreaFeature:
                subset = filtroDaFolha(QgsFeature(mapAreaFeature).geometry(), layer.crs())
                if not layer.setSubsetString(subset):
                    raise RuntimeError(
                        f"O provedor recusou o filtro da folha na camada {layerName}."
                    )
            if stylePath := self.getStylePath(
                layer.name(), defaults, productType, stylesFolder, scale
            ):
                layer.loadNamedStyle(str(stylePath), True)
                layer.triggerRepaint()
            layersList.append(layer)
            layersIDsList.append(layer.id())
        return layersList, layersIDsList

    def getLayerFromSap(self, fonte, data: Dict) -> Union[QgsVectorLayer, None]:
        """Reads a vector layer of the sheet through the SAP (provider dsgversioning), read-only.
        Args:
            fonte: FonteSap (modules/sap/fonte.py)
            data: dict holding the camadas.json entry: schema and table name
        Returns:
            A vector layer named after the table, or None (the reason goes to the log and fonte.faltantes)
        """
        return fonte.camada(data.get("schema"), data.get("table"))

    # origem: branch qgis4, factories/mapBuilderUtils.py (getLayersFromDB e getLayerFromPostgres,
    # byte a byte; so o nome do primeiro mudou, para o getLayersFromDB despachar por modo)
    def getLayersFromPostgres(
        self,
        uri: QgsDataSourceUri,
        data: Dict,
        defaults: ConfigDefaults,
        productPath: Path,
        group: str,
        filterF: Callable,
        mapAreaFeature: Union[QgsFeature, None] = None,
    ) -> Tuple[List[QgsVectorLayer], List[str]]:
        """Reads layer from "uri". The layers to be read are defined by "productType" and "group" and filtered by "filterF",
        which is callable. If mapAreaFeature is given, it will be used as a filter query in the layer.
        Returns a tuple of two lists containing QgsMapLayers and its ids, respectively.
        Args:
            uri: URI definition holding the database info
            data: Dict holding the map info
            defaults: Dataclass holding default plugin info
            productPath: Path instance pointing to the product path
            group: map
            filterF: filter function that receives available layers and return the filtered ones
            mapAreaFeature (QgsFeature): feature holding the map area
        Returns:
            Tuple of two lists: [QgsMapLayers] and [QgsMapLayers ids]
        """
        layersList = []
        layersIDsList = []
        scale = data.get("scale")
        equidistancia = data.get("equidistancia")
        exibirAuxiliar = data.get("exibirAuxiliar")
        productType = data.get("productType")
        useLayerFilter = data.get("useLayerFilter", True)
        stylesFolder = productPath / "styles" / group
        availableLayers = self.readJsonFromPath(productPath / "camadas.json").get(group)
        availableLayers = filterF(availableLayers)
        for lyr in availableLayers:
            layer = self.getLayerFromPostgres(uri, lyr)
            if layer.isValid():
                self.instance.addMapLayer(layer, False)
                layerName = layer.dataProvider().uri().table()
                if layerName == "elemnat_curva_nivel_l":
                    QgsExpressionContextUtils.setLayerVariable(
                        layer, "equidistancia", equidistancia
                    )
                    QgsExpressionContextUtils.setLayerVariable(
                        layer, "exibir_auxiliar", exibirAuxiliar
                    )
                if useLayerFilter and mapAreaFeature:
                    mapAreaFeature = QgsFeature(mapAreaFeature)
                    mapAreaGeometry = self.transformGeometryIfNecessary(
                        mapAreaFeature.geometry(), "EPSG:4674", layer.crs().authid()
                    )
                    mapAreaGeometryWkt = mapAreaGeometry.asWkt()
                    srid = (
                        layer.crs().postgisSrid()
                        if layer.crs().authid() != ""
                        else "4674"
                    )
                    layer.setSubsetString(
                        f"st_relate(geom,st_geomfromewkt('SRID={srid};{mapAreaGeometryWkt}'),'T********')"
                    )
                if stylePath := self.getStylePath(
                    layer.name(), defaults, productType, stylesFolder, scale
                ):
                    layer.loadNamedStyle(str(stylePath), True)
                    layer.triggerRepaint()
                layersList.append(layer)
                layersIDsList.append(layer.id())
        return layersList, layersIDsList

    def getLayerFromPostgres(self, uri: QgsDataSourceUri, data: Dict) -> QgsVectorLayer:
        """Reads a vector layer from a postgres database.
        Args:
            uri: URI definition holding the database info
            data: dict holding two postgres table infos: schema and table name
        Returns:
            A vector layer
        """
        schema = data.get("schema")
        table = data.get("table")
        uri.setDataSource(schema, table, "geom")
        return QgsVectorLayer(uri.uri(False), table, "postgres")

    def classifiedMapHandler(self, composition: QgsPrintLayout, data: Dict):
        """Switches the visibility status of QgsLayoutItems based on the product type.
        Args:
            composition: QgsPrintLayout
            data: Dict holding the map info
        """
        if data.get("tipo_produto") in (
            "Carta Topográfica Militar",
            "Carta Ortoimagem Militar",
        ):
            if item := composition.itemById("label_bdgexQR"):
                item.setVisibility(False)
            if item := composition.itemById("label_bdgexWeb"):
                item.setVisibility(False)
            if item := composition.itemById("symbol_QRCODE"):
                item.setVisibility(False)
            if item := composition.itemById("label_militar"):
                item.setVisibility(True)
            if item := composition.itemById("label_militar_titulo"):
                item.setVisibility(True)
        else:
            if item := composition.itemById("label_bdgexQR"):
                item.setVisibility(True)
            if item := composition.itemById("label_bdgexWeb"):
                item.setVisibility(True)
            if item := composition.itemById("symbol_QRCODE"):
                item.setVisibility(True)
            if item := composition.itemById("label_militar"):
                item.setVisibility(False)
            if item := composition.itemById("label_militar_titulo"):
                item.setVisibility(False)

    def getStylePath(
        self,
        layerName: str,
        defaults: ConfigDefaults,
        productType: str,
        stylesFolder: Path,
        scale: int,
    ) -> Path:
        """Returns the style path of some layer. The style path depends on its "productType", "scale". Variables such as
        "stylesFolder" and "layerName" are also necessary to define the path.

        A carta militar reusa o estilo do produto civil, menos onde existe
        variante própria: o arquivo com sufixo `_mil` VENCE quando existe, e a
        falta dele cai no estilo civil sem erro. A regra vale para qualquer
        camada e para qualquer conjunto de estilos (`map`, `mapEdition` e os
        demais), porque a pasta chega por parâmetro. Hoje só o
        `edicao_grid_edicao_l` tem variante militar, e só no topoMap 2.0.

        Args:
            layerName: layer's name string
            defaults: Dataclass holding default plugin info
            productType: orthoMap or topoMap
            stylesFolder: Path instance pointing to the styles folder
            scale: int in (25,50,100,250)
        Returns:
            Path instance containing the style path
        """
        if productType in ("orthoMap", "militaryOrthoMap"):
            basedOnScale = defaults.scaleBasedStyleOrtho
        elif productType in ("topoMap", "militaryTopoMap"):
            basedOnScale = defaults.scaleBasedStyleTopo
        elif productType == "omMap":
            basedOnScale = set()
        candidates = []
        if productType in ("militaryOrthoMap", "militaryTopoMap"):
            if layerName in basedOnScale:
                candidates.append(stylesFolder / f"{layerName}_{scale}_mil.qml")
            candidates.append(stylesFolder / f"{layerName}_mil.qml")
        if layerName in basedOnScale:
            candidates.append(stylesFolder / f"{layerName}_{scale}.qml")
        candidates.append(stylesFolder / f"{layerName}.qml")
        for p in candidates:
            if p.exists():
                return p

    def createRasterLayers(
        self, listDictImages: List[Dict]
    ) -> Tuple[List[QgsRasterLayer], List[str]]:
        instance = QgsProject.instance()
        imageLayers = []
        imageLayersIDs = []
        for dictImage in listDictImages:
            rasterPath = dictImage.get("caminho_imagem")
            stylePath = dictImage.get("caminho_estilo")
            epsg = dictImage.get("epsg")
            if rasterLayer := self.createRasterLayer(rasterPath, stylePath):
                if epsg:
                    epsgId = QgsCoordinateReferenceSystem(f"EPSG:{epsg}")
                    rasterLayer.setCrs(epsgId)
                imageLayers.insert(0, (rasterLayer))
                imageLayersIDs.insert(0, (rasterLayer.id()))
                instance.addMapLayer(rasterLayer, False)
        return imageLayers, imageLayersIDs

    def createRasterLayer(self, rasterPath: str, stylePath: str = None):
        """Creates a QgsRasterLayer using getRasterLayerByType and checks if it's valid.
        Also applies a style, when it's provided.
        Args:
            rasterPath: str with raster path
            stylePath: str with raster style path
        Returns:
            A QgsMapLayer
        """
        rasterLayer = self.getRasterLayerByType(rasterPath)
        if not rasterLayer or not rasterLayer.isValid():
            return None
        elif stylePath:
            rasterLayer.loadNamedStyle(stylePath)
        rasterLayer.triggerRepaint()
        return rasterLayer

    def getRasterLayerByType(self, rasterUri: str) -> QgsRasterLayer:
        """Returs a QgsRasterLayer based on its source: xyz or path-like.
        Args:
            rasterUri: str containing the raster path or its url (in case of xyz)
        Returns:
            A QgsRasterLayer (it may be valid or not, the caller of this function should check it)
        """
        if "type=xyz" in rasterUri:
            expression = re.compile(
                r"type=xyz&url=https?:\/\/(.+?)&zmax=\d{1,2}&zmin=\d{1,2}"
            )
            if found := expression.findall(rasterUri):
                return QgsRasterLayer(rasterUri, found[0], "wms")
        elif "GetCapabilities" in rasterUri:
            return QgsRasterLayer(rasterUri, "servico_wms", "wms")
        else:
            rasterPath = Path(rasterUri)
            return QgsRasterLayer(str(rasterPath), rasterPath.stem)

    def readJsonFromPath(self, jsonPath: Path) -> Dict:
        """Reads a json file.
        Args:
            jsonPath: json's path instance
        Returns:
            dict containig the json data
        """
        with open(jsonPath, "r", encoding="utf-8") as fp:
            data = json.load(fp)
        return data

    def deleteLayerTreeNode(self, group: str):
        """Delete LayerTreeNodes
        Args:
            group: string with group name
        """
        root = self.instance.layerTreeRoot()
        if foundGroup := root.findGroup(group):
            root.removeChildNode(foundGroup)

    def cleanProject(self, debugMode: bool = False):
        """Removes a composition from the layoutManager. Only called when not in debug mode.
        Args:
            debugMode: Boolean value holding the debugMode status
        """
        if debugMode:
            return
        if iface is not None:
            iface.newProject()
        if not hasattr(self, "composition"):
            return
        self.instance.layoutManager().removeLayout(self.composition)

    def removeLayers(self, debugMode: bool = False):
        """Removes map layers and layer tree roots. Should be called when not running in debug mode, specially when exporting multiple maps at once.
        This function is called pre-export process to remove mapLayers that won't be used and in the end of the exportation process (when not running in debug mode)
        to cleanup layers from the interface.
        Args:
            debugMode: Boolean value holding the debugMode status
        """
        if debugMode:
            return
        if iface is None:
            return
        iface.newProject(promptToSaveFlag=False)
        # if not debugMode and hasattr(self, 'layersIdsToBeRemoved') and hasattr(self, 'groupsToBeRemoved'):
        #     self.instance.removeMapLayers(self.layersIdsToBeRemoved)
        #     root = self.instance.layerTreeRoot()
        #     for group in self.groupsToBeRemoved:
        #         groupTree = root.findGroup(group)
        #         root.removeChildNode(groupTree)

    def transformGeometryIfNecessary(self, geom: QgsGeometry, srcSrc: str, dstSrc: str):
        if srcSrc != dstSrc:
            transform = QgsCoordinateTransform(
                QgsCoordinateReferenceSystem(srcSrc),
                QgsCoordinateReferenceSystem(dstSrc),
                QgsCoordinateTransformContext(),
            )
            geom.transform(transform)
        return geom

    def buildAllComponents(self, context: BuildContext, layersByGroup: dict) -> list:
        """Iterates through components, building each with the appropriate layers.
        Returns list of all layer IDs produced by components."""
        allLayerIds = []
        for key, component in self.components.items():
            self.deleteLayerTreeNode(key)
            context.layers = layersByGroup.get(key, [])
            try:
                result = component.build(context)
            except Exception as e:
                raise RuntimeError(f"Componente '{key}' falhou: {e}") from e
            if result:
                allLayerIds.extend(result)
        return allLayerIds

    # Máscaras mantidas mesmo com "Desabilitar máscaras adicionais": recortes
    # cartograficamente indispensáveis e de custo baixo (cada um mascara poucas
    # camadas). Curva de nível e cota mestra; e o grid numérico, cujos números
    # de coordenada precisam recortar as linhas do grid (edicao_grid_edicao_l)
    # para continuarem legíveis — vale para carta topográfica e ortoimagem.
    ESSENTIAL_MASK_KEYS = (
        "elemnat_curva_nivel_l",
        "edicao_simb_cota_mestra_l",
        "edicao_grid_numerico_p",
    )

    def setupMasks(self, productPath: Path, layers: List[QgsVectorLayer]):
        """Runs the "loadmasks" processing to setup the layers masks.
        Args:
            productPath: Product Path instance
            layers: list of vector layers which masks will be modified
        """
        pathJson = productPath / "masks.json"
        if not pathJson.exists():
            return
        jsonFileArg = str(pathJson)
        if getattr(self, "disableAdditionalMasks", False):
            with open(pathJson, encoding="utf-8") as fh:
                fullMasks = json.load(fh)
            filteredMasks = {
                k: v for k, v in fullMasks.items() if k in self.ESSENTIAL_MASK_KEYS
            }
            tmpPath = productPath / "masks_filtered.json"
            with open(tmpPath, "w", encoding="utf-8") as fh:
                json.dump(filteredMasks, fh)
            jsonFileArg = str(tmpPath)
        try:
            processing.run(
                "ferramentasedicao:loadmasks",
                {"JSON_FILE": jsonFileArg, "INPUT_LAYERS": layers},
            )
        finally:
            if getattr(self, "disableAdditionalMasks", False):
                Path(jsonFileArg).unlink(missing_ok=True)
