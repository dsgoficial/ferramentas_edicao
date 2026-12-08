#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A conferência do produto contra o modelo do banco, no modo banco.

Desde 2026-12-07 a Carta Ortoimagem é editada num banco EDGV Topo 2.0 (a EDGV
Orto 3.0 deixou de existir). A 2.5.1 trocou a regra no modo SAP
(`modules/sap/fonte.py`), mas o modo banco
(`validateProductTypeAgainstDatabaseMetadata` em
`controllers/mapBuilderController.py`) seguia exigindo "orto" no `edgvversion`
do banco e recusava a carta ortoimagem sobre a Topo 2.0.

O controlador importa o QGIS: o teste lê o método pelo `ast` e o executa com um
banco falso, sem QGIS e sem banco.

    cd ferramentas_edicao_cli
    python -m unittest discover -s tests -v
"""
import ast
import unittest
from pathlib import Path
from types import SimpleNamespace

CONTROLADOR = Path(__file__).resolve().parents[2] / "controllers" / "mapBuilderController.py"


def _metodo():
    arvore = ast.parse(CONTROLADOR.read_text(encoding="utf-8"))
    for no in ast.walk(arvore):
        if isinstance(no, ast.FunctionDef) and no.name == "validateProductTypeAgainstDatabaseMetadata":
            modulo = ast.Module(body=[no], type_ignores=[])
            escopo = {}
            exec(compile(modulo, str(CONTROLADOR), "exec"), escopo)
            return escopo[no.name]
    raise AssertionError("validateProductTypeAgainstDatabaseMetadata não está no controlador")


def _banco(versao):
    return SimpleNamespace(getDatabaseVersion=lambda: versao)


class ModoBancoCartaOrto(unittest.TestCase):
    def setUp(self):
        self.conferir = _metodo()

    def _aceita(self, produto, versao):
        return self.conferir(None, _banco(versao), {"tipo_produto": produto})

    def test_carta_ortoimagem_sobre_topo_20_passa(self):
        self.assertTrue(self._aceita("Carta Ortoimagem", "EDGV Topo 2.0"))
        self.assertTrue(self._aceita("Carta Ortoimagem Militar", "EDGV Topo 2.0"))

    def test_carta_ortoimagem_sobre_outra_modelagem_e_recusada(self):
        self.assertFalse(self._aceita("Carta Ortoimagem", "EDGV Orto 3.0"))
        self.assertFalse(self._aceita("Carta Ortoimagem", "Non_EDGV"))
        self.assertFalse(self._aceita("Carta Ortoimagem", None))

    def test_topografica_e_sarp_nao_mudam(self):
        self.assertTrue(self._aceita("Carta Topográfica", "EDGV Topo 2.0"))
        self.assertTrue(self._aceita("Carta Ortoimagem SARP", "qualquer"))


if __name__ == "__main__":
    unittest.main()
