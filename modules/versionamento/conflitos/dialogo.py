"""A tela de resolução de conflitos de uma sessão (finalização, integração, atualização com o bloco).

Uma janela com quatro áreas (plano "SAP 3.0: conflitos", seção "A tela do Operador"):
- no alto, o contador "N pendentes de M", os filtros por classe, tipo de
  conflito e campo, "Anterior (P)" e "Próxima (N)" e o avanço automático
  (guardado no perfil do QGIS, `AUTO_ADVANCE_KEY`); "Finalizar de novo" só
  liga com zero pendente;
- à esquerda, a árvore classe > tipo > feição com a contagem em cada nível e a
  situação de cada feição (pendente, resolvido, revisado), e "Aplicar aos
  filtrados" (cada item vira uma decisão própria, com uma justificativa só);
- no meio, a grade por campo (Original, Minha edição, "Edição de <nome>,
  <data>" e Resultado; 1, 2 e 3 escolhem Minha, Outra e Original no campo em
  foco, Enter grava), ou o painel próprio da exclusão contra edição, da
  inclusão concorrente e da linhagem; o sentido de linha ganha "Inverter o
  resultado"; "Revisado" com nota e o histórico de decisões do item;
- à direita, o mapa com os modos sobrepor (transparência), cortina e vértices,
  espelhado no mapa principal, e "Editar no mapa".
A justificativa é obrigatória sempre que o resultado descarta a edição do
outro lado; o resultado passa pela validação (`nucleo.validate_result`) antes
de ir ao serviço. A tela reabre na posição que o servidor guardou.

`somenteLeitura` (o Gerente, "Abrir sessão só para ver") desliga tudo o que
grava: decisão, justificativa, "Editar no mapa", "Aplicar aos filtrados",
"Revisado" e a posição na fila; navegação, filtros, mapa e modos seguem.
"""
import copy

from qgis.PyQt.QtCore import QEventLoop,Qt
from qgis.PyQt.QtGui import QColor,QFont,QKeySequence
try:
    from qgis.PyQt.QtGui import QShortcut
except ImportError:  # PyQt5
    from qgis.PyQt.QtWidgets import QShortcut
from qgis.PyQt.QtWidgets import (QAbstractItemView,QApplication,QCheckBox,QComboBox,QDialog,QDialogButtonBox,QFrame,
    QHBoxLayout,QLabel,QLineEdit,QMessageBox,QProgressDialog,QPushButton,QSlider,QSplitter,QTableWidget,QTableWidgetItem,
    QTreeWidget,QTreeWidgetItem,QVBoxLayout,QWidget)
from qgis.core import Qgis,QgsMessageLog,QgsSettings

from .. import model as model_rules
from .. import painel as base
from .. import provider as versioning
from ..client import ServiceError,refusal_message
from . import mapa,nucleo

LOG_TAG=versioning.LOG_TAG
GEOMETRY=versioning.GEOMETRY_KEY
ROLE=Qt.ItemDataRole.UserRole
AUTO_ADVANCE_KEY='dsgversioning/conflitos/avanco_automatico'
# Código de `done` da edição no mapa: a tela fecha para o mapa principal
# receber o mouse e volta quando o operador usa (ou cancela) a geometria.
EDIT_ON_MAP=7
READ_ONLY=('Sessão aberta só para ver: as decisões ficam com o operador. Navegue, filtre e compare no mapa; '
           'nada é gravado daqui.')
DECIDED=('Este item já foi decidido. Use "Mudar decisão" para refazer a escolha enquanto a sessão não for aplicada.')
PANEL_ONLY='Este tipo de conflito se decide pelos botões do painel acima da grade.'


def plural(count,one,many):
    return str(count)+' '+(one if count==1 else many)


def read_auto_advance():
    value=QgsSettings().value(AUTO_ADVANCE_KEY,True)
    if isinstance(value,str): return value.strip().lower() not in ('false','0','não','nao','no')
    return bool(value)


def batch_resolution(item,item_sides,side):
    """(resultado, exclui, decisão, resumo) de "Aplicar aos filtrados" num item: o lado
    `side` ('mine' ou 'theirs') nos campos em conflito, e o resto como o merge compôs.
    Inclusão, exclusão e conflito da feição inteira levam o lado inteiro."""
    mine,theirs=item_sides
    chosen=item.get(mine if side=='mine' else theirs)
    if chosen is None: return None,True,side,'exclusão da feição'
    whole=(item.get('base') is None or item.get(mine) is None or item.get(theirs) is None or
           nucleo.item_kind(item) in ('inclusao','exclusao','selecao') or
           any(c.get('field') in (nucleo.FEATURE,nucleo.EXISTENCE) for c in item.get('conflicts') or []))
    if whole: return chosen,False,side,base.CHOICE_NAMES[side]+': feição inteira'
    choices={field:side for field in nucleo.conflict_fields(item)}
    return base.compose(item,item_sides,choices,{},False)


class ConflictTree(QTreeWidget):
    """Árvore classe > tipo > feição. Guarda o jeito da tabela antiga: `selectRow(n)`,
    `currentRow()` e `rowCount()` contam as feições na ordem mostrada."""
    def leaves(self):
        out=[]
        def walk(node):
            for index in range(node.childCount()):
                child=node.child(index)
                if child.data(0,ROLE) is not None: out.append(child)
                else: walk(child)
        walk(self.invisibleRootItem())
        return out

    def rowCount(self):
        return len(self.leaves())

    def currentRow(self):
        current=self.currentItem()
        if current is None or current.data(0,ROLE) is None: return -1
        wanted=current.data(0,ROLE)
        return next((row for row,leaf in enumerate(self.leaves()) if leaf.data(0,ROLE)==wanted),-1)

    def selectRow(self,row):
        leaves=self.leaves()
        if 0<=row<len(leaves): self.setCurrentItem(leaves[row])


class DecisionsDialog(QDialog):
    """Histórico de decisões de um item (append-only no serviço), com as datas em Brasília."""
    def __init__(self,parent,title,rows):
        super().__init__(parent)
        self.setWindowTitle('Histórico de decisões · '+title); self.setObjectName('dsgDecisionsDialog'); self.resize(820,320)
        layout=QVBoxLayout(self)
        self.table=QTableWidget(len(rows),5); self.table.setObjectName('decisionRows')
        self.table.setHorizontalHeaderLabels(['Quando (Brasília)','Quem','Escolha','Justificativa','Identificador novo'])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        for row,decision in enumerate(rows):
            renumbered=decision.get('renumbered') or {}
            outcome=decision.get('outcome') or decision.get('result_kind') or decision.get('choice') or ''
            cells=(nucleo.brasilia_full(decision.get('at')) or str(decision.get('at') or ''),
                   decision.get('nome') or decision.get('actor') or '',str(outcome),decision.get('reason') or '',
                   (str(renumbered.get('from'))+' → '+str(renumbered.get('to'))) if renumbered else '')
            for column,text in enumerate(cells):
                cell=QTableWidgetItem(str(text)); cell.setToolTip(str(text)); self.table.setItem(row,column,cell)
        self.table.horizontalHeader().setStretchLastSection(True); layout.addWidget(self.table)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Close); buttons.rejected.connect(self.reject); layout.addWidget(buttons)


