#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Os ângulos do diagrama de convergência e declinação, em texto.

Até a 2.3.26 a declinação saía truncada no minuto (-14,1655° dava -14° 9', e o certo
é -14° 10'), e a convergência podia sair com 60".

    cd ferramentas_edicao_cli
    python -m unittest discover -s tests -v
"""
import importlib.util
import unittest
from pathlib import Path

ARQUIVO = (
    Path(__file__).resolve().parents[2]
    / "modules/mapBuilder/components/angles/formatAngle.py"
)
especificacao = importlib.util.spec_from_file_location("formatAngle", ARQUIVO)
modulo = importlib.util.module_from_spec(especificacao)
especificacao.loader.exec_module(modulo)
formatAngle = modulo.formatAngle


class Angulos(unittest.TestCase):
    def test_declinacao_arredonda_no_minuto(self):
        for angulo, texto in [
            (-14.165528780902894, "-14° 10'"),
            (-14.15, "-14° 9'"),
            (14 + 9.4 / 60, "14° 9'"),
            (-(14 + 59.6 / 60), "-15° 0'"),
            (59.6 / 60, "1° 0'"),
            (-0.5, "-0° 30'"),
            (-59.6 / 60, "-1° 0'"),
            (-0.001, "0° 0'"),
            (0.0, "0° 0'"),
        ]:
            with self.subTest(angulo=angulo):
                self.assertEqual(formatAngle(angulo), texto)

    def test_convergencia_arredonda_no_segundo(self):
        for angulo, texto in [
            (-(22 / 60 + 50.4 / 3600), "-0° 22' 50\""),
            (9 / 60 + 5 / 3600, "0° 09' 05\""),
            (20 / 60 + 59.7 / 3600, "0° 21' 00\""),
            (-(59 / 60 + 59.8 / 3600), "-1° 00' 00\""),
            (1 + 59 / 60 + 59.6 / 3600, "2° 00' 00\""),
            (-0.0001, "0° 00' 00\""),
        ]:
            with self.subTest(angulo=angulo):
                self.assertEqual(formatAngle(angulo, seconds=True), texto)


if __name__ == "__main__":
    unittest.main()
