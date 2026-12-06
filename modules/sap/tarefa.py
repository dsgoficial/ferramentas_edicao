# -*- coding: utf-8 -*-
"""Pedidos ao SAP 3.0 em segundo plano, com a interface viva.

Decisão do chefe da DGEO de 2026-12-05 (pendência do lançamento do SAP 3.0): o
login, as listas de projetos, lotes e folhas da aba "Produtos do SAP 3.0", o JSON
de cada folha e a exportação em lote deixam de pedir ao SAP na linha principal.

O padrão é o que o QGIS recomenda para trabalho longo (`QgsTask`): o pedido roda
em `QgsTask.run`, numa linha do gerenciador de tarefas do QGIS, e o resultado é
entregue em `QgsTask.finished`, que o QGIS chama na linha principal. Daí as regras
deste módulo:

- a `funcao` de uma `TarefaSap` roda na linha da tarefa e só fala com a rede (a
  `SessaoSap` e o cliente do versionamento): nunca toca widget, projeto do QGIS
  ou layout;
- o `aoTerminar(tarefa)` roda na linha principal, e só ele mexe na interface;
- cancelar descarta o resultado na hora e devolve a interface: o pedido que já
  saiu segue na linha da tarefa até o servidor responder ou o tempo esgotar
  (`sessao.TIMEOUT`), sem segurar ninguém, e a resposta é jogada fora.

A montagem e a exportação de cada carta (camadas no projeto, layout, PDF) ficam
na linha principal, como o QGIS exige para o layout (o algoritmo de
processamento "Exportar layout de impressão como PDF" do próprio QGIS roda sem
linha própria pelo mesmo motivo). `ConducaoEmSegundoPlano` conduz o lote: cada
pedido ao SAP numa `TarefaSap`, a carta de cada folha na linha principal entre
um pedido e outro, com progresso e cancelamento entre os passos.
"""
from collections import namedtuple

from qgis.core import QgsApplication, QgsTask
from qgis.PyQt import QtCore, QtWidgets

# Um passo da exportação: `funcao` é o pedido ao SAP (roda numa TarefaSap) ou
# None, o passo que roda na linha principal (a carta da folha).
Pedido = namedtuple("Pedido", ["descricao", "funcao"])


class ExportacaoCancelada(BaseException):
    """A pessoa cancelou o lote. BaseException, e não Exception, para atravessar
    os `except Exception` que guardam o erro de cada folha no relatório."""


# As tarefas em voo: o QGIS só segura o objeto C++, e o Python tem de segurar o
# dele até o `finished`, senão o coletor o leva com a tarefa ainda na fila.
_vivas = set()


class TarefaSap(QgsTask):
    """Um pedido ao SAP numa linha do gerenciador de tarefas do QGIS."""

    def __init__(self, descricao, funcao, aoTerminar):
        super().__init__(descricao)
        self._funcao = funcao
        self._aoTerminar = aoTerminar
        self.resultado = None
        self.erro = None

    def run(self):
        # Linha da tarefa: só a rede, nada de widget.
        try:
            self.resultado = self._funcao()
        except Exception as erro:
            self.erro = erro
        return not self.isCanceled()

    def descartar(self):
        """Cancela e solta o `aoTerminar`: a resposta que chegar depois é ignorada."""
        self._aoTerminar = None
        self.cancel()

    def finished(self, ok):
        # Linha principal (o QGIS chama o finished nela).
        _vivas.discard(self)
        aoTerminar, self._aoTerminar = self._aoTerminar, None
        if aoTerminar is not None:
            aoTerminar(self)


def lancar(descricao, funcao, aoTerminar):
    """Põe `funcao` numa TarefaSap no gerenciador de tarefas do QGIS e devolve a
    tarefa; `aoTerminar(tarefa)` roda na linha principal com `tarefa.resultado`,
    `tarefa.erro` e `tarefa.isCanceled()`."""
    tarefa = TarefaSap(descricao, funcao, aoTerminar)
    _vivas.add(tarefa)
    QgsApplication.taskManager().addTask(tarefa)
    return tarefa


def executarNaLinha(passos):
    """Roda os passos (gerador de `Pedido`) na linha de quem chama, sem interface:
    o standalone, a CLI e as provas. Devolve o valor do `return` do gerador."""
    try:
        pedido = next(passos)
        while True:
            if pedido.funcao is None:
                pedido = passos.send(None)
                continue
            try:
                resultado = pedido.funcao()
            except Exception as erro:
                pedido = passos.throw(erro)
            else:
                pedido = passos.send(resultado)
    except StopIteration as fim:
        return fim.value


