# -*- coding: utf-8 -*-
"""A entrada do SAP Operador na Ferramentas de Edição (2.6.0).

Decisão do chefe da DGEO de 2026-12-07 ("Botão na atividade"): na atividade de
Edição em execução, o painel do SAP Operador ganha "Gerar carta" e "Ferramentas
de edição", que chamam ESTE plugin, instalado à parte, com a sessão do Operador
e as folhas da unidade de trabalho já escolhidas. Recusados na mesma decisão: o
preparo automático ao iniciar a atividade (mudaria dado do clone sozinho) e
copiar a Ferramentas para dentro do Operador. Por isso nada aqui roda sozinho:
"Gerar carta" abre o diálogo de exportação com tudo marcado e espera o operador
escolher a saída e confirmar, e "Ferramentas de edição" só mostra a barra.

CONTRATO (VERSAO_CONTRATO), lido pelo Operador no objeto do plugin em
`qgis.utils.plugins` (o Operador nunca importa este pacote):

- `EditionPlugin.INTEGRACAO_SAP_OPERADOR` (int): a versão do contrato. Sem o
  atributo, a Ferramentas é anterior à 2.6.0 e o Operador diz o que falta.
- `EditionPlugin.abrirCartaDaAtividade(sessao, lote, folhas, parent=None)`:
    sessao = {'servidor': 'http://host[:porta]' (com ou sem /api),
              'token': função sem argumento que devolve o token do SAP (ou o
                       texto do token),
              'reautenticar': função do novo login do Operador num 401, ou None,
              'usuario': login, opcional, só para a aba dizer quem está no SAP}
    lote   = {'id': id do lote (atividade.lote_id do pacote),
              'nome': opcional, 'projeto': nome do projeto, opcional}
    folhas = [{'uuid_versao': obrigatório, 'mi', 'inom', 'nome': opcionais}]
- `EditionPlugin.mostrarFerramentasDeEdicao(parent=None)`.
- As duas devolvem {'ok': bool, 'mensagem': str, 'avisado': bool}; `avisado`
  diz que a Ferramentas já mostrou o motivo numa janela dela, e o Operador não
  repete.

Mudança incompatível sobe VERSAO_CONTRATO; chave opcional nova não sobe. O
token é FUNÇÃO de propósito: o Operador refaz o login no 401 e troca o token, e
a carta lida depois disso tem de usar o novo (o mesmo contrato do
`startPluginExternally` do Operador com o SAP Gerente).

As conferências do contrato não importam Qt nem QGIS, para a prova sem QGIS
(`ferramentas_edicao_cli/tests/test_integracao_operador.py`) carregar o módulo
pelo caminho; o que fala com a sessão, o provedor e o diálogo importa na hora.
"""

VERSAO_CONTRATO = 1
# A primeira versão da Ferramentas com o contrato 1, para as mensagens.
VERSAO_DO_PLUGIN = "2.6.0"


class ErroIntegracao(ValueError):
    """O que o Operador mandou não serve ao contrato (mensagem para o usuário)."""


def resposta(ok, mensagem="", avisado=False):
    return {"ok": bool(ok), "mensagem": str(mensagem or ""), "avisado": bool(avisado)}


def _texto(valor):
    return str(valor or "").strip()


def conferirSessao(sessao):
    """{'servidor', 'token', 'reautenticar', 'usuario'} conferido; ErroIntegracao
    quando falta o servidor ou o token (como o `normalizeExternalSession` do
    Operador faz com a sessão do Gerente)."""
    if not isinstance(sessao, dict):
        raise ErroIntegracao("A sessão entregue pelo SAP Operador não é um dicionário.")
    servidor = _texto(sessao.get("servidor"))
    if not servidor:
        raise ErroIntegracao("A sessão entregue pelo SAP Operador veio sem o servidor do SAP.")
    token = sessao.get("token")
    if not (callable(token) or (isinstance(token, str) and token.strip())):
        raise ErroIntegracao("A sessão entregue pelo SAP Operador veio sem o token do SAP.")
    reautenticar = sessao.get("reautenticar")
    return {
        "servidor": servidor,
        "token": token,
        "reautenticar": reautenticar if callable(reautenticar) else None,
        "usuario": _texto(sessao.get("usuario")) or None,
    }


def conferirLote(lote):
    """{'id', 'nome', 'projeto'} conferido; ErroIntegracao sem o id. O pacote do SAP
    3.57.0 traz o id em `atividade.lote_id`; sem ele não há de onde listar as folhas."""
    if not isinstance(lote, dict) or lote.get("id") in (None, ""):
        raise ErroIntegracao(
            "O SAP Operador não mandou o lote da atividade (lote_id do pacote): a carta "
            "precisa do SAP 3.57.0 ou posterior."
        )
    return {
        "id": lote["id"],
        "nome": _texto(lote.get("nome")) or None,
        "projeto": _texto(lote.get("projeto")) or None,
    }


