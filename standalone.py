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
    relatorio = controller.run()
    # Modo SAP: o relatório por folha; código 1 quando alguma não saiu.
    if relatorio is not None and not (relatorio and all(item["ok"] for item in relatorio)):
        return 1
    return 0


def credenciaisDoSap(args):
    """Modo SAP (--sap): o servidor (argumento ou FERRAMENTAS_EDICAO_SAP_URL) e o
    login do SAP, NUNCA por argumento: FERRAMENTAS_EDICAO_SAP_USER e
    FERRAMENTAS_EDICAO_SAP_PASSWORD (ou FERRAMENTAS_EDICAO_SAP_TOKEN, o token de
    uma sessão aberta) ou o prompt, com a senha sem eco."""
    args.sap = args.sap or os.environ.get("FERRAMENTAS_EDICAO_SAP_URL", "")
    if not args.sap:
        sys.exit("informe o servidor do SAP: --sap http://servidor:porta ou FERRAMENTAS_EDICAO_SAP_URL")
    args.token = os.environ.get("FERRAMENTAS_EDICAO_SAP_TOKEN") or None
    args.sapUsername = os.environ.get("FERRAMENTAS_EDICAO_SAP_USER")
    args.sapPassword = os.environ.get("FERRAMENTAS_EDICAO_SAP_PASSWORD")
    if args.token:
        return
    if not args.sapUsername:
        args.sapUsername = input("Usuário do SAP: ").strip()
    if not args.sapPassword:
        import getpass

        args.sapPassword = getpass.getpass("Senha do SAP: ")
    if not (args.sapUsername and args.sapPassword):
        sys.exit("login do SAP vazio")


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
    # origem: branch qgis4, standalone.py (modo banco: -l/-s são usuário e senha
    # do BANCO; deixaram de ser obrigatórios porque o modo SAP não os usa, e sem
    # eles valem FERRAMENTAS_EDICAO_DB_USER e FERRAMENTAS_EDICAO_DB_PASSWORD)
    parser.add_argument("-l", "--login", dest="username")
    parser.add_argument("-s", "--senha", dest="password")
    # Modo SAP 3.0 (2.5.0): sem arquivo, o JSON e o dado vêm do SAP. --sap [servidor]
    # (sem valor: FERRAMENTAS_EDICAO_SAP_URL) com --uuid <uuid_versao ...> ou
    # --lote <id>; o login do SAP vem das variáveis FERRAMENTAS_EDICAO_SAP_USER e
    # FERRAMENTAS_EDICAO_SAP_PASSWORD (ou FERRAMENTAS_EDICAO_SAP_TOKEN) ou do prompt,
    # nunca de argumento. -t não vale no modo SAP: o produto é o do JSON de cada folha.
    parser.add_argument("--sap", dest="sap", nargs="?", const="", default=None)
    parser.add_argument("--uuid", dest="uuid", nargs="+", default=[])
    parser.add_argument("--lote", dest="lote", type=int, default=None)
    parser.add_argument("-ph", "--proxyHost", type=str)
    parser.add_argument("-pp", "--proxyPort", type=int)
    parser.add_argument("-pu", "--proxyUser")
    parser.add_argument("-ppass", "--proxyPassword")
    parser.add_argument("-ef", "--exportFolder", required=True)
    parser.add_argument("-et", "--exportTiff", action="store_true")
    parser.add_argument("-etwg", "--exportTiffWithoutGrid", action="store_true")
    parser.add_argument("-dam", "--disableAdditionalMasks", action="store_true")
    args = parser.parse_args()
    if args.sap is not None:
        if args.json:
            parser.error("--sap não aceita -j: no modo SAP o JSON vem do SAP, sem arquivo")
        if bool(args.uuid) == (args.lote is not None):
            parser.error("--sap pede --uuid <uuid_versao ...> ou --lote <id> (um dos dois)")
        credenciaisDoSap(args)
        return args
    if args.uuid or args.lote is not None:
        parser.error("--uuid e --lote são do modo SAP: use com --sap")
    if not args.json:
        parser.error("modo banco: informe os JSON de edição em -j")
    args.username = args.username or os.environ.get("FERRAMENTAS_EDICAO_DB_USER")
    args.password = args.password or os.environ.get("FERRAMENTAS_EDICAO_DB_PASSWORD")
    if not (args.username and args.password):
        parser.error(
            "modo banco: informe usuário e senha do banco (-l/-s ou as variáveis "
            "FERRAMENTAS_EDICAO_DB_USER e FERRAMENTAS_EDICAO_DB_PASSWORD)"
        )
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
    if args.sap is not None:
        print(
            f"Iniciando a exportação pelo SAP 3.0: {len(args.uuid)} folha(s) por uuid"
            if args.uuid
            else f"Iniciando a exportação pelo SAP 3.0: as folhas do lote {args.lote}"
        )
    else:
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
    codigo = exportMaps(args)
    qgs.exitQgis()
    sys.exit(codigo)
