# -*- coding: utf-8 -*-
"""A aba "Produtos do SAP 3.0" do diálogo "Exportar produtos" (modo logado, 2.5.0).

Decisões do chefe da DGEO de 2026-12-05: sem arquivo de JSON e sem editar o JSON
no plugin. O usuário entra no SAP (login próprio ou a sessão do SAP Operador,
`loginDialog.garantirSessao`), escolhe projeto e lote, busca e marca as folhas
numa lista que mostra a fase, a subfase e a situação da produção de cada uma e
um aviso quando falta metadado para o JSON sair. O botão "Gerar cartas" do
diálogo exporta as folhas marcadas (`MapBuildController.run`, modo SAP).

Os pedidos ao SAP (projetos e lotes, folhas do lote) rodam em segundo plano,
numa QgsTask (`tarefa.py`, decisão do chefe da DGEO de 2026-12-05): a aba mostra
"Lendo do SAP" com o botão "Cancelar" e segue viva, e só o `aoTerminar`, na linha
principal, preenche combos e tabela. Um pedido novo descarta o anterior.

Na 2.6.0 o SAP Operador abre a aba já escolhida ("Gerar carta" na atividade de
Edição, decisão do chefe da DGEO de 2026-12-07, `integracao.py`):
`preselecionar` relê projetos e lotes pela leitura de sempre da aba, escolhe o
projeto e o lote da atividade e marca as folhas da unidade de trabalho quando a
lista do lote chega. Nada se exporta sozinho: o operador escolhe a pasta de
saída e confirma em "Gerar cartas".
"""
from qgis.PyQt import QtCore, QtWidgets

from . import produtos, sessao as sessaoSap
from . import tarefa as tarefaSap
from .sessao import ErroSap

COLUNAS = ("MI", "INOM", "Nome", "Escala", "Fase", "Subfase", "Situação", "Aviso")
COL_MI = 0
COL_AVISO = len(COLUNAS) - 1
PAPEL_FOLHA = QtCore.Qt.ItemDataRole.UserRole


