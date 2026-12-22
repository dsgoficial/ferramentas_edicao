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
import subprocess
from datetime import datetime
from pathlib import Path
from typing import NamedTuple, Dict

from osgeo import gdal
from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsGeometry,
    QgsLayoutExporter,
    QgsPrintLayout,
    QgsProject,
    QgsLayoutItemMap,
)
from qgis import utils


class ExporterSingleton:

    _instance = None
    # A folha sai rasterizada no PDF, e o GeoTIFF sai da conversão desse PDF por GDAL,
    # nunca de uma segunda renderização do layout. A regra é do produto, e o "dpi" do
    # JSON não vale mais para a exportação (decisão do chefe da DGEO de 2026-12-16).
    # Carta de traço e texto (topográfica e topográfica militar): 600 dpi sem perda,
    # porque o JPEG deixa halo na curva e a 300 dpi a diagonal sai em degraus no plotter.
    # Carta de imagem (ortoimagem, ortoimagem militar e SARP): 300 dpi em JPEG, porque
    # ali sem perda triplica o tamanho e o DPI acima de 300 não traz detalhe novo.
    LINE_PRODUCT_TYPES = {"topoMap", "militaryTopoMap"}
    LINE_DPI = 600
    IMAGE_DPI = 300
    LINE_TIFF_OPTIONS = [
        "COMPRESS=DEFLATE",
        "PREDICTOR=1",
        "ZLEVEL=9",
        "TILED=YES",
        "BLOCKXSIZE=512",
        "BLOCKYSIZE=512",
    ]
    IMAGE_TIFF_OPTIONS = ["COMPRESS=JPEG", "PHOTOMETRIC=YCBCR", "TILED=YES"]
    # Sem PAM, o GDAL não deixa o .aux.xml ao lado do PDF e dos GeoTIFF.
    GDAL_NO_PAM = ["--config", "GDAL_PAM_ENABLED", "NO"]

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def reset(cls):
        cls._instance = None

    exportNameDict = {
        "orthoMap": "Carta_Ortoimagem",
        "topoMap": "Carta_Topografica",
        "omMap": "Carta_Especial",
        "militaryOrthoMap": "Carta_Ortoimagem_Militar",
        "militaryTopoMap": "Carta_Topografica_Militar",
    }

    def setParams(self, dlg: NamedTuple, data: Dict, debugMode: bool):
        """Sets parameters for each export process
        Args:
            dlg: holds the interface info
            data: has the json data
            debugMode: whether the debug mode is on of off
        """
        if data.get("omTemplateType"):
            self.basename = data.get("nome")
        else:
            self.basename = data.get("mi") or data.get("inom")
        self.productName = data.get("productName")
        self.productVersion = data.get("productVersion")
        self.basename = (
            (f"{self.exportNameDict.get(data.get('productType'))}_{self.basename}")
            if self.basename != "Especial"
            else f"{self.exportNameDict.get(data.get('productType'))}_{self.basename}_{data.get('scale')}k_{data.get('nome')}"
        )
        self.basename = self._sanitizeFilename(self.basename)
        self.exportFolder = dlg.exportFolder
        self.exportTiff = dlg.exportTiff
        self.exportTiffWithoutGrid = dlg.exportTiffWithoutGrid
        self.debugMode = debugMode
        self.sheetFrame = data.get("productType") != "omMap"
        self.lineProduct = data.get("productType") in self.LINE_PRODUCT_TYPES
        self.exportDpi = self.LINE_DPI if self.lineProduct else self.IMAGE_DPI
        self.tiffOptions = (
            self.LINE_TIFF_OPTIONS if self.lineProduct else self.IMAGE_TIFF_OPTIONS
        )

    @staticmethod
    def _sanitizeFilename(name: str) -> str:
        """Replaces characters invalid in file names (Windows) with underscore."""
        for ch in '<>:"/\\|?*':
            name = name.replace(ch, "_")
        return name.strip()

    def setMetadata(self):
        metadata = QgsProject.instance().metadata()
        dsgToolsVersion = utils.pluginMetadata("DsgTools", "version")
        FEVersion = utils.pluginMetadata("ferramentas_edicao", "version")
        now = self.get_datetime()
        metadata.setCreationDateTime(now)
        metadata.setAbstract(
            f"DSGTools: {dsgToolsVersion}; ferramentas_edicao: {FEVersion}; Produto: {self.productName} {self.productVersion}; {self.exportDpi} dpi; horário da exportação: {now:%A, %B %d, %Y} at {now:%I:%M %p}"
        )
        metadata.setAuthor("Diretoria de Serviço Geográfico")
        metadata.setTitle(f"{self.basename}")
        QgsProject.instance().setMetadata(metadata)

    def get_datetime(self):
        try:
            import pytz
            timezone_str = "America/Sao_Paulo"
            tz = pytz.timezone(timezone_str)
            return datetime.now(tz)
        except:
            return datetime.now()


    def export(self, composition: QgsPrintLayout, mapArea: QgsGeometry) -> bool:
        """Creates a QgsLayoutExporter per composition to be exported
        Args:
            composition: The composition which will be used in the export process
            mapArea: the sheet frame in EPSG:4674, used to crop the GeoTIFF without grid
        Returns:
            The export status
        """
        composition.refresh()
        exporter = QgsLayoutExporter(composition)
        hasError = False
        errorMessage = ""
        self.setMetadata()
        if self.debugMode:
            return not hasError, errorMessage
        pdfFilePath = Path(self.exportFolder, f"{self.basename}.pdf")
        statusPdf = self._exportPdf(exporter, pdfFilePath)
        if statusPdf != QgsLayoutExporter.ExportResult.Success:
            return False, self.getErrorMessage(statusPdf)
        if self.exportTiff:
            tiffFilePath = Path(self.exportFolder, f"{self.basename}.tif")
            failed, msg = self._pdfToTiff(pdfFilePath, tiffFilePath)
            hasError = hasError or failed
            errorMessage += msg
        if self.exportTiffWithoutGrid:
            # O GeoTIFF sem grid sai de um PDF temporário sem grid nem traço de moldura,
            # exportado com a mesma regra do PDF da folha, e recortado na moldura.
            tiffFilePath = Path(self.exportFolder, f"{self.basename}_sem_grid.tif")
            tmpPdfPath = Path(self.exportFolder, f"{self.basename}_sem_grid_tmp.pdf")
            self.removeGrid(composition)
            statusTmp = self._exportPdf(exporter, tmpPdfPath)
            if statusTmp != QgsLayoutExporter.ExportResult.Success:
                hasError = True
                errorMessage += self.getErrorMessage(statusTmp)
            else:
                failed, msg = self._pdfToTiff(
                    tmpPdfPath, tiffFilePath, self.getFrame(composition, mapArea)
                )
                hasError = hasError or failed
                errorMessage += msg
            tmpPdfPath.unlink(missing_ok=True)
        return not hasError, errorMessage

    def _exportPdf(self, exporter: QgsLayoutExporter, pdfFilePath: Path):
        """Exports the whole sheet as one raster image in a georeferenced PDF.

        No PDF vetorial cada leitor desenha o traço fino do seu jeito: o PDFium
        (Chrome, Edge) não desce de 1 pixel de tela, e a curva de nível de 0,1 mm
        saía com 0,3 a 0,4 mm, igual à mestra. Em imagem, a carta é a mesma em
        qualquer leitor. A carta de traço vai sem perda (Flate); a de imagem, em JPEG.
        """
        pdfExportSettings = QgsLayoutExporter.PdfExportSettings()
        pdfExportSettings.rasterizeWholeImage = True
        pdfExportSettings.simplifyGeometries = False
        pdfExportSettings.appendGeoreference = True
        pdfExportSettings.exportMetadata = True
        pdfExportSettings.dpi = self.exportDpi
        if self.lineProduct:
            pdfExportSettings.flags = (
                pdfExportSettings.flags | Qgis.LayoutRenderFlag.LosslessImageRendering
            )
        status = exporter.exportToPdf(str(pdfFilePath), pdfExportSettings)
        # O GDAL do QGIS, ao anexar a georreferência, deixa um .aux.xml que só
        # guarda o INTERLEAVE; não faz parte da entrega.
        pdfFilePath.with_name(f"{pdfFilePath.name}.aux.xml").unlink(missing_ok=True)
        return status

    def _pdfToTiff(
        self, pdfFilePath: Path, tiffFilePath: Path, frame: QgsGeometry = None
    ):
        """Converts the exported PDF into the GeoTIFF, without rendering the layout again.

        O GDAL rasteriza o PDF no DPI em que ele foi exportado (a imagem 1:1),
        reprojeta para o EPSG:4674 e comprime pela regra do produto. Com `frame`
        (a moldura em EPSG:4674), sai só o que está dentro dela.
        """
        rawPath = tiffFilePath.with_stem(f"{tiffFilePath.stem}_raster_tmp")
        reprojectPath = tiffFilePath.with_stem(f"{tiffFilePath.stem}_4674_tmp")
        try:
            self._runGdal(
                [
                    "gdal_translate",
                    *self.GDAL_NO_PAM,
                    "-oo",
                    f"DPI={self.exportDpi}",
                    "-of",
                    "GTiff",
                    str(pdfFilePath),
                    str(rawPath),
                ]
            )
            self.reproject(rawPath, reprojectPath, frame)
            self.compress(reprojectPath, tiffFilePath)
        except Exception as e:
            tiffFilePath.unlink(missing_ok=True)
            return (
                True,
                f"Falha na conversão do PDF para o GeoTIFF {tiffFilePath.name}: {e}\n",
            )
        finally:
            rawPath.unlink(missing_ok=True)
            reprojectPath.unlink(missing_ok=True)
        return False, ""

    @staticmethod
    def _runGdal(command):
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"{command[0]} falhou: {result.stderr.strip()}")

    def getErrorMessage(self, exportStatus, fileType=None):
        fileType = "pdf" if fileType is None else fileType
        if exportStatus == QgsLayoutExporter.ExportResult.Success:
            return ""
        elif exportStatus == QgsLayoutExporter.ExportResult.Canceled:
            return "Processo cancelado pelo usuário.\n"
        elif exportStatus == QgsLayoutExporter.ExportResult.MemoryError:
            return "Erro de memória. Não foi possível alocar a memória necessária para a exportação.\n"
        elif exportStatus == QgsLayoutExporter.ExportResult.FileError:
            return f"Não foi possível escrever no arquivo de destino. Provavelmente o arquivo {fileType} está aberto por outro programa. Feche o arquivo e tente novamente.\n"
        elif exportStatus == QgsLayoutExporter.ExportResult.PrintError:
            return "Não foi possível iniciar a impressão no dispositivo escolhido.\n"
        elif exportStatus == QgsLayoutExporter.ExportResult.SvgLayerError:
            return "Não foi possível criar o arquivo SVG de destino.\n"
        elif exportStatus == QgsLayoutExporter.ExportResult.IteratorError:
            return "Erro ao iterar sobre o layout.\n"
        else:
            return "Erro desconhecido.\n"

    def reproject(self, srcPath: Path, dstPath: Path, frame: QgsGeometry = None):
        """Calls gdalwarp to reproject the sheet raster to EPSG:4674 (BDGEx default).
        A origem é o CRS que o GDAL lê da georreferência do PDF (UTM da folha).
        Com `frame`, recorta nela, no pixel que a folha inteira teria (sem o -tr, o
        gdalwarp tira o pixel do recorte, 3% mais fino), e o que sobra da caixa
        envolvente sai branco.
        """
        framePath = dstPath.with_suffix(".geojson")
        crop = []
        if frame is not None:
            framePath.write_text(
                json.dumps(
                    {
                        "type": "FeatureCollection",
                        "crs": {
                            "type": "name",
                            "properties": {"name": "urn:ogc:def:crs:EPSG::4674"},
                        },
                        "features": [
                            {
                                "type": "Feature",
                                "properties": {},
                                "geometry": json.loads(frame.asJson(12)),
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            crop = ["-cutline", str(framePath), "-wo", "INIT_DEST=255"]
            # Sem o ALL_TOUCHED, a última linha e a última coluna saem com trechos
            # brancos. Com ele, o -crop_to_cutline passa da moldura, e por isso o -te.
            crop += ["-wo", "CUTLINE_ALL_TOUCHED=TRUE", "-te"]
            box = frame.boundingBox()
            crop += [
                repr(v)
                for v in (box.xMinimum(), box.yMinimum(), box.xMaximum(), box.yMaximum())
            ]
            sheet = gdal.Warp("", str(srcPath), format="VRT", dstSRS="EPSG:4674")
            _, xRes, _, _, _, yRes = sheet.GetGeoTransform()
            crop += ["-tr", repr(xRes), repr(-yRes)]
        try:
            self._runGdal(
                [
                    "gdalwarp",
                    *self.GDAL_NO_PAM,
                    "-overwrite",
                    "-t_srs",
                    "EPSG:4674",
                    *crop,
                    "-of",
                    "GTiff",
                    str(srcPath),
                    str(dstPath),
                ]
            )
        finally:
            framePath.unlink(missing_ok=True)

    def compress(self, srcPath: Path, dstPath: Path):
        """Calls gdal_translate to write the final GeoTIFF with the product's compression:
        DEFLATE sem perda (PREDICTOR 1, tiles de 512) na carta de traço, que é de cor
        chapada e onde o PREDICTOR 2 gasta de 15 a 20% a mais; JPEG/YCbCr na de imagem.
        Só as três bandas de cor, sem o alfa.
        """
        command = ["gdal_translate", *self.GDAL_NO_PAM, "-b", "1", "-b", "2", "-b", "3"]
        for option in self.tiffOptions:
            command += ["-co", option]
        self._runGdal(command + [str(srcPath), str(dstPath)])

    def removeGrid(self, composition: QgsPrintLayout):
        """
        Removes the grid and the frame line from the map item of the sheet. O item tem
        lista de camadas própria (Map.updateComposition), e por isso desmarcar a grade
        na árvore do projeto não a tirava da folha. O traço da moldura cai metade para
        dentro do recorte e deixava um filete preto na borda. A máscara dos rótulos fica,
        porque é ela que os impede de sair da moldura, mas transparente: branca, ela
        entra no pixel da borda.
        """
        hiddenNames = {
            "aux_label",
            "edicao_grid_edicao_l",
            "edicao_grid_numerico_p",
            "aux_moldura",
            "auxiliar_moldura",
        }
        if mapItem := composition.itemById("map"):
            mapItem.setLayers(
                [lyr for lyr in mapItem.layers() if lyr.name() not in hiddenNames]
            )
            for lyr in mapItem.layers():
                if lyr.name() == "mascara_rotulo":
                    lyr.renderer().symbol().setOpacity(0)
            mapItem.refresh()

    def getFrame(self, composition: QgsPrintLayout, mapArea: QgsGeometry):
        """Returns the frame of the sheet in EPSG:4674. Na SARP é o quadro inteiro do
        mapa, que é girado; nas outras cartas, a área da folha.
        """
        mapItem = composition.itemById("map")
        if self.sheetFrame or mapItem is None:
            # O lado da folha é paralelo ou meridiano: sem vértices no meio, o recorte
            # em UTM sairia pela corda (27 m na 1:250.000).
            return mapArea.densifyByCount(20)
        frame = QgsGeometry.fromQPolygonF(mapItem.visibleExtentPolygon())
        frame = frame.densifyByCount(20)
        frame.transform(
            QgsCoordinateTransform(
                mapItem.crs(),
                QgsCoordinateReferenceSystem("EPSG:4674"),
                QgsProject.instance(),
            )
        )
        return frame
