# -*- coding: utf-8 -*-
"""Os produtos do SAP 3.0 para o modo logado (aba "Produtos do SAP 3.0").

Decisões do chefe da DGEO de 2026-12-05: no modo logado não há arquivo de JSON.
O usuário escolhe projeto e lote, marca as folhas numa lista, e o JSON de cada
folha vem do SAP, em memória, sem ajuste no plugin (o ajuste se faz nos
metadados do SAP 3.0). O modo logado é para operador e gerente da produção.

Rotas (servidor controle_acervo, sob `/api`):
- `GET /acompanhamento/projetos` (perfil `consulta` em `producao`):
  [{projeto_id, projeto, status, lotes, ...}];
- `GET /acompanhamento/lotes` (`consulta`): [{id, nome, pit, projeto}], com o
  NOME do projeto, e não o id: o lote se filtra pelo nome do projeto;
- `GET /metadados/json_edicao/lote/:loteId/folhas` (`operador`): {lote: {id, nome,
  projeto_id, projeto_nome}, folhas: [{uuid_versao, versao_id, produto_id, mi, inom,
  nome, escala (o denominador), subtipo_produto, fase, subfase (null sem atividade
  começada), situacao ('nao_iniciada' | 'em_execucao' | 'concluida'), faltas}]} na
  ordem do INOM, sem o Registro Histórico; 404 "Lote não encontrado";
- `GET /metadados/json_edicao/produto/:uuid` (`consulta`): {json, erros}.

Sem Qt: a aba (`abaProdutos.py`), o controlador e o standalone usam o mesmo
código, e a prova o exercita contra o servidor falso.
"""
from urllib.parse import quote

from .sessao import ErroSap

ROTA_PROJETOS = "/acompanhamento/projetos"
ROTA_LOTES = "/acompanhamento/lotes"
ROTA_FOLHAS = "/metadados/json_edicao/lote/{0}/folhas"
ROTA_JSON = "/metadados/json_edicao/produto/{0}"

SEM_PERFIL = "O modo logado é para operador e gerente da produção."
SITUACOES = {
    "concluida": "concluída",
    "em_execucao": "em execução",
    "nao_iniciada": "não iniciada",
}


class ErroProduto(Exception):
    """A folha não sai: o JSON não veio do SAP ou veio com erro (mensagens)."""

    def __init__(self, mensagens):
        if isinstance(mensagens, str):
            mensagens = [mensagens]
        self.mensagens = [str(m) for m in mensagens if str(m or "").strip()]
        super().__init__("; ".join(self.mensagens) or "erro sem mensagem")


def _dados(resposta):
    return resposta.get("dados") if isinstance(resposta, dict) else None


def _comPerfil(chamada):
    """Chama a rota; o 403 vira a frase do perfil (operador e gerente da produção)."""
    try:
        return chamada()
    except ErroSap as erro:
        if erro.status == 403:
            raise ErroSap(SEM_PERFIL, 403) from None
        raise


def listarProjetos(sessao):
    """[{id, nome, status}] dos projetos, em ordem de nome."""
    dados = _comPerfil(lambda: _dados(sessao.get(ROTA_PROJETOS))) or []
    projetos = []
    for linha in dados:
        if not isinstance(linha, dict):
            continue
        projetos.append(
            {
                "id": linha.get("projeto_id", linha.get("id")),
                "nome": str(linha.get("projeto", linha.get("nome")) or ""),
                "status": linha.get("status"),
            }
        )
    return sorted(projetos, key=lambda p: p["nome"].casefold())


def listarLotes(sessao, projeto=None):
    """[{id, nome, pit, projeto}] dos lotes com produção; com `projeto` (o dict
    de listarProjetos), só os dele (pelo nome, como a rota devolve)."""
    dados = _comPerfil(lambda: _dados(sessao.get(ROTA_LOTES))) or []
    lotes = []
    for linha in dados:
        if not isinstance(linha, dict):
            continue
        lote = {
            "id": linha.get("id"),
            "nome": str(linha.get("nome") or ""),
            "pit": linha.get("pit"),
            "projeto": str(linha.get("projeto") or ""),
        }
        if projeto is not None and lote["projeto"] != projeto.get("nome"):
            continue
        lotes.append(lote)
    return sorted(lotes, key=lambda l: l["nome"].casefold())


def listarFolhas(sessao, loteId):
    """{lote, folhas} da rota de folhas do lote (sem o JSON). 403 vira a frase do
    perfil: o modo logado é para operador e gerente da produção."""
    dados = _comPerfil(lambda: _dados(sessao.get(ROTA_FOLHAS.format(quote(str(loteId), safe=""))))) or {}
    folhas = []
    for linha in dados.get("folhas") or []:
        if not isinstance(linha, dict):
            continue
        folha = dict(linha)
        folha["faltas"] = [str(f) for f in (linha.get("faltas") or [])]
        folhas.append(folha)
    return {"lote": dados.get("lote") or {}, "folhas": folhas}


def jsonDaFolha(sessao, uuidVersao):
    """O JSON de edição da folha, em memória. ErroProduto com as mensagens quando
    o SAP recusa (400 sem metadado, 404) ou devolve o JSON com `erros`."""
    try:
        dados = _comPerfil(lambda: _dados(sessao.get(ROTA_JSON.format(quote(str(uuidVersao), safe="")))))
    except ErroSap as erro:
        raise ErroProduto([str(erro)]) from None
    if not isinstance(dados, dict) or not isinstance(dados.get("json"), dict):
        raise ErroProduto(["o SAP não devolveu o JSON de edição da folha"])
    erros = [str(e) for e in (dados.get("erros") or []) if str(e or "").strip()]
    if erros:
        raise ErroProduto(erros)
    return dados["json"]


def rotuloDaFolha(folha):
    """'MI 2848-1 / INOM SG-22-... (nome)' para a lista e o relatório."""
    partes = []
    if folha.get("mi"):
        partes.append("MI {0}".format(folha["mi"]))
    if folha.get("inom"):
        partes.append("INOM {0}".format(folha["inom"]))
    rotulo = " / ".join(partes) or str(folha.get("uuid_versao") or "folha")
    if folha.get("nome"):
        rotulo += " ({0})".format(folha["nome"])
    return rotulo


def escalaDaFolha(folha):
    """'1:25.000' do denominador que a rota devolve (25000); vazio sem escala."""
    try:
        denominador = int(folha.get("escala"))
    except (TypeError, ValueError):
        return str(folha.get("escala") or "")
    return "1:{0:,}".format(denominador).replace(",", ".")


def situacaoDaFolha(folha):
    """'Fase / subfase: em execução', a situação da produção para a lista."""
    fase = (folha.get("fase") or {}).get("nome") if isinstance(folha.get("fase"), dict) else None
    subfase = (folha.get("subfase") or {}).get("nome") if isinstance(folha.get("subfase"), dict) else None
    situacao = SITUACOES.get(folha.get("situacao"), folha.get("situacao") or "")
    return fase, subfase, situacao


def filtrarFolhas(folhas, texto):
    """As folhas cujo MI, INOM ou nome contém o texto (sem caixa nem espaços nas pontas)."""
    texto = str(texto or "").strip().casefold()
    if not texto:
        return list(folhas)
    return [
        f
        for f in folhas
        if any(texto in str(f.get(c) or "").casefold() for c in ("mi", "inom", "nome"))
    ]
