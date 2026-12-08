#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Testes do contrato com o SAP Operador (2.6.0), SEM QGIS.

Decisão do chefe da DGEO de 2026-12-07 ("Botão na atividade"): o SAP Operador
chama a Ferramentas de Edição instalada pelo objeto do plugin no QGIS, sem
importar o pacote. O que se confere aqui é a forma do contrato, lida da fonte:
o atributo de versão e os dois métodos do EditionPlugin (por `ast`, porque o
editionPlugin.py importa qgis no topo), a versão do metadata.txt e as
conferências de `modules/sap/integracao.py` (carregado pelo caminho: o módulo
não importa Qt nem QGIS fora das funções que falam com o QGIS).

    cd ferramentas_edicao_cli
    python -m unittest discover -s tests -v

Reprova o código anterior (2.5.0): não há `modules/sap/integracao.py`, nem
`INTEGRACAO_SAP_OPERADOR`, nem os métodos, nem `AbaProdutosSap.preselecionar`, e
o metadata diz 2.5.0. O comportamento no QGIS (a aba pré-selecionada contra o
servidor falso, a sessão do Operador, a barra) está em
`tests/sap/prova_integracao_operador.py`.
"""
import ast
import configparser
import importlib.util
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
INTEGRACAO = RAIZ / "modules" / "sap" / "integracao.py"


def carregarIntegracao():
    spec = importlib.util.spec_from_file_location("integracao_sem_qgis", INTEGRACAO)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def classe(caminho, nome):
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    for no in ast.walk(arvore):
        if isinstance(no, ast.ClassDef) and no.name == nome:
            return no
    return None


def metodo(no, nome):
    for filho in no.body:
        if isinstance(filho, ast.FunctionDef) and filho.name == nome:
            return filho
    return None


def versao(texto):
    return tuple(int(p) for p in texto.split("-")[0].split("."))


class TestContratoNoPlugin(unittest.TestCase):
    """O Operador lê o contrato no objeto do plugin: atributo e métodos com estes nomes."""

    @classmethod
    def setUpClass(cls):
        cls.integracao = carregarIntegracao()
        cls.plugin = classe(RAIZ / "editionPlugin.py", "EditionPlugin")

    def test_atributo_de_versao_igual_ao_do_modulo(self):
        valor = None
        for filho in self.plugin.body:
            if isinstance(filho, ast.Assign) and any(
                isinstance(alvo, ast.Name) and alvo.id == "INTEGRACAO_SAP_OPERADOR" for alvo in filho.targets
            ):
                valor = ast.literal_eval(filho.value)
        self.assertIsNotNone(valor, "EditionPlugin sem INTEGRACAO_SAP_OPERADOR")
        self.assertGreaterEqual(valor, 1)
        self.assertEqual(valor, self.integracao.VERSAO_CONTRATO)

    def test_assinaturas_dos_dois_metodos(self):
        carta = metodo(self.plugin, "abrirCartaDaAtividade")
        barra = metodo(self.plugin, "mostrarFerramentasDeEdicao")
        self.assertIsNotNone(carta, "EditionPlugin sem abrirCartaDaAtividade")
        self.assertIsNotNone(barra, "EditionPlugin sem mostrarFerramentasDeEdicao")
        self.assertEqual([a.arg for a in carta.args.args], ["self", "sessao", "lote", "folhas", "parent"])
        self.assertEqual(len(carta.args.defaults), 1, "só parent tem valor padrão")
        self.assertEqual([a.arg for a in barra.args.args], ["self", "parent"])

    def test_metadata_na_versao_do_contrato(self):
        leitor = configparser.ConfigParser()
        leitor.read(RAIZ / "metadata.txt", encoding="utf-8")
        self.assertGreaterEqual(
            versao(leitor.get("general", "version")), versao(self.integracao.VERSAO_DO_PLUGIN)
        )

    def test_aba_tem_a_preselecao(self):
        aba = classe(RAIZ / "modules" / "sap" / "abaProdutos.py", "AbaProdutosSap")
        pre = metodo(aba, "preselecionar")
        self.assertIsNotNone(pre, "AbaProdutosSap sem preselecionar")
        self.assertEqual([a.arg for a in pre.args.args], ["self", "lote", "folhas"])


class TestConferencias(unittest.TestCase):
    """O que o Operador manda é conferido antes de abrir qualquer janela."""

    @classmethod
    def setUpClass(cls):
        cls.integracao = carregarIntegracao()

    def test_sessao_com_token_funcao(self):
        sessao = self.integracao.conferirSessao(
            {"servidor": "http://sap.invalid/api", "token": lambda: "t", "reautenticar": "não é função"}
        )
        self.assertEqual(sessao["servidor"], "http://sap.invalid/api")
        self.assertTrue(callable(sessao["token"]))
        self.assertIsNone(sessao["reautenticar"])
        self.assertIsNone(sessao["usuario"])

    def test_sessao_sem_servidor_ou_token_recusada(self):
        erro = self.integracao.ErroIntegracao
        for ruim in (None, [], {"token": "t"}, {"servidor": "http://s", "token": "  "}, {"servidor": "http://s"}):
            with self.assertRaises(erro, msg=repr(ruim)):
                self.integracao.conferirSessao(ruim)

    def test_lote_sem_id_recusado(self):
        with self.assertRaises(self.integracao.ErroIntegracao) as caso:
            self.integracao.conferirLote({"nome": "Lote sem id"})
        self.assertIn("lote_id", str(caso.exception))
        self.assertEqual(self.integracao.conferirLote({"id": 12})["id"], 12)

    def test_folhas_sem_repeticao_e_so_com_uuid(self):
        folhas = self.integracao.conferirFolhas(
            [
                {"uuid_versao": "u-1", "mi": "2833-1"},
                {"uuid_versao": "u-1", "mi": "2833-1"},
                {"mi": "sem uuid"},
                "não é dict",
                {"uuid_versao": " u-2 ", "inom": "SG-22"},
            ]
        )
        self.assertEqual([f["uuid_versao"] for f in folhas], ["u-1", "u-2"])
        self.assertEqual(folhas[1]["inom"], "SG-22")

    def test_sem_folha_recusado(self):
        with self.assertRaises(self.integracao.ErroIntegracao) as caso:
            self.integracao.conferirFolhas([{"mi": "2833-1"}])
        self.assertIn("metadado_edicao", str(caso.exception))

    def test_resposta_tem_as_tres_chaves(self):
        self.assertEqual(
            self.integracao.resposta(False, "motivo"), {"ok": False, "mensagem": "motivo", "avisado": False}
        )


if __name__ == "__main__":
    unittest.main()
