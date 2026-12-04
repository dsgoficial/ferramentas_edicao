# -*- coding: utf-8 -*-
"""
/***************************************************************************
 DsgTools
                                 A QGIS plugin
 Brazilian Army Cartographic Production Tools
                              -------------------
        begin                : 2024-02-16
        git sha              : $Format:%H$
        copyright            : (C) 2024 by Philipe Borba - Cartographic Engineer @ Brazilian Army
        email                : borba.philipe@eb.mil.br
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
import platform
from typing import Dict
import requests
import json
import processing
from time import sleep
from pathlib import Path

from qgis.core import (
    QgsProcessingAlgorithm,
    QgsProcessingParameterFile,
    QgsProcessingParameterString,
    QgsProcessingParameterFolderDestination,
    QgsProcessingMultiStepFeedback,
    QgsProcessingException,
    QgsProcessingParameterEnum,
    QgsProcessingParameterBoolean,
    QgsProcessingFeedback,
)
from qgis.PyQt.QtCore import QCoreApplication

from qgis.PyQt.QtWidgets import QLineEdit

from processing.gui.wrappers import WidgetWrapper

from ...Help.algorithmHelpCreator import HTMLHelpCreator as help
from ..sap import sessao as sessaoSap
from ..sap.sessao import ErroSap, SessaoSap


class PasswordWrapper(WidgetWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.placeholder = args[0]

    def createWidget(self):
        self._lineedit = QLineEdit()
        self._lineedit.setEchoMode(QLineEdit.EchoMode.Password)
        return self._lineedit

    def value(self):
        return self._lineedit.text()


class RunRemoteProductExportAlgorithm(QgsProcessingAlgorithm):
    SERVICE_ADDRESS = "SERVICE_ADDRESS"
    FILE = "FILE"
    TEXT = "TEXT"
    PRODUCT_TYPE = "PRODUCT_TYPE"
    # SAP 3.0: o serviço de exportação lê a carta pela base versionada do SAP
    # com o TOKEN da sessão de quem pede; nenhuma credencial de banco e
    # nenhuma senha saem desta máquina.
    SAP_ADDRESS = "SAP_ADDRESS"
    SAP_USER = "SAP_USER"
    SAP_PASSWORD = "SAP_PASSWORD"
    PROXY_HOST = "PROXY_HOST"
    PROXY_PORT = "PROXY_PORT"
    PROXY_USER = "PROXY_USER"
    PROXY_PASSWORD = "PROXY_PASSWORD"
    EXPORT_TIFF = "EXPORT_TIFF"
    EXPORT_TIFF_WITHOUT_GRID = "EXPORT_TIFF_WITHOUT_GRID"
    OUTPUT_FOLDER = "OUTPUT_FOLDER"

    def initAlgorithm(self, config):
        """
        Parameter setting.
        """
        self.addParameter(
            QgsProcessingParameterString(
                self.SERVICE_ADDRESS, self.tr("Endereço do serviço de exportação")
            )
        )
        self.addParameter(
            QgsProcessingParameterFile(
                self.FILE, self.tr("JSON de exportação"), defaultValue=".json"
            )
        )

        self.addParameter(
            QgsProcessingParameterString(
                self.TEXT,
                description=self.tr("Texto do json de exportação"),
                multiLine=True,
                defaultValue="[]",
            )
        )

        self.product_type_value_list = [
            self.tr("Carta Topográfica 2.0"),
            self.tr("Carta Ortoimagem 3.0"),
            self.tr("Carta Ortoimagem SARP 1.0"),
            self.tr("Carta Ortoimagem Militar 3.0"),
            self.tr("Carta Topográfica Militar 2.0"),
        ]

        self.addParameter(
            QgsProcessingParameterEnum(
                self.PRODUCT_TYPE,
                self.tr("Tipo da carta"),
                options=self.product_type_value_list,
            )
        )
        self.addParameter(
            QgsProcessingParameterString(
                self.SAP_ADDRESS,
                self.tr("Servidor do SAP (vazio: o da sessão aberta)"),
                defaultValue=sessaoSap.servidorLembrado(),
                optional=True,
            )
        )
        self.addParameter(
            QgsProcessingParameterString(
                self.SAP_USER,
                self.tr("Usuário do SAP (vazio: a sessão aberta no plugin ou no SAP Operador)"),
                optional=True,
            )
        )
        passwordParameter = QgsProcessingParameterString(
            self.SAP_PASSWORD, self.tr("Senha do SAP"), optional=True
        )
        passwordParameter.setMetadata(
            {
                "widget_wrapper": "ferramentas_edicao.modules.processings.runRemoteProductExportAlgorithm.PasswordWrapper",
            }
        )
        self.addParameter(passwordParameter)
        self.addParameter(
            QgsProcessingParameterString(
                self.PROXY_HOST, self.tr("Endereço do Proxy"), optional=True
            )
        )
        self.addParameter(
            QgsProcessingParameterString(
                self.PROXY_PORT, self.tr("Porta do Proxy"), optional=True
            )
        )
        self.addParameter(
            QgsProcessingParameterString(
                self.PROXY_USER, self.tr("Usuário do Proxy"), optional=True
            )
        )
        proxyPasswordParameter = QgsProcessingParameterString(
            self.PROXY_PASSWORD, self.tr("Senha do Proxy"), optional=True
        )
        proxyPasswordParameter.setMetadata(
            {
                "widget_wrapper": "ferramentas_edicao.modules.processings.runRemoteProductExportAlgorithm.PasswordWrapper",
            }
        )
        self.addParameter(proxyPasswordParameter)

        self.addParameter(
            QgsProcessingParameterBoolean(self.EXPORT_TIFF, self.tr("Exportar TIFF"))
        )
        self.addParameter(
            QgsProcessingParameterBoolean(
                self.EXPORT_TIFF_WITHOUT_GRID, self.tr("Exportar TIFF sem grid")
            )
        )

        self.addParameter(
            QgsProcessingParameterFolderDestination(
                self.OUTPUT_FOLDER, self.tr("Pasta para salvar os arquivos exportados")
            )
        )
        self.statusIdDict = {
            1: "Em execução",
            2: "Executado",
            3: "Erro",
        }

    def processAlgorithm(self, parameters, context, feedback):
        """
        Here is where the processing itself takes place.

        """
        server = self.parameterAsString(parameters, self.SERVICE_ADDRESS, context)
        inputJSONFile = self.parameterAsFile(parameters, self.FILE, context)
        inputJSONDataFromText = json.loads(
            self.parameterAsString(parameters, self.TEXT, context)
        )
        productType = self.parameterAsEnum(parameters, self.PRODUCT_TYPE, context)
        sapServer = self.parameterAsString(parameters, self.SAP_ADDRESS, context)
        sapUser = self.parameterAsString(parameters, self.SAP_USER, context)
        sapPassword = self.parameterAsString(parameters, self.SAP_PASSWORD, context)
        proxyHost = self.parameterAsString(parameters, self.PROXY_HOST, context)
        proxyPort = self.parameterAsString(parameters, self.PROXY_PORT, context)
        proxyUser = self.parameterAsString(parameters, self.PROXY_USER, context)
        proxyPassword = self.parameterAsString(parameters, self.PROXY_PASSWORD, context)
        exportTiff = self.parameterAsBool(parameters, self.EXPORT_TIFF, context)
        exportTiffWithoutGrid = self.parameterAsBool(
            parameters, self.EXPORT_TIFF_WITHOUT_GRID, context
        )
        self.outputFolder = self.parameterAsString(
            parameters, self.OUTPUT_FOLDER, context
        )
        if os.path.exists(inputJSONFile):
            with open(inputJSONFile, encoding="utf-8-sig") as f:
                productJsonData = json.load(f)
        elif len(inputJSONDataFromText) > 0:
            productJsonData = inputJSONDataFromText
        else:
            raise QgsProcessingException(
                "Invalid Product JSON Parameters! Check the inputs and try again."
            )

        if "banco" in productJsonData:
            raise QgsProcessingException(
                "O JSON traz o bloco banco, que não é mais aceito: gere o JSON de edição de novo no SAP (bloco fonte)."
            )
        sessao = self.sapSession(sapServer, sapUser, sapPassword)
        inputJSONData = {
            "json": productJsonData,
            "tipo": self.product_type_value_list[productType],
            # O serviço roda o standalone com --sap e --token: a carta se lê
            # da base versionada com a identidade de quem pediu.
            "sap": sessao.servidor,
            "token": sessao.token(),
            "exportTiff": exportTiff,
            "exportTiffWithoutGrid": exportTiffWithoutGrid,
        }
        if proxyHost != "":
            inputJSONData["proxyHost"] = proxyHost
        if proxyPort != "":
            inputJSONData["proxyPort"] = proxyPort
        if proxyUser != "":
            inputJSONData["proxyUser"] = proxyUser
        if proxyPassword != "":
            inputJSONData["proxyPassword"] = proxyPassword

        return self.runFromJSONData(server, inputJSONData, feedback)

    def sapSession(self, sapServer: str, sapUser: str, sapPassword: str) -> SessaoSap:
        """A sessão do SAP cujo token vai ao serviço: login com usuário e senha
        quando dados; senão a sessão aberta (deste plugin ou do SAP Operador
        conectado ao mesmo servidor)."""
        from ..sap import provedor as provedorSap

        server = sapServer.strip() or sessaoSap.servidorLembrado()
        try:
            if sapUser and sapPassword:
                if not server:
                    raise ErroSap("Informe o servidor do SAP.")
                return sessaoSap.definir(SessaoSap.entrar(server, sapUser, sapPassword))
            sessao = sessaoSap.atual() or provedorSap.sessaoDoOperador(server)
        except ErroSap as e:
            raise QgsProcessingException(f"Login no SAP: {e}")
        if sessao is None or not sessao.token():
            raise QgsProcessingException(
                "Sem sessão no SAP: informe o usuário e a senha do SAP, ou entre no SAP pelo plugin."
            )
        return sessao

    def runFromJSONData(
        self,
        server: str,
        inputJSONData: Dict[str, str],
        feedback: QgsProcessingFeedback,
    ):

        header = {"content-type": "application/json"}
        session = requests.Session()
        session.trust_env = False
        url = f"{server}/api/execucoes"
        response = session.post(url, data=json.dumps(inputJSONData), headers=header)

        if not response:
            responseDict = json.loads(response.text)
            raise QgsProcessingException(
                f"""Erro ao iniciar rotina.\n{responseDict.get("message", "")}"""
            )
        uuid = response.json().get("dados", {}).get("job_uuid", None)
        if uuid is None:
            raise QgsProcessingException(
                "Erro no servidor! A requisição não retornou o uuid da execução."
            )
        url_to_status = f"{server}/api/execucoes/{uuid}"
        multiStepFeedback = QgsProcessingMultiStepFeedback(2, feedback)
        multiStepFeedback.setCurrentStep(0)
        maxAttempts = 360  # teto de ~2 h com intervalo de 20 s entre as consultas
        responseData = {"status_id": "erro", "log": "Cancelado pelo usuário."}
        for _ in range(maxAttempts):
            if multiStepFeedback.isCanceled():
                multiStepFeedback.pushInfo(self.tr("Cancelado pelo usuário.\n"))
                break
            sleep(20)
            try:
                session = requests.Session()
                session.trust_env = False
                response = session.get(url_to_status)
                session.close()
                responseData = response.json()["dados"]
            except Exception as e:
                responseData = {"status_id": "erro", "log": f"Erro no plugin!\n{e}"}
            if responseData["status_id"] in [2, 3, "erro"]:
                break
        else:
            raise QgsProcessingException(
                self.tr("Tempo de espera do serviço de exportação esgotado.")
            )
        multiStepFeedback.setCurrentStep(1)
        return self.handleOutputs(server, responseData, multiStepFeedback)

    def handleOutputs(self, server, responseData, feedback):
        status = responseData.get("status_id")
        feedback.pushInfo(
            f"O processo finalizou com status={self.statusIdDict.get(status)}."
        )
        if status == 3:
            responseText = (
                f"""\nA mensagem de erro foi {responseData["text"]}"""
                if "text" in responseData
                else ""
            )
            raise QgsProcessingException(
                f"O processo finalizou com erro! Verifique o servidor e tente novamente.{responseText}"
            )
        pdfUrl = responseData.get("sumario", {}).get("pdf", None)
        geotiffUrl = responseData.get("sumario", {}).get("geotiff", None)
        geotiffWithoutGridUrl = responseData.get("sumario", {}).get(
            "geotiff_sem_grid", None
        )
        nSteps = (
            1
            + (geotiffUrl is not None and geotiffUrl != "")
            + (geotiffWithoutGridUrl is not None and geotiffWithoutGridUrl != "")
        )
        multiStepFeedback = QgsProcessingMultiStepFeedback(nSteps, feedback)
        multiStepFeedback.setCurrentStep(0)
        self.downloadOutput(
            url=f"{server}/{pdfUrl}",
            output=str(Path(self.outputFolder) / Path(pdfUrl).name),
            feedback=multiStepFeedback,
        )
        if geotiffUrl is None or geotiffUrl == "":
            return {self.OUTPUT_FOLDER: self.outputFolder}
        multiStepFeedback.setCurrentStep(1)
        if geotiffUrl is not None and geotiffUrl != "":
            self.downloadOutput(
                url=f"{server}/{geotiffUrl}",
                output=str(Path(self.outputFolder) / Path(geotiffUrl).name),
                feedback=multiStepFeedback,
            )
        multiStepFeedback.setCurrentStep(2)
        if geotiffWithoutGridUrl is not None and geotiffWithoutGridUrl != "":
            self.downloadOutput(
                url=f"{server}/{geotiffWithoutGridUrl}",
                output=str(Path(self.outputFolder) / Path(geotiffWithoutGridUrl).name),
                feedback=multiStepFeedback,
            )
        return {self.OUTPUT_FOLDER: self.outputFolder}

    def downloadOutput(self, url, output, feedback):
        response = processing.run(
            "native:filedownloader",
            {
                "URL": str(url),
                "METHOD": 0,
                "DATA": "",
                "OUTPUT": str(output),
            },
            feedback=feedback,
        )
        return response["OUTPUT"]

    def name(self):
        """
        Returns the algorithm name, used for identifying the algorithm. This
        string should be fixed for the algorithm, and must not be localised.
        The name should be unique within each provider. Names should contain
        lowercase alphanumeric characters only and no spaces or other
        formatting characters.
        """
        return "runremoteproductexportalgorithm"

    def displayName(self):
        """
        Returns the translated algorithm name, which should be used for any
        user-visible display of the algorithm name.
        """
        return self.tr("Exportar produto utilizando o serviço de edição")

    def group(self):
        """
        Returns the name of the group this algorithm belongs to. This string
        should be localised.
        """
        return self.tr("Auxiliar")

    def groupId(self):
        """
        Returns the unique ID of the group this algorithm belongs to. This
        string should be fixed for the algorithm, and must not be localised.
        The group id should be unique within each provider. Group id should
        contain lowercase alphanumeric characters only and no spaces or other
        formatting characters.
        """
        return "auxiliar"

    def tr(self, string):
        return QCoreApplication.translate("RunRemoteProductExportAlgorithm", string)

    def createInstance(self):
        return RunRemoteProductExportAlgorithm()

    def shortHelpString(self):
        return help().shortHelpString(self.name())

    def helpUrl(self):
        return help().helpUrl(self.name())
