"""Prevenir o conflito na atividade: a prévia antes de finalizar e o aviso de divergência.

As duas leituras são do SAP (`GET /api/versionamento/atividade/:id/previa_conflitos`
e `.../divergencia`, que repassam o `merge_preview` e o `divergence` do serviço);
quem chama é o controlador do plugin, que entrega aqui só o resultado ou a
função que lê. Rota ausente (servidor anterior) não trava nada: a prévia segue
para o finalizar e o aviso de divergência se cala, com o motivo no log.

O aviso de divergência é pedido ao abrir o painel e depois de cada salvamento,
nunca por relógio: os salvamentos de um mesmo instante (um por camada) viram um
pedido só (`DivergenceWatch`, espera de `debounce_ms`), e dois pedidos ficam a
pelo menos `min_interval` segundos um do outro.
"""
import time

from qgis.PyQt.QtCore import QTimer,Qt
from qgis.PyQt.QtWidgets import (QAbstractItemView,QDialog,QHBoxLayout,QLabel,QPushButton,QTableWidget,QTableWidgetItem,
    QVBoxLayout)
from qgis.core import Qgis,QgsMessageLog

from . import nucleo

LOG_TAG='SAP Versionamento'
MISSING_ROUTE=(404,405,501)


def answer_data(answer):
    """O `dados` do envelope do SAP, ou a própria resposta."""
    if isinstance(answer,dict) and isinstance(answer.get('dados'),dict): return answer['dados']
    return answer if isinstance(answer,dict) else {}


def missing_route(error):
    return getattr(error,'status',0) in MISSING_ROUTE


def plural(count,one,many):
    return str(count)+' '+(one if count==1 else many)


def divergence_count(answer):
    data=answer_data(answer)
    try: return int(data.get('changed') if data.get('changed') is not None else data.get('alteradas') or 0)
    except (TypeError,ValueError): return 0


def divergence_text(answer):
    """"o bloco mudou N feições na sua área desde a sua última atualização", ou '' sem mudança."""
    count=divergence_count(answer)
    if count<=0: return ''
    return 'O bloco mudou '+plural(count,'feição','feições')+' na sua área desde a sua última atualização.'


def kind_label(key):
    """Rótulo de uma chave de `by_kind` (o motivo do serviço ou o tipo da tela)."""
    if key in nucleo.KINDS: return nucleo.KINDS[key]
    return nucleo.KINDS[nucleo.reason_kind(None,key)] if key else 'Outro conflito'


def preview_rows(mapping,label=str):
    rows=[]
    for key,value in (mapping or {}).items():
        try: count=int(value if not isinstance(value,dict) else value.get('conflicts',value.get('count',0)))
        except (TypeError,ValueError): count=0
        rows.append((label(key),count))
    merged={}
    for name,count in rows: merged[name]=merged.get(name,0)+count
    return sorted(merged.items(),key=lambda row:(-row[1],row[0]))


