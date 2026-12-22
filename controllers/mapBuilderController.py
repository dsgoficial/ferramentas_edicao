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
from types import SimpleNamespace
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
    QgsDataSourceUri,
)
from qgis.gui import QgisInterface
from qgis.PyQt.QtWidgets import QDialog, QMessageBox

from ..config import jsonStructure
from ..config.configDefaults import ConfigDefaults
from ..factories.compositionSingleton import CompositionSingleton
# origem: branch qgis4, controllers/mapBuilderController.py (o ConnectionSingleton do modo banco)
from ..factories.connectionSingleton import ConnectionSingleton
from ..factories.exporterSingleton import ExporterSingleton
from ..factories.militaryOrthoMapBuilder import MilitaryOrthoMapBuilder
from ..factories.militaryTopoMapBuilder import MilitaryTopoMapBuilder
from ..factories.mapBuilderUtils import MapBuilderUtils
from ..factories.omMapbuilder import OmMapBuilder
from ..factories.orthoMapBuilder import OrthoMapBuilder
from ..factories.topoMapBuilder import TopoMapBuilder
from ..modules.mapBuilder.factories.componentFactory import ComponentFactory
from ..modules.mapBuilder.factories.gridFactory.gridFactory import GridFactory
from ..modules.sap import produtos as produtosSap
from ..modules.sap import sessao as sessaoSap
from ..modules.sap.fonte import FonteSap, atividadeEmExecucao, escolherRepositorio
from ..modules.sap.sessao import ErroSap, SessaoSap
from ..modules.sap.tarefa import (
    ConducaoEmSegundoPlano,
    ExportacaoCancelada,
    Pedido,
    executarNaLinha,
)
from .mapBuilderControllerUtils import MapBuildControllerUtils

