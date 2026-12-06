# -*- coding: utf-8 -*-
"""Janela de login no SAP e a sessão que a carta usa.

`garantirSessao(parent)` devolve a sessão em uso; sem ela, reaproveita a do
SAP Operador quando ele já está conectado ao mesmo servidor no QGIS
(`provedor.sessaoDoOperador`), e só então abre a janela. A janela não guarda a
senha: guarda o servidor e o usuário (QSettings) para a próxima vez.

O login roda em segundo plano, numa QgsTask (`tarefa.py`): a janela diz
"Entrando no SAP", segue viva, e "Cancelar" desiste na hora (a resposta que
chegar depois é ignorada).
"""
from qgis.PyQt import QtCore, QtWidgets

from . import provedor, sessao as sessaoSap
from . import tarefa as tarefaSap
from .sessao import ErroSap, SessaoSap


class LoginSapDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, servidor="", usuario=""):
        super().__init__(parent)
        self.setWindowTitle("Ferramentas de Edição: entrar no SAP")
        self.sessao = None
        # O login em voo (TarefaSap), ou None.
        self._tarefa = None
        self.servidorLe = QtWidgets.QLineEdit(servidor)
        self.servidorLe.setPlaceholderText("http://servidor:porta")
        self.usuarioLe = QtWidgets.QLineEdit(usuario)
        self.senhaLe = QtWidgets.QLineEdit()
        self.senhaLe.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        formulario = QtWidgets.QFormLayout()
        formulario.addRow("Servidor do SAP", self.servidorLe)
        formulario.addRow("Usuário", self.usuarioLe)
        formulario.addRow("Senha", self.senhaLe)
        aviso = QtWidgets.QLabel(
            "As camadas da carta são lidas da base versionada pelo SAP, com o seu usuário."
        )
        aviso.setWordWrap(True)
        self.situacao = QtWidgets.QLabel()
        botoes = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel
        )
        botoes.accepted.connect(self.entrar)
        botoes.rejected.connect(self.reject)
        self.botaoOk = botoes.button(QtWidgets.QDialogButtonBox.StandardButton.Ok)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addLayout(formulario)
        layout.addWidget(aviso)
        layout.addWidget(self.situacao)
        layout.addWidget(botoes)
        (self.senhaLe if usuario else self.usuarioLe).setFocus()

    def entrar(self):
        if self._tarefa is not None:
            return
        servidor = self.servidorLe.text().strip()
        usuario = self.usuarioLe.text().strip()
        senha = self.senhaLe.text()
        if not (servidor and usuario and senha):
            QtWidgets.QMessageBox.warning(self, "Aviso", "Preencha servidor, usuário e senha.")
            return
        self._ocupar(True)
        self._tarefa = tarefaSap.lancar(
            "Ferramentas de Edição: entrar no SAP",
            lambda: SessaoSap.entrar(servidor, usuario, senha),
            lambda tarefa: self._entrou(tarefa, usuario),
        )

    def _entrou(self, tarefa, usuario):
        # Linha principal: o resultado do login que rodou na QgsTask.
        if tarefa is not self._tarefa:
            return
        self._tarefa = None
        self._ocupar(False)
        if tarefa.isCanceled():
            return
        if tarefa.erro is not None:
            erro = tarefa.erro
            mensagem = str(erro) if isinstance(erro, ErroSap) else "{0}: {1}".format(type(erro).__name__, erro)
            QtWidgets.QMessageBox.critical(self, "Erro no login do SAP", mensagem)
            return
        self.sessao = tarefa.resultado
        sessaoSap.lembrar(self.sessao.servidor, usuario)
        self.accept()

    def _ocupar(self, ocupada):
        for campo in (self.servidorLe, self.usuarioLe, self.senhaLe, self.botaoOk):
            campo.setEnabled(not ocupada)
        self.situacao.setText("Entrando no SAP..." if ocupada else "")

    def reject(self):
        """Cancelar (ou fechar) desiste do login em voo na hora."""
        if self._tarefa is not None:
            tarefa, self._tarefa = self._tarefa, None
            tarefa.descartar()
        super().reject()


def garantirSessao(parent=None):
    """A sessão do SAP para ler a carta, ou None quando a pessoa cancela."""
    atual = sessaoSap.atual()
    if atual is not None:
        return atual
    servidor = sessaoSap.servidorLembrado()
    doOperador = provedor.sessaoDoOperador(servidor) if servidor else None
    if doOperador is not None:
        return sessaoSap.definir(doOperador)
    usuario = str(QtCore.QSettings().value(sessaoSap.CHAVE_USUARIO) or "")
    janela = LoginSapDialog(parent, servidor, usuario)
    if janela.exec() != QtWidgets.QDialog.DialogCode.Accepted or janela.sessao is None:
        return None
    return sessaoSap.definir(janela.sessao)