class ConducaoEmSegundoPlano(QtCore.QObject):
    """Conduz os passos de um lote (gerador de `Pedido`) sem congelar o QGIS.

    Cada pedido ao SAP roda numa TarefaSap e o resultado volta ao gerador na linha
    principal; o passo sem `funcao` (a carta da folha) roda na linha principal
    depois de o laço de eventos girar uma vez, para o progresso se desenhar e o
    cancelamento entrar. A janela de progresso diz a folha e o passo, e o botão
    "Cancelar" (ou o cancelamento no gerenciador de tarefas do QGIS) lança
    `ExportacaoCancelada` no gerador no próximo passo: a folha em curso e as que
    faltam saem no relatório como canceladas, e o gerador fecha o lote.

    `progresso()` devolve (feitas, total, rótulo da folha); `aoFim(valor, erro)`
    recebe o `return` do gerador ou o erro que o derrubou."""

    def __init__(self, passos, titulo, progresso, aoFim, parent=None):
        super().__init__(parent)
        self._passos = passos
        self._progresso = progresso
        self._aoFim = aoFim
        self._tarefa = None
        self._executando = False
        self._agendado = False
        self.cancelado = False
        self.terminado = False
        self.janela = QtWidgets.QProgressDialog(titulo, "Cancelar", 0, 0, parent)
        self.janela.setWindowTitle(titulo)
        self.janela.setWindowModality(QtCore.Qt.WindowModality.WindowModal)
        self.janela.setMinimumDuration(0)
        self.janela.setAutoClose(False)
        self.janela.setAutoReset(False)
        self.janela.canceled.connect(self.cancelar)

    def ativa(self):
        return not self.terminado

    def iniciar(self):
        self.janela.show()
        self._agendar(primeiro=True)

    # Avanço do gerador -------------------------------------------------------------

    def _agendar(self, **kwargs):
        """O próximo avanço depois de o laço de eventos girar (nunca reentrante)."""
        self._agendado = True
        QtCore.QTimer.singleShot(0, lambda: self._avancar(**kwargs))

    def _avancar(self, primeiro=False, enviar=None, erro=None):
        self._agendado = False
        if self.terminado:
            return
        if self.cancelado and erro is None and not primeiro:
            erro = ExportacaoCancelada()
        self._executando = True
        try:
            if primeiro:
                pedido = next(self._passos)
            elif erro is not None:
                pedido = self._passos.throw(erro)
            else:
                pedido = self._passos.send(enviar)
        except StopIteration as fim:
            self._executando = False
            self._terminar(fim.value, None)
            return
        except BaseException as falha:  # o gerador caiu: o lote acaba com o erro
            self._executando = False
            self._terminar(None, falha)
            return
        self._executando = False
        self._mostrar(pedido.descricao)
        if self.cancelado:
            self._agendar(erro=ExportacaoCancelada())
        elif pedido.funcao is None:
            self._agendar(enviar=None)
        else:
            self._tarefa = lancar(pedido.descricao, pedido.funcao, self._tarefaTerminou)

    def _tarefaTerminou(self, tarefa):
        if tarefa is not self._tarefa:
            return
        self._tarefa = None
        if tarefa.isCanceled():
            # Cancelada no gerenciador de tarefas do QGIS: vale como cancelar o lote.
            self.cancelado = True
        if self.cancelado:
            self._agendar(erro=ExportacaoCancelada())
        elif tarefa.erro is not None:
            self._agendar(erro=tarefa.erro)
        else:
            self._agendar(enviar=tarefa.resultado)

    def cancelar(self):
        """Cancela o lote: descarta o pedido em voo e fecha no próximo passo."""
        if self.terminado or self.cancelado:
            return
        self.cancelado = True
        self.janela.setLabelText("Cancelando: a folha em curso e as que faltam saem no relatório.")
        if self._tarefa is not None:
            tarefa, self._tarefa = self._tarefa, None
            tarefa.descartar()
            self._agendar(erro=ExportacaoCancelada())
        # Sem tarefa em voo, o avanço já agendado (ou o fim do passo na linha
        # principal) vê `cancelado` e lança o cancelamento no gerador.

    def _mostrar(self, passo):
        feitas, total, rotulo = self._progresso()
        self.janela.setMaximum(max(int(total or 0), 1))
        self.janela.setValue(min(int(feitas or 0), max(int(total or 0), 1)))
        texto = "Folha {0} de {1}".format(min(feitas + 1, total), total) if total else ""
        if rotulo:
            texto += ": {0}".format(rotulo)
        if not self.cancelado:
            self.janela.setLabelText("{0}\n{1}".format(texto, passo) if texto else passo)

    def _terminar(self, valor, erro):
        self.terminado = True
        self.janela.canceled.disconnect(self.cancelar)
        self.janela.close()
        self._aoFim(valor, erro)
