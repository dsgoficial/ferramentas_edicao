# -*- coding: utf-8 -*-
"""Janela de login no SAP e a sessão que a carta usa.

`garantirSessao(parent)` devolve a sessão em uso; sem ela, reaproveita a do
SAP Operador quando ele já está conectado ao mesmo servidor no QGIS
(`provedor.sessaoDoOperador`), e só então abre a janela. A janela não guarda a
senha: guarda o servidor e o usuário (QSettings) para a próxima vez.
"""
from qgis.PyQt import QtCore, QtWidgets

from . import provedor, sessao as sessaoSap
from .sessao import ErroSap, SessaoSap


class LoginSapDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, servidor="", usuario=""):
        super().__init__(parent)
        self.setWindowTitle("Ferramentas de Edição: entrar no SAP")
        self.sessao = None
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
        botoes = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel
        )
        botoes.accepted.connect(self.entrar)
        botoes.rejected.connect(self.reject)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addLayout(formulario)
        layout.addWidget(aviso)
        layout.addWidget(botoes)
        (self.senhaLe if usuario else self.usuarioLe).setFocus()

    def entrar(self):
        servidor = self.servidorLe.text().strip()
        usuario = self.usuarioLe.text().strip()
        senha = self.senhaLe.text()
        if not (servidor and usuario and senha):
            QtWidgets.QMessageBox.warning(self, "Aviso", "Preencha servidor, usuário e senha.")
            return
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.CursorShape.WaitCursor)
        try:
            self.sessao = SessaoSap.entrar(servidor, usuario, senha)
        except ErroSap as erro:
            QtWidgets.QApplication.restoreOverrideCursor()
            QtWidgets.QMessageBox.critical(self, "Erro no login do SAP", str(erro))
            return
        QtWidgets.QApplication.restoreOverrideCursor()
        sessaoSap.lembrar(self.sessao.servidor, usuario)
        self.accept()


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
