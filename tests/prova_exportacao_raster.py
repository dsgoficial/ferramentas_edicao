# -*- coding: utf-8 -*-
"""Prova da regra de exportação raster por produto, sobre a saída REAL de uma exportação.

Decisão do chefe da DGEO de 2026-12-16 (2.3.23): o PDF sai com a folha inteira em
uma imagem, e o GeoTIFF sai da conversão desse PDF por GDAL, com a mesma regra:

- Topográfica e Topográfica Militar: PDF a 600 dpi sem perda (imagem em Flate) e
  GeoTIFF a 600 dpi em DEFLATE, PREDICTOR 1, blocos de 512.
- Ortoimagem, Ortoimagem Militar e SARP: PDF a 300 dpi em JPEG (DCT) e GeoTIFF a
  300 dpi em JPEG/YCbCr.

A prova lê os arquivos que a exportação gravou, nunca o código: a imagem do PDF
(filtro, largura e altura contra a página no DPI do produto), o GeoTIFF (compressão,
preditor, bloco, EPSG:4674 e tamanho coerente com o DPI) e a pasta (sem arquivo
temporário nem .aux.xml esquecido).

Uso (Windows, QGIS 4), depois de exportar pelo plugin ou pelo CLI com --tiff:
    "<QGIS>\\bin\\python-qgis.bat" tests\\prova_exportacao_raster.py <pasta> <linha|imagem> [<pasta> <linha|imagem> ...]

Sai com código 1 quando alguma conferência falha. Reprova a 2.3.22: lá o PDF da
topográfica sai a 300 dpi em JPEG, e o GeoTIFF em JPEG/YCbCr no dpi do json.
"""

import re
import sys
from pathlib import Path

from osgeo import gdal, osr

gdal.UseExceptions()
gdal.SetConfigOption("GDAL_PAM_ENABLED", "NO")

REGRA = {
    "linha": {"dpi": 600, "pdf_filtro": "FlateDecode", "tif_compressao": "DEFLATE", "bloco": 512},
    "imagem": {"dpi": 300, "pdf_filtro": "DCTDecode", "tif_compressao": "JPEG", "bloco": 256},
}


def imagens_pdf(pdf: Path):
    """Dicionários das imagens (XObject /Image) do PDF do Qt, que grava os objetos sem compressão de objeto."""
    dados = pdf.read_bytes()
    saida = []
    for m in re.finditer(rb"<<(?:(?!>>).)*?/Subtype\s*/Image(?:(?!stream).)*?>>", dados, re.S):
        d = m.group(0)
        w = re.search(rb"/Width\s+(\d+)", d)
        h = re.search(rb"/Height\s+(\d+)", d)
        f = re.search(rb"/Filter\s*/(\w+)", d)
        smask = b"/SMask" in d
        if w and h:
            saida.append({"w": int(w.group(1)), "h": int(h.group(1)), "filtro": f.group(1).decode() if f else None, "smask": smask})
    return saida


def tag_tiff(tif: Path, tag: int):
    """Valor de uma tag do primeiro IFD de um TIFF clássico ou BigTIFF. O GDAL não
    expõe o Predictor nos metadados, então a prova lê a tag 317 do arquivo."""
    import struct

    with open(tif, "rb") as f:
        bo = "<" if f.read(2) == b"II" else ">"
        versao = struct.unpack(bo + "H", f.read(2))[0]
        if versao == 43:
            f.read(4)
            f.seek(struct.unpack(bo + "Q", f.read(8))[0])
            n = struct.unpack(bo + "Q", f.read(8))[0]
            fmt, tam = bo + "HHQ8s", 20
        else:
            f.seek(struct.unpack(bo + "I", f.read(4))[0])
            n = struct.unpack(bo + "H", f.read(2))[0]
            fmt, tam = bo + "HHI4s", 12
        for _ in range(n):
            t, tipo, _cont, valor = struct.unpack(fmt, f.read(tam))
            if t == tag:
                return struct.unpack(bo + ("H" if tipo == 3 else "I"), valor[: 2 if tipo == 3 else 4])[0]
    return None


