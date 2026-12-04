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
import argparse
from pathlib import Path
import os
import sys
from pathlib import Path

# import ptvsd

# ptvsd.enable_attach(address=("localhost", 5678))
# ptvsd.wait_for_attach()

from qgis.core import QgsApplication, QgsNetworkAccessManager, QgsExpression
from qgis.PyQt.QtNetwork import QNetworkProxy
from qgis import core, gui


def exportMaps(args):
    from ferramentas_edicao.controllers.mapBuilderController import MapBuildController

    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    controller = MapBuildController(args, None)
    controller.run()


def setupArgparser():
    parser = argparse.ArgumentParser()
    parser.add_argument("pathQgis", default=str(getInstallationFolder()))
    parser.add_argument(
        "-t",
        "--tipo",
        default="Carta Topográfica 2.0",
        choices=(
            "Carta Topográfica 2.0",
            "Carta Ortoimagem 3.0",
            "Carta Ortoimagem SARP 1.0",
            "Carta Ortoimagem Militar 3.0",
            "Carta Topográfica Militar 2.0",
        ),
        type=str,
    )
    parser.add_argument("-j", "--json", default=[], nargs="+")
    # Credenciais do SAP 3.0, e não do banco: a carta se lê da base versionada
    # pelo repasse do SAP (bloco `fonte` do JSON). --token (o de uma sessão já
    # aberta, como o serviço de exportação remota recebe) dispensa --login/--senha.
    parser.add_argument("--sap", dest="sap", required=True)
    parser.add_argument("-l", "--login", dest="username")
    parser.add_argument("-s", "--senha", dest="password")
    parser.add_argument("--token", dest="token")
    parser.add_argument("-ph", "--proxyHost", type=str)
    parser.add_argument("-pp", "--proxyPort", type=int)
    parser.add_argument("-pu", "--proxyUser")
    parser.add_argument("-ppass", "--proxyPassword")
    parser.add_argument("-ef", "--exportFolder", required=True)
    parser.add_argument("-et", "--exportTiff", action="store_true")
    parser.add_argument("-etwg", "--exportTiffWithoutGrid", action="store_true")
    parser.add_argument("-dam", "--disableAdditionalMasks", action="store_true")
    args = parser.parse_args()
    if not args.token and not (args.username and args.password):
        parser.error("informe o login do SAP (-l/--login e -s/--senha) ou o token (--token)")
    return args


def getInstallationFolder() -> Path:
    if sys.platform == "win32":
        matches = sorted(Path("C:\\Program Files\\").glob("QGIS*"))
        return matches[-1] if matches else None
    return None


def startNetwork(args):
    if args.proxyHost and args.proxyPort:
        proxy = QNetworkProxy(
            QNetworkProxy.ProxyType.HttpProxy,
            args.proxyHost,
            args.proxyPort,
        )
        if args.proxyUser:
            proxy.setUser(args.proxyUser)
        if args.proxyPassword:
            proxy.setPassword(args.proxyPassword)
    else:
        proxy = QNetworkProxy(QNetworkProxy.ProxyType.NoProxy)
    manager = QgsNetworkAccessManager().instance()
    manager.setFallbackProxyAndExcludes(proxy, [], [])


if __name__ == "__main__":
    args = setupArgparser()
    print(f"Iniciando a exportação do produto {args.tipo} de json {args.json}")
    qgs = QgsApplication([], True, profileFolder="default")
    p = Path(args.pathQgis)
    prefixPath = p / "apps/qgis"
    qgs.setPrefixPath(str(prefixPath), True)
    qgs.initQgis()
    pluginsFolder = Path(
        "~\\AppData\\Roaming\\QGIS\\QGIS4\\profiles\\default\\python\\plugins"
    ).expanduser()
    qgs.setPluginPath(str(pluginsFolder))
    sys.path.append(str(p / "apps/qgis/python/plugins"))
    sys.path.append(str(pluginsFolder))

    # para funcionar tem que ser nesse escopo, nao pode encapsular numa funcao
    from ferramentas_edicao.modules.expressionFunctions.functions.createCustomGridNumbers import (
        longNumber,
        shortNumber,
    )
    from processing.core.Processing import Processing
    from ferramentas_edicao.modules.processings.provider import Provider
    from DsgTools.core.DSGToolsProcessingAlgs.dsgtoolsProcessingAlgorithmProvider import (
        DSGToolsProcessingAlgorithmProvider,
    )

    Processing.initialize()
    feProvider = Provider()
    QgsApplication.processingRegistry().addProvider(feProvider)
    dsgtoolsProvider = DSGToolsProcessingAlgorithmProvider()
    QgsApplication.processingRegistry().addProvider(dsgtoolsProvider)
    QgsExpression.registerFunction(longNumber)
    QgsExpression.registerFunction(shortNumber)

    startNetwork(args)
    exportMaps(args)
    qgs.exitQgis()
