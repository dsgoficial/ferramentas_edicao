# -*- coding: utf-8 -*-
"""Prova da entrada do SAP Operador (2.6.0), no QGIS 4 real, sem interface.

Decisão do chefe da DGEO de 2026-12-07 ("Botão na atividade"): na atividade de
Edição em execução, o painel do SAP Operador chama "Gerar carta" e "Ferramentas
de edição" deste plugin, instalado à parte, com a sessão do Operador e as
folhas da unidade de trabalho. Esta prova roda o código de verdade
(`modules/sap/integracao.py`, `abaProdutos.py`, `sessao.py`, `provedor.py` e o
diálogo `EditionPluginDialog`) contra o servidor FALSO do SAP Operador
(`SAP_Operador/tests/versionamento/servidor_falso.py`, pelo caminho), estendido
aqui com as rotas de projetos, lotes e folhas do lote na forma do servidor
(controle_acervo, `metadado_ctrl.js` listarFolhasJsonEdicaoLote). Sobe no
loopback, em porta livre, só durante a prova. O SAP Operador é simulado pelo
que ele entrega: o dicionário da sessão (servidor com o `/api`, o token como
FUNÇÃO e o novo login dele).

Uso (Windows, QGIS 4):
    set QT_QPA_PLATFORM=offscreen
    "<QGIS>\\bin\\python-qgis.bat" tests\\sap\\prova_integracao_operador.py <saida.json> [--operador <pasta SAP_Operador>] [--plugin-pai <pasta que contém ferramentas_edicao>]

Sai com código 1 quando alguma conferência falha.

Como reprova o código anterior (2.5.0, `git archive` do HEAD da sap3 numa pasta
`ferramentas_edicao` passada em --plugin-pai): lá não há `modules/sap/integracao.py`
nem `AbaProdutosSap.preselecionar`, e a prova para no import; os blocos medem
também o comportamento:

- `contrato_*`: o pedido sem servidor, sem token, sem lote ou sem folha volta
  com o motivo e NÃO abre o diálogo (`initialize` não é chamado).
- `sessao_*`: a sessão do Operador substitui o login anterior deste plugin
  (outro usuário), o token é lido da função dele a cada pedido e, sem conexão
  do Operador no provedor dono, a conexão passa a existir com o token dele. Na
  2.5.0 a sessão `operador` não registrava conexão, e a carta caía em "Sem
  conexão com o versionamento do SAP".
- `aba_*`: a aba relê projetos e lotes, escolhe o projeto e o lote da atividade
  e marca exatamente as folhas da UT (a que não está no lote fica fora, com o
  rótulo na mensagem); outro lote, fora da lista do usuário, deixa a escolha à
  mão com o motivo.
- `confirmacao_*`: abrir a carta não pede o JSON de nenhuma folha (o JSON só
  sai na exportação) nem chama o run do controlador; o diálogo é aberto
  (`exec`) e a resposta é `ok`.
- `token_*`: com o token vencido, o 401 chama o novo login DO OPERADOR e repete
  o pedido com o token novo.
- `barra_*`: "Ferramentas de edição" mostra a barra escondida, expande o botão
  de colapso, não ativa ferramenta e avisa quando o projeto não tem camada
  `edicao_` (e conta quando tem).
"""
import argparse
import copy
import importlib
import importlib.util
import json
import os
import sys
import threading
import time
import traceback
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

AQUI = Path(__file__).resolve().parent
PLUGIN = AQUI.parents[1]

parser = argparse.ArgumentParser()
parser.add_argument("saida")
parser.add_argument("--operador", default=str(PLUGIN.parent / "SAP_Operador"))
parser.add_argument("--plugin-pai", default=str(PLUGIN.parent))
ARGS = parser.parse_args()

from qgis.core import QgsApplication, QgsProject, QgsVectorLayer  # noqa: E402

app = QgsApplication([], True)
app.initQgis()
# `config/jsonStructure.py` importa `qgis.processing`, que mora nos plugins do QGIS.
sys.path.append(os.path.join(QgsApplication.prefixPath(), "python", "plugins"))
sys.path.insert(0, ARGS.plugin_pai)

log = {"checks": {}, "erros": []}


