# -*- coding: utf-8 -*-
"""Prova da licença do produto nos dois modos da exportação, no QGIS 4 real, sem interface.

Decisão do chefe da DGEO de 2026-12-05: `licenca_produto` é opcional, mas quando
vem tem de ser exatamente "CC-BY-SA 4.0" ou "CC-BY-NC-SA 4.0", no modo banco (JSON
de edição em arquivo) e no modo SAP 3.0 (JSON do SAP, em memória), e a recusa diz o
valor recebido e os aceitos. Qualquer outro valor caía no quadro de direitos padrão
(factories/compositionSingleton.py, licenseDict) e saía com a licença errada na
folha.

Roda o código de verdade do plugin (`config/jsonStructure.py` e o `run` de
`controllers/mapBuilderController.py`), sem servidor e sem banco: no modo SAP o
JSON da folha entra pelo `entradasDoSap` (o carregar em memória, como o que vem do
SAP), e no modo banco por um arquivo. A folha que passa da validação para no
`getComplementaryData` (o primeiro passo depois dela), sem montar carta.

Uso (Windows, QGIS 4):
    set QT_QPA_PLATFORM=offscreen
    "<QGIS>\\bin\\python-qgis.bat" tests\\sap\\prova_licenca.py <saida.json> [--plugin-pai <pasta que contém ferramentas_edicao>]

Sai com código 1 quando alguma conferência falha; o JSON de saída tem cada
conferência com o detalhe medido.

Como reprova o código antigo (sap3 em c88362c4, `git archive c88362c4` numa pasta
`ferramentas_edicao` passada em --plugin-pai): lá a comparação de licença em
`validate_keys` lia o schema (`item[key]`) e só rodava para chave obrigatória, e a
licença é opcional. Então:

- `validador_*_recusa_*`: o validate_dict aceitava qualquer licença, nos dois modos.
- `mensagem_*`: não havia validate_licenca nem LICENCAS_ACEITAS.
- `run_*_invalida_*`: a folha com licença inválida passava da validação e chegava
  ao getComplementaryData, nos dois modos, sem mensagem de licença.
- `formulario_*`: o campo de licença do formulário "Criar Arquivo JSON" era texto
  livre (QLineEdit); passa a lista fechada com o vazio e as duas aceitas, o padrão
  segue "CC-BY-SA 4.0", e o vazio grava o JSON sem a chave.

Os blocos `*_passa` (licença ausente, nula ou uma das duas) passam nos dois
códigos: a correção não pode recusar o que era certo.

`aceitas_quadro_com_o_nome_da_licenca` (pendência do lançamento decidida em
2026-12-05): o quadro do "CC-BY-NC-SA 4.0" se chamava
reproductionRights_CC-BY-SA_4_0.qpt, o nome da OUTRA licença. Passa a
reproductionRights_CC-BY-NC-SA_4_0.qpt, e o arquivo de nome enganoso não existe
mais. Reprova o código até 95970000, onde o licenseDict apontava o nome velho.
"""
import argparse
import json
import os
import sys
import tempfile
import traceback
from argparse import Namespace
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

AQUI = Path(__file__).resolve().parent
PLUGIN = AQUI.parents[1]

parser = argparse.ArgumentParser()
parser.add_argument("saida")
parser.add_argument("--plugin-pai", default=str(PLUGIN.parent))
ARGS = parser.parse_args()

from qgis.core import QgsApplication  # noqa: E402

app = QgsApplication([], True)
app.initQgis()
# `config/jsonStructure.py` importa `qgis.processing`, que mora nos plugins do QGIS.
sys.path.append(os.path.join(QgsApplication.prefixPath(), "python", "plugins"))
sys.path.insert(0, ARGS.plugin_pai)

log = {"checks": {}, "erros": []}