class ConflictDialog(QDialog):
    """Conflitos de uma sessão (finalização da atividade, integração ou atualização com o bloco).

    Aceita (`accept`) pelo botão de repetir ("Finalizar de novo"), que só liga
    com zero pendente: quem abriu chama a rota outra vez. Fechar mantém a
    atividade em execução. `somenteLeitura` abre só para ver."""
    def __init__(self,parent,resolver,payload=None,retryLabel='Finalizar de novo',iface=None,somenteLeitura=False):
        super().__init__(parent)
        self.resolver=resolver; self.payload=payload; self.iface=iface; self.somenteLeitura=bool(somenteLeitura)
        self.items=[]; self.counts={}; self.truncated=False; self.pending=None; self.total=0
        self.rows=[]; self.combos={}; self.shown=None; self.unlocked=set(); self.overrides={}; self.row_differs=[]
        self.map_edit=None; self.cursor_key=None; self.extra=[]; self.successors=[]; self.special_buttons={}
        self.labels={'mine':'Minha edição','theirs':'Outra edição','base':'Original'}; self.last_batch=None; self.problems_found=[]
        pull=False
        try: pull=resolver.mode()=='pull'
        except (ServiceError,ValueError,AttributeError) as error:
            QgsMessageLog.logMessage('Modo da sessão não lido: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
        self.setWindowTitle(('Conflitos da atualização com o bloco' if pull else 'Conflitos da integração')+' · sessão '+resolver.session+
                            (' · só para ver' if self.somenteLeitura else ''))
        self.setObjectName('dsgConflictDialog'); base._fit(self,1280,720)
        layout=QVBoxLayout(self)
        intro=QLabel(READ_ONLY if self.somenteLeitura else
                     ('O que você gravou na atividade (Minha edição) conflita com o que chegou do bloco. ' if pull else
                      'O que você gravou na atividade (Minha edição) conflita com o que já foi integrado. ')+
                     'Escolha, campo a campo, o que fica no resultado e grave (1, 2 e 3 escolhem Minha, Outra e Original no '
                     'campo em foco; Enter grava; N e P passam ao próximo e ao anterior pendente). Fechar mantém a atividade '
                     'em execução.')
        intro.setWordWrap(True); intro.setObjectName('conflictIntro'); layout.addWidget(intro)
        if payload is not None and payload.message:
            message=QLabel(payload.message); message.setWordWrap(True); message.setObjectName('conflictMessage'); layout.addWidget(message)

        # Alto: contador, filtros, navegação.
        top=QHBoxLayout(); layout.addLayout(top)
        self.counter=QLabel(); self.counter.setObjectName('conflictCounter')
        bold=QFont(); bold.setBold(True); self.counter.setFont(bold); top.addWidget(self.counter)
        top.addStretch(1)
        self.filterClass=self._filter(top,'conflictFilterClass','Classe')
        self.filterKind=self._filter(top,'conflictFilterKind','Tipo')
        self.filterField=self._filter(top,'conflictFilterField','Campo')
        self.only=QCheckBox('Só pendentes'); self.only.setObjectName('conflictsOnly'); self.only.setChecked(False)
        self.only.toggled.connect(lambda _:self.guard(lambda:self.refresh_tree())); top.addWidget(self.only)
        self.previousButton=self.button(top,'conflictPrevious','Anterior (P)',lambda:self.previous_pending())
        self.nextButton=self.button(top,'conflictNextPending','Próxima (N)',lambda:self.next_pending())
        self.autoAdvance=QCheckBox('Avançar ao gravar'); self.autoAdvance.setObjectName('conflictAutoAdvance')
        self.autoAdvance.setToolTip('Depois de gravar, abre o próximo pendente (fica guardado no seu perfil do QGIS).')
        self.autoAdvance.setChecked(read_auto_advance())
        self.autoAdvance.toggled.connect(lambda checked:QgsSettings().setValue(AUTO_ADVANCE_KEY,bool(checked)))
        top.addWidget(self.autoAdvance)

        splitter=QSplitter(Qt.Orientation.Horizontal); splitter.setObjectName('conflictSplitter'); layout.addWidget(splitter,1)

        # Lista.
        left=QWidget(); box=QVBoxLayout(left); box.setContentsMargins(0,0,0,0)
        self.table=ConflictTree(); self.table.setObjectName('conflictItems'); self.table.setColumnCount(2)
        self.table.setHeaderLabels(['Conflito','Situação'])
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.currentItemChanged.connect(lambda *_:self.selected()); box.addWidget(self.table,1)
        self.summary=QLabel(); self.summary.setObjectName('conflictSummary'); self.summary.setWordWrap(True); box.addWidget(self.summary)
        row=QHBoxLayout(); box.addLayout(row)
        self.applyMine=self.button(row,'conflictApplyMine','Aplicar a minha aos filtrados',lambda:self.apply_filtered('mine'))
        self.applyTheirs=self.button(row,'conflictApplyTheirs','Aplicar a outra aos filtrados',lambda:self.apply_filtered('theirs'))
        left.setMinimumWidth(220); splitter.addWidget(left)

        # Campo a campo e painel próprio.
        middle=QWidget(); box=QVBoxLayout(middle); box.setContentsMargins(0,0,0,0)
        self.reasons=QLabel(); self.reasons.setWordWrap(True); self.reasons.setObjectName('conflictReasons')
        self.reasons.setTextFormat(Qt.TextFormat.PlainText); box.addWidget(self.reasons)
        self.special=QFrame(); self.special.setObjectName('conflictSpecial'); self.special.setFrameShape(QFrame.Shape.StyledPanel)
        self.specialLayout=QVBoxLayout(self.special); self.special.setVisible(False); box.addWidget(self.special)
        self.onlyConflicting=QCheckBox('Só o que conflita'); self.onlyConflicting.setObjectName('conflictOnlyConflicting')
        self.onlyConflicting.toggled.connect(lambda _:self.apply_row_filter()); box.addWidget(self.onlyConflicting)
        self.fields=QTableWidget(0,len(base.FIELD_COLUMNS)); self.fields.setObjectName('conflictFields')
        self.fields.setHorizontalHeaderLabels(base.FIELD_COLUMNS)
        self.fields.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.fields.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.fields.setEditTriggers(QAbstractItemView.EditTrigger.DoubleClicked|QAbstractItemView.EditTrigger.EditKeyPressed|
                                    QAbstractItemView.EditTrigger.SelectedClicked)
        self.fields.horizontalHeader().setStretchLastSection(True); self.fields.verticalHeader().setVisible(False)
        self.fields.itemChanged.connect(lambda _cell:self.update_preview(False))
        box.addWidget(self.fields,1)
        self.delete=QCheckBox('Excluir a feição no resultado'); self.delete.setObjectName('conflictDelete')
        self.delete.toggled.connect(self.delete_toggled); box.addWidget(self.delete)
        row=QHBoxLayout(); box.addLayout(row)
        self.reviewed=QCheckBox('Revisado'); self.reviewed.setObjectName('conflictReviewed')
        self.reviewed.setToolTip('Separa o que você já olhou do que decidiu; a marca e a nota ficam no servidor.')
        self.reviewed.toggled.connect(lambda _:self.guard(self.save_review)); row.addWidget(self.reviewed)
        self.reviewNote=QLineEdit(); self.reviewNote.setObjectName('conflictReviewNote'); self.reviewNote.setPlaceholderText('Nota da revisão')
        self.reviewNote.editingFinished.connect(lambda:self.guard(self.note_changed)); row.addWidget(self.reviewNote,1)
        self.decisionsButton=self.button(row,'conflictDecisions','Histórico de decisões',lambda:self.show_decisions())
        middle.setMinimumWidth(340); splitter.addWidget(middle)

        # Mapa e modos.
        right=QWidget(); box=QVBoxLayout(right); box.setContentsMargins(0,0,0,0)
        self.preview=base.ConflictPreview(right,iface); box.addWidget(self.preview.canvas,1)
        self.legend=QLabel(); self.legend.setWordWrap(True); self.legend.setObjectName('conflictLegend'); box.addWidget(self.legend)
        row=QHBoxLayout(); box.addLayout(row)
        self.mode=QComboBox(); self.mode.setObjectName('conflictMode'); self.mode.setAccessibleName('Modo de comparar')
        for key,text in mapa.MODES: self.mode.addItem(text,key)
        self.mode.currentIndexChanged.connect(lambda _:self.mode_changed()); row.addWidget(self.mode)
        self.opacity=QSlider(Qt.Orientation.Horizontal); self.opacity.setObjectName('conflictOpacity')
        self.opacity.setRange(0,100); self.opacity.setValue(50); self.opacity.setToolTip('À esquerda, só a minha; à direita, só a outra.')
        self.opacity.valueChanged.connect(lambda value:self.preview.set_opacity(value)); row.addWidget(self.opacity,1)
        self.swipe=QSlider(Qt.Orientation.Horizontal); self.swipe.setObjectName('conflictSwipe'); self.swipe.setRange(0,100)
        self.swipe.setValue(50); self.swipe.setToolTip('Posição da cortina (também se arrasta no mapa).')
        self.swipe.valueChanged.connect(lambda value:self.preview.set_swipe(value/100.0)); row.addWidget(self.swipe,1)
        self.vertexPair=QComboBox(); self.vertexPair.setObjectName('conflictVertexPair')
        for first,second,text in mapa.VERTEX_PAIRS: self.vertexPair.addItem(text,(first,second))
        self.vertexPair.currentIndexChanged.connect(lambda _:self.preview.set_pair(*self.vertexPair.currentData()))
        row.addWidget(self.vertexPair)
        row=QHBoxLayout(); box.addLayout(row)
        self.arrows=QCheckBox('Setas de sentido'); self.arrows.setObjectName('conflictArrows')
        self.arrows.toggled.connect(lambda on:self.preview.set_arrows(on)); row.addWidget(self.arrows)
        self.mirror=QCheckBox('Também no mapa principal'); self.mirror.setObjectName('conflictMirror')
        self.mirror.setChecked(self.preview.mirror is not None); self.mirror.setEnabled(self.preview.mirror is not None)
        self.mirror.toggled.connect(lambda on:self.preview.set_mirror(on)); row.addWidget(self.mirror)
        row.addStretch(1)
        row=QHBoxLayout(); box.addLayout(row)
        self.zoomButton=self.button(row,'conflictZoom','Aproximar do item',lambda:self.preview.zoom())
        self.zoomMainButton=self.button(row,'conflictZoomMain','Aproximar no mapa principal',lambda:self.preview.zoom_main())
        self.editMap=self.button(row,'conflictEditMap','Editar no mapa',lambda:self.edit_on_map())
        self.problems=QLabel(); self.problems.setObjectName('conflictProblems'); self.problems.setWordWrap(True)
        self.problems.setStyleSheet('color: #a23434;'); self.problems.setTextFormat(Qt.TextFormat.PlainText); self.problems.hide()
        box.addWidget(self.problems)
        right.setMinimumWidth(220); splitter.addWidget(right)
        splitter.setSizes([300,560,420])
        self.mode_changed()

        # Justificativa e decisões.
        row=QHBoxLayout(); layout.addLayout(row)
        row.addWidget(QLabel('Justificativa'))
        self.reason=QLineEdit(); self.reason.setObjectName('conflictReason'); self.reason.setAccessibleName('Justificativa')
        self.reason.setPlaceholderText('Obrigatória ao descartar a edição do outro, com valor digitado ou com a exclusão')
        row.addWidget(self.reason,1)
        row=QHBoxLayout(); layout.addLayout(row)
        self.mine=self.button(row,'resolveMine','Manter a minha',lambda:self.decide('mine'))
        self.theirs=self.button(row,'resolveTheirs','Manter a outra',lambda:self.decide('theirs'))
        self.edit=self.button(row,'resolveEdit','Gravar o resultado',lambda:self.decide_composed())
        self.deprecation=self.button(row,'resolveDeprecation','Aceitar a depreciação',lambda:self.decide('absent'))
        self.deprecation.setVisible(False)
        self.change=self.button(row,'resolveChange','Mudar decisão',lambda:self.change_decision())
        self.change.setVisible(False)
        row.addStretch(1)
        row=QHBoxLayout(); layout.addLayout(row)
        self.notice=QLabel(); self.notice.setWordWrap(True); self.notice.setObjectName('conflictNotice'); row.addWidget(self.notice,1)
        self.retry=self.button(row,'conflictRetry',retryLabel or 'Repetir',self.accept)
        self.retry.setVisible(bool(retryLabel) and not self.somenteLeitura)
        self.button(row,'conflictClose','Fechar',self.reject)

        self.shortcuts={}
        for key,callback in (('N',self.next_pending),('P',self.previous_pending),('1',lambda:self.choose_focused('mine')),
                             ('2',lambda:self.choose_focused('theirs')),('3',lambda:self.choose_focused('base'))):
            shortcut=QShortcut(QKeySequence(key),self); shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            shortcut.activated.connect(lambda callback=callback:self.guard(callback)); self.shortcuts[key]=shortcut
        if self.somenteLeitura:
            for widget in (self.reason,self.applyMine,self.applyTheirs,self.reviewed,self.reviewNote,self.editMap,self.delete):
                widget.setEnabled(False)
            for widget in (self.mine,self.theirs,self.edit,self.deprecation,self.change,self.applyMine,self.applyTheirs):
                widget.setVisible(False)
        self.guard(lambda:self.load(initial=True))

    # Infra -------------------------------------------------------------------------

    def _filter(self,layout,name,label):
        layout.addWidget(QLabel(label))
        combo=QComboBox(); combo.setObjectName(name); combo.setAccessibleName('Filtro: '+label); combo.addItem('Todos',None)
        combo.setMinimumWidth(110)
        combo.currentIndexChanged.connect(lambda _:self.guard(lambda:self.refresh_tree()))
        layout.addWidget(combo); return combo

    def button(self,layout,name,text,callback):
        button=QPushButton(text); button.setObjectName(name); button.setAutoDefault(False); button.setDefault(False)
        button.clicked.connect(lambda _=False:self.guard(callback))
        layout.addWidget(button); return button

    def guard(self,callback):
        try: return base._busy(callback)
        except Exception as error:
            self.message(model_rules.refusal_text(error.violations,'\n') if getattr(error,'violations',None) else refusal_message(error),True)

    def message(self,text,error=False):
        self.notice.setText(text); self.notice.setStyleSheet('color: #a23434;' if error else 'color: #176e69;')

    def refuse_read_only(self):
        if self.somenteLeitura: raise ValueError(READ_ONLY)

    def exec(self):
        """Modal como antes; "Editar no mapa" fecha a tela, espera "Usar esta geometria" (ou
        "Cancelar a edição") na barra de mensagens do QGIS e reabre no mesmo item."""
        while True:
            code=super().exec()
            if code==EDIT_ON_MAP and self.map_edit is not None:
                loop=QEventLoop(); self.map_edit.finished.connect(lambda _use:loop.quit()); loop.exec()
                continue
            return code

    def done(self,code):
        if code!=EDIT_ON_MAP:
            if self.map_edit is not None: self.finish_map_edit(False)
            try: self.preview.remove()
            except Exception: pass
        super().done(code)

    def keyPressEvent(self,event):
        if event.key() in (Qt.Key.Key_Return,Qt.Key.Key_Enter) and not event.modifiers()&~Qt.KeyboardModifier.KeypadModifier:
            event.accept(); self.guard(self.record); return
        super().keyPressEvent(event)

    # Carga, filtros e árvore ----------------------------------------------------------

    def load(self,initial=False,keep=None):
        items,counts,truncated=self.resolver.all_items()
        self.items=items; self.counts=counts if isinstance(counts,dict) else {}; self.truncated=truncated
        pending=sum(1 for item in items if nucleo.is_pending(item)); resolved=sum(1 for item in items if item.get('status')=='resolved')
        try: self.pending=int(self.counts.get('conflict',pending))
        except (TypeError,ValueError): self.pending=pending
        try: self.total=self.pending+int(self.counts.get('resolved',resolved))
        except (TypeError,ValueError): self.total=self.pending+resolved
        self.fill_filters()
        target=keep
        if initial:
            cursor=self.resolver.server_cursor()
            if cursor:
                key=(str(cursor['dataset']),str(cursor['id']))
                if any(nucleo.item_key(item)==key and nucleo.is_pending(item) for item in items):
                    target=key; self.cursor_key=key
        self.refresh_tree(target)
        self.update_counter()

    def update_counter(self):
        pending=self.pending or 0
        self.counter.setText(plural(pending,'pendente','pendentes')+' de '+str(self.total))
        self.retry.setEnabled(pending==0 and not self.truncated)
        self.retry.setToolTip('' if pending==0 else 'Resolva os '+plural(pending,'pendente','pendentes')+' antes de repetir.')
        if pending==0 and not self.somenteLeitura:
            self.message('Nenhum conflito pendente: repita a finalização (ou a atualização).')

    def fill_filters(self):
        options={'class':sorted({str(item.get('dataset')) for item in self.items}),
                 'kind':[k for k in nucleo.KINDS if any(k in nucleo.item_kinds(item) for item in self.items)],
                 'field':sorted({f for item in self.items for f in nucleo.conflict_fields(item)},key=lambda f:(f==GEOMETRY,f))}
        for combo,key,label in ((self.filterClass,'class',str),(self.filterKind,'kind',lambda k:nucleo.KINDS[k]),
                                (self.filterField,'field',base.field_label)):
            chosen=combo.currentData()
            combo.blockSignals(True); combo.clear(); combo.addItem('Todos',None)
            for value in options[key]: combo.addItem(label(value),value)
            index=combo.findData(chosen) if chosen is not None else 0
            combo.setCurrentIndex(max(0,index)); combo.blockSignals(False)

    def filtered(self):
        """Índices dos itens que passam nos filtros, na ordem da árvore."""
        dataset=self.filterClass.currentData(); kind=self.filterKind.currentData(); field=self.filterField.currentData()
        return [index for index,item in enumerate(self.items)
                if nucleo.item_matches(item,dataset,kind,field,self.only.isChecked())]

    def refresh_tree(self,target=None):
        if target is None and self.shown is not None: target=nucleo.item_key(self.shown)
        visible=self.filtered()
        groups={}
        for index in visible:
            item=self.items[index]
            groups.setdefault(str(item.get('dataset')),{}).setdefault(nucleo.item_kind(item),[]).append(index)
        def count(indices):
            pending=sum(1 for i in indices if nucleo.is_pending(self.items[i]))
            return ' ('+str(pending)+' de '+str(len(indices))+')'
        self.table.blockSignals(True); self.table.clear()
        bold=QFont(); bold.setBold(True)
        for dataset in sorted(groups):
            kinds=groups[dataset]
            node=QTreeWidgetItem(self.table,[dataset+count([i for v in kinds.values() for i in v]),''])
            for kind in [k for k in nucleo.KINDS if k in kinds]:
                kind_node=QTreeWidgetItem(node,[nucleo.KINDS[kind]+count(kinds[kind]),''])
                for index in sorted(kinds[kind],key=lambda i:str(self.items[i].get('feature_id'))):
                    item=self.items[index]
                    leaf=QTreeWidgetItem(kind_node,[str(item.get('feature_id')),nucleo.status_text(item)])
                    leaf.setData(0,ROLE,index)
                    leaf.setToolTip(0,'\n'.join(base.conflict_text(c) for c in item.get('conflicts') or []))
                    if nucleo.is_pending(item): leaf.setFont(1,bold)
                    else: leaf.setForeground(1,QColor(23,110,105))
        self.table.expandAll(); self.table.resizeColumnToContents(0)
        self.table.blockSignals(False)
        targets=sum(1 for i in visible if nucleo.is_pending(self.items[i]) and not self.items[i].get('only_absent'))
        self.applyMine.setText('Aplicar a minha aos '+str(targets)); self.applyTheirs.setText('Aplicar a outra aos '+str(targets))
        for button in (self.applyMine,self.applyTheirs): button.setEnabled(targets>0 and not self.somenteLeitura)
        self.summary.setText(plural(len(visible),'feição','feições')+' no filtro; '+plural(self.pending or 0,'pendente','pendentes')+
                             ' na sessão.'+(' A sessão passa de '+str(self.resolver.MAX_ITEMS)+' itens: a lista mostra só os primeiros.'
                                           if self.truncated else ''))
        leaves=self.table.leaves()
        chosen=None
        if target is not None: chosen=next((leaf for leaf in leaves if nucleo.item_key(self.items[leaf.data(0,ROLE)])==tuple(target)),None)
        if chosen is None: chosen=next((leaf for leaf in leaves if nucleo.is_pending(self.items[leaf.data(0,ROLE)])),None)
        if chosen is None and leaves: chosen=leaves[0]
        if chosen is None:
            self.clear_item()
        elif chosen is self.table.currentItem():
            self.selected()
        else:
            self.table.setCurrentItem(chosen)

    def current(self):
        leaf=self.table.currentItem(); index=leaf.data(0,ROLE) if leaf is not None else None
        if index is None or not 0<=index<len(self.items): raise ValueError('Selecione uma feição na lista de conflitos.')
        return self.items[index]

    def select_item(self,dataset,feature_id):
        """Abre na árvore a feição (`dataset`, `feature_id`); False quando ela não está no filtro."""
        key=(str(dataset),str(feature_id))
        for leaf in self.table.leaves():
            if nucleo.item_key(self.items[leaf.data(0,ROLE)])==key:
                if leaf is self.table.currentItem(): self.selected()
                else: self.table.setCurrentItem(leaf)
                return True
        return False

    def selected(self):
        leaf=self.table.currentItem()
        if leaf is None or leaf.data(0,ROLE) is None: return
        item=self.items[leaf.data(0,ROLE)]
        self.guard(lambda:self.show_item(item))
        self.remember_cursor(item)

    def remember_cursor(self,item):
        """Guarda no servidor a posição na fila (a tela reabre nela); falha só vai ao log."""
        if self.somenteLeitura: return
        key=nucleo.item_key(item)
        if key==self.cursor_key: return
        self.cursor_key=key
        try: self.resolver.set_cursor(item)
        except Exception as error:
            QgsMessageLog.logMessage('Posição na fila não gravada: '+str(error),LOG_TAG,Qgis.MessageLevel.Info)

    def step(self,forward=True,from_key=None):
        leaves=self.table.leaves()
        if not leaves: raise ValueError('Nenhuma feição no filtro.')
        keys=[nucleo.item_key(self.items[leaf.data(0,ROLE)]) for leaf in leaves]
        position=keys.index(tuple(from_key)) if from_key is not None and tuple(from_key) in keys else self.table.currentRow()
        order=list(range(len(leaves)))
        order=(order[position+1:]+order[:position+1]) if forward else (list(reversed(order[:position]))+list(reversed(order[position:])))
        for row in order:
            if row==position: continue
            if nucleo.is_pending(self.items[leaves[row].data(0,ROLE)]):
                self.table.setCurrentItem(leaves[row]); return True
        self.message('Nenhum outro conflito pendente'+(' no filtro' if len(self.filtered())<len(self.items) else '')+'.')
        return False

    def next_pending(self,from_key=None):
        return self.step(True,from_key)

    def previous_pending(self):
        return self.step(False)

    # Um item -----------------------------------------------------------------------

    def clear_item(self):
        self.shown=None; self.rows=[]; self.combos={}; self.row_differs=[]; self.extra=[]; self.successors=[]
        self.fields.blockSignals(True); self.fields.setRowCount(0); self.fields.blockSignals(False)
        self.reasons.clear(); self.preview.clear(); self.show_problems([])
        self.delete.blockSignals(True); self.delete.setChecked(False); self.delete.blockSignals(False)
        self.clear_special()
        for button in (self.mine,self.theirs,self.edit): button.setVisible(not self.somenteLeitura)
        self.deprecation.setVisible(False); self.change.setVisible(False)
        self.fields.setVisible(True); self.delete.setVisible(True); self.onlyConflicting.setVisible(True)

    def decided_locked(self,item):
        return item.get('status')=='resolved' and nucleo.item_key(item) not in self.unlocked

    def show_item(self,item):
        # Item grande: as geometrias que a página adiou, lidas agora (teto de vértices).
        hydrate=getattr(self.resolver,'hydrate',None)
        if callable(hydrate): hydrate(item)
        self.clear_item(); self.shown=item
        item_sides=self.resolver.sides()
        self.labels=nucleo.side_labels(item,item_sides)
        self.fields.setHorizontalHeaderLabels(['Campo','Original','Minha edição',self.labels['theirs'],'Escolha','Resultado'])
        kinds=nucleo.item_kinds(item); kind=kinds[0]; absent=bool(item.get('only_absent'))
        decided=self.decided_locked(item); locked=absent or decided or self.somenteLeitura
        lines=['Tipo: '+', '.join(nucleo.KINDS[k] for k in kinds)]+['Conflito · '+base.conflict_text(c) for c in item.get('conflicts') or []]
        if absent:
            lines.append('A depreciação não se desfaz por resolução: o único resultado aceito é a feição ausente. '
                         'Refaça a alteração nas feições sucessoras.')
        if item.get('status')=='resolved':
            lines.append('Decidido: o resultado gravado está na coluna "Resultado".'+
                         ('' if self.somenteLeitura else ' "Mudar decisão" refaz a escolha enquanto a sessão não for aplicada.'))
        self.reasons.setText('\n'.join(lines))
        grid=kind not in nucleo.PANEL_KINDS
        for button in (self.mine,self.theirs,self.edit):
            button.setVisible(not absent and kind not in ('exclusao','inclusao') and not self.somenteLeitura)
            button.setEnabled(not decided)
        self.deprecation.setVisible(absent and not self.somenteLeitura); self.deprecation.setEnabled(not decided)
        self.change.setVisible(item.get('status')=='resolved' and not self.somenteLeitura); self.change.setEnabled(decided)
        self.delete.setEnabled(not locked)
        self.fill_fields(item,item_sides,locked)
        self.fields.setVisible(grid); self.delete.setVisible(grid); self.onlyConflicting.setVisible(grid)
        self.build_special(item,kind,locked)
        self.fill_review(item)
        spec=self.resolver.spec(item['dataset']) or {}
        self.editMap.setEnabled(not locked and bool(spec.get('geometry_type')) and not item.get('only_absent'))
        direction=nucleo.direction_protected_class(item['dataset']) or 'sentido' in kinds
        self.arrows.blockSignals(True); self.arrows.setChecked(direction); self.arrows.blockSignals(False)
        self.preview.set_arrows(direction)
        self.update_legend()
        self.update_preview(True)
        self.focus_first_conflict()

    def update_legend(self):
        other=self.labels.get('theirs','Outra edição')
        text=('No mapa: minha edição em azul tracejado; '+other.lower()[:1]+other[1:]+' em laranja pontilhado; '
              'resultado em verde contínuo.')
        if self.mode.currentData()=='vertices':
            text+=' Vértices: '+'; '.join(style[1] for style in mapa.VERTEX_STYLES.values())+'.'
        if self.extra: text+=' Sucessoras da linhagem em roxo.'
        self.legend.setText(text)

    def fill_fields(self,item,item_sides,locked=False):
        mine,theirs=item_sides
        rules=self.resolver.rules(item['dataset'])
        ours,others,original=item.get(mine),item.get(theirs),item.get('base')
        conflicted={c.get('field') for c in item.get('conflicts') or []}
        key=nucleo.item_key(item)
        self.rows=base.field_names(item,item_sides)+[GEOMETRY]; self.combos={}; self.row_differs=[]
        bold=QFont(); bold.setBold(True)
        self.fields.blockSignals(True); self.fields.setRowCount(len(self.rows))
        for row,name in enumerate(self.rows):
            geometry=name==GEOMETRY
            def shown(state,absent,name=name,geometry=geometry):
                if state is None: return absent
                value=versioning.state_value(state,name)
                return base.geometry_text(value) if geometry else model_rules.shown_value(rules,name,value)
            differs=ours is None or others is None or not versioning.same_value(
                versioning.state_value(ours,name),versioning.state_value(others,name))
            marked=name in conflicted or ('$feature' in conflicted and differs) or ('$existence' in conflicted and differs)
            self.row_differs.append(differs or marked)
            texts=[('Geometria' if geometry else name)+(' (conflito)' if marked else ''),shown(original,'(sem original)'),
                   shown(ours,'(feição ausente)'),shown(others,'(feição ausente)')]
            for column,text in enumerate(texts):
                cell=QTableWidgetItem(text); cell.setToolTip(text); cell.setFlags(cell.flags()&~Qt.ItemFlag.ItemIsEditable)
                if differs: cell.setBackground(QColor(*base.DIFFERENT))
                if marked: cell.setFont(bold)
                self.fields.setItem(row,column,cell)
            combo=QComboBox(); combo.setObjectName('choice:'+name); combo.setAccessibleName('Escolha de '+base.field_label(name))
            for choice,text in (base.GEOMETRY_CHOICES if geometry else base.CHOICES): combo.addItem(text,choice)
            if geometry and key in self.overrides: combo.addItem(base.GEOMETRY_EDITED[1],base.GEOMETRY_EDITED[0])
            for choice,state in (('mine',ours),('theirs',others),('base',original)):
                index=combo.findData(choice)
                if state is None and index>=0: combo.model().item(index).setEnabled(False)
            initial='edit' if geometry and key in self.overrides else base.default_choice(item,item_sides,name)
            combo.setCurrentIndex(max(0,combo.findData(initial)))
            combo.setEnabled(not locked and (differs or not geometry or key in self.overrides))
            combo.currentIndexChanged.connect(lambda _index,row=row:self.guard(lambda:self.choice_changed(row)))
            self.fields.setCellWidget(row,4,combo); self.combos[name]=combo
            self.fields.setItem(row,5,QTableWidgetItem())
            self.result_cell(row,item,item_sides,rules)
        self.fields.blockSignals(False)
        self.fields.resizeColumnsToContents()
        for column in range(4): self.fields.setColumnWidth(column,min(self.fields.columnWidth(column),160))
        self.apply_row_filter()

    def apply_row_filter(self):
        only=self.onlyConflicting.isChecked()
        for row,differs in enumerate(self.row_differs): self.fields.setRowHidden(row,only and not differs)

    def focus_first_conflict(self):
        if not self.rows: return
        row=next((r for r,d in enumerate(self.row_differs) if d),0)
        self.fields.setCurrentCell(row,4)

    def result_cell(self,row,item,item_sides,rules):
        """A célula "Resultado" do campo: o valor do lado escolhido, a geometria editada, ou a célula editável em "Editar"."""
        name=self.rows[row]; choice=self.combos[name].currentData(); cell=self.fields.item(row,5)
        mine,theirs=item_sides
        if choice=='edit' and name==GEOMETRY:
            text=base.geometry_text(self.overrides.get(nucleo.item_key(item)))+' (editada)'
            cell.setText(text); cell.setToolTip(text); cell.setFlags(cell.flags()&~Qt.ItemFlag.ItemIsEditable)
            cell.setBackground(QColor(226,244,230)); return
        if choice=='edit':
            start=item.get('result') if item.get('result') is not None else item.get(mine) or item.get(theirs)
            cell.setText(base.edit_text(versioning.state_value(start,name)))
            cell.setFlags(cell.flags()|Qt.ItemFlag.ItemIsEditable)
            cell.setBackground(QColor(232,244,255))
            cell.setToolTip('Digite o valor guardado (o código do domínio, o número ou o texto); vazio é sem valor.')
            return
        state=item.get({'mine':mine,'theirs':theirs,'base':'base'}.get(choice,mine))
        if state is None: text='(feição ausente)'
        else:
            value=versioning.state_value(state,name)
            text=base.geometry_text(value) if name==GEOMETRY else model_rules.shown_value(rules,name,value)
        cell.setText(text); cell.setToolTip(text); cell.setFlags(cell.flags()&~Qt.ItemFlag.ItemIsEditable)
        cell.setBackground(QColor(255,255,255))

    def choice_changed(self,row):
        item=self.shown
        if item is None: return
        self.fields.blockSignals(True)
        try: self.result_cell(row,item,self.resolver.sides(),self.resolver.rules(item['dataset']))
        finally: self.fields.blockSignals(False)
        self.update_preview(False)

    def delete_toggled(self,checked):
        self.fields.setEnabled(not checked)
        self.update_preview(False)

    def choices(self):
        return {name:combo.currentData() for name,combo in self.combos.items()}

    def set_choice(self,name,choice):
        """Escolhe `choice` ('mine', 'theirs', 'base' ou 'edit') para o campo `name` ('$geometry' para a geometria)."""
        combo=self.combos[name]; index=combo.findData(choice)
        if index<0: raise ValueError(base.field_label(name)+': escolha indisponível.')
        combo.setCurrentIndex(index)

    def set_typed(self,name,text):
        """Digita `text` no resultado do campo `name` (que precisa estar em "Editar")."""
        self.fields.item(self.rows.index(name),5).setText(str(text))

    def choose_focused(self,choice):
        """1, 2 e 3: Minha, Outra e Original no campo em foco da grade."""
        self.refuse_read_only()
        if self.shown is not None and nucleo.item_kind(self.shown) in nucleo.PANEL_KINDS: raise ValueError(PANEL_ONLY)
        if not self.rows: raise ValueError('Selecione uma feição na lista de conflitos.')
        row=self.fields.currentRow()
        if row<0: row=next((r for r,d in enumerate(self.row_differs) if d),0)
        name=self.rows[row]; combo=self.combos[name]
        index=combo.findData(choice)
        if not combo.isEnabled() or index<0 or not combo.model().item(index).isEnabled():
            raise ValueError(base.field_label(name)+': '+{'mine':'a minha','theirs':'a outra','base':'o original'}[choice]+
                             ' não está disponível neste campo.')
        combo.setCurrentIndex(index)
        following=next((r for r in range(row+1,len(self.rows)) if self.row_differs[r] and not self.fields.isRowHidden(r)),row)
        self.fields.setCurrentCell(following,4)

    def result_geometry(self,item):
        """A geometria do resultado pela escolha da grade (None com a exclusão)."""
        if self.delete.isChecked() or GEOMETRY not in self.combos: return None
        mine,theirs=self.resolver.sides(); choice=self.combos[GEOMETRY].currentData()
        if choice=='edit': return self.overrides.get(nucleo.item_key(item))
        state=item.get({'mine':mine,'theirs':theirs,'base':'base'}.get(choice,mine))
        return (state or {}).get('geometry')

    def composition(self):
        """(resultado, exclui, decisão, resumo) do item mostrado, pelas escolhas da tabela."""
        item=self.current()
        if self.shown is None or nucleo.item_key(self.shown)!=nucleo.item_key(item): self.show_item(item)
        choices=self.choices(); typed={}
        for row,name in enumerate(self.rows):
            if name==GEOMETRY:
                if choices.get(name)=='edit': typed[GEOMETRY]=self.overrides.get(nucleo.item_key(item))
                continue
            if choices.get(name)=='edit':
                typed[name]=base.typed_value(self.resolver.field_spec(item['dataset'],name),name,self.fields.item(row,5).text())
        return base.compose(item,self.resolver.sides(),choices,typed,self.delete.isChecked(),[n for n in self.rows if n!=GEOMETRY])

    def update_preview(self,zoom=True):
        item=self.shown
        if item is None: return
        mine,theirs=self.resolver.sides()
        states={'mine':(item.get(mine) or {}).get('geometry'),'theirs':(item.get(theirs) or {}).get('geometry'),
                'base':(item.get('base') or {}).get('geometry'),'result':self.result_geometry(item)}
        spec=self.resolver.spec(item['dataset']) or {}
        return self.preview.show(states,spec.get('srid'),spec.get('z'),zoom,self.extra)

    def mode_changed(self):
        mode=self.mode.currentData() or 'overlay'
        self.preview.set_mode(mode)
        self.opacity.setVisible(mode=='overlay'); self.swipe.setVisible(mode=='swipe'); self.vertexPair.setVisible(mode=='vertices')
        if mode=='swipe' and self.preview.view.tool is not None:
            # A linha arrastada no mapa da tela acompanha o controle (e o espelho).
            self.preview.view.tool.moved=lambda fraction:self.swipe.setValue(int(round(fraction*100)))
        if self.shown is not None: self.update_legend()

    def show_problems(self,problems):
        self.problems_found=list(problems or [])
        if self.problems_found:
            self.problems.setText('Não grava enquanto houver:\n- '+'\n- '.join(self.problems_found)); self.problems.show()
        else:
            self.problems.clear(); self.problems.hide()

    def check_model(self,item,result):
        rules=self.resolver.rules(item['dataset'])
        if rules is None or result is None: return
        from .. import values
        found=rules.check(item['feature_id'],{name:values.plain(value) for name,value in (result.get('properties') or {}).items()})
        if found: raise ValueError(model_rules.refusal_text(found,'\n'))

    # Painéis próprios -------------------------------------------------------------------

    def clear_special(self):
        while self.specialLayout.count():
            child=self.specialLayout.takeAt(0)
            widget=child.widget()
            if widget is not None: widget.deleteLater()
            elif child.layout() is not None:
                inner=child.layout()
                while inner.count():
                    sub=inner.takeAt(0)
                    if sub.widget() is not None: sub.widget().deleteLater()
        self.special_buttons={}; self.special.setVisible(False)

    def _special(self,text,buttons,locked):
        label=QLabel(text); label.setWordWrap(True); label.setObjectName('conflictSpecialText'); self.specialLayout.addWidget(label)
        row=QHBoxLayout(); self.specialLayout.addLayout(row)
        for key,caption,callback in buttons:
            button=QPushButton(caption); button.setObjectName('conflictSpecial:'+key); button.setAutoDefault(False)
            button.clicked.connect(lambda _=False,callback=callback:self.guard(callback))
            button.setEnabled(not locked and not self.somenteLeitura); button.setVisible(not self.somenteLeitura or key=='successor')
            row.addWidget(button); self.special_buttons[key]=button
        row.addStretch(1)
        self.special.setVisible(True)

    def build_special(self,item,kind,locked):
        mine,theirs=self.resolver.sides(); other=self.labels['theirs']
        if kind=='exclusao':
            who=('Você excluiu a feição; '+other+' a alterou.' if item.get(mine) is None else
                 other+' excluiu a feição; você a alterou.')
            self._special(who+' Escolha o que fica.',[('keep','Manter a feição editada',self.keep_edited),
                                                       ('delete','Aceitar a exclusão',self.accept_deletion),
                                                       ('original','Voltar ao original',self.revert_original)],locked)
        elif kind=='inclusao':
            self._special('As duas edições incluíram uma feição nova com a mesma identidade. Fique com uma, com a outra, ou '
                          'com as duas (a outra ganha identificador novo).',
                          [('mine','Ficar com a minha',lambda:self.decide('mine')),('theirs','Ficar com a outra',lambda:self.decide('theirs')),
                           ('both','Ficar com as duas',self.decide_both)],locked)
            allowed=getattr(self.resolver,'both_allowed',None)
            if callable(allowed) and not allowed(item):
                self.special_buttons['both'].setEnabled(False)
                self.special_buttons['both'].setToolTip('O servidor não oferece "ficar com as duas" neste item.')
        elif kind=='sentido':
            self._special('As setas mostram o sentido de cada versão. Escolha a geometria na grade, ou inverta o resultado.',
                          [('invert','Inverter o resultado',self.invert_result)],locked)
        elif kind=='linhagem':
            lineage=self.resolver.lineage(item)
            ids=[]
            for event in (lineage or {}).get('successors') or []:
                for member in event.get('successors') or []:
                    identity=member.get('id') if isinstance(member,dict) else member
                    if identity and identity not in ids: ids.append(identity)
            self.successors=ids
            features=self.resolver.features(item['dataset'],ids) if ids else {}
            self.extra=[feature.get('geometry') for feature in features.values() if feature.get('geometry')]
            text=(base.lineage_text(lineage) if lineage is not None else 'Linhagem não lida.')+(
                ' A edição que se perde precisa ser refeita na sucessora: abra-a no mapa principal.' if ids else '')
            self._special(text,[('successor','Abrir sucessora',self.open_successor)],locked=False)
            combo=QComboBox(); combo.setObjectName('conflictSuccessor')
            for identity in ids: combo.addItem(identity,identity)
            self.successorCombo=combo; self.specialLayout.addWidget(combo)
            self.special_buttons['successor'].setEnabled(bool(ids))

    def keep_edited(self):
        item=self.current(); mine,theirs=self.resolver.sides()
        self.decide('mine' if item.get(mine) is not None else 'theirs')

    def accept_deletion(self):
        item=self.current(); mine,theirs=self.resolver.sides()
        self.decide('mine' if item.get(mine) is None else 'theirs')

    def revert_original(self):
        item=self.current()
        if item.get('base') is None: raise ValueError('Não há original: a feição não existia antes das duas edições.')
        result=copy.deepcopy(item['base']); result['id']=item['feature_id']
        self.submit(item,'composed',self.reason.text(),result,False,'volta ao original')

    def decide_both(self,reason=None):
        self.refuse_read_only()
        item=self.current()
        if self.decided_locked(item): raise ValueError(DECIDED)
        answer=self.resolver.resolve(item,'both',self.reason.text() if reason is None else reason)
        self.decided(item,answer)

    def invert_result(self):
        self.refuse_read_only()
        item=self.current()
        geometry=self.result_geometry(item)
        if not geometry: raise ValueError('O resultado não tem geometria para inverter.')
        self.set_override(item,nucleo.reverse_lines(geometry))
        self.message('Sentido do resultado invertido. Grave com a justificativa.')

    def set_override(self,item,geojson):
        key=nucleo.item_key(item); self.overrides[key]=geojson
        combo=self.combos.get(GEOMETRY)
        if combo is None: return
        if combo.findData('edit')<0: combo.addItem(base.GEOMETRY_EDITED[1],base.GEOMETRY_EDITED[0])
        combo.setEnabled(True)
        if combo.currentData()=='edit': self.choice_changed(self.rows.index(GEOMETRY))
        else: combo.setCurrentIndex(combo.findData('edit'))
        spec=self.resolver.spec(item['dataset']) or {}
        self.show_problems(nucleo.validate_result(item['dataset'],spec,{'geometry':geojson},item.get('base')))

    def open_successor(self,identity=None):
        """Seleciona a sucessora na camada da atividade e aproxima o mapa principal dela."""
        item=self.current()
        identity=identity or (self.successorCombo.currentData() if getattr(self,'successorCombo',None) is not None else None)
        if not identity: raise ValueError('Esta identidade não tem sucessora.')
        found=None
        for layer in base.repo_layers(self.resolver.client.url,self.resolver.home):
            try: dataset=versioning.parse_uri(layer.source())['dataset']
            except ValueError: continue
            if dataset!=item['dataset']: continue
            layer.selectByExpression('"'+versioning.ID_FIELD+'" = \''+str(identity).replace("'","''")+'\'')
            if layer.selectedFeatureCount(): found=layer; break
        if found is None: raise ValueError('A sucessora '+str(identity)+' não está aberta no projeto (camada '+item['dataset']+').')
        canvas=base._main_canvas(self.iface)
        if canvas is not None: canvas.zoomToSelected(found)
        iface=self.iface or self._iface()
        try: iface.setActiveLayer(found)
        except Exception: pass
        self.message('Sucessora '+str(identity)+' selecionada no mapa principal. Feche esta tela (a sessão continua pendente) '
                     'para refazer a edição nela.')
        return found

    def _iface(self):
        try:
            from qgis.utils import iface
            return iface
        except ImportError:
            return None

    # Revisado e histórico ---------------------------------------------------------------

    def fill_review(self,item):
        review=item.get('review') or {}
        for widget in (self.reviewed,self.reviewNote): widget.blockSignals(True)
        self.reviewed.setChecked(bool(review.get('reviewed'))); self.reviewNote.setText(str(review.get('note') or ''))
        for widget in (self.reviewed,self.reviewNote): widget.blockSignals(False)
        by=review.get('nome') or review.get('by')
        self.reviewed.setToolTip(('Revisado por '+str(by)+(' em '+nucleo.brasilia_full(review.get('at')) if review.get('at') else '')+'.')
                                 if review.get('reviewed') and by else 'Separa o que você já olhou do que decidiu.')

    def save_review(self):
        if self.shown is None: return
        item=self.shown
        try:
            self.refuse_read_only()
            answer=self.resolver.review(item,self.reviewed.isChecked(),self.reviewNote.text())
        except Exception:
            self.fill_review(item)
            raise
        item['review']=answer
        leaf=self.table.currentItem()
        if leaf is not None and leaf.data(0,ROLE) is not None: leaf.setText(1,nucleo.status_text(item))
        self.message('Marcado como revisado.' if answer.get('reviewed') else 'Marca de revisado retirada.')

    def note_changed(self):
        if self.shown is None or not self.reviewed.isChecked() or self.somenteLeitura: return
        if str((self.shown.get('review') or {}).get('note') or '')==self.reviewNote.text().strip(): return
        self.save_review()

    def show_decisions(self,show=True):
        item=self.current()
        rows=self.resolver.decisions(item)
        dialog=DecisionsDialog(self,str(item['feature_id']),rows)
        if show: dialog.exec()
        return dialog

    # Editar no mapa -----------------------------------------------------------------------

    def edit_on_map(self):
        self.refuse_read_only()
        item=self.current()
        if self.decided_locked(item): raise ValueError(DECIDED)
        if self.map_edit is not None: raise ValueError('Já há uma edição no mapa aberta.')
        spec=self.resolver.spec(item['dataset']) or {}
        if not spec.get('geometry_type'): raise ValueError('A classe não tem geometria.')
        geometry=self.result_geometry(item) or (item.get(self.resolver.sides()[0]) or item.get(self.resolver.sides()[1]) or {}).get('geometry')
        layers=base.repo_layers(self.resolver.client.url,self.resolver.home)
        self.map_edit=mapa.MapEdit(self.iface or self._iface(),spec,geometry,item['feature_id'],layers)
        self.map_edit.finished.connect(self.finish_map_edit)
        self.message('Edite a geometria na camada "'+self.map_edit.layer.name()+'" e clique em "Usar esta geometria" na barra '
                     'de mensagens do QGIS.')
        if self.isVisible() and self.isModal(): self.done(EDIT_ON_MAP)
        return self.map_edit

    def finish_map_edit(self,use=True):
        """Traz a geometria editada para o resultado ("Usar esta geometria") ou descarta, e tira a camada temporária."""
        edit=self.map_edit
        if edit is None: return None
        self.map_edit=None
        try:
            if use:
                item=self.shown
                geojson=edit.result()
                self.set_override(item,geojson)
                self.message('Geometria editada no resultado (verde). Grave com a justificativa.')
                return geojson
            self.message('Edição no mapa cancelada; o resultado ficou como estava.')
            return None
        except Exception as error:
            self.message(str(error),True)
            return None
        finally:
            edit.close()

    # Decisões ------------------------------------------------------------------------

    def submit(self,item,choice,reason,result=None,delete=False,summary=None):
        """Valida o resultado (geometria, tipo, anéis, sentido) e grava a decisão."""
        self.refuse_read_only()
        if self.decided_locked(item): raise ValueError(DECIDED)
        if result is not None and not delete:
            problems=nucleo.validate_result(item['dataset'],self.resolver.spec(item['dataset']) or {},result,item.get('base'))
            self.show_problems(problems)
            if problems: raise ValueError('O resultado não foi gravado:\n- '+'\n- '.join(problems))
        answer=self.resolver.resolve(item,choice,reason,result,summary)
        self.decided(item,answer)
        return answer

    def decide(self,choice,reason=None,edited=None,ask=True):
        """Grava a decisão do item selecionado. 'mine' e 'theirs' mandam um lado inteiro;
        'edit' com `edited` manda esse estado (None exclui); 'edit' sem ele, pela tela,
        é a composição da tabela (`decide_composed`). A justificativa vem do campo da tela
        (ou do formulário da depreciação); em branco, `resolution_reason` decide."""
        self.refuse_read_only()
        item=self.current()
        if reason is None and ask: reason=self.reason.text()
        if item.get('only_absent'):
            why=' '.join(c.get('message') or base.conflict_text(c) for c in item.get('conflicts') or [])
            if self.decided_locked(item): raise ValueError(DECIDED)
            if ask:
                dialog=base.Form(self,'Aceitar a depreciação: '+item['feature_id'],[('reason','Justificativa','multiline',reason or '')])
                note=QLabel(why+' A depreciação não se desfaz por resolução: o único resultado aceito é a feição ausente. '
                            'Refaça a alteração nas feições sucessoras.')
                note.setWordWrap(True); note.setTextFormat(Qt.TextFormat.PlainText); dialog.layout().insertWidget(0,note)
                if dialog.exec()!=QDialog.DialogCode.Accepted: return
                reason=dialog.values()['reason']
            return self.submit(item,choice,reason,None,True)
        if choice=='edit' and edited is None and ask:
            return self.decide_composed(reason)
        if choice=='absent':
            raise ValueError('Só um item contra depreciação se decide por "Aceitar a depreciação".')
        if choice in ('mine','theirs'):
            mine,theirs=self.resolver.sides(); state=item.get(mine if choice=='mine' else theirs)
            return self.submit(item,choice,reason,state,state is None)
        return self.submit(item,choice,reason,edited,edited is None)

    def decide_composed(self,reason=None):
        """Grava o resultado composto campo a campo na tabela do item selecionado."""
        self.refuse_read_only()
        item=self.current()
        if item.get('only_absent'): return self.decide('absent',reason)
        if reason is None: reason=self.reason.text()
        result,delete,kind,summary=self.composition()
        if kind=='edit' and not str(reason or '').strip(): raise ValueError(base.EDIT_REASON_REQUIRED)
        if kind=='edit': self.check_model(item,result)
        return self.submit(item,kind,reason,result,delete,summary)

    def record(self):
        """Enter: grava o que está na tela."""
        self.refuse_read_only()
        item=self.current()
        if nucleo.item_kind(item) in ('exclusao','inclusao'): raise ValueError(PANEL_ONLY)
        if item.get('only_absent'): return self.decide('absent')
        return self.decide_composed()

    def change_decision(self):
        """Libera um item já decidido para nova escolha (o serviço aceita até aplicar a sessão)."""
        self.refuse_read_only()
        item=self.current()
        if item.get('status')!='resolved': raise ValueError('Só um item já decidido muda de decisão.')
        self.unlocked.add(nucleo.item_key(item))
        self.show_item(item)
        self.message('Refaça a escolha e grave: a decisão nova fica no histórico junto da anterior.')

    def decided(self,item,answer=None):
        self.reason.clear()
        key=nucleo.item_key(item); self.unlocked.discard(key); self.overrides.pop(key,None)
        self.load(keep=key)
        advanced=False
        if self.autoAdvance.isChecked() and self.pending:
            leaves=self.table.leaves()
            if any(nucleo.is_pending(self.items[leaf.data(0,ROLE)]) for leaf in leaves):
                advanced=self.next_pending(from_key=key)
        text='Decisão gravada para '+str(item['feature_id'])+'.'
        renumbered=(answer or {}).get('renumbered') if isinstance(answer,dict) else None
        if isinstance(renumbered,dict) and renumbered.get('to'):
            text+=' A feição '+str(renumbered.get('from') or item['feature_id'])+' entrou também com o identificador novo '+str(renumbered['to'])+'.'
        if not self.pending: text+=' Nenhum conflito pendente: repita a finalização (ou a atualização).'
        else: text+=' Faltam '+plural(self.pending,'pendente','pendentes')+('; aberto o próximo.' if advanced else '.')
        self.message(text)

    # Lote ------------------------------------------------------------------------------

    def apply_filtered(self,side,ask=True,reason=None):
        """"Aplicar a minha (ou a outra) aos filtrados": cada pendente do filtro vira uma
        decisão própria, com a justificativa dada uma vez; para no primeiro erro."""
        self.refuse_read_only()
        item_sides=self.resolver.sides()
        indices=[i for i in self.filtered() if nucleo.is_pending(self.items[i])]
        skipped=[i for i in indices if self.items[i].get('only_absent')]
        targets=[self.items[i] for i in indices if not self.items[i].get('only_absent')]
        if not targets: raise ValueError('Nenhum conflito pendente no filtro para aplicar.')
        plans=[]
        hydrate=getattr(self.resolver,'hydrate',None)
        for item in targets:
            if callable(hydrate): hydrate(item)
            plans.append((item,)+tuple(batch_resolution(item,item_sides,side)))
        discards=any(nucleo.discarded_fields(item,item_sides,result,delete) for item,result,delete,_,_ in plans)
        name='a minha edição' if side=='mine' else 'a outra edição'
        if ask:
            text=('Aplicar '+name+' aos '+plural(len(targets),'conflito pendente','conflitos pendentes')+' do filtro? Cada item '
                  'fica com '+name+' nos campos em conflito (o resto, como o merge compôs) e vira uma decisão própria, que '
                  'ainda pode mudar.'+(' '+plural(len(skipped),'item de depreciação fica','itens de depreciação ficam')+
                                        ' de fora: decida-os um a um.' if skipped else ''))
            if QMessageBox.question(self,'Aplicar aos filtrados',text)!=QMessageBox.StandardButton.Yes: return None
            label='Justificativa para os '+str(len(targets))+(' (obrigatória: o resultado descarta a edição do outro)' if discards else ' (opcional)')
            dialog=base.Form(self,'Aplicar aos filtrados',[('reason',label,'multiline',reason or '')],
                             validate=lambda answer:(nucleo.DISCARD_REASON_REQUIRED+'.') if discards and not answer['reason'].strip() else None)
            if dialog.exec()!=QDialog.DialogCode.Accepted: return None
            reason=dialog.values()['reason']
        if discards and not str(reason or '').strip(): raise ValueError(nucleo.DISCARD_REASON_REQUIRED+'.')
        progress=QProgressDialog('Gravando as decisões...','Parar',0,len(plans),self)
        progress.setObjectName('conflictBatchProgress'); progress.setWindowModality(Qt.WindowModality.WindowModal); progress.setMinimumDuration(0)
        done=0; failed=None; stopped=False
        try:
            for item,result,delete,kind,summary in plans:
                if progress.wasCanceled(): stopped=True; break
                problems=[] if delete else nucleo.validate_result(item['dataset'],self.resolver.spec(item['dataset']) or {},result,item.get('base'))
                if problems: failed=(item,'; '.join(problems)); break
                try:
                    self.resolver.resolve(item,kind,reason,result,summary)
                except Exception as error:
                    failed=(item,refusal_message(error)); break
                done+=1; progress.setValue(done); QApplication.processEvents()
        finally:
            progress.close()
        self.last_batch={'total':len(plans),'done':done,'skipped':len(skipped),'stopped':stopped,
                         'failed':(nucleo.item_key(failed[0]),failed[1]) if failed else None}
        self.load(keep=nucleo.item_key(self.shown) if self.shown is not None else None)
        text='Aplicado a '+str(done)+' de '+str(len(plans))+'.'
        if failed:
            text+=(' Parou em '+str(failed[0]['feature_id'])+' ('+str(failed[0]['dataset'])+'): '+failed[1]+'. '+
                   plural(len(plans)-done-1,'item seguinte não foi enviado','itens seguintes não foram enviados')+'.')
        elif stopped:
            text+=' Parado a pedido; o resto continua pendente.'
        if skipped: text+=' '+plural(len(skipped),'depreciação ficou','depreciações ficaram')+' de fora.'
        self.message(text,bool(failed))
        return self.last_batch
