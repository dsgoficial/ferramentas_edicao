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
import os
from argparse import Namespace
from collections import namedtuple
from pathlib import Path
from typing import Any, NamedTuple, Tuple, Union

from ..config.logging_setup import get_logger

logger = get_logger(__name__)

from qgis.PyQt.QtCore import QFile, QFileInfo
from qgis.core import (
    Qgis,
    QgsApplication,
    QgsFeature,
    QgsSymbolLayerUtils,
    QgsUserColorScheme,
    QgsVectorLayer,
)
from qgis.gui import QgisInterface
from qgis.PyQt.QtWidgets import QDialog, QMessageBox

from ..config import jsonStructure
from ..config.configDefaults import ConfigDefaults
from ..factories.compositionSingleton import CompositionSingleton
from ..factories.exporterSingleton import ExporterSingleton
from ..factories.militaryOrthoMapBuilder import MilitaryOrthoMapBuilder
from ..factories.militaryTopoMapBuilder import MilitaryTopoMapBuilder
from ..factories.mapBuilderUtils import MapBuilderUtils
from ..factories.omMapbuilder import OmMapBuilder
from ..factories.orthoMapBuilder import OrthoMapBuilder
from ..factories.topoMapBuilder import TopoMapBuilder
from ..modules.mapBuilder.factories.componentFactory import ComponentFactory
from ..modules.mapBuilder.factories.gridFactory.gridFactory import GridFactory
from ..modules.sap import sessao as sessaoSap
from ..modules.sap.fonte import FonteSap
from ..modules.sap.sessao import ErroSap, SessaoSap
from .mapBuilderControllerUtils import MapBuildControllerUtils