PRODUTO = "Carta Topográfica"
ACEITAS = ["CC-BY-SA 4.0", "CC-BY-NC-SA 4.0"]
# Fora das aceitas: outra licença CC, a aceita com um espaço a mais (a pior, porque
# parece certa e sairia CC-BY-SA no lugar da NãoComercial), a aceita em minúsculas,
# texto livre e um tipo que não é texto.
INVALIDAS = ["CC-BY 4.0", "CC-BY-NC-SA 4.0 ", "cc-by-sa 4.0", "Domínio público", 4]


def check(nome, condicao, detalhe=None):
    log["checks"][nome] = {"ok": bool(condicao), "detalhe": detalhe}
    print(("OK    " if condicao else "FALHA ") + nome + ("" if detalhe is None else ": " + str(detalhe)))


def exemplo(schema):
    """Um JSON com as chaves obrigatórias do schema, valores de mentira (o mesmo da
    prova_dois_modos)."""
    saida = {}
    for item in schema:
        if not item.get("required"):
            continue
        tipo, filhos = item["type"], item["children"]
        if tipo is dict:
            saida[item["key"]] = exemplo(filhos or [])
        elif tipo is list:
            saida[item["key"]] = [exemplo(filhos)] if filhos else []
        elif tipo is int:
            saida[item["key"]] = 1
        elif tipo is float:
            saida[item["key"]] = 1.0
        elif tipo is bool:
            saida[item["key"]] = True
        else:
            saida[item["key"]] = "x"
    return saida


def comLicenca(dados, licenca):
    """Cópia de `dados` com a licença: "ausente" tira a chave, None grava nulo."""
    dados = json.loads(json.dumps(dados))
    if licenca == "ausente":
        dados.pop("licenca_produto", None)
    else:
        dados["licenca_produto"] = licenca
    return dados