# Os dois modos da exportação (2.5.0, decisão do chefe da DGEO de 2026-12-05):
# BANCO, o JSON de edição em arquivo com o bloco `banco` e o PostGIS com o login
# digitado (o modo da qgis4, sem login no SAP); SAP, sem arquivo, as folhas
# marcadas na aba "Produtos do SAP 3.0" (ou --sap --uuid/--lote no standalone),
# com o JSON e o dado vindos do SAP 3.0.
MODO_BANCO = "banco"
MODO_SAP = "sap"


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
        self.conn = ConnectionSingleton()
        self.compositions = CompositionSingleton(defaults)
        self.debugMode = (Path(__file__).parent.parent / ".env").exists()
        self.exporter = ExporterSingleton()
        self.builders = dict()
        # Modo SAP: [{folha, uuid, ok, mensagens, origem}] da última exportação,
        # uma linha por folha marcada (o relatório do fim). None no modo banco.
        self.relatorioSap = None
        self._itemAtual = None
        # Modo SAP no QGIS: o lote roda em segundo plano (modules/sap/tarefa.py).
        # `progresso` é (feitas, total, rótulo da folha), lido pela janela de
        # progresso; `canceladaSap` diz se a pessoa cancelou o último lote.
        self.emSegundoPlano = True
        self._conducao = None
        self.progresso = (0, 0, "")
        self.canceladaSap = False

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
                "modo",
                "productType",
                "jsonFilePaths",
                "exportFolder",
                "username",
                "password",
                "sap",
                "sapUsername",
                "sapPassword",
                "token",
                "folhasSap",
                "loteSap",
                "exportTiff",
                "exportTiffWithoutGrid",
                "disableAdditionalMasks",
            ],
        )
        # Modo banco: `username`/`password` são do BANCO (os campos do diálogo, como
        # na qgis4, ou -l/-s do standalone) e ficam só em memória. Modo SAP: no QGIS
        # a sessão é a da aba "Produtos do SAP 3.0" (ou a do SAP Operador); sem
        # interface, --sap com o login por variável de ambiente ou prompt.
        if isinstance(dlg, QDialog):
            modo = dlg.modoAtual() if hasattr(dlg, "modoAtual") else MODO_BANCO
            dlgCfg = _dlgCfg(
                "qgis",
                modo,
                dlg.productType.currentText(),
                dlg.jsonConfigs.splitFilePaths(dlg.jsonConfigs.filePath()),
                Path(dlg.exportFolder.filePath()),
                dlg.username.text(),
                dlg.password.text(),
                None,
                None,
                None,
                None,
                dlg.folhasMarcadas() if modo == MODO_SAP else [],
                None,
                dlg.checkBoxExportGeotiff.isChecked(),
                dlg.checkBoxExportGeotiffWithoutGrid.isChecked(),
                dlg.checkBoxDisableAdditionalMasks.isChecked(),
            )
        elif isinstance(dlg, Namespace):
            modo = MODO_SAP if getattr(dlg, "sap", None) is not None else MODO_BANCO
            dlgCfg = _dlgCfg(
                "headless",
                modo,
                dlg.tipo,
                [Path(x) for x in (dlg.json or [])],
                Path(dlg.exportFolder),
                getattr(dlg, "username", None),
                getattr(dlg, "password", None),
                getattr(dlg, "sap", None),
                getattr(dlg, "sapUsername", None),
                getattr(dlg, "sapPassword", None),
                getattr(dlg, "token", None),
                [{"uuid_versao": u} for u in (getattr(dlg, "uuid", None) or [])],
                getattr(dlg, "lote", None),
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
        ConnectionSingleton.reset()
        ExporterSingleton.reset()
        if self._conducao is not None:
            self._conducao.cancelar()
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
        # TODO: better layers / composition cleanup
        """Runs the specified MapBuilder according to dlg / json preferences.

        Two modes (2.5.0): BANCO, the JSON files with the `banco` block and the PostGIS
        login of the dialog (the qgis4 mode); SAP, no file, the sheets marked in the
        "Produtos do SAP 3.0" tab (or --sap --uuid/--lote in the standalone), with the
        JSON and the data from the SAP 3.0. In the SAP mode a sheet that fails does not
        stop the others: each sheet ends in `self.relatorioSap`, which is returned and
        shown at the end.

        No QGIS, o modo SAP roda em segundo plano (decisão do chefe da DGEO de
        2026-12-05): cada pedido ao SAP numa QgsTask, a carta de cada folha na linha
        principal entre um pedido e outro, com progresso e cancelamento, e o run
        volta na hora (None); o relatório aparece no fim. Sem interface (standalone,
        CLI, provas) e no modo banco, os mesmos passos rodam na linha de quem chama, e
        o run devolve o relatório como antes."""
        if self._conducao is not None and self._conducao.ativa():
            QMessageBox.information(
                self.dlg, "Informação", "Já há uma exportação pelo SAP 3.0 em andamento."
            )
            return None
        dlgCfg = self.setupDlgCfg(self.dlg)
        passos = self._passosDaExportacao(dlgCfg)
        if (
            dlgCfg.modo == MODO_SAP
            and dlgCfg.instance != "headless"
            and self.emSegundoPlano
        ):
            self._conducao = ConducaoEmSegundoPlano(
                passos,
                "Exportação pelo SAP 3.0",
                lambda: self.progresso,
                self._loteTerminou,
                self.dlg,
            )
            self._conducao.iniciar()
            return None
        return executarNaLinha(passos)

    def _loteTerminou(self, relatorio, erro):
        """Fim do lote em segundo plano (linha principal): o relatório, ou o erro que
        derrubou o lote antes dele."""
        if erro is not None:
            logger.error("[export] o lote do SAP caiu: %s: %s", type(erro).__name__, erro)
            QMessageBox.warning(
                self.dlg, "Erro", f"A exportação pelo SAP parou: {type(erro).__name__}: {erro}"
            )
            return
        if relatorio:
            # Sem folha no relatório (nenhuma marcada, login cancelado), o motivo
            # já foi dito numa janela própria.
            self.mostrarRelatorioSap(False)

    def _passosDaExportacao(self, dlgCfg):
        """Os passos da exportação (gerador de `Pedido`); o `return` é o do run."""
        modoSap = dlgCfg.modo == MODO_SAP
        origem = jsonStructure.ORIGEM_SAP if modoSap else jsonStructure.ORIGEM_ARQUIVO
        if not modoSap:
            productType, productName, productVersion, versionFolder = self.getProductType(
                dlgCfg.productType
            )
        builder = None
        is_headless = dlgCfg.instance == "headless"
        self.relatorioSap = [] if modoSap else None
        self.canceladaSap = False
        self._itemAtual = None
        if self.debugMode:
            logger.warning(
                "debugMode ligado (há um arquivo .env na raiz do plugin): a validação do JSON e a exportação de PDF/GeoTIFF serão PULADAS (modo de geração de QPT)."
            )
        if Qgis.QGIS_VERSION_INT < 40000:
            self._reportError(
                is_headless, "Exportação disponível apenas no QGIS 4.0 ou superior."
            )
            return self.relatorioSap
        MapBuilderUtils().cleanProject(self.debugMode)
        if modoSap:
            entradas = self.entradasDoSap(dlgCfg)
            if entradas is None:
                return self.relatorioSap
        else:
            if dlgCfg.jsonFilePaths == []:
                self._reportError(
                    is_headless,
                    "Não foi inserido um arquivo ou pasta de JSON para produto solicitado.",
                )
                return
            entradas = [
                (jsonPath, None, (lambda caminho=jsonPath: self.readJson(caminho)))
                for jsonPath in dlgCfg.jsonFilePaths
            ]
        if dlgCfg.exportFolder == "":
            self._reportError(
                is_headless, "Não foi inserida uma pasta de saída para o produto solicitado."
            )
            return self.relatorioSap
        if (
            not is_headless
            and not modoSap
            and "Carta Ortoimagem SARP" in dlgCfg.productType
        ):
            self.qptDlg()
        # Modo SAP: uma FonteSap por repositório lido nesta execução (o clone da
        # atividade ou a base): o lote de folhas da mesma base pergunta ao SAP uma
        # vez pela atividade e pelas classes.
        ctx = SimpleNamespace(
            dlgCfg=dlgCfg,
            is_headless=is_headless,
            modoSap=modoSap,
            origem=origem,
            fontes={},
            tipos=None if modoSap else (productType, productName, productVersion, versionFolder),
            exportResult=False,
            exportMessage="",
            successCount=0,
            builder=None,
        )
        total = len(entradas)
        for indice, (jsonPath, folhaSap, carregar) in enumerate(entradas):
            self.progresso = (indice, total, str(jsonPath) if modoSap else Path(str(jsonPath)).name)
            try:
                yield from self._exportarFolha(ctx, jsonPath, folhaSap, carregar)
            except ExportacaoCancelada:
                self._cancelarRestantes(entradas[indice + 1:])
                break
            except Exception as e:
                # Modo SAP: o erro inesperado de uma folha fica na linha dela e as
                # outras seguem; no modo banco sobe, como na qgis4.
                if not modoSap:
                    raise
                logger.exception("[export] falha inesperada na folha %s", jsonPath)
                self._reportError(is_headless, f"Erro inesperado na folha: {type(e).__name__}: {e}")
        self.progresso = (total, total, "")
        builder = ctx.builder
        exportMessage = ctx.exportMessage
        successCount = ctx.successCount
        self._itemAtual = None

        if modoSap:
            if builder:
                builder.cleanProject(self.debugMode)
            if self._conducao is None or self._conducao.terminado:
                # Na linha de quem chama; em segundo plano, o relatório sai no fim do
                # lote (_loteTerminou), depois de fechar a janela de progresso.
                self.mostrarRelatorioSap(is_headless)
            return self.relatorioSap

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

    def _exportarFolha(self, ctx, jsonPath, folhaSap, carregar):
        """Os passos de UMA folha (gerador de `Pedido`, ver modules/sap/tarefa.py).
        Cada pedido ao SAP (o JSON, a atividade em execução, o modelo da base, o grid
        numérico na folha) sai como `Pedido` e volta com a resposta (ou o erro);
        `return` é o `continue` do laço do run. O modo banco não pede nada."""
        dlgCfg, is_headless, modoSap, origem, fontes = (
            ctx.dlgCfg, ctx.is_headless, ctx.modoSap, ctx.origem, ctx.fontes
        )
        if not modoSap:
            productType, productName, productVersion, versionFolder = ctx.tipos
        self._itemAtual = None
        if modoSap:
            self._itemAtual = {
                "folha": str(jsonPath),
                "uuid": (folhaSap or {}).get("uuid_versao"),
                "ok": False,
                "mensagens": [],
                "origem": None,
            }
            self.relatorioSap.append(self._itemAtual)
        self.setColorPalette()
        if modoSap:
            # O JSON vem do SAP, em memória; folha sem metadado ou com erro fica
            # no relatório e as outras seguem.
            try:
                jsonData = yield Pedido("Lendo o JSON de edição da folha no SAP", carregar)
            except (produtosSap.ErroProduto, ErroSap) as e:
                self._reportError(
                    is_headless, f"O JSON de edição não saiu do SAP: {e}"
                )
                return
            except Exception as e:
                self._reportError(
                    is_headless,
                    f"O JSON de edição não saiu do SAP: {type(e).__name__}: {e}",
                )
                return
        else:
            jsonData = carregar()
        if "tipo_produto" not in jsonData:
            self._reportError(
                is_headless,
                f"A chave tipo_produto não foi encontrada no json de entrada {jsonPath}, ignorando produto."
                "Adicione a chave e tente novamente.",
                "A chave tipo_produto não foi encontrada no json de entrada, ignorando produto.",
            )
            ctx.exportResult = False
            return
        if modoSap:
            # No modo SAP não há combo: o produto é o do JSON de cada folha.
            tipos = self.getProductType(
                f"{jsonData.get('tipo_produto')} {jsonData.get('versao_produto')}"
            )
            if tipos is None:
                self._reportError(
                    is_headless,
                    f"O produto {jsonData.get('tipo_produto')} {jsonData.get('versao_produto')} "
                    "do JSON de edição não é exportado por este plugin.",
                )
                ctx.exportResult = False
                return
            productType, productName, productVersion, versionFolder = tipos
            # O bloco `banco` não vale no JSON do SAP: recusa com o motivo,
            # antes da lista de chaves faltantes, que só diria "falta fonte".
            fonteError = jsonStructure.validate_fonte(jsonData)
            if fonteError != "":
                self._reportError(is_headless, f"{fonteError} ({jsonPath})")
                ctx.exportResult = False
                return
        else:
            # O bloco `fonte` só vem do SAP 3.0, sem arquivo: em arquivo, recusa
            # e manda para a aba "Produtos do SAP 3.0".
            arquivoError = jsonStructure.validate_arquivo(jsonData)
            if arquivoError != "":
                self._reportError(is_headless, f"{arquivoError} ({jsonPath})")
                ctx.exportResult = False
                return
        # Nos dois modos: licença presente fora das aceitas sairia com o quadro
        # de direitos padrão, ou seja, a licença errada impressa na folha.
        licencaError = jsonStructure.validate_licenca(jsonData)
        if licencaError != "":
            self._reportError(is_headless, f"{licencaError} ({jsonPath})")
            ctx.exportResult = False
            return
        if not self.debugMode and not jsonStructure.validate_dict(
            jsonData, product_type=jsonData["tipo_produto"], origem=origem
        ):
            missingKeySet = jsonStructure.find_missing_required_keys_on_dict(
                jsonData, product_type=jsonData["tipo_produto"], origem=origem
            )
            missingKeyText = ",".join(list(missingKeySet))
            self._reportError(
                is_headless,
                f"Há erros de validação no json de entrada. Faltam as seguintes chaves obrigatórias: {missingKeyText}. "
                "Corrija o json e tente novamente.",
                f"Há erros de validação no json de entrada. Faltam as seguintes chaves obrigatórias: {missingKeyText}.",
            )
            ctx.exportResult = False
            return
        filePathError = jsonStructure.validate_file_paths(jsonData)
        if filePathError != "":
            self._reportError(
                is_headless,
                f"Erro: {filePathError}" "",
                "Erro no arquivo do diagrama de elevação." if not modoSap else f"Erro: {filePathError}",
            )
            ctx.exportResult = False
            return
        internationalError = jsonStructure.validate_international_territory(jsonData)
        if internationalError != "":
            self._reportError(is_headless, f"Erro: {internationalError}")
            ctx.exportResult = False
            return
        if (
            productName != "Carta Especial"
            and productName != jsonData["tipo_produto"]
        ):
            self._reportError(
                is_headless,
                f"O tipo de produto escolhido na interface não corresponde à chave tipo_produto informada no arquivo json {jsonPath}, ignorando produto. "
                "Escolha corretamente o produto ou altere o json de entrada e tente novamente.",
                "O tipo de produto escolhido na interface não corresponde à chave tipo_produto informada no arquivo json, ignorando produto.",
            )
            ctx.exportResult = False
            return
        if (
            "versao_produto" in jsonData
            and productVersion != jsonData["versao_produto"]
        ):
            self._reportError(
                is_headless,
                f"O tipo de produto escolhido na interface não corresponde à chave versao_produto informada no arquivo json {jsonPath}, ignorando produto. "
                "Escolha corretamente o produto ou altere o json de entrada e tente novamente.",
                "O tipo de produto escolhido na interface não corresponde à chave tipo_produto informada no arquivo json, ignorando produto.",
            )
            ctx.exportResult = False
            return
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
        if productType != "omMap" and modoSap:
            # A carta lê só pelo SAP (provedor dsgversioning): o clone da
            # atividade em execução da pessoa, se for desta fonte e a UT cobrir
            # a folha, ou a base só leitura (modules/sap/fonte.py).
            try:
                if dlgCfg.instance != "headless" and "__emExecucao__" not in fontes:
                    sessao = self.getSessao(dlgCfg)
                    if sessao is not None:
                        fontes["__emExecucao__"] = yield Pedido(
                            "Lendo a sua atividade em execução no SAP",
                            (lambda sessao=sessao: atividadeEmExecucao(sessao)),
                        )
                connection = self.getFonte(
                    jsonData, dlgCfg, fontes, QgsFeature(mapExtentsFeat).geometry()
                )
            except Exception as e:
                self._reportError(
                    is_headless,
                    f"Sem acesso à base versionada do SAP, ignorando produto ({jsonPath}): {e}",
                )
                ctx.exportResult = False
                return
            if connection is None:
                self._reportError(
                    is_headless,
                    "Login no SAP cancelado: a carta não tem de onde ler as camadas.",
                )
                ctx.exportResult = False
                return
            if self._itemAtual is not None:
                self._itemAtual["origem"] = connection.descricaoDaOrigem()
            modelError = yield Pedido(
                "Conferindo o modelo da base no SAP",
                (lambda fonte=connection, tipo=jsonData["tipo_produto"]: fonte.conferirModelo(tipo)),
            )
            if modelError != "":
                self._reportError(
                    is_headless, f"{modelError} Ignorando produto ({jsonPath})."
                )
                ctx.exportResult = False
                return
        elif productType != "omMap":
            # origem: branch qgis4, controllers/mapBuilderController.py (teste de
            # credencial e conferência da versão do banco pelo DbFactory do DsgTools)
            try:
                abstractDb = self.getAbstractDb(jsonData, dlgCfg)
            except Exception:
                self._reportError(
                    is_headless,
                    f"Conexão inválida com o banco de dados, ignorando produto. "
                    "Verifique as configurações de conexão no json e as informações de usuário e senha e tente novamente.",
                    "Conexão inválida com o banco de dados. Verifique as configurações de conexão no json e as informações de usuário e senha.",
                )
                ctx.exportResult = False
                return
            if not self.validateProductTypeAgainstDatabaseMetadata(
                abstractDb, jsonData
            ):
                self._reportError(
                    is_headless,
                    f"O tipo de produto em exportação não corresponde ao produto com a modelagem de banco de dados adequada, ignorando produto. "
                    "Escolha corretamente o produto ou altere o json de entrada e tente novamente.",
                    "O tipo de produto em exportação não corresponde ao produto com a modelagem de banco de dados adequada.",
                )
                ctx.exportResult = False
                return
            del abstractDb
        imageError = jsonStructure.validate_rasters_against_extents(
            frameLyr=mapExtentsLyr, input_dict=jsonData
        )
        if imageError != "":
            self._reportError(is_headless, f"Erro: {imageError}" "")
            ctx.exportResult = False
            return

        if modoSap:
            # A carta (camadas no projeto, layout, PDF) é montada na linha principal;
            # o passo deixa o laço de eventos girar antes, para o progresso e o
            # cancelamento (tarefa.py).
            yield Pedido("Montando e exportando a carta", None)
        builder = ctx.builder = self.getProductBuilder(productType, versionFolder)
        # builder.removeLayers(False)
        composition = self.compositions.getComposition(jsonData).clone()
        if not modoSap:
            # origem: branch qgis4, controllers/mapBuilderController.py (a URI do
            # PostGIS do bloco banco, com a credencial digitada só em memória)
            connection = (
                self.conn.getConnection(
                    jsonData.get("banco"), dlgCfg.username, dlgCfg.password
                )
                if productType != "omMap"
                else None
            )
        # Na 1:2.000 só o km cheio múltiplo de 2 km leva número, e a folha pode não ter nenhum
        temGrid = True
        if productType != "omMap" and jsonData["scale"] != 2:
            if modoSap:
                temGrid = yield Pedido(
                    "Conferindo o grid numérico na folha",
                    (
                        lambda fonte=connection, feicao=QgsFeature(mapExtentsFeat): self.validate_numeric_grid(
                            fonte, feicao
                        )
                    ),
                )
            else:
                temGrid = self.validate_numeric_grid(connection, mapExtentsFeat)
        if not temGrid:
            self._reportError(
                is_headless,
                "A camada edicao_grid_numerico_p não tem feição na folha. Gere o grid numérico e tente novamente."
                if modoSap
                else "A camada edicao_grid_numerico_p está vazia. Gere o grid numérico e tente novamente.",
            )
            ctx.exportResult = False
            return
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
            ctx.exportResult, ctx.exportMessage = exporter.export(
                composition, mapExtentsFeat.geometry()
            )
            if ctx.exportResult:
                ctx.successCount += 1
                if self._itemAtual is not None:
                    self._itemAtual["ok"] = True
            elif self._itemAtual is not None:
                self._itemAtual["mensagens"].append(
                    ctx.exportMessage or "A exportação não gerou a carta."
                )
        except Exception as e:
            ctx.exportResult = False
            ctx.exportMessage = f"{type(e).__name__}: {e}"
            logger.exception("[export] falha ao construir ou exportar carta")
            if self._itemAtual is not None:
                self._itemAtual["mensagens"].append(ctx.exportMessage)
        finally:
            builder.removeLayers(self.debugMode)

    def _cancelarRestantes(self, restantes):
        """A pessoa cancelou o lote: a folha em curso e as que faltam ficam no
        relatório como canceladas."""
        self.canceladaSap = True
        if self._itemAtual is not None and not self._itemAtual["ok"]:
            self._itemAtual["mensagens"].append("exportação cancelada antes de a folha terminar")
        for jsonPath, folhaSap, _ in restantes:
            self.relatorioSap.append(
                {
                    "folha": str(jsonPath),
                    "uuid": (folhaSap or {}).get("uuid_versao"),
                    "ok": False,
                    "mensagens": ["exportação cancelada antes desta folha"],
                    "origem": None,
                }
            )
        self._itemAtual = None

    def _reportError(self, is_headless: bool, message: str, headlessMessage: str = None):
        """O erro de uma folha. No modo SAP vai para a linha dela no relatório do
        fim (e para o log), sem janela por folha; no modo banco, uma janela (no
        QGIS) ou o log (sem interface), como na qgis4."""
        if self._itemAtual is not None:
            self._itemAtual["ok"] = False
            self._itemAtual["mensagens"].append(message)
            logger.error("%s: %s", self._itemAtual["folha"], headlessMessage or message)
            return
        if is_headless:
            logger.error("%s", headlessMessage or message)
        else:
            QMessageBox.warning(self.dlg, "Erro", message)

    # Modo SAP ------------------------------------------------------------------------

    def entradasDoSap(self, dlgCfg):
        """[(rótulo, folha, carregar)] das folhas do modo SAP, ou None quando não há
        o que exportar (o motivo já foi dito). `carregar()` busca o JSON da folha em
        GET /api/metadados/json_edicao/produto/:uuid, na hora de exportá-la."""
        is_headless = dlgCfg.instance == "headless"
        try:
            sessao = self.getSessao(dlgCfg)
        except ErroSap as e:
            self._reportError(is_headless, f"Login no SAP: {e}")
            return None
        if sessao is None:
            self._reportError(
                is_headless, "Login no SAP cancelado: não há de onde ler as folhas."
            )
            return None
        folhas = list(dlgCfg.folhasSap or [])
        if not folhas and dlgCfg.loteSap is not None:
            try:
                folhas = produtosSap.listarFolhas(sessao, dlgCfg.loteSap)["folhas"]
            except ErroSap as e:
                self._reportError(is_headless, f"Folhas do lote {dlgCfg.loteSap}: {e}")
                return None
        folhas = [f for f in folhas if f.get("uuid_versao")]
        if not folhas:
            self._reportError(
                is_headless,
                "Nenhuma folha marcada: escolha o projeto e o lote e marque as folhas na aba "
                "\"Produtos do SAP 3.0\" (sem interface: --sap --uuid <uuid ...> ou --sap --lote <id>).",
            )
            return None
        return [
            (
                produtosSap.rotuloDaFolha(folha),
                folha,
                (lambda uuid=folha["uuid_versao"]: produtosSap.jsonDaFolha(sessao, uuid)),
            )
            for folha in folhas
        ]

    def textoDoRelatorioSap(self):
        """(resumo, linhas) do relatório da última exportação do modo SAP."""
        relatorio = self.relatorioSap or []
        ok = sum(1 for item in relatorio if item["ok"])
        resumo = f"Exportação pelo SAP 3.0: {ok} de {len(relatorio)} folha(s) exportada(s)."
        if self.canceladaSap:
            resumo += " Cancelada pelo usuário."
        linhas = []
        for item in relatorio:
            estado = "exportada" if item["ok"] else "NÃO exportada"
            linha = f"{item['folha']}: {estado}"
            if item.get("origem"):
                linha += f"; lida de: {item['origem']}"
            if item["mensagens"]:
                linha += "; " + " | ".join(item["mensagens"])
            linhas.append(linha)
        return resumo, linhas

    def mostrarRelatorioSap(self, is_headless: bool):
        resumo, linhas = self.textoDoRelatorioSap()
        tudoOk = all(item["ok"] for item in (self.relatorioSap or [])) and bool(self.relatorioSap)
        if is_headless:
            (logger.info if tudoOk else logger.warning)(resumo)
            for item, linha in zip(self.relatorioSap or [], linhas):
                (logger.info if item["ok"] else logger.warning)("  %s", linha)
            return
        caixa = QMessageBox(self.dlg)
        caixa.setWindowTitle("Informação" if tudoOk else "Erro")
        caixa.setIcon(
            QMessageBox.Icon.Information if tudoOk else QMessageBox.Icon.Warning
        )
        caixa.setText(resumo)
        caixa.setInformativeText("\n".join(linhas[:15]) + ("\n..." if len(linhas) > 15 else ""))
        caixa.setDetailedText("\n".join(linhas))
        caixa.exec()

    def getSessao(self, dlgCfg):
        """A sessão do SAP: no QGIS, a da aba "Produtos do SAP 3.0" (ou a do SAP
        Operador conectado ao mesmo servidor, ou a janela de login); sem interface,
        --sap com o login do SAP por variável de ambiente ou prompt (o standalone o
        põe em sapUsername/sapPassword) ou FERRAMENTAS_EDICAO_SAP_TOKEN. None quando
        a pessoa cancela o login."""
        if dlgCfg.instance != "headless":
            from ..modules.sap.loginDialog import garantirSessao

            return garantirSessao(self.dlg)
        atual = sessaoSap.atual()
        if atual is not None:
            return atual
        if not dlgCfg.sap:
            raise ErroSap(
                "Informe o servidor do SAP (--sap http://servidor:porta ou a variável "
                "FERRAMENTAS_EDICAO_SAP_URL)."
            )
        if dlgCfg.token:
            return sessaoSap.definir(SessaoSap.deToken(dlgCfg.sap, dlgCfg.token))
        if not (dlgCfg.sapUsername and dlgCfg.sapPassword):
            raise ErroSap(
                "Informe o login do SAP pelas variáveis FERRAMENTAS_EDICAO_SAP_USER e "
                "FERRAMENTAS_EDICAO_SAP_PASSWORD, ou digite quando o standalone pedir."
            )
        return sessaoSap.definir(
            SessaoSap.entrar(dlgCfg.sap, dlgCfg.sapUsername, dlgCfg.sapPassword)
        )

    def getFonte(self, jsonData: dict, dlgCfg, fontes: dict, moldura4674=None):
        """FonteSap da folha (uma por repositório lido nesta execução), ou None sem
        sessão. No QGIS lê o clone da atividade em execução da pessoa quando o dado
        de produção é o da fonte e a UT cobre a folha; sem interface, a base só
        leitura."""
        sessao = self.getSessao(dlgCfg)
        if sessao is None:
            return None
        fonte = jsonData.get("fonte") or {}
        usarAtividade = dlgCfg.instance != "headless"
        if "__emExecucao__" not in fontes:
            fontes["__emExecucao__"] = atividadeEmExecucao(sessao) if usarAtividade else None
        emExecucao = fontes["__emExecucao__"]
        if usarAtividade:
            repo, _, _ = escolherRepositorio(fonte, emExecucao, moldura4674)
        else:
            repo = str(fonte.get("repo_id"))
        chave = (sessao.servidor, repo, str(fonte.get("dado_producao_id")))
        if chave not in fontes:
            fontes[chave] = FonteSap(
                sessao,
                fonte,
                usarAtividade=usarAtividade,
                moldura4674=moldura4674,
                emExecucao=emExecucao,
            )
        return fontes[chave]

    def validate_numeric_grid(self, connection, mapAreaFeature: QgsFeature) -> bool:
        """Há grid numérico? No modo banco, a conferência da qgis4 (a classe inteira
        no PostGIS); no modo SAP, um pedido por área com limite 1 na folha."""
        if isinstance(connection, QgsDataSourceUri):
            return self.validate_numeric_grid_postgres(connection)
        return connection.temFeicaoNaFolha(
            "edgv", "edicao_grid_numerico_p", QgsFeature(mapAreaFeature).geometry()
        )

    # Modo banco ------------------------------------------------------------------------
    # origem: branch qgis4, controllers/mapBuilderController.py
    # (validateProductTypeAgainstDatabaseMetadata, getAbstractDb e validate_numeric_grid,
    # este renomeado validate_numeric_grid_postgres; o import do DbFactory desceu para
    # dentro do getAbstractDb, para o modo SAP e as provas não dependerem do DsgTools
    # no import do controlador)

    def validateProductTypeAgainstDatabaseMetadata(self, abstractDb, jsonData):
        if jsonData["tipo_produto"] == "Carta Ortoimagem SARP":
            return True
        version = abstractDb.getDatabaseVersion()
        # Desde 2026-12-07 a carta ortoimagem é editada num banco EDGV Topo 2.0,
        # o mesmo modelo da topográfica (a EDGV Orto 3.0 deixou de existir), como
        # no modo SAP (`modules/sap/fonte.py`): o `edgvversion` do banco diz
        # "EDGV Topo 2.0", e a carta ortoimagem sobre outra modelagem é recusada.
        if "orto" in jsonData["tipo_produto"].lower() and "topo" not in str(version or "").lower():
            return False
        return True

    def getAbstractDb(self, jsonData, dlgCfg):
        from DsgTools.core.dsgEnums import DsgEnums
        from DsgTools.core.Factories.DbFactory.dbFactory import DbFactory

        dbData = jsonData.get("banco")
        abstractDb = DbFactory().createDbFactory(driver=DsgEnums.DriverPostGIS)
        if not abstractDb.testCredentials(
            host=dbData.get("servidor"),
            port=dbData.get("porta"),
            database=dbData.get("nome"),
            user=dlgCfg.username,
            password=dlgCfg.password,
        ):
            raise Exception("Connection error")
        abstractDb.connectDatabaseWithParameters(
            host=dbData.get("servidor"),
            port=dbData.get("porta"),
            database=dbData.get("nome"),
            user=dlgCfg.username,
            password=dlgCfg.password,
        )
        return abstractDb

    def validate_numeric_grid_postgres(self, uri: QgsDataSourceUri) -> bool:
        uri = QgsDataSourceUri(uri)
        numeric_grid_layer = MapBuilderUtils().getLayerFromPostgres(
            uri,
            {"table": "edicao_grid_numerico_p", "schema": "edgv"}
        )
        return not numeric_grid_layer.featureCount() == 0