def check(nome, condicao, detalhe=None):
    log["checks"][nome] = {"ok": bool(condicao), "detalhe": detalhe}
    print(("OK    " if condicao else "FALHA ") + nome + ("" if detalhe is None else ": " + str(detalhe)))


def carregarPacote(nome, pasta):
    """Carrega `pasta` como o pacote `nome` (import relativo funciona)."""
    spec = importlib.util.spec_from_file_location(
        nome, os.path.join(pasta, "__init__.py"), submodule_search_locations=[pasta]
    )
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def esperar(condicao, segundos=10.0):
    """Gira o laço de eventos (as QgsTask entregam o resultado nele) até a condição
    valer ou o tempo acabar; devolve a condição."""
    from qgis.PyQt.QtCore import QCoreApplication

    limite = time.perf_counter() + segundos
    while time.perf_counter() < limite:
        QCoreApplication.processEvents()
        if condicao():
            return True
        time.sleep(0.005)
    QCoreApplication.processEvents()
    return bool(condicao())


# Servidor falso com as rotas de produtos do SAP 3.0 ------------------------------------

PROJETOS = [
    {"projeto_id": 1, "projeto": "Projeto de Foz", "descricao": None, "status": "Em execução", "lotes": 1},
    {"projeto_id": 2, "projeto": "Projeto alheio", "descricao": None, "status": "Em execução", "lotes": 1},
]
LOTES = [
    {"id": 12, "nome": "Lote de Foz", "pit": 2026, "projeto": "Projeto de Foz"},
    {"id": 8, "nome": "Lote alheio", "pit": 2026, "projeto": "Projeto alheio"},
]


def folha(letra, mi, inom, nome):
    return {"uuid_versao": "uuid-" + letra, "versao_id": ord(letra), "produto_id": 100 + ord(letra),
            "mi": mi, "inom": inom, "nome": nome, "escala": 25000,
            "subtipo_produto": {"id": 2, "nome": "Carta Topográfica - T34-700"},
            "fase": {"id": 4, "nome": "Edição"}, "subfase": {"id": 40, "nome": "Edição da carta"},
            "situacao": "em_execucao", "faltas": []}


FOLHAS = [
    folha("A", "2833-1", "SG-22-V-C-II-1", "Foz Oeste"),
    folha("B", "2833-2", "SG-22-V-C-II-2", "Foz Leste"),
    folha("C", "2833-3", "SG-22-V-C-II-3", "Foz Sul"),
]


def iniciarComProdutos(falso):
    """O servidor falso do SAP Operador com projetos, lotes e folhas do lote 12."""
    estado = falso.Estado()

    def envelope(dados):
        return {"version": "3.57.0", "success": True, "message": "ok", "dados": dados}

    def produtos(path):
        if path == "/api/acompanhamento/projetos":
            return 200, envelope(copy.deepcopy(PROJETOS))
        if path == "/api/acompanhamento/lotes":
            return 200, envelope(copy.deepcopy(LOTES))
        prefixo = "/api/metadados/json_edicao/lote/"
        if path.startswith(prefixo) and path.endswith("/folhas"):
            loteId = path[len(prefixo):-len("/folhas")]
            if loteId != "12":
                return 404, {"version": "3.57.0", "success": False, "message": "Lote não encontrado"}
            return 200, envelope({"lote": {"id": 12, "nome": "Lote de Foz", "projeto_id": 1,
                                           "projeto_nome": "Projeto de Foz"}, "folhas": copy.deepcopy(FOLHAS)})
        if path.startswith("/api/metadados/json_edicao/produto/"):
            # A prova exige que NINGUÉM peça isto antes de confirmar a exportação.
            return 404, {"version": "3.57.0", "success": False, "message": "Versão não encontrada"}
        return None

    original = falso.Handler._route

    class Handler(falso.Handler):
        pass

    Handler.estado = estado

    def _route(self, method):
        path = urlsplit(self.path).path
        if method == "GET":
            with estado.lock:
                resposta = produtos(path)
                if resposta is not None:
                    estado.pedidos.append({"method": method, "path": path, "query": {}, "body": None,
                                           "authorization": self.headers.get("Authorization"),
                                           "actor_header": None})
                    auth = self.headers.get("Authorization") or ""
                    if auth.replace("Bearer ", "") != estado.token:
                        return self._send(401, {"version": "3.57.0", "success": False, "message": "Token inválido"})
                    return self._send(*resposta)
        return original(self, method)

    Handler._route = _route
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor, estado, "http://127.0.0.1:" + str(servidor.server_address[1])