def pagina_pt(pdf: Path):
    m = re.search(rb"/MediaBox\s*\[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\]", pdf.read_bytes())
    return float(m.group(3)) - float(m.group(1)), float(m.group(4)) - float(m.group(2))


def confere_pasta(pasta: Path, classe: str):
    r = REGRA[classe]
    res = []

    def conf(nome, ok, detalhe):
        res.append((f"{pasta.name}: {nome}", bool(ok), detalhe))

    pdfs = [p for p in pasta.glob("*.pdf") if not p.stem.endswith("_tmp")]
    conf("um PDF na pasta", len(pdfs) == 1, [p.name for p in pdfs])
    if len(pdfs) != 1:
        return res
    pdf = pdfs[0]
    wpt, hpt = pagina_pt(pdf)
    esperado = (round(wpt / 72 * r["dpi"]), round(hpt / 72 * r["dpi"]))
    imgs = imagens_pdf(pdf)
    folha = max(imgs, key=lambda i: i["w"] * i["h"]) if imgs else None
    conf("PDF com a folha em uma imagem", folha is not None, imgs[:3])
    if folha:
        conf(f"imagem do PDF em {r['pdf_filtro']}", folha["filtro"] == r["pdf_filtro"], folha["filtro"])
        conf(
            f"imagem do PDF a {r['dpi']} dpi",
            abs(folha["w"] - esperado[0]) <= 2 and abs(folha["h"] - esperado[1]) <= 2,
            f"{folha['w']}x{folha['h']} contra {esperado[0]}x{esperado[1]}",
        )
    tifs = sorted(pasta.glob("*.tif"))
    conf("GeoTIFF exportado", len(tifs) >= 1, [t.name for t in tifs])
    for tif in tifs:
        ds = gdal.Open(str(tif))
        md = ds.GetMetadata("IMAGE_STRUCTURE")
        comp = md.get("COMPRESSION", "")
        conf(f"{tif.name} em {r['tif_compressao']}", comp.endswith(r["tif_compressao"]), comp)
        if classe == "linha":
            # Tag 317 ausente vale 1 pela especificação TIFF; o GDAL só a grava com PREDICTOR > 1.
            pred = tag_tiff(tif, 317)
            conf(f"{tif.name} PREDICTOR 1", pred in (None, 1), f"tag 317 = {pred}")
        else:
            conf(f"{tif.name} em YCbCr", md.get("SOURCE_COLOR_SPACE") == "YCbCr", md.get("SOURCE_COLOR_SPACE"))
        bx, by = ds.GetRasterBand(1).GetBlockSize()
        conf(f"{tif.name} bloco {r['bloco']}", (bx, by) == (r["bloco"], r["bloco"]), (bx, by))
        conf(f"{tif.name} com 3 bandas", ds.RasterCount == 3, ds.RasterCount)
        srs = osr.SpatialReference(wkt=ds.GetProjection())
        srs.AutoIdentifyEPSG()
        conf(f"{tif.name} em EPSG:4674", srs.GetAuthorityCode(None) == "4674", srs.GetAuthorityCode(None))
        # A folha girada para 4674 fica um pouco maior que a página no DPI do produto.
        conf(
            f"{tif.name} no DPI do produto",
            esperado[0] * 0.98 <= ds.RasterXSize <= esperado[0] * 1.15,
            f"{ds.RasterXSize} px de largura contra {esperado[0]} da página",
        )
        ds = None
    sobra = [p.name for p in pasta.iterdir() if p.name.endswith(".aux.xml") or "_tmp" in p.stem]
    conf("sem arquivo temporário nem .aux.xml", not sobra, sobra)
    return res


def main(argv):
    if len(argv) < 2 or len(argv) % 2:
        print(__doc__)
        return 2
    falhas = 0
    for pasta, classe in zip(argv[0::2], argv[1::2]):
        for nome, ok, detalhe in confere_pasta(Path(pasta), classe):
            falhas += not ok
            print(f"[{'ok' if ok else 'FALHA'}] {nome} ({detalhe})")
    print(f"{falhas} falha(s)")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