def conferirFolhas(folhas):
    """[{'uuid_versao', 'mi', 'inom', 'nome'}] sem repetição e na ordem recebida;
    ErroIntegracao quando nenhuma folha tem `uuid_versao` (o JSON de edição se pede
    pelo uuid da VERSÃO, e não do produto)."""
    vistas = set()
    saida = []
    for folha in folhas or []:
        if not isinstance(folha, dict):
            continue
        uuid = _texto(folha.get("uuid_versao"))
        if not uuid or uuid in vistas:
            continue
        vistas.add(uuid)
        saida.append(
            {
                "uuid_versao": uuid,
                "mi": _texto(folha.get("mi")) or None,
                "inom": _texto(folha.get("inom")) or None,
                "nome": _texto(folha.get("nome")) or None,
            }
        )
    if not saida:
        raise ErroIntegracao(
            "A atividade não tem folha associada à unidade de trabalho (metadado_edicao do "
            "pacote vazio): não há carta a gerar."
        )
    return saida


def conferir(sessao, lote, folhas):
    """O pedido do Operador conferido: {'sessao', 'lote', 'folhas'}."""
    return {
        "sessao": conferirSessao(sessao),
        "lote": conferirLote(lote),
        "folhas": conferirFolhas(folhas),
    }


# Daqui para baixo, QGIS -------------------------------------------------------------------


def ativarSessao(dadosSessao):
    """A sessão do Operador vira a sessão deste plugin, e a conexão do provedor
    `dsgversioning` passa a ler com o token dele (`provedor.conectar`, que só
    registra quando o Operador ainda não registrou a sua)."""
    from . import provedor, sessao as sessaoSap

    nova = sessaoSap.SessaoSap(
        dadosSessao["servidor"],
        token=dadosSessao["token"],
        reautenticar=dadosSessao["reautenticar"],
        origem="operador",
    )
    nova.usuario = dadosSessao.get("usuario")
    sessaoSap.definir(nova)
    provedor.conectar(nova)
    return nova


def prepararDialogo(dlg, dados):
    """Abre a aba "Produtos do SAP 3.0" e pede a ela o projeto, o lote e as folhas
    (`AbaProdutosSap.preselecionar`, que reaproveita a leitura da aba)."""
    dlg.tabsModo.setCurrentWidget(dlg.tabSap)
    dlg.abaSap.preselecionar(dados["lote"], dados["folhas"])


def abrirCarta(plugin, sessao, lote, folhas, parent=None):
    """"Gerar carta" do Operador: o diálogo de exportação, na aba do SAP, com a sessão
    do Operador e as folhas da UT marcadas. Volta quando o diálogo fecha; exportar
    é o operador que confirma em "Gerar cartas"."""
    try:
        dados = conferir(sessao, lote, folhas)
    except ErroIntegracao as erro:
        return resposta(False, str(erro))
    # As conferências de sempre do plugin (idioma, fontes, GRASS, DsgTools), com a
    # janela delas; sem o diálogo, o motivo já foi mostrado.
    plugin.initialize()
    dlg = getattr(plugin, "dlg", None)
    if dlg is None:
        return resposta(False, "A Ferramentas de Edição não abriu o diálogo de exportação.", avisado=True)
    try:
        ativarSessao(dados["sessao"])
    except Exception as erro:
        return resposta(False, "A sessão do SAP Operador não serviu à Ferramentas de Edição: {0}".format(erro))
    prepararDialogo(dlg, dados)
    dlg.show()
    dlg.raise_()
    dlg.activateWindow()
    dlg.exec()
    return resposta(True, "")


def camadasDeEdicao():
    """Nomes das camadas do projeto cuja tabela começa por `edicao_`, as que os
    botões da barra editam."""
    from qgis.core import QgsProject, QgsVectorLayer

    from .camadas import tabelaDaCamada

    nomes = []
    for camada in QgsProject.instance().mapLayers().values():
        if isinstance(camada, QgsVectorLayer) and tabelaDaCamada(camada).startswith("edicao_"):
            nomes.append(camada.name())
    return sorted(nomes)


def mostrarFerramentas(plugin, parent=None):
    """"Ferramentas de edição" do Operador: mostra a barra do plugin, expandida, e
    diz se há camadas `edicao_` no projeto. Não ativa ferramenta nem roda rotina."""
    barra = getattr(plugin, "toolBar", None)
    if barra is None:
        return resposta(False, "A barra da Ferramentas de Edição não foi criada neste QGIS: reinicie o QGIS.")
    barra.setVisible(True)
    colapso = getattr(getattr(plugin, "tools", None), "collapseButton", None)
    if colapso is not None and getattr(colapso, "_action", None) is not None:
        # O botão "Expandir/Colapsar Barra" marcado é a barra inteira à vista.
        colapso._action.setChecked(True)
        colapso.toggleToolbar(True)
    edicao = camadasDeEdicao()
    if edicao:
        mensagem = "Barra da Ferramentas de Edição aberta: as ferramentas atuam nas {0} camada(s) edicao_ do projeto.".format(
            len(edicao)
        )
    else:
        mensagem = (
            "Barra da Ferramentas de Edição aberta, mas o projeto não tem camada edicao_: carregue as "
            "camadas da atividade (\"Carregar Camadas\") antes de usar as ferramentas."
        )
    iface = getattr(plugin, "iface", None)
    if iface is not None:
        from qgis.core import Qgis

        nivel = Qgis.MessageLevel.Info if edicao else Qgis.MessageLevel.Warning
        iface.messageBar().pushMessage("Ferramentas de Edição", mensagem, nivel, 8)
    # Na barra de mensagens do QGIS, o motivo já foi dito: o Operador não repete.
    return resposta(True, mensagem, avisado=iface is not None)