def principal():
    from ferramentas_edicao.config import jsonStructure
    from ferramentas_edicao.config.configDefaults import ConfigDefaults
    from ferramentas_edicao.controllers import mapBuilderController as controllerMod
    from ferramentas_edicao.factories.compositionSingleton import CompositionSingleton

    if (PLUGIN / ".env").exists() or (Path(ARGS.plugin_pai) / "ferramentas_edicao" / ".env").exists():
        log["erros"].append("há um .env na raiz do plugin: o debugMode pula a validação do JSON")

    pasta = Path(tempfile.mkdtemp(prefix="prova_licenca_"))
    mde = pasta / "mde.tif"
    mde.write_bytes(b"mde de mentira: a folha para antes de ler")

    # 1. De onde vêm as aceitas: o quadro de direitos de cada uma ----------------------------
    aceitas = list(getattr(jsonStructure, "LICENCAS_ACEITAS", []))
    check("aceitas_sao_as_duas", aceitas == ACEITAS, aceitas)
    quadros = CompositionSingleton(ConfigDefaults()).licenseDict
    textos = {}
    for licenca in ACEITAS:
        caminho = quadros.get(licenca)
        textos[licenca] = Path(caminho).read_text(encoding="utf-8") if caminho else ""
    check("aceitas_tem_quadro_de_direitos", all(textos.values()),
          {k: str(quadros.get(k)) for k in ACEITAS})
    check("aceitas_quadro_nc_e_o_naocomercial",
          "NãoComercial" in textos["CC-BY-NC-SA 4.0"] and "NãoComercial" not in textos["CC-BY-SA 4.0"]
          and "CompartilhaIgual" in textos["CC-BY-SA 4.0"], None)
    quadroNc = Path(quadros.get("CC-BY-NC-SA 4.0") or "")
    enganoso = quadroNc.parent / "reproductionRights_CC-BY-SA_4_0.qpt"
    check("aceitas_quadro_com_o_nome_da_licenca",
          quadroNc.name == "reproductionRights_CC-BY-NC-SA_4_0.qpt" and quadroNc.is_file() and not enganoso.exists(),
          {"quadro_nc": quadroNc.name, "nome_enganoso_existe": enganoso.exists()})

    # 2. O validador, nos dois modos ---------------------------------------------------------
    base = {
        "arquivo": exemplo(jsonStructure.schema_for(PRODUTO, jsonStructure.ORIGEM_ARQUIVO)),
        "sap": exemplo(jsonStructure.schema_for(PRODUTO, jsonStructure.ORIGEM_SAP)),
    }
    base["sap"]["fonte"]["tipo"] = "sap"
    origens = {"arquivo": jsonStructure.ORIGEM_ARQUIVO, "sap": jsonStructure.ORIGEM_SAP}
    validaLicenca = getattr(jsonStructure, "validate_licenca", None)
    for modo, dados in base.items():
        for licenca in ["ausente", None, *ACEITAS]:
            check("validador_{0}_passa_{1}".format(modo, licenca),
                  jsonStructure.validate_dict(comLicenca(dados, licenca), PRODUTO, origem=origens[modo]), None)
        for licenca in INVALIDAS:
            check("validador_{0}_recusa_{1!r}".format(modo, licenca),
                  not jsonStructure.validate_dict(comLicenca(dados, licenca), PRODUTO, origem=origens[modo]), None)
    for licenca in ["ausente", None, *ACEITAS]:
        mensagem = validaLicenca(comLicenca(base["arquivo"], licenca)) if validaLicenca else None
        check("mensagem_vazia_{0}".format(licenca), mensagem == "", mensagem)
    for licenca in INVALIDAS:
        mensagem = validaLicenca(comLicenca(base["arquivo"], licenca)) if validaLicenca else None
        check("mensagem_diz_o_valor_e_as_aceitas_{0!r}".format(licenca),
              bool(mensagem) and repr(licenca) in mensagem and all('"{0}"'.format(a) in mensagem for a in ACEITAS),
              mensagem)

    # 3. O run do controlador, nos dois modos -------------------------------------------------
    class Parada(BaseException):
        """A folha passou da validação: chegou ao getComplementaryData. BaseException
        porque o modo SAP guarda no relatório o erro inesperado de uma folha
        (Exception) e segue o lote; a parada da prova tem de atravessar."""

    class Controlador(controllerMod.MapBuildController):
        jsonSap = None

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.mensagens = []
            self.chegou = []

        def setColorPalette(self):
            pass

        def _reportError(self, is_headless, message, headlessMessage=None):
            self.mensagens.append(message)
            super()._reportError(is_headless, message, headlessMessage)

        def entradasDoSap(self, dlgCfg):
            # O JSON da folha em memória, como o `carregar` que busca no SAP.
            folha = {"uuid_versao": "uuid-licenca"}
            return [("folha uuid-licenca", folha, lambda: json.loads(json.dumps(self.jsonSap)))]

        def getComplementaryData(self, dados):
            self.chegou.append(dados.get("licenca_produto", "ausente"))
            raise Parada()

    def jsonDaFolha(modo):
        dados = json.loads(json.dumps(base[modo]))
        dados.update({"tipo_produto": PRODUTO, "versao_produto": "2.0", "inom": "SG-22-V-C-II-1",
                      "nome": "Foz Oeste", "mde_diagrama_elevacao": {"caminho_mde": str(mde), "epsg": "4674"}})
        return dados

    saidaExport = pasta / "saida"
    saidaExport.mkdir()
    comum = dict(tipo="Carta Topográfica 2.0", exportFolder=str(saidaExport), sapUsername=None,
                 sapPassword=None, token=None, exportTiff=False, exportTiffWithoutGrid=False,
                 disableAdditionalMasks=False)

    def rodar(modo, licenca):
        dados = comLicenca(jsonDaFolha(modo), licenca)
        if modo == "sap":
            argumentos = Namespace(json=[], username=None, password=None, sap="http://127.0.0.1:9",
                                   uuid=["uuid-licenca"], lote=None, **comum)
        else:
            arquivo = pasta / "folha_{0}.json".format(len(list(pasta.glob("folha_*.json"))))
            arquivo.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
            argumentos = Namespace(json=[str(arquivo)], username="usuario_prova", password="senha-ficticia",
                                   sap=None, uuid=[], lote=None, **comum)
        controlador = Controlador(argumentos, None, ConfigDefaults())
        controlador.jsonSap = dados
        try:
            controlador.run()
            parou = False
        except Parada:
            parou = True
        relatorio = [m for item in (controlador.relatorioSap or []) for m in item.get("mensagens", [])]
        return {"chegou": controlador.chegou, "parou": parou, "mensagens": controlador.mensagens,
                "relatorio": relatorio}

    for modo in ("banco", "sap"):
        chave = "sap" if modo == "sap" else "arquivo"
        for licenca in ["ausente", *ACEITAS]:
            r = rodar(chave, licenca)
            check("run_{0}_passa_{1}".format(modo, licenca),
                  r["parou"] and r["chegou"] == [licenca]
                  and not any("licen" in m.lower() for m in r["mensagens"]), r)
        for licenca in INVALIDAS:
            r = rodar(chave, licenca)
            check("run_{0}_invalida_recusada_antes_da_carta_{1!r}".format(modo, licenca),
                  not r["parou"] and r["chegou"] == [], r)
            ditas = r["relatorio"] if modo == "sap" else r["mensagens"]
            check("run_{0}_invalida_diz_o_valor_e_as_aceitas_{1!r}".format(modo, licenca),
                  any(repr(licenca) in m and all('"{0}"'.format(a) in m for a in ACEITAS) for m in ditas), ditas)

    # 4. O formulário "Criar Arquivo JSON": lista fechada, o vazio grava sem a chave ---------
    from qgis.PyQt import QtWidgets
    from ferramentas_edicao.config import exportJsonBuilder
    from ferramentas_edicao.resources.dialogs.editionPluginDialog import EditionPluginDialog

    dialogo = EditionPluginDialog()
    dialogo.open_json_form()
    campo = dialogo.json_form_dialog.findChild(QtWidgets.QWidget, "input_licenciamento")
    ehLista = isinstance(campo, QtWidgets.QComboBox)
    itens = [campo.itemText(i) for i in range(campo.count())] if ehLista else None
    check("formulario_licenca_e_lista_fechada", ehLista and not campo.isEditable() and itens == ["", *ACEITAS],
          {"widget": type(campo).__name__, "itens": itens})
    check("formulario_licenca_padrao_cc_by_sa",
          ehLista and campo.currentText() == "CC-BY-SA 4.0",
          campo.currentText() if ehLista else (campo.text() if campo is not None else None))
    formulario = campo.parent() if campo is not None else None
    while formulario is not None and not hasattr(formulario, "input_produto"):
        formulario = formulario.parent()
    for indice, esperado in enumerate(["ausente", *ACEITAS]):
        if not ehLista or formulario is None:
            check("formulario_grava_{0}".format(esperado), False, "sem a lista no formulário")
            continue
        campo.setCurrentIndex(indice)
        gerado = exportJsonBuilder.build_export_json(exportJsonBuilder.collect_export_form_fields(formulario))
        gravada = gerado.get("licenca_produto", "ausente")
        check("formulario_grava_{0}".format(esperado),
              gravada == esperado and jsonStructure.validate_licenca(gerado) == "", gravada)
    dialogo.json_form_dialog.close()


try:
    principal()
except Exception:
    log["erros"].append(traceback.format_exc())
    print(traceback.format_exc())

falhas = [n for n, c in log["checks"].items() if not c["ok"]]
log["resumo"] = {"conferencias": len(log["checks"]), "falhas": falhas}
Path(ARGS.saida).write_text(json.dumps(log, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
print("{0} conferências, {1} falha(s), {2} erro(s)".format(len(log["checks"]), len(falhas), len(log["erros"])))
app.exitQgis()
sys.exit(1 if falhas or log["erros"] else 0)
