# -*- coding: utf-8 -*-
"""Prova da leitura da carta pelo SAP 3.0, no QGIS 4 real, sem interface.

Roda o código de verdade do plugin (`modules/sap/`, a cópia do provedor em
`modules/versionamento/`, `config/jsonStructure.py`) contra o servidor FALSO
do SAP Operador (`SAP_Operador/tests/versionamento/servidor_falso.py`,
importado pelo caminho), que sobe no loopback, em porta livre, só durante a
prova. Nenhum sistema real é tocado.

Uso (Windows, QGIS 4):
    set QT_QPA_PLATFORM=offscreen
    "<QGIS>\\bin\\python-qgis.bat" tests\\sap\\prova_fonte_sap.py <saida.json> [--operador <pasta SAP_Operador>] [--plugin-pai <pasta que contém ferramentas_edicao>]

Sai com código 1 quando alguma conferência falha; o JSON de saída tem cada
conferência com o detalhe medido.

O que cada bloco prova, e como reprova o código antigo (2.3.16, `git archive
HEAD` numa pasta `ferramentas_edicao` passada em --plugin-pai): o 2.3.16 não
tem `modules/sap/` nem `modules/versionamento/`, e a prova para no import. Os
blocos abaixo medem também o comportamento antigo, para que a reprovação não
dependa só do import:

- `dono_*`: o SAP Operador registra o provedor ANTES. A conexão registrada na
  cópia deste plugin (o caminho ingênuo) deixa a camada inválida ("Sem
  conexão"); a registrada pelo `provedor.conectar` (no módulo dono) abre.
- `folha_*`: folha de 15' a 25° S, camada em EPSG:31982. Ponto 1 m FORA da
  borda sul (no meio dela) e ponto 1 m DENTRO da borda norte. O filtro novo
  (moldura densificada) tira o de fora e mantém o de dentro; o filtro com a
  moldura de 4 cantos (como o SQL antigo) erra os dois, e a prova exige que
  erre, para mostrar que o caso discrimina.
- `tabela_*`: camada de memória sem tabela no endereço: o `uri().table()`
  antigo devolve '' e `tabelaDaCamada` devolve o nome.
- `json_*`: o JSON que vem do SAP (origem ORIGEM_SAP, 2.5.0) com `banco` e sem
  `fonte` é recusado com o motivo; com `fonte`, aceito. O JSON em arquivo (modo
  banco) é provado em `prova_dois_modos.py`.
- `grid_*`: grid numérico só FORA da folha: o `featureCount()` antigo (classe
  inteira) aprovaria; o pedido por área com limite 1 reprova. Com um ponto
  dentro, aprova.
- `modelo_*`: modelo do repositório igual à fonte passa; versão diferente é
  recusada. A carta ortoimagem sobre a EDGV Topo 2.0 passa (desde 2026-12-07 é
  o modelo dela), e sobre uma base que não é Topo (a EDGV Orto 3.0) é recusada.
- `atividade_*`: o clone da atividade só é lido quando o pacote diz o mesmo
  dado de produção da fonte; outro dado ou pacote sem o dado leem a base.
- `login_*`: o login vai com `cliente: 'ferramentas_edicao'`, `plugins` e
  `qgis`, sem `versao`; o token vencido (401) refaz o login e repete o pedido,
  nas rotas do SAP e no repasse do provedor.
- `operador_*`: a conexão que o SAP Operador registrou para o servidor vira a
  sessão deste plugin e não é substituída.
"""
import argparse
import importlib
import importlib.util
import json
import os
import sys
import traceback
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

AQUI = Path(__file__).resolve().parent
PLUGIN = AQUI.parents[1]

parser = argparse.ArgumentParser()
parser.add_argument("saida")
parser.add_argument("--operador", default=str(PLUGIN.parent / "SAP_Operador"))
parser.add_argument("--plugin-pai", default=str(PLUGIN.parent))
ARGS = parser.parse_args()

from qgis.core import (  # noqa: E402
    QgsApplication,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsProject,
    QgsRectangle,
    QgsVectorLayer,
)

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