class PreviewDialog(QDialog):
    """"Prévia de conflitos" antes de finalizar: o ensaio do merge no servidor, sem sessão.

    `choice` sai 'update' ("Atualizar com o bloco antes"), 'finish' ("Finalizar
    assim mesmo") ou None (cancelar)."""
    def __init__(self,parent,answer):
        super().__init__(parent)
        data=answer_data(answer); self.data=data; self.choice=None
        conflicts=int(data.get('conflicts') or 0); features=int(data.get('features') or 0)
        self.setWindowTitle('Prévia de conflitos'); self.setObjectName('dsgConflictPreview'); self.resize(560,420)
        layout=QVBoxLayout(self)
        intro=QLabel('Se você finalizar agora, virão '+plural(conflicts,'conflito','conflitos')+' em '+
                     plural(features,'feição','feições')+' com o que já foi integrado no bloco. Atualizar com o bloco antes '
                     'traz essas mudanças para a sua atividade, onde você decide cada uma com o mapa da atividade; '
                     'finalizar assim mesmo abre os conflitos na integração.')
        intro.setWordWrap(True); intro.setObjectName('previewSummary'); layout.addWidget(intro)
        self.kinds=self._table('previewKinds',['Tipo de conflito','Quantidade'],preview_rows(data.get('by_kind'),kind_label))
        self.classes=self._table('previewClasses',['Classe','Quantidade'],preview_rows(data.get('by_class')))
        layout.addWidget(QLabel('Por tipo')); layout.addWidget(self.kinds)
        layout.addWidget(QLabel('Por classe')); layout.addWidget(self.classes)
        row=QHBoxLayout(); layout.addLayout(row); row.addStretch(1)
        for name,text,choice in (('previewUpdate','Atualizar com o bloco antes','update'),
                                 ('previewFinish','Finalizar assim mesmo','finish'),('previewCancel','Cancelar',None)):
            button=QPushButton(text); button.setObjectName(name); button.setAutoDefault(False)
            button.clicked.connect(lambda _=False,choice=choice:self.choose(choice)); row.addWidget(button)

    def _table(self,name,headers,rows):
        table=QTableWidget(len(rows),2); table.setObjectName(name); table.setHorizontalHeaderLabels(headers)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers); table.verticalHeader().setVisible(False)
        for index,(label,count) in enumerate(rows):
            table.setItem(index,0,QTableWidgetItem(str(label))); item=QTableWidgetItem(str(count))
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter); table.setItem(index,1,item)
        table.horizontalHeader().setStretchLastSection(True); table.resizeColumnsToContents()
        return table

    def choose(self,choice):
        self.choice=choice
        if choice is None: self.reject()
        else: self.accept()


def conflict_preview_decision(fetch,parent=None,dialog_class=PreviewDialog):
    """'finish' (seguir para o finalizar), 'update' (atualizar antes) ou None (cancelar).

    Sem conflito previsto, ou sem a rota no servidor, segue ('finish') sem tela."""
    try:
        answer=fetch()
    except Exception as error:
        QgsMessageLog.logMessage('Prévia de conflitos não lida ('+str(error)+'); o finalizar segue sem ela.',LOG_TAG,
                                 Qgis.MessageLevel.Warning)
        return 'finish'
    if int(answer_data(answer).get('conflicts') or 0)<=0: return 'finish'
    dialog=dialog_class(parent,answer)
    dialog.exec()
    return dialog.choice


class DivergenceWatch:
    """Pede a divergência do clone com o bloco ao abrir e depois de salvar, sem relógio fixo.

    `fetch()` lê a rota; `notify(resposta)` mostra. `request()` agenda um pedido
    depois de `debounce_ms` (pedidos no intervalo viram um), respeitando
    `min_interval` segundos desde o último; `poll()` pede já."""
    def __init__(self,fetch,notify,min_interval=60.0,debounce_ms=2000):
        self.fetch=fetch; self.notify=notify; self.min_interval=float(min_interval); self.debounce_ms=int(debounce_ms)
        self.last=None; self.unsupported=False; self.answer=None; self.polls=0
        self.timer=QTimer(); self.timer.setSingleShot(True); self.timer.timeout.connect(self.poll)

    def request(self):
        if self.unsupported: return
        wait=self.debounce_ms
        if self.last is not None:
            wait=max(wait,int((self.min_interval-(time.monotonic()-self.last))*1000))
        if not self.timer.isActive(): self.timer.start(max(0,wait))

    def poll(self):
        if self.unsupported: return None
        self.timer.stop(); self.last=time.monotonic(); self.polls+=1
        try:
            answer=self.fetch()
        except Exception as error:
            if missing_route(error):
                self.unsupported=True
                QgsMessageLog.logMessage('O SAP não oferece a divergência com o bloco ('+str(error)+'): o aviso fica desligado.',
                                         LOG_TAG,Qgis.MessageLevel.Info)
            else:
                QgsMessageLog.logMessage('Divergência com o bloco não lida: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
            return None
        self.answer=answer
        try: self.notify(answer)
        except Exception as error:
            QgsMessageLog.logMessage('Aviso de divergência não mostrado: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
        return answer

    def stop(self):
        self.timer.stop()