class MapBuildController(MapBuildControllerUtils):
    def __init__(
        self,
        dlg: Union[QDialog, Namespace],
        iface: Union[QgisInterface, None],
        defaults: Union[ConfigDefaults, None] = None,
    ) -> None:
        super().__init__()
        self.dlg = dlg
        self.iface = iface
        self.defaults = ConfigDefaults() if defaults is None else defaults
        self.grid = GridFactory()
        self.compositions = CompositionSingleton(defaults)
        self.debugMode = (Path(__file__).parent.parent / ".env").exists()
        self.exporter = ExporterSingleton()
        self.builders = dict()

    def setColorPalette(self):
        schemeName = "Project colors"
        filePath = os.path.join(
            os.path.abspath(os.path.dirname(__file__)),
            "..",
            "modules",
            "mapBuilder",
            "resources",
            "products",
            "common",
            "paleta.gpl",
        )
        fileInfo = QFileInfo(filePath)
        importedColors = QgsSymbolLayerUtils.importColorsFromGpl(
            QFile(filePath), schemeName
        )
        currentScheme = None
        schemes = QgsApplication.colorSchemeRegistry().schemes()
        for s in schemes:
            if not (s.schemeName() == schemeName):
                continue
            currentScheme = s
        if currentScheme:
            currentScheme.setColors(importedColors[0])
        else:
            currentScheme = QgsUserColorScheme(fileInfo.fileName())
            currentScheme.setName(schemeName)
            currentScheme.setColors(importedColors[0])
            QgsApplication.colorSchemeRegistry().addColorScheme(currentScheme)

    def readJson(self, jsonPath: Path) -> dict:
        """Reads the json file
        Args:
            jsonPath: Path instance
        Returns:
            json object (dict)
        """
        with open(jsonPath, "r", encoding="utf-8-sig") as fp:
            data = json.load(fp)
        return data

    def getComplementaryData(self, jsonData: dict) -> Tuple[QgsVectorLayer, QgsFeature]:
        """Gets, if necessary, complemetar data to generate a map, such as mi, scale, etc.
        The complementar data is used to update jsonData.
        Args:
            jsonData: JSON object (dict) containing map metadata
        Returns:
            Tuple containing a feature of the map area and a layer containing that feature
        """
        if inom := jsonData.get("inom"):
            mi = self.grid.get_MI_MIR_from_inom(inom)
            scale = self.grid.getScale(inom)
            mapExtentsLyr, mapExtentsFeat = self.grid.getNewGridFromInom(inom)
        elif center := jsonData.get("center"):
            mi = "Especial"
            scale = int(jsonData["escala"] / 1000)
            lat = center.get("latitude")
            lon = center.get("longitude")
            inom = self.grid.get_INOM_from_lat_lon(lon, lat, scale)
            mapExtentsLyr, mapExtentsFeat = self.createLayerFromLatLong(
                self.grid, lon, lat, scale
            )
        elif polygonWkt := jsonData.get("poligono"):
            mi = "Especial"
            mapExtentsLyr, mapExtentsFeat = self.createLayerFromWkt(polygonWkt)
            centroid = mapExtentsFeat.geometry().centroid().asPoint()
            lat, lon = centroid.y(), centroid.x()
            inom = self.grid.get_INOM_from_lat_lon(lon, lat, 1)
            epsg = self.getEpsg(inom[0], int(inom[3:5]))
            if (angle := jsonData.get("rotacao_poligono")) and (
                orientedBbox := jsonData.get("poligono_rotacionado")
            ):
                templateType, scale = self.getInfoOmMapGivenRotation(orientedBbox, epsg)
            else:
                templateType, scale, angle = self.getInfoOmMap(polygonWkt, epsg)
            jsonData.update({"omTemplateType": templateType, "rotationAngle": angle})

        equidistanciaDefault = {"2": 1, "10": 5, "25": 10, "50": 20, "100": 40, "250": 100}
        info_tecnica = jsonData.get("info_tecnica")
        equidistancia = info_tecnica.get(
            "equidistancia_personalizada", equidistanciaDefault.get(str(scale), 0)
        )
        exibirAuxiliar = info_tecnica.get("exibir_curva_auxiliar", 0)
        exibirAuxiliar = int(exibirAuxiliar)

        jsonData.update(
            {
                "mi": mi,
                "inom": inom,
                "hemisphere": inom[0],
                "timeZone": int(inom[3:5]),
                "scale": scale,
                "epsg": self.getEpsg(inom[0], int(inom[3:5])),
                "equidistancia": equidistancia,
                "exibirAuxiliar": exibirAuxiliar,
            }
        )
        return mapExtentsLyr, mapExtentsFeat

    def qptDlg(self):
        qptCheck = QMessageBox(self.dlg)
        qptCheck.setIcon(QMessageBox.Icon.Question)
        qptCheck.setText("Deseja gerar o QPT para esse produto?")
        qptCheck.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        result = qptCheck.exec()
        if result == QMessageBox.StandardButton.Yes:
            self.debugMode = True
        else:
            self.debugMode = False
        return self.qptDlg

    def setupDlgCfg(self, dlg: Union[QDialog, Namespace]) -> NamedTuple:
        """Organizes the configuration according to its origin (dialog or headless).
        Args:
            dlg: A Dialog object or a Namespace containing te interface info
        Returns:
            dlgCfg: A NamedTuple with necessary configurations to run the export
        """
        _dlgCfg = namedtuple(
            "dlgCfg",
            [
                "instance",
                "productType",
                "jsonFilePaths",
                "exportFolder",
                "sap",
                "username",
                "password",
                "token",
                "exportTiff",
                "exportTiffWithoutGrid",
                "disableAdditionalMasks",
            ],
        )
        # Credenciais do SAP (não do banco): no QGIS vêm da janela de login
        # (modules/sap/loginDialog.py), na hora em que a carta precisa delas.
        if isinstance(dlg, QDialog):
            dlgCfg = _dlgCfg(
                "qgis",
                dlg.productType.currentText(),
                dlg.jsonConfigs.splitFilePaths(dlg.jsonConfigs.filePath()),
                Path(dlg.exportFolder.filePath()),
                None,
                None,
                None,
                None,
                dlg.checkBoxExportGeotiff.isChecked(),
                dlg.checkBoxExportGeotiffWithoutGrid.isChecked(),
                dlg.checkBoxDisableAdditionalMasks.isChecked(),
            )
        elif isinstance(dlg, Namespace):
            dlgCfg = _dlgCfg(
                "headless",
                dlg.tipo,
                [Path(x) for x in dlg.json],
                Path(dlg.exportFolder),
                getattr(dlg, "sap", None),
                getattr(dlg, "username", None),
                getattr(dlg, "password", None),
                getattr(dlg, "token", None),
                dlg.exportTiff,
                dlg.exportTiffWithoutGrid,
                getattr(dlg, "disableAdditionalMasks", False),
            )
        return dlgCfg

    def getProductType(self, comboBoxDisplayString: str) -> Tuple[str, str, str, str]:
        """Gets the product type and its string representation
        Args:
            productType: The product type in format lower_case or Upper Case
        Returns:
            A tuple with the product type, product name, product version and version folder
        """
        *strList, productVersion = comboBoxDisplayString.split(" ")
        productType = " ".join(strList)
        versionFolder = productVersion.replace(".", "_")
        if productType == "Carta Ortoimagem":
            return "orthoMap", productType, productVersion, versionFolder
        if productType == "Carta Topográfica":
            return "topoMap", productType, productVersion, versionFolder
        if productType == "Carta Ortoimagem SARP":
            return "omMap", "Carta Especial", productVersion, versionFolder
        if productType == "Carta Ortoimagem Militar":
            return (
                "militaryOrthoMap",
                "Carta Ortoimagem Militar",
                productVersion,
                versionFolder,
            )
        if productType == "Carta Topográfica Militar":
            return (
                "militaryTopoMap",
                "Carta Topográfica Militar",
                productVersion,
                versionFolder,
            )

    def unload(self):
        """Unloads the Controller. It's called when the plugin is uninstalled or reloaded"""
        CompositionSingleton.reset()
        ExporterSingleton.reset()
        sessaoSap.encerrar()
        self.builders = dict()

    def getProductBuilder(
        self, productType: str, versionFolder: str
    ) -> Union[OrthoMapBuilder, TopoMapBuilder, OmMapBuilder]:
        """Gets a builder for the desired product and stores it in self.builders;
        Args:
            productType (str): product type
        Returns:
            A builder for the desired product type
        """
        if productType == "orthoMap" and productType not in self.builders:
            self.builders.update(
                {
                    productType: OrthoMapBuilder(
                        componentFactory=ComponentFactory(), versionFolder=versionFolder
                    )
                }
            )
        elif productType == "topoMap" and productType not in self.builders:
            self.builders.update(
                {
                    productType: TopoMapBuilder(
                        componentFactory=ComponentFactory(),
                        versionFolder=versionFolder,
                    ),
                }
            )
        elif productType == "omMap" and productType not in self.builders:
            self.builders.update(
                {
                    productType: OmMapBuilder(
                        componentFactory=ComponentFactory(), versionFolder=versionFolder
                    )
                }
            )
        elif productType == "militaryOrthoMap" and productType not in self.builders:
            self.builders.update(
                {
                    productType: MilitaryOrthoMapBuilder(
                        componentFactory=ComponentFactory(), versionFolder=versionFolder
                    )
                }
            )
        elif productType == "militaryTopoMap" and productType not in self.builders:
            self.builders.update(
                {
                    productType: MilitaryTopoMapBuilder(
                        componentFactory=ComponentFactory(), versionFolder=versionFolder
                    )
                }
            )
        return self.builders.get(productType)

    def getExporter(
        self, dlg: NamedTuple, data: dict, debugMode: bool
    ) -> ExporterSingleton:
        """Sets up the exporter configuration and returns it
        Args:
            dlg (NamedTuple): Configuration details from the plugin window or cmd
            data (dict): current map info
            debugMode (bool): Debug flag
        Returns:
            An exporter singleton
        """
        self.exporter.setParams(dlg, data, debugMode)
        return self.exporter

    def run(self):
        # TODO: run in a different thread
        # TODO: better layers / composition cleanup
        """Runs the specified MapBuilder according to dlg / json preferences"""
        dlgCfg = self.setupDlgCfg(self.dlg)
        productType, productName, productVersion, versionFolder = self.getProductType(
            dlgCfg.productType
        )
        builder = None
        is_headless = dlgCfg.instance == "headless"
        if self.debugMode:
            logger.warning(
                "debugMode ligado (há um arquivo .env na raiz do plugin): a validação do JSON e a exportação de PDF/GeoTIFF serão PULADAS (modo de geração de QPT)."
            )
        if Qgis.QGIS_VERSION_INT < 40000:
            if is_headless:
                logger.error(
                    "Exportação disponível apenas no QGIS 4.0 ou superior."
                )
            else:
                QMessageBox.warning(
                    self.dlg,
                    "Erro",
                    "Exportação disponível apenas no QGIS 4.0 ou superior.",
                )
            return
        MapBuilderUtils().cleanProject(self.debugMode)
        if dlgCfg.jsonFilePaths == []:
            if is_headless:
                logger.error(
                    "Não foi inserido um arquivo ou pasta de JSON para produto solicitado."
                )
            else:
                QMessageBox.warning(
                    self.dlg,
                    "Erro",
                    f"Não foi inserido um arquivo ou pasta de JSON para produto solicitado.",
                )
            return
        if dlgCfg.exportFolder == "":
            if is_headless:
                logger.error("Não foi inserida uma pasta de saída para o produto solicitado.")
            else:
                QMessageBox.warning(
                    self.dlg,
                    "Erro",
                    f"Não foi inserida uma pasta de saída para o produto solicitado.",
                )
            return
        if not is_headless and "Carta Ortoimagem SARP" in dlgCfg.productType:
            self.qptDlg()
        exportResult, exportMessage = False, ""
        successCount = 0
        # Uma FonteSap por fonte do JSON nesta execução: o lote de folhas da
        # mesma base pergunta ao SAP uma vez pela atividade e pelas classes.
        fontes = {}
        for jsonPath in dlgCfg.jsonFilePaths:
            self.setColorPalette()
            jsonData = self.readJson(jsonPath)
            if "tipo_produto" not in jsonData:
                if is_headless:
                    logger.error(
                        "A chave tipo_produto não foi encontrada no json de entrada, ignorando produto."
                    )
                else:
                    QMessageBox.warning(
                        self.dlg,
                        "Erro",
                        f"A chave tipo_produto não foi encontrada no json de entrada {jsonPath}, ignorando produto."
                        "Adicione a chave e tente novamente.",
                    )
                exportResult = False
                continue
            # O bloco `banco` saiu (SAP 3.0): recusa com o motivo, antes da
            # lista de chaves faltantes, que só diria "falta fonte".
            fonteError = jsonStructure.validate_fonte(jsonData)
            if fonteError != "":
                self._reportError(is_headless, f"{fonteError} ({jsonPath})")
                exportResult = False
                continue
            if not self.debugMode and not jsonStructure.validate_dict(
                jsonData, product_type=jsonData["tipo_produto"]
            ):
                if "licenca_produto" in jsonData and jsonData[
                    "licenca_produto"
                ] not in ["CC-BY-SA 4.0", "CC-BY-NC-SA 4.0"]:
                    if is_headless:
                        logger.error(
                            """Licença inválida no json. Os únicos valores possíveis aceitos são "CC-BY-SA 4.0" ou "CC-BY-NC-SA 4.0" """
                        )
                    else:
                        QMessageBox.warning(
                            self.dlg,
                            "Erro",
                            """Licença inválida no json. Os únicos valores possíveis aceitos são "CC-BY-SA 4.0" ou "CC-BY-NC-SA 4.0" """
                            "Corrija o json e tente novamente.",
                        )
                missingKeySet = jsonStructure.find_missing_required_keys_on_dict(
                    jsonData, product_type=jsonData["tipo_produto"]
                )
                missingKeyText = ",".join(list(missingKeySet))
                if is_headless:
                    logger.error(
                        "Há erros de validação no json de entrada. Faltam as seguintes chaves obrigatórias: %s.",
                        missingKeyText,
                    )
                else:
                    QMessageBox.warning(
                        self.dlg,
                        "Erro",
                        f"Há erros de validação no json de entrada. Faltam as seguintes chaves obrigatórias: {missingKeyText}. "
                        "Corrija o json e tente novamente.",
                    )
                exportResult = False
                continue
            filePathError = jsonStructure.validate_file_paths(jsonData)
            if filePathError != "":
                if is_headless:
                    logger.error("Erro no arquivo do diagrama de elevação.")
                else:
                    QMessageBox.warning(
                        self.dlg,
                        "Erro",
                        f"Erro: {filePathError}" "",
                    )
                exportResult = False
                continue
            internationalError = jsonStructure.validate_international_territory(jsonData)
            if internationalError != "":
                if is_headless:
                    logger.error("Erro: %s", internationalError)
                else:
                    QMessageBox.warning(
                        self.dlg,
                        "Erro",
                        f"Erro: {internationalError}",
                    )
                exportResult = False
                continue
            if (
                productName != "Carta Especial"
                and productName != jsonData["tipo_produto"]
            ):
                if is_headless:
                    logger.error(
                        "O tipo de produto escolhido na interface não corresponde à chave tipo_produto informada no arquivo json, ignorando produto."
                    )
                else:
                    QMessageBox.warning(
                        self.dlg,
                        "Erro",
                        f"O tipo de produto escolhido na interface não corresponde à chave tipo_produto informada no arquivo json {jsonPath}, ignorando produto. "
                        "Escolha corretamente o produto ou altere o json de entrada e tente novamente.",
                    )
                exportResult = False
                continue
            if (
                "versao_produto" in jsonData
                and productVersion != jsonData["versao_produto"]
            ):
                if is_headless:
                    logger.error(
                        "O tipo de produto escolhido na interface não corresponde à chave tipo_produto informada no arquivo json, ignorando produto."
                    )
                else:
                    QMessageBox.warning(
                        self.dlg,
                        "Erro",
                        f"O tipo de produto escolhido na interface não corresponde à chave versao_produto informada no arquivo json {jsonPath}, ignorando produto. "
                        "Escolha corretamente o produto ou altere o json de entrada e tente novamente.",
                    )
                exportResult = False
                continue
            jsonData.update(
                {
                    "productType": productType,
                    "productName": productName,
                    "productVersion": productVersion,
                    "versionFolder": versionFolder,
                }
            )
            mapExtentsLyr, mapExtentsFeat = self.getComplementaryData(jsonData)
            connection = None
            if productType != "omMap":
                # A carta lê só pelo SAP (provedor dsgversioning): o clone da
                # atividade em execução da pessoa, se for desta fonte, ou a
                # base só leitura (modules/sap/fonte.py).
                try:
                    connection = self.getFonte(jsonData, dlgCfg, fontes)
                except Exception as e:
                    self._reportError(
                        is_headless,
                        f"Sem acesso à base versionada do SAP, ignorando produto ({jsonPath}): {e}",
                    )
                    exportResult = False
                    continue
                if connection is None:
                    self._reportError(
                        is_headless,
                        "Login no SAP cancelado: a carta não tem de onde ler as camadas.",
                    )
                    exportResult = False
                    continue
                modelError = connection.conferirModelo(jsonData["tipo_produto"])
                if modelError != "":
                    self._reportError(
                        is_headless, f"{modelError} Ignorando produto ({jsonPath})."
                    )
                    exportResult = False
                    continue
            imageError = jsonStructure.validate_rasters_against_extents(
                frameLyr=mapExtentsLyr, input_dict=jsonData
            )
            if imageError != "":
                if is_headless:
                    logger.error("Erro: %s", imageError)
                else:
                    QMessageBox.warning(
                        self.dlg,
                        "Erro",
                        f"Erro: {imageError}" "",
                    )
                exportResult = False
                continue

            builder = self.getProductBuilder(productType, versionFolder)
            # builder.removeLayers(False)
            composition = self.compositions.getComposition(jsonData).clone()
            # Na 1:2.000 só o km cheio múltiplo de 2 km leva número, e a folha pode não ter nenhum
            if (
                productType != "omMap"
                and jsonData["scale"] != 2
                and not self.validate_numeric_grid(connection, mapExtentsFeat)
            ):
                self._reportError(
                    is_headless,
                    "A camada edicao_grid_numerico_p não tem feição na folha. Gere o grid numérico e tente novamente.",
                )
                exportResult = False
                continue
            # Build components
            builder.setParams(
                jsonData,
                self.defaults,
                connection,
                composition,
                mapExtentsFeat,
                mapExtentsLyr,
            )
            builder.disableAdditionalMasks = dlgCfg.disableAdditionalMasks
            try:
                builder.run(self.debugMode)
                exporter = self.getExporter(dlgCfg, jsonData, self.debugMode)
                exportResult, exportMessage = exporter.export(composition)
                if exportResult:
                    successCount += 1
            except Exception as e:
                exportResult = False
                exportMessage = f"{type(e).__name__}: {e}"
                logger.exception("[export] falha ao construir ou exportar carta")
            finally:
                builder.removeLayers(self.debugMode)

        messageType = "Informação"
        if not builder:
            if dlgCfg.instance == "headless":
                logger.warning("Não há cartas a serem exportadas")
                return
            QMessageBox.warning(
                self.dlg, messageType, "Não há cartas a serem exportadas"
            )
            return
        builder.cleanProject(self.debugMode)
        total = len(dlgCfg.jsonFilePaths)
        allOk = successCount == total
        messageType = "Informação" if allOk else "Erro"
        msg = f"Exportação finalizada: {successCount}/{total} produto(s) com sucesso."
        if not allOk and exportMessage:
            msg += f" Último erro: {exportMessage}"
        if dlgCfg.instance == "headless":
            (logger.info if allOk else logger.warning)(msg)
            return
        QMessageBox.warning(self.dlg, messageType, msg)

    def _reportError(self, is_headless: bool, message: str):
        if is_headless:
            logger.error("%s", message)
        else:
            QMessageBox.warning(self.dlg, "Erro", message)

    def getSessao(self, dlgCfg):
        """A sessão do SAP: no QGIS, a janela de login (ou a sessão do SAP
        Operador conectado ao mesmo servidor); sem interface, --sap com
        --token ou --login/--senha. None quando a pessoa cancela o login."""
        if dlgCfg.instance != "headless":
            from ..modules.sap.loginDialog import garantirSessao

            return garantirSessao(self.dlg)
        atual = sessaoSap.atual()
        if atual is not None:
            return atual
        if not dlgCfg.sap:
            raise ErroSap(
                "Informe o servidor do SAP (--sap http://servidor:porta) e o login (--login/--senha) "
                "ou o token (--token)."
            )
        if dlgCfg.token:
            return sessaoSap.definir(SessaoSap.deToken(dlgCfg.sap, dlgCfg.token))
        if not (dlgCfg.username and dlgCfg.password):
            raise ErroSap("Informe o login do SAP (--login/--senha) ou o token (--token).")
        return sessaoSap.definir(
            SessaoSap.entrar(dlgCfg.sap, dlgCfg.username, dlgCfg.password)
        )

    def getFonte(self, jsonData: dict, dlgCfg, fontes: dict):
        """FonteSap do bloco `fonte` do JSON (uma por fonte nesta execução), ou
        None sem sessão. Sem interface lê sempre a base só leitura."""
        sessao = self.getSessao(dlgCfg)
        if sessao is None:
            return None
        fonte = jsonData.get("fonte") or {}
        chave = (
            sessao.servidor,
            str(fonte.get("repo_id")),
            str(fonte.get("dado_producao_id")),
        )
        if chave not in fontes:
            fontes[chave] = FonteSap(
                sessao, fonte, usarAtividade=dlgCfg.instance != "headless"
            )
        return fontes[chave]

    def validate_numeric_grid(self, fonte: FonteSap, mapAreaFeature: QgsFeature) -> bool:
        """Há grid numérico na folha? Um pedido por área com limite 1, e não a
        contagem da classe inteira (que aprovava a folha sem grid quando outra
        folha da base tinha)."""
        return fonte.temFeicaoNaFolha(
            "edgv", "edicao_grid_numerico_p", QgsFeature(mapAreaFeature).geometry()
        )