class AbaProdutosSap(QtWidgets.QWidget):
    """Login, projeto, lote e a lista de folhas com busca e marcação."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.folhas = []
        self.projetos = []
        self.lotes = []
        # O pedido ao SAP em voo (TarefaSap), ou None, e o que ele lê.
        self._tarefa = None
        self._tipoPedido = None
        # O lote e as folhas que o SAP Operador pediu (`preselecionar`), até a lista
        # do lote chegar e as folhas serem marcadas; None fora disso.
        self._preselecao = None

        # Sessão
        self.situacaoSessao = QtWidgets.QLabel()
        self.situacaoSessao.setWordWrap(True)
        self.botaoEntrar = QtWidgets.QPushButton("Entrar no SAP")
        self.botaoEntrar.clicked.connect(self.entrar)
        linhaSessao = QtWidgets.QHBoxLayout()
        linhaSessao.addWidget(self.situacaoSessao, 1)
        linhaSessao.addWidget(self.botaoEntrar)

        # Pedido em segundo plano
        self.situacaoPedido = QtWidgets.QLabel()
        self.ocupacao = QtWidgets.QProgressBar()
        self.ocupacao.setRange(0, 0)
        self.ocupacao.setTextVisible(False)
        self.ocupacao.setMaximumHeight(12)
        self.botaoCancelar = QtWidgets.QPushButton("Cancelar")
        self.botaoCancelar.setToolTip("Desiste do pedido ao SAP; a resposta que chegar depois é ignorada.")
        self.botaoCancelar.clicked.connect(self.cancelarPedido)
        linhaPedido = QtWidgets.QHBoxLayout()
        linhaPedido.addWidget(self.situacaoPedido, 1)
        linhaPedido.addWidget(self.ocupacao)
        linhaPedido.addWidget(self.botaoCancelar)
        self.ocupacao.hide()
        self.botaoCancelar.hide()

        # Projeto e lote
        self.comboProjeto = QtWidgets.QComboBox()
        self.comboProjeto.currentIndexChanged.connect(self._projetoMudou)
        self.comboLote = QtWidgets.QComboBox()
        self.comboLote.currentIndexChanged.connect(self._loteMudou)
        self.botaoAtualizar = QtWidgets.QPushButton("Atualizar")
        self.botaoAtualizar.setToolTip(
            "Lê de novo as folhas do lote no SAP (sem projetos na lista, lê os projetos e os lotes)."
        )
        self.botaoAtualizar.clicked.connect(self.atualizar)
        formulario = QtWidgets.QFormLayout()
        formulario.addRow("Projeto", self.comboProjeto)
        linhaLote = QtWidgets.QHBoxLayout()
        linhaLote.addWidget(self.comboLote, 1)
        linhaLote.addWidget(self.botaoAtualizar)
        formulario.addRow("Lote", linhaLote)

        # Busca e marcação
        self.busca = QtWidgets.QLineEdit()
        self.busca.setPlaceholderText("Buscar por MI, INOM ou nome")
        self.busca.setClearButtonEnabled(True)
        self.busca.textChanged.connect(self._aplicarBusca)
        self.marcarTodas = QtWidgets.QCheckBox("Marcar todas")
        self.marcarTodas.setToolTip("Marca ou desmarca as folhas visíveis (as da busca).")
        self.marcarTodas.clicked.connect(self._marcarVisiveis)
        linhaBusca = QtWidgets.QHBoxLayout()
        linhaBusca.addWidget(self.busca, 1)
        linhaBusca.addWidget(self.marcarTodas)

        # Tabela de folhas
        self.tabela = QtWidgets.QTableWidget(0, len(COLUNAS))
        self.tabela.setHorizontalHeaderLabels(list(COLUNAS))
        self.tabela.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.verticalHeader().setVisible(False)
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.itemChanged.connect(self._marcacaoMudou)
        self.contagem = QtWidgets.QLabel()

        # O que a pré-seleção do SAP Operador marcou (ou não achou) no lote.
        self.situacaoAtividade = QtWidgets.QLabel()
        self.situacaoAtividade.setWordWrap(True)
        self.situacaoAtividade.hide()

        aviso = QtWidgets.QLabel(
            "O JSON de cada folha vem do SAP e não se edita aqui: o ajuste se faz nos metadados "
            "do SAP 3.0. A folha da sua atividade em execução sai do clone dela; as outras, da base."
        )
        aviso.setWordWrap(True)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(linhaSessao)
        layout.addLayout(linhaPedido)
        layout.addLayout(formulario)
        layout.addLayout(linhaBusca)
        layout.addWidget(self.tabela, 1)
        layout.addWidget(self.contagem)
        layout.addWidget(self.situacaoAtividade)
        layout.addWidget(aviso)
        self._mostrarSessao()
        self._contar()

    # Sessão -------------------------------------------------------------------------

    def _mostrarSessao(self):
        atual = sessaoSap.atual()
        if atual is None:
            self.situacaoSessao.setText("Fora do SAP: entre para listar os projetos e as folhas.")
            self.botaoEntrar.setText("Entrar no SAP")
        else:
            quem = atual.usuario or ("sessão do SAP Operador" if atual.origem == "operador" else "sessão aberta")
            self.situacaoSessao.setText("No SAP como {0}.".format(quem))
            self.botaoEntrar.setText("Trocar usuário")

    def entrar(self):
        """Entra no SAP (ou reaproveita a sessão do SAP Operador) e lista os projetos.
        Com sessão aberta, o botão troca o usuário."""
        from .loginDialog import garantirSessao

        if sessaoSap.atual() is not None and self.botaoEntrar.text() == "Trocar usuário":
            self.cancelarPedido()
            sessaoSap.encerrar()
        sessao = garantirSessao(self)
        self._mostrarSessao()
        if sessao is not None:
            self.carregarProjetos()

    def sessao(self):
        return sessaoSap.atual()

    def showEvent(self, evento):
        super().showEvent(evento)
        self._mostrarSessao()
        if self.sessao() is not None and not self.projetos and not self.ocupada():
            self.carregarProjetos()

    def _erro(self, titulo, erro):
        if isinstance(erro, ErroSap) and erro.status == 403:
            mensagem = produtos.SEM_PERFIL
        elif isinstance(erro, ErroSap):
            mensagem = str(erro)
        else:
            mensagem = "{0}: {1}".format(type(erro).__name__, erro)
        QtWidgets.QMessageBox.warning(self, titulo, mensagem)

    # Pedidos em segundo plano ---------------------------------------------------------

    def ocupada(self):
        """Há pedido ao SAP em voo?"""
        return self._tarefa is not None

    def _pedir(self, tipo, descricao, funcao, aoTerminar):
        """`funcao()` numa QgsTask (só rede); `aoTerminar(resultado, erro)` na linha
        principal. O pedido anterior em voo é descartado."""
        self._descartar()
        self._tipoPedido = tipo
        self._tarefa = tarefaSap.lancar(
            "Ferramentas de Edição: " + descricao,
            funcao,
            lambda tarefa: self._terminou(tarefa, aoTerminar),
        )
        self.situacaoPedido.setText(descricao + "...")
        self.ocupacao.show()
        self.botaoCancelar.show()

    def _terminou(self, tarefa, aoTerminar):
        if tarefa is not self._tarefa:
            return
        self._tarefa = None
        self._tipoPedido = None
        self._liberar()
        if tarefa.isCanceled():
            self.situacaoPedido.setText("Pedido ao SAP cancelado.")
            return
        aoTerminar(tarefa.resultado, tarefa.erro)

    def _descartar(self):
        if self._tarefa is not None:
            tarefa, self._tarefa = self._tarefa, None
            self._tipoPedido = None
            tarefa.descartar()

    def _liberar(self):
        self.situacaoPedido.setText("")
        self.ocupacao.hide()
        self.botaoCancelar.hide()

    def cancelarPedido(self):
        """Desiste do pedido em voo: a interface volta na hora, e a resposta que
        chegar depois é ignorada."""
        if self._tarefa is None:
            return
        self._descartar()
        self._liberar()
        self.situacaoPedido.setText("Pedido ao SAP cancelado.")

    # Projetos, lotes e folhas -------------------------------------------------------

    def atualizar(self):
        """As folhas do lote de novo; sem projetos (o pedido foi cancelado ou falhou),
        os projetos e os lotes."""
        if not self.projetos:
            self.carregarProjetos()
        else:
            self.carregarFolhas()

    def carregarProjetos(self):
        sessao = self.sessao()
        if sessao is None:
            return
        self._pedir(
            "projetos",
            "Lendo projetos e lotes do SAP",
            lambda: (produtos.listarProjetos(sessao), produtos.listarLotes(sessao)),
            self._projetosChegaram,
        )

    def _projetosChegaram(self, resultado, erro):
        if erro is not None:
            self._erro("Projetos do SAP", erro)
            return
        self.projetos, self.lotes = resultado
        self.comboProjeto.blockSignals(True)
        self.comboProjeto.clear()
        self.comboProjeto.addItem("Escolha o projeto", None)
        for projeto in self.projetos:
            self.comboProjeto.addItem(projeto["nome"], projeto)
        self.comboProjeto.blockSignals(False)
        self._projetoMudou()
        self._escolherLoteDaPreselecao()

    def _projetoMudou(self, *args):
        projeto = self.comboProjeto.currentData()
        self.comboLote.blockSignals(True)
        self.comboLote.clear()
        self.comboLote.addItem("Escolha o lote", None)
        if projeto is not None:
            for lote in self.lotes:
                if lote["projeto"] == projeto["nome"]:
                    self.comboLote.addItem(lote["nome"], lote)
        self.comboLote.blockSignals(False)
        self._loteMudou()

    def _loteMudou(self, *args):
        lote = self.comboLote.currentData()
        if self._preselecao is not None and lote is not None and str(lote.get("id")) != str(
            self._preselecao["lote_id"]
        ):
            # A pessoa escolheu outro lote antes de a lista da atividade chegar.
            self._preselecao = None
        if self._preselecao is None:
            self._dizerAtividade("")
        self.folhas = []
        self._preencher()
        if self.comboLote.currentData() is not None:
            self.carregarFolhas()
        elif self._tipoPedido == "folhas":
            # Voltou para "Escolha o lote": a lista do lote anterior não vale mais.
            self.cancelarPedido()

    def carregarFolhas(self):
        lote = self.comboLote.currentData()
        sessao = self.sessao()
        if lote is None or sessao is None:
            return
        loteId = lote["id"]
        self._pedir(
            "folhas",
            "Lendo as folhas do lote {0}".format(lote.get("nome") or loteId),
            lambda: produtos.listarFolhas(sessao, loteId)["folhas"],
            lambda folhas, erro: self._folhasChegaram(loteId, folhas, erro),
        )

    def _folhasChegaram(self, loteId, folhas, erro):
        atual = self.comboLote.currentData()
        if atual is None or atual.get("id") != loteId:
            return
        if erro is not None:
            self.folhas = []
            self._preencher()
            if self._preselecao is not None:
                self._preselecao = None
                self._dizerAtividade("As folhas do lote da atividade não foram lidas do SAP.")
            self._erro("Folhas do lote", erro)
            return
        self.folhas = folhas
        self._preencher()
        self._marcarFolhasDaPreselecao(loteId)

    def _preencher(self):
        self.tabela.blockSignals(True)
        self.tabela.setRowCount(0)
        icone = self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_MessageBoxWarning)
        for folha in self.folhas:
            linha = self.tabela.rowCount()
            self.tabela.insertRow(linha)
            fase, subfase, situacao = produtos.situacaoDaFolha(folha)
            valores = (
                folha.get("mi"),
                folha.get("inom"),
                folha.get("nome"),
                produtos.escalaDaFolha(folha),
                fase,
                subfase,
                situacao,
                "",
            )
            for coluna, valor in enumerate(valores):
                item = QtWidgets.QTableWidgetItem("" if valor is None else str(valor))
                self.tabela.setItem(linha, coluna, item)
            marca = self.tabela.item(linha, COL_MI)
            marca.setFlags(marca.flags() | QtCore.Qt.ItemFlag.ItemIsUserCheckable)
            marca.setCheckState(QtCore.Qt.CheckState.Unchecked)
            # O índice em self.folhas, e não o dict: o QVariant devolveria uma cópia.
            marca.setData(PAPEL_FOLHA, linha)
            if folha.get("faltas"):
                avisoItem = self.tabela.item(linha, COL_AVISO)
                avisoItem.setIcon(icone)
                avisoItem.setText("Falta metadado ({0})".format(len(folha["faltas"])))
                avisoItem.setToolTip("O JSON desta folha não sai do SAP:\n- " + "\n- ".join(folha["faltas"]))
        self.tabela.blockSignals(False)
        self.tabela.resizeColumnsToContents()
        self._aplicarBusca()

    # Busca e marcação ----------------------------------------------------------------

    def _aplicarBusca(self, *args):
        visiveis = {id(f) for f in produtos.filtrarFolhas(self.folhas, self.busca.text())}
        indices = {i for i, f in enumerate(self.folhas) if id(f) in visiveis}
        for linha in range(self.tabela.rowCount()):
            indice = self.tabela.item(linha, COL_MI).data(PAPEL_FOLHA)
            self.tabela.setRowHidden(linha, indice not in indices)
        self._contar()

    def _linhasVisiveis(self):
        return [linha for linha in range(self.tabela.rowCount()) if not self.tabela.isRowHidden(linha)]

    def _marcarVisiveis(self, marcar):
        estado = QtCore.Qt.CheckState.Checked if marcar else QtCore.Qt.CheckState.Unchecked
        self.tabela.blockSignals(True)
        for linha in self._linhasVisiveis():
            self.tabela.item(linha, COL_MI).setCheckState(estado)
        self.tabela.blockSignals(False)
        self._contar()

    def _marcacaoMudou(self, item):
        if item.column() == COL_MI:
            self._contar()

    def _contar(self):
        total = self.tabela.rowCount()
        marcadas = len(self.folhasMarcadas())
        visiveis = self._linhasVisiveis()
        comFalta = sum(1 for f in self.folhasMarcadas() if f.get("faltas"))
        texto = "{0} de {1} folha(s) marcada(s)".format(marcadas, total)
        if comFalta:
            texto += "; {0} com metadado faltando (sai no relatório, sem carta)".format(comFalta)
        self.contagem.setText(texto)
        todasMarcadas = bool(visiveis) and all(
            self.tabela.item(l, COL_MI).checkState() == QtCore.Qt.CheckState.Checked for l in visiveis
        )
        self.marcarTodas.blockSignals(True)
        self.marcarTodas.setChecked(todasMarcadas)
        self.marcarTodas.blockSignals(False)

    # Pré-seleção pelo SAP Operador (2.6.0) --------------------------------------------

    def preselecionar(self, lote, folhas):
        """Projeto, lote e folhas da atividade de Edição do SAP Operador, já conferidos
        por `integracao.conferir`: `lote` = {id, nome, projeto} e `folhas` =
        [{uuid_versao, mi, inom, nome}]. Relê projetos e lotes com a sessão em uso
        (a do Operador, que pode ser de outro servidor que a lista aberta), escolhe o
        projeto e o lote e, quando a lista do lote chega, marca as folhas da UT e
        desmarca as outras. Não exporta."""
        self._preselecao = {
            "lote_id": lote["id"],
            "nome": lote.get("nome") or "{0}".format(lote["id"]),
            "uuids": [f["uuid_versao"] for f in folhas],
            "rotulos": {f["uuid_versao"]: produtos.rotuloDaFolha(f) for f in folhas},
        }
        self.busca.clear()
        self._mostrarSessao()
        self._dizerAtividade(
            "Atividade de Edição do SAP Operador: lendo o lote {0} e as {1} folha(s) da unidade de "
            "trabalho.".format(self._preselecao["nome"], len(folhas))
        )
        self.carregarProjetos()

    def _dizerAtividade(self, texto):
        self.situacaoAtividade.setText(texto)
        self.situacaoAtividade.setVisible(bool(texto))

    def _escolherLoteDaPreselecao(self):
        """Com projetos e lotes lidos, escolhe o projeto e o lote da atividade; a troca
        do lote pede a lista de folhas (`_loteMudou`)."""
        pre = self._preselecao
        if pre is None:
            return
        lote = next((l for l in self.lotes if str(l.get("id")) == str(pre["lote_id"])), None)
        indiceProjeto = -1
        if lote is not None:
            for indice in range(self.comboProjeto.count()):
                projeto = self.comboProjeto.itemData(indice)
                if projeto is not None and projeto.get("nome") == lote.get("projeto"):
                    indiceProjeto = indice
                    break
        if indiceProjeto < 0:
            self._preselecao = None
            self._dizerAtividade(
                "O lote {0} da atividade não está na lista de lotes do SAP para este usuário: escolha o "
                "projeto e o lote à mão.".format(pre["nome"])
            )
            return
        self.comboProjeto.blockSignals(True)
        self.comboProjeto.setCurrentIndex(indiceProjeto)
        self.comboProjeto.blockSignals(False)
        self._projetoMudou()
        indiceLote = next(
            (
                i
                for i in range(self.comboLote.count())
                if self.comboLote.itemData(i) is not None
                and str(self.comboLote.itemData(i).get("id")) == str(pre["lote_id"])
            ),
            -1,
        )
        self.comboLote.blockSignals(True)
        self.comboLote.setCurrentIndex(indiceLote)
        self.comboLote.blockSignals(False)
        self._loteMudou()

    def _marcarFolhasDaPreselecao(self, loteId):
        """Marca as folhas da UT na lista do lote que chegou e diz o que ficou de fora."""
        pre = self._preselecao
        if pre is None or str(pre["lote_id"]) != str(loteId):
            return
        self._preselecao = None
        uuids = set(pre["uuids"])
        achadas = set()
        self.tabela.blockSignals(True)
        for linha in range(self.tabela.rowCount()):
            item = self.tabela.item(linha, COL_MI)
            indice = item.data(PAPEL_FOLHA)
            folha = self.folhas[indice] if isinstance(indice, int) and 0 <= indice < len(self.folhas) else {}
            uuid = folha.get("uuid_versao")
            marcar = uuid in uuids
            item.setCheckState(QtCore.Qt.CheckState.Checked if marcar else QtCore.Qt.CheckState.Unchecked)
            if marcar:
                achadas.add(uuid)
        self.tabela.blockSignals(False)
        self._contar()
        texto = (
            "Atividade de Edição do SAP Operador: {0} folha(s) da unidade de trabalho marcada(s) no lote {1}. "
            "Escolha a pasta de saída e confirme em \"Gerar cartas\"; a folha que a UT cobre sai do clone "
            "da atividade, a outra, da base.".format(len(achadas), pre["nome"])
        )
        fora = [pre["rotulos"].get(u, u) for u in pre["uuids"] if u not in achadas]
        if fora:
            texto += " Fora da lista do lote, sem carta: {0}.".format("; ".join(fora))
        self._dizerAtividade(texto)

    def folhasMarcadas(self):
        """As folhas marcadas (os dicts da rota de folhas), na ordem da lista."""
        marcadas = []
        for linha in range(self.tabela.rowCount()):
            item = self.tabela.item(linha, COL_MI)
            if item is not None and item.checkState() == QtCore.Qt.CheckState.Checked:
                indice = item.data(PAPEL_FOLHA)
                if isinstance(indice, int) and 0 <= indice < len(self.folhas):
                    marcadas.append(self.folhas[indice])
        return marcadas