def principal():
    operador = Path(ARGS.operador)
    # O servidor falso do SAP Operador, pelo caminho (só biblioteca padrão).
    sys.path.insert(0, str(operador / "tests" / "versionamento"))
    falso = importlib.import_module("servidor_falso")

    # 1. O SAP Operador carrega PRIMEIRO e registra o provedor.
    carregarPacote("operador_versionamento", str(operador / "modules" / "versionamento"))
    provOperador = importlib.import_module("operador_versionamento.provider")
    check("dono_operador_registrou", provOperador.register_provider() is not False)

    from ferramentas_edicao.config import jsonStructure
    from ferramentas_edicao.modules.sap import fonte as fonteMod
    from ferramentas_edicao.modules.sap import provedor
    from ferramentas_edicao.modules.sap.camadas import tabelaDaCamada
    from ferramentas_edicao.modules.sap.folha import filtroDaFolha
    from ferramentas_edicao.modules.sap.sessao import SessaoSap
    from ferramentas_edicao.modules.versionamento import provider as copia
    from ferramentas_edicao.modules.versionamento.client import service_base

    servidor, estado, url = falso.iniciar()
    base = estado.atividade  # o falso só serve o repositório da "atividade"
    modelo = {"digest": "e" * 64, "name": "EDGV Topo 2.0", "version": "0.20.0", "domains": {}, "classes": {}}
    estado.model = lambda: modelo
    for nome in ("edgv.edicao_teste_p", "edgv.edicao_grid_numerico_p"):
        estado.specs[nome] = {"name": nome, "geometry_type": "Point", "srid": 31982, "z": False,
                              "fields": [{"name": "nome", "kind": "text", "nullable": True}]}
        estado.features[nome] = {}

    # A folha: 15' x 15' a 25° S (1:50.000), em EPSG:4674; a camada em 31982.
    moldura = QgsGeometry.fromRect(QgsRectangle(-51.0, -25.0, -50.75, -24.75))
    paraUtm = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4674"),
                                     QgsCoordinateReferenceSystem("EPSG:31982"), QgsProject.instance())
    sul = paraUtm.transform(QgsPointXY(-50.875, -25.0))
    norte = paraUtm.transform(QgsPointXY(-50.875, -24.75))
    centro = paraUtm.transform(QgsPointXY(-50.875, -24.875))

    def ponto(nomeDataset, rotulo, x, y):
        identidade = falso._id()
        estado.features[nomeDataset][identidade] = {"id": identidade, "properties": {"nome": rotulo},
                                                    "geometry": {"type": "Point", "coordinates": [x, y]}}

    ponto("edgv.edicao_teste_p", "centro", centro.x(), centro.y())
    ponto("edgv.edicao_teste_p", "fora_sul_1m", sul.x(), sul.y() - 1.0)
    ponto("edgv.edicao_teste_p", "dentro_norte_1m", norte.x(), norte.y() - 1.0)
    fora = paraUtm.transform(QgsPointXY(-50.5, -24.875))
    ponto("edgv.edicao_grid_numerico_p", "fora_da_folha", fora.x(), fora.y())

    # 2. Login (cliente ferramentas_edicao) -------------------------------------------
    sessao = SessaoSap.entrar(url, "usuario.teste", "senha-ficticia")
    login = [p for p in estado.pedidos if p["path"] == "/api/login"][-1]["body"]
    check("login_cliente", login.get("cliente") == "ferramentas_edicao", login.get("cliente"))
    check("login_plugins_e_qgis", isinstance(login.get("plugins"), list) and bool(login.get("qgis")),
          {"qgis": login.get("qgis"), "plugins": len(login.get("plugins") or [])})
    check("login_sem_versao", "versao" not in login, sorted(login))

    # 3. Dono do provedor -----------------------------------------------------------------
    dono = provedor.moduloDono()
    check("dono_e_o_operador", dono.__name__ == "operador_versionamento.provider", dono.__name__)

    fonte = {"tipo": "sap", "repo_id": base, "dado_producao_id": 7, "srid": 31982,
             "modelo": {"nome": "EDGV Topo 2.0", "versao": "0.20.0"}}
    leitor = fonteMod.FonteSap(sessao, fonte, usarAtividade=False)
    camada = leitor.camada("edgv", "edicao_teste_p")
    check("dono_camada_abre_pela_conexao_no_dono", camada is not None and camada.isValid(), leitor.faltantes)
    repasse = [p for p in estado.pedidos if p["path"].startswith(falso.SERVICE + "/repos/")]
    check("dono_repasse_com_bearer_do_sap", bool(repasse) and all(
        p["authorization"] == "Bearer " + estado.token for p in repasse), len(repasse))
    check("dono_camada_so_leitura", "somente_leitura" in camada.source(), None)

    # Caminho ingênuo (antigo): conexão só na cópia do plugin, outro servidor falso.
    servidor2, estado2, url2 = falso.iniciar()
    estado2.specs["edgv.edicao_teste_p"] = estado.specs["edgv.edicao_teste_p"]
    estado2.features["edgv.edicao_teste_p"] = {}
    copia.register_connection(service_base(url2), estado2.token)
    ingenua = QgsVectorLayer(copia.make_uri(service_base(url2), estado2.atividade, "edgv.edicao_teste_p",
                                            "edgv", "edicao_teste_p", read_only=True),
                             "ingenua", copia.PROVIDER_KEY)
    motivo = getattr(ingenua.dataProvider(), "open_error", None)
    check("dono_conexao_so_na_copia_nao_abre", not ingenua.isValid() and "Sem conexão" in str(motivo), motivo)

    # 4. Filtro da folha ------------------------------------------------------------------
    def rotulos(subset):
        layer = leitor.camada("edgv", "edicao_teste_p")
        aceito = layer.setSubsetString(subset)
        return aceito, sorted(f["nome"] for f in layer.getFeatures())

    aceito, ficaram = rotulos(filtroDaFolha(moldura, camada.crs()))
    check("folha_filtro_aceito_pelo_provedor", aceito, None)
    check("folha_fora_1m_sai", "fora_sul_1m" not in ficaram, ficaram)
    check("folha_dentro_1m_fica", "dentro_norte_1m" in ficaram and "centro" in ficaram, ficaram)
    ingenuaMoldura = QgsGeometry(moldura)
    ingenuaMoldura.transform(paraUtm)
    _, ficaramAntes = rotulos("relate($geometry, geom_from_wkt('{0}'), 'T********')".format(ingenuaMoldura.asWkt(3)))
    check("folha_sem_densificar_erra", "fora_sul_1m" in ficaramAntes or "dentro_norte_1m" not in ficaramAntes,
          ficaramAntes)

    # 5. Nome da tabela ---------------------------------------------------------------------
    memoria = QgsVectorLayer("Point?crs=EPSG:4674", "minha_tabela", "memory")
    antigo = memoria.dataProvider().uri().table()
    check("tabela_memoria_cai_no_nome", tabelaDaCamada(memoria) == "minha_tabela" and antigo == "",
          {"novo": tabelaDaCamada(memoria), "uri().table()": antigo})
    check("tabela_versionamento_pelo_endereco", tabelaDaCamada(camada) == "edicao_teste_p", tabelaDaCamada(camada))

    # 6. JSON de edição: `banco` recusado, `fonte` aceita --------------------------------------
    def exemplo(schema):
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

    # 2.5.0 (dois modos): o JSON que vem do SAP (origem ORIGEM_SAP) leva `fonte` e
    # recusa `banco`; o de ARQUIVO é o do modo banco (tests/sap/prova_dois_modos.py).
    produto = "Carta Topográfica"
    sap = jsonStructure.ORIGEM_SAP
    novo = exemplo(jsonStructure.schema_for(produto, sap))
    novo["fonte"]["tipo"] = "sap"
    check("json_fonte_aceita", jsonStructure.validate_dict(novo, produto, origem=sap)
          and jsonStructure.validate_fonte(novo) == "", sorted(novo))
    velho = dict(novo)
    del velho["fonte"]
    velho["banco"] = {"servidor": "h", "porta": 5432, "nome": "b"}
    mensagem = jsonStructure.validate_fonte(velho)
    check("json_banco_recusado_com_motivo", not jsonStructure.validate_dict(velho, produto, origem=sap)
          and "banco" in mensagem, mensagem)
    check("json_sem_fonte_aponta_fonte", "fonte" in jsonStructure.find_missing_required_keys_on_dict(
        {k: v for k, v in novo.items() if k != "fonte"}, produto, origem=sap), None)

    # 7. Grid numérico ----------------------------------------------------------------------
    gridInteiro = leitor.camada("edgv", "edicao_grid_numerico_p")
    check("grid_so_fora_reprova", gridInteiro.featureCount() == 1 and not leitor.temFeicaoNaFolha(
        "edgv", "edicao_grid_numerico_p", moldura), {"featureCount_antigo": gridInteiro.featureCount()})
    ponto("edgv.edicao_grid_numerico_p", "dentro", centro.x(), centro.y())
    estado.generation += 1  # o cache de leitura do provedor é por geração
    check("grid_com_ponto_dentro_aprova", leitor.temFeicaoNaFolha("edgv", "edicao_grid_numerico_p", moldura), None)

    # 8. Modelo ---------------------------------------------------------------------------
    check("modelo_igual_passa", leitor.conferirModelo(produto) == "", leitor.conferirModelo(produto))
    outra = fonteMod.FonteSap(sessao, dict(fonte, modelo={"nome": "EDGV Topo 2.0", "versao": "0.19.0"}), usarAtividade=False)
    check("modelo_versao_diferente_recusa", outra.conferirModelo(produto) != "", outra.conferirModelo(produto))
    # Desde 2026-12-07 a carta ortoimagem é editada na EDGV Topo 2.0.
    check("modelo_orto_sobre_topo_passa", leitor.conferirModelo("Carta Ortoimagem") == "",
          leitor.conferirModelo("Carta Ortoimagem"))
    estado.model = lambda: dict(modelo, name="EDGV Orto 3.0")
    orto30 = fonteMod.FonteSap(sessao, dict(fonte, modelo={"nome": "EDGV Orto 3.0", "versao": "0.20.0"}),
                               usarAtividade=False)
    check("modelo_orto_sobre_orto30_recusa", orto30.conferirModelo("Carta Ortoimagem") != "",
          orto30.conferirModelo("Carta Ortoimagem"))
    estado.model = lambda: modelo

    # 9. Clone da atividade ou base -----------------------------------------------------------
    fonteBase = dict(fonte, repo_id="base-ficticia")

    def comDado(dado):
        def ajuste(dados):
            if dado is not None:
                dados["versionamento"]["dado_producao_id"] = dado
            return dados
        estado.ajuste = ajuste
        return fonteMod.FonteSap(sessao, fonteBase, usarAtividade=True)

    mesma = comDado(7)
    check("atividade_mesmo_dado_le_o_clone", (mesma.repo, mesma.origem) == (estado.atividade, "atividade"),
          mesma.origem)
    outroDado = comDado(8)
    check("atividade_outro_dado_le_a_base", (outroDado.repo, outroDado.origem) == ("base-ficticia", "base"),
          outroDado.origem)
    semDado = comDado(None)
    check("atividade_pacote_sem_dado_le_a_base", (semDado.repo, semDado.origem) == ("base-ficticia", "base"),
          semDado.origem)
    estado.ajuste = None
    check("atividade_standalone_le_a_base",
          fonteMod.FonteSap(sessao, fonteBase, usarAtividade=False).repo == "base-ficticia", None)

    # 10. Token vencido: novo login e o pedido repetido -----------------------------------------
    logins = len([p for p in estado.pedidos if p["path"] == "/api/login"])
    estado.token = "tok-novo-1"
    resposta = sessao.get("/distribuicao/verifica")
    depois = len([p for p in estado.pedidos if p["path"] == "/api/login"])
    check("login_401_refaz_nas_rotas_do_sap", resposta.get("success") is True and depois == logins + 1,
          {"logins": depois - logins})
    estado.token = "tok-novo-2"
    reaberta = leitor.camada("edgv", "edicao_teste_p")
    check("login_401_refaz_no_repasse", reaberta is not None and reaberta.isValid(), leitor.faltantes[-1:])

    # 11. Sessão do SAP Operador reaproveitada ---------------------------------------------------
    urlOperador = "http://sap-operador.invalid"
    conexaoOperador = provOperador.register_connection(service_base(urlOperador), "tok-do-operador")
    doOperador = provedor.sessaoDoOperador(urlOperador)
    check("operador_sessao_reaproveitada", doOperador is not None and doOperador.origem == "operador"
          and doOperador.token() == "tok-do-operador", None)
    provedor.conectar(doOperador)
    check("operador_conexao_nao_substituida",
          provOperador.connection_for(service_base(urlOperador)) is conexaoOperador, None)

    servidor.shutdown()
    servidor2.shutdown()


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