def principal():
    operador = Path(ARGS.operador)
    sys.path.insert(0, str(operador / "tests" / "versionamento"))
    falso = importlib.import_module("servidor_falso")
    # O SAP Operador carrega PRIMEIRO e registra o provedor (o dono, como no QGIS).
    carregarPacote("operador_versionamento", str(operador / "modules" / "versionamento"))
    provOperador = importlib.import_module("operador_versionamento.provider")
    provOperador.register_provider()

    from qgis.PyQt import QtWidgets
    from qgis.PyQt.QtGui import QAction

    from ferramentas_edicao.modules.sap import integracao, provedor
    from ferramentas_edicao.modules.sap import sessao as sessaoSap
    from ferramentas_edicao.modules.sap.sessao import SessaoSap
    from ferramentas_edicao.modules.versionamento.client import service_base
    from ferramentas_edicao.resources.dialogs.editionPluginDialog import EditionPluginDialog

    avisos = []
    QtWidgets.QMessageBox.warning = staticmethod(lambda parent, titulo, texto, *a, **k: avisos.append(texto))

    servidor, estado, url = iniciarComProdutos(falso)

    # O "SAP Operador": o token dele mora aqui, e o novo login o renova.
    operadorEstado = {"token": estado.token, "relogins": 0}

    def reautenticarDoOperador():
        operadorEstado["relogins"] += 1
        operadorEstado["token"] = estado.token
        return True

    sessaoDoOperador = {
        "servidor": url + "/api",  # o sapApi.getServer() do Operador leva o /api
        "token": lambda: operadorEstado["token"],
        "reautenticar": reautenticarDoOperador,
        "usuario": "operador.teste",
    }
    loteDaAtividade = {"id": 12, "nome": "Lote de Foz", "projeto": "Projeto de Foz"}
    folhasDaUt = [
        {"uuid_versao": "uuid-A", "mi": "2833-1", "inom": "SG-22-V-C-II-1"},
        {"uuid_versao": "uuid-C", "mi": "2833-3", "inom": "SG-22-V-C-II-3"},
        # Folha da UT que não está na lista do lote (versão movida de lote, por exemplo).
        {"uuid_versao": "uuid-X", "mi": "2833-4", "inom": "SG-22-V-C-II-4"},
    ]

    # 1. Contrato: pedido incompleto não abre nada -------------------------------------------
    class PluginFalso:
        def __init__(self):
            self.inicializado = 0
            self.dlg = None

        def initialize(self):
            self.inicializado += 1

    for nome, pedido in (
        ("contrato_sem_servidor", (dict(sessaoDoOperador, servidor=""), loteDaAtividade, folhasDaUt)),
        ("contrato_sem_token", (dict(sessaoDoOperador, token=""), loteDaAtividade, folhasDaUt)),
        ("contrato_sem_lote", (sessaoDoOperador, {"nome": "sem id"}, folhasDaUt)),
        ("contrato_sem_folha", (sessaoDoOperador, loteDaAtividade, [{"mi": "2833-1"}])),
    ):
        falsoPlugin = PluginFalso()
        resposta = integracao.abrirCarta(falsoPlugin, *pedido)
        check(nome, resposta["ok"] is False and resposta["mensagem"] and falsoPlugin.inicializado == 0, resposta)

    # 2. Sessão do Operador no lugar do login anterior deste plugin ----------------------------
    # O servidor falso dá o mesmo token a todo login: quem lê a conexão se confere
    # pela sessão dona da função de token (`client._token` é o `SessaoSap.token`).
    anterior = sessaoSap.definir(SessaoSap.entrar(url, "usuario.anterior", "senha-ficticia"))
    base = service_base(url)
    check("sessao_sem_conexao_antes_do_login", provOperador.connection_for(base) is None, None)
    provedor.conectar(anterior)

    def donoDoToken():
        conexaoAtual = provOperador.connection_for(base)
        funcao = getattr(getattr(conexaoAtual, "client", None), "_token", None)
        return getattr(funcao, "__self__", None)

    check("sessao_conexao_do_login_anterior", donoDoToken() is anterior, None)
    dados = integracao.conferir(sessaoDoOperador, loteDaAtividade, folhasDaUt)
    integracao.ativarSessao(dados["sessao"])
    atual = sessaoSap.atual()
    check("sessao_e_a_do_operador", atual is not anterior and atual.origem == "operador"
          and atual.usuario == "operador.teste" and atual.token() == operadorEstado["token"],
          {"origem": atual.origem, "usuario": atual.usuario})
    check("sessao_servidor_sem_api", atual.servidor == url, atual.servidor)
    check("sessao_conexao_passa_a_ler_pela_sessao_do_operador", donoDoToken() is atual, None)
    # O token é lido da função do Operador a cada pedido, não copiado na hora.
    operadorEstado["token"] = "tok-trocado"
    check("sessao_token_lido_a_cada_pedido", provOperador.connection_for(base).client.token == "tok-trocado", None)
    operadorEstado["token"] = estado.token
    # Uma conexão que o próprio Operador registrou não é trocada.
    conexaoDoOperador = provOperador.register_connection(base, lambda: operadorEstado["token"])
    integracao.ativarSessao(dados["sessao"])
    check("sessao_conexao_do_operador_fica", provOperador.connection_for(base) is conexaoDoOperador, None)

    # 3. A aba pré-selecionada --------------------------------------------------------------
    dialogo = EditionPluginDialog()
    antes = len(estado.pedidos)
    integracao.prepararDialogo(dialogo, dados)
    aba = dialogo.abaSap
    esperar(lambda: aba._preselecao is None and not aba.ocupada())
    check("aba_modo_sap", dialogo.modoAtual() == "sap", dialogo.modoAtual())
    check("aba_projeto_e_lote_da_atividade",
          aba.comboProjeto.currentText() == "Projeto de Foz" and aba.comboLote.currentText() == "Lote de Foz",
          {"projeto": aba.comboProjeto.currentText(), "lote": aba.comboLote.currentText()})
    marcadas = [f["uuid_versao"] for f in dialogo.folhasMarcadas()]
    check("aba_marca_so_as_folhas_da_ut", marcadas == ["uuid-A", "uuid-C"], marcadas)
    texto = aba.situacaoAtividade.text()
    check("aba_diz_o_que_marcou_e_o_que_ficou_fora",
          "2 folha(s)" in texto and "2833-4" in texto and aba.situacaoAtividade.isVisibleTo(aba), texto)
    novos = estado.pedidos[antes:]
    caminhos = [p["path"] for p in novos]
    check("aba_releu_projetos_lotes_e_folhas", {"/api/acompanhamento/projetos", "/api/acompanhamento/lotes",
                                                "/api/metadados/json_edicao/lote/12/folhas"} <= set(caminhos), caminhos)
    check("aba_pedidos_com_o_token_do_operador",
          all((p["authorization"] or "") == operadorEstado["token"] for p in novos), None)
    check("confirmacao_nenhum_json_de_folha_pedido",
          not any(c.startswith("/api/metadados/json_edicao/produto/") for c in caminhos), caminhos)

    # Lote fora da lista do usuário: escolha à mão, com o motivo.
    aba.preselecionar({"id": 999, "nome": "Lote sumido", "projeto": None}, dados["folhas"])
    esperar(lambda: aba._preselecao is None and not aba.ocupada())
    check("aba_lote_fora_da_lista_diz_o_motivo", "não está na lista de lotes" in aba.situacaoAtividade.text(),
          aba.situacaoAtividade.text())

    # 4. Token vencido: o novo login é o do Operador ---------------------------------------------
    integracao.prepararDialogo(dialogo, dados)
    esperar(lambda: aba._preselecao is None and not aba.ocupada())
    estado.token = "tok-renovado-pelo-operador"
    relogins = operadorEstado["relogins"]
    aba.atualizar()
    esperar(lambda: not aba.ocupada())
    check("token_401_refaz_o_login_do_operador",
          operadorEstado["relogins"] == relogins + 1 and len(aba.folhas) == 3,
          {"relogins": operadorEstado["relogins"] - relogins, "folhas": len(aba.folhas)})
    ultimo = [p for p in estado.pedidos if p["path"] == "/api/metadados/json_edicao/lote/12/folhas"][-1]
    check("token_repetido_com_o_token_novo", ultimo["authorization"] == "tok-renovado-pelo-operador",
          ultimo["authorization"])

    # 5. abrirCarta inteiro: abre o diálogo e não exporta ------------------------------------------
    class PluginComDialogo:
        def __init__(self, dlg):
            self.dlg = None
            self._dlg = dlg
            self.execs = 0
            self.runs = 0

        def initialize(self):
            self.dlg = self._dlg

    plugin = PluginComDialogo(EditionPluginDialog())

    def execDaProva():
        plugin.execs += 1
        esperar(lambda: plugin.dlg.abaSap._preselecao is None and not plugin.dlg.abaSap.ocupada())
        return 0

    plugin._dlg.exec = execDaProva
    plugin._dlg.pushButton.clicked.connect(lambda *a: setattr(plugin, "runs", plugin.runs + 1))
    antes = len(estado.pedidos)
    resposta = integracao.abrirCarta(plugin, sessaoDoOperador, loteDaAtividade, folhasDaUt)
    check("confirmacao_abre_o_dialogo_e_responde_ok", resposta["ok"] is True and plugin.execs == 1, resposta)
    check("confirmacao_nao_aciona_gerar_cartas", plugin.runs == 0, plugin.runs)
    check("confirmacao_folhas_marcadas_no_dialogo",
          [f["uuid_versao"] for f in plugin.dlg.folhasMarcadas()] == ["uuid-A", "uuid-C"],
          [f["uuid_versao"] for f in plugin.dlg.folhasMarcadas()])
    check("confirmacao_sem_json_de_folha_no_abrir",
          not any(p["path"].startswith("/api/metadados/json_edicao/produto/") for p in estado.pedidos[antes:]),
          None)

    # 6. "Ferramentas de edição" -------------------------------------------------------------------
    class Barra:
        def __init__(self):
            self.mensagens = []

        def pushMessage(self, titulo, texto, nivel, duracao):
            self.mensagens.append((titulo, texto, nivel))

    class IfaceFalsa:
        def __init__(self):
            self.barra = Barra()

        def messageBar(self):
            return self.barra

    class Colapso:
        def __init__(self):
            self._action = QAction("Expandir/Colapsar Barra")
            self._action.setCheckable(True)
            self.estados = []

        def toggleToolbar(self, checked=None):
            self.estados.append(checked)

    class Ferramentas:
        def __init__(self):
            self.collapseButton = Colapso()

    class PluginComBarra:
        def __init__(self):
            self.iface = IfaceFalsa()
            self.toolBar = QtWidgets.QToolBar("ferramentas_edicao")
            self.toolBar.setVisible(False)
            self.tools = Ferramentas()

    janela = QtWidgets.QMainWindow()
    comBarra = PluginComBarra()
    janela.addToolBar(comBarra.toolBar)
    comBarra.toolBar.setVisible(False)
    QgsProject.instance().clear()
    resposta = integracao.mostrarFerramentas(comBarra)
    check("barra_visivel_e_expandida", comBarra.toolBar.isVisibleTo(janela)
          and comBarra.tools.collapseButton._action.isChecked() and comBarra.tools.collapseButton.estados == [True],
          comBarra.tools.collapseButton.estados)
    check("barra_sem_camada_edicao_avisa", resposta["ok"] and "não tem camada edicao_" in resposta["mensagem"]
          and resposta["avisado"] and len(comBarra.iface.barra.mensagens) == 1, resposta)
    camada = QgsVectorLayer("LineString?crs=EPSG:4674", "edicao_texto_generico_l", "memory")
    QgsProject.instance().addMapLayer(camada)
    resposta = integracao.mostrarFerramentas(comBarra)
    check("barra_conta_as_camadas_edicao", "1 camada(s) edicao_" in resposta["mensagem"], resposta["mensagem"])
    QgsProject.instance().clear()

    servidor.shutdown()


try:
    principal()
except Exception:
    log["erros"].append(traceback.format_exc())
    print(traceback.format_exc())

falhas = [nome for nome, c in log["checks"].items() if not c["ok"]]
log["falhas"] = falhas
Path(ARGS.saida).write_text(json.dumps(log, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print("{0} conferências, {1} falhas{2}".format(len(log["checks"]), len(falhas), "; ERRO" if log["erros"] else ""))
app.exitQgis()
sys.exit(1 if falhas or log["erros"] or not log["checks"] else 0)
