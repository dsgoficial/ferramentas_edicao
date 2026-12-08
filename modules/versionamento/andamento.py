"""A operação que continua no servidor: o plugin repete o pedido sozinho, com barra de progresso.

Decisão do chefe da DGEO de 2026-12-06: quando o SAP 3.0 responde 409
`operacao_em_andamento` (contrato do versionamento no SAP 3.0, seção 20), a
tarefa segue no serviço de versionamento e o pedido seguinte da MESMA operação
confere a mesma tarefa, sem refazer nada. O plugin não pede mais o clique de
novo: repete o mesmo pedido (mesmo método, endereço e corpo) com intervalo
crescente de 2 s a 10 s, mostra "Etapa X de N", a fase que o serviço gravou e o
tempo de espera, e oferece "Parar de esperar", que fecha a barra, aborta o
pedido em curso e avisa que a operação continua no servidor e que o mesmo
botão retoma a espera. Não há teto curto: o teto, em horas, é a chave
`SAP/esperaAndamentoHoras` das configurações do QGIS (12 h quando ausente).

Os pedidos repetidos saem pelo `QNetworkAccessManager` do Qt, na linha
principal e sem bloqueá-la: a barra responde durante os 25 s que cada pedido
espera no SAP, e "Parar de esperar" aborta a conexão de verdade (nenhum pedido
fica pendurado, e nenhuma linha de execução sobra). O que o pedido devolve no
fim volta como `requests.Response`, igual ao do primeiro pedido.

A peça é uma só para os dois plugins: este diretório é copiado igual para o SAP
Gerente (`.dev/copiar_versionamento.py`), e a camada HTTP de cada um
(`modules/sap/api/sapHttp.py`) a chama com a primeira resposta.

O 409 `recusa_versionamento` (a tarefa recusada pelo serviço, `dados.codigo_servico`)
NÃO se repete: repetir dá a mesma recusa, e quem chama a mostra como aviso.
"""
import json
import re
import time

IN_PROGRESS='operacao_em_andamento'
REFUSAL='recusa_versionamento'

FIRST_INTERVAL=2.0
MAX_INTERVAL=10.0
GROWTH=1.5
CEILING_KEY='SAP/esperaAndamentoHoras'
DEFAULT_CEILING_HOURS=12.0
# Falhas de rede seguidas que encerram a espera (o servidor fora do ar).
NETWORK_FAILURES=3
OBJECT_NAME='sapEsperaAndamento'

# A operação que o 409 diz (`dados.operacao`) e os caminhos que a REPETEM. O 409
# só se repete quando o pedido feito é um deles: o `atualizar` com a finalização
# em andamento responde o 409 com `operacao: 'finaliza'`, e repeti-lo não
# andaria (quem anda é o Finalizar).
OPERATION_ROUTES={
    'finaliza':(r'/distribuicao/finaliza',r'/gerencia_producao/finalizar_modo_local',
                r'/versionamento/atividade/[^/]+/campo/finalizar_com_servidor'),
    'atualizar':(r'/versionamento/atividade/[^/]+/atualizar',),
    'concluir_merge_com_perda':(r'/versionamento/atividade/[^/]+/concluir_merge_com_perda',),
    'inicia':(r'/distribuicao/inicia',),
    'iniciar_modo_local':(r'/gerencia_producao/iniciar_modo_local',),
    'descarte':(r'/versionamento/repositorio/[^/]+/descartar',),
    'soltar_atividades_do_usuario':(r'/perigo/atividades/usuario/[^/]+',),
}

OPERATION_LABELS={
    'finaliza':'A finalização da atividade',
    'atualizar':'A atualização com o lote',
    'concluir_merge_com_perda':'A conclusão do merge com perda',
    'inicia':'O início da atividade',
    'iniciar_modo_local':'O início da atividade em campo',
    'descarte':'O descarte do clone',
    'soltar_atividades_do_usuario':'A liberação das atividades do usuário',
}

STAGE_LABELS={
    'pull_preparo':'preparação da atualização com o lote',
    'pull_aplicacao':'aplicação da atualização no clone',
    'merge_preparo':'preparação da integração no lote',
    'merge_aplicacao':'aplicação da integração no lote',
    'clone':'criação do clone da atividade',
    'descarte':'descarte do clone',
}

# A INTEGRAÇÃO DO LOTE NA BASE (decisão do chefe da DGEO de 2026-12-07): na
# atividade de integração (etapa 6) o repositório é o do lote, o pull vem da
# BASE e o merge vai para a base; nas demais o pull vem do lote e o merge vai
# para o lote. O pacote diz qual é pelo `versionamento.papel`, que o SAP 3.0
# põe como 'integracao' na integração e 'atividade' nas demais (controle_acervo,
# server/src/versionamento/ciclo_atividade.js, `completarPacote`), e o SAP
# responde "Atividade N atualizada com a base" no `atualizar` dela. O 409 de
# andamento do portão (a finalização da integração) traz `integracao_id`
# (portao.js, `emAndamento`); o do `atualizar` não traz nada, e para ele vale o
# que o controlador do plugin disse ao abrir a atividade (`set_integration`).
INTEGRATION_ROLE='integracao'

INTEGRATION_OPERATION_LABELS={
    'atualizar':'A atualização com a base',
}

INTEGRATION_STAGE_LABELS={
    'pull_preparo':'preparação da atualização com a base',
    'pull_aplicacao':'aplicação da atualização no lote',
    'merge_preparo':'preparação da integração na base',
    'merge_aplicacao':'aplicação da integração na base',
}

_state={'active':None,'last':None,'integracao':False}


def is_integration_package(versionamento):
    """True quando a seção `versionamento` do pacote é a da integração do lote na base."""
    return isinstance(versionamento,dict) and versionamento.get('papel')==INTEGRATION_ROLE


def pull_parent(versionamento):
    """De onde vem o pull: 'a base' na integração do lote, 'o lote' nas demais atividades."""
    return 'a base' if is_integration_package(versionamento) else 'o lote'


def pull_button_text(versionamento):
    """"Atualizar com a base" na integração do lote; "Atualizar com o lote" nas demais."""
    return 'Atualizar com '+pull_parent(versionamento)


def set_integration(flag):
    """O controlador diz, ao abrir a atividade, se ela é a integração do lote (pacote com
    `versionamento.papel` 'integracao'): a barra da espera nomeia a base em vez do lote."""
    _state['integracao']=bool(flag)


def is_integration(data=None):
    """True quando a espera é de uma operação da integração do lote na base."""
    return bool((data or {}).get('integracao_id')) or bool(_state.get('integracao'))


class WaitStopped(Exception):
    """A espera parou (o operador clicou em "Parar de esperar", ou o teto de horas
    passou) e a operação continua no servidor. O aviso já saiu (`warned`): quem
    chama não mostra outra caixa. `data` são os dados do último 409."""
    def __init__(self,message,data=None,reason='parou'):
        super().__init__(message)
        self.message=message
        self.data=data if isinstance(data,dict) else {}
        self.reason=reason
        self.warned=True


def body_of(response):
    try: body=response.json()
    except Exception: return None
    return body if isinstance(body,dict) else None


def code_of(body):
    """O código estável do SAP (`codigo`, o de AppError), ou None."""
    if not isinstance(body,dict): return None
    code=body.get('codigo')
    return code if isinstance(code,str) and code else None


def in_progress_data(response):
    """Os `dados` do 409 `operacao_em_andamento`, ou None para outra resposta."""
    if getattr(response,'status_code',None)!=409: return None
    body=body_of(response)
    if code_of(body)!=IN_PROGRESS: return None
    data=body.get('dados')
    return data if isinstance(data,dict) else {}


def repeats(operation,url):
    """True quando o pedido a `url` repete a `operation` do 409 (contrato, seção 20)."""
    path=re.sub(r'[?#].*$','',str(url or '')).rstrip('/')
    for pattern in OPERATION_ROUTES.get(operation) or ():
        if re.search(pattern+r'$',path): return True
    return False


def should_wait(response,url,method='post'):
    """True quando a resposta é o 409 de andamento da MESMA operação do pedido."""
    if str(method).lower()=='get': return False
    data=in_progress_data(response)
    return data is not None and repeats(data.get('operacao'),url)


def intervals(first=None,ceiling=None,growth=None):
    """Os intervalos entre os pedidos, em segundos: 2, 3, 4,5, 6,75, 10, 10, ..."""
    value=FIRST_INTERVAL if first is None else first
    top=MAX_INTERVAL if ceiling is None else ceiling
    factor=GROWTH if growth is None else growth
    while True:
        yield min(value,top)
        value=min(value*factor,top)


def ceiling_hours():
    """O teto da espera, em horas (`SAP/esperaAndamentoHoras`; 12 quando ausente ou ilegível)."""
    try:
        from qgis.core import QgsSettings
        value=QgsSettings().value(CEILING_KEY,None)
        hours=float(str(value).replace(',','.')) if value not in (None,'') else DEFAULT_CEILING_HOURS
    except (TypeError,ValueError,ImportError):
        hours=DEFAULT_CEILING_HOURS
    return hours if hours>0 else DEFAULT_CEILING_HOURS


def operation_label(data):
    operation=(data or {}).get('operacao')
    label=(INTEGRATION_OPERATION_LABELS.get(operation) if is_integration(data) else None) or OPERATION_LABELS.get(operation)
    return label or ('A operação '+str(operation) if operation else 'A operação')


def stage_text(data):
    """"Etapa 2 de 4: aplicação da atualização no clone" (o que houver dos dados)."""
    data=data or {}
    stage=data.get('etapa')
    label=((INTEGRATION_STAGE_LABELS.get(stage) if is_integration(data) else None) or STAGE_LABELS.get(stage) or
           (str(stage).replace('_',' ') if stage else None))
    number,total=data.get('etapa_numero'),data.get('etapas_total')
    head='Etapa {0} de {1}'.format(number,total) if number and total else 'Etapa em andamento'
    return head+(': '+label if label else '')


def phase_text(data):
    """A fase que o serviço gravou na tarefa (`progresso`: {phase, completed}), ou ''."""
    progress=(data or {}).get('progresso')
    if isinstance(progress,dict):
        phase=progress.get('phase'); completed=progress.get('completed')
        parts=[]
        if phase: parts.append(str(phase))
        if completed is not None: parts.append('{0} concluído(s)'.format(completed))
        return 'Fase no serviço: '+', '.join(parts) if parts else ''
    if isinstance(progress,str) and progress.strip():
        return 'Fase no serviço: '+progress.strip()
    state=(data or {}).get('estado_da_tarefa')
    return 'Tarefa no serviço: '+{'queued':'na fila','running':'em execução'}.get(state,str(state)) if state else ''


def elapsed_text(seconds):
    seconds=int(max(0,seconds))
    hours,rest=divmod(seconds,3600); minutes,secs=divmod(rest,60)
    if hours: return '{0} h {1:02d} min'.format(hours,minutes)
    if minutes: return '{0} min {1:02d} s'.format(minutes,secs)
    return '{0} s'.format(secs)


def stopped_text(data,reason='parou',hours=None):
    what=operation_label(data)
    where=stage_text(data)
    if reason=='teto':
        head='A espera passou de {0} h e parou.'.format(_hours(hours))
    else:
        head='Você parou de esperar.'
    return ('{0} {1} continua no servidor ({2}). Para retomar a espera, clique de novo no mesmo botão: '
            'o servidor confere a mesma tarefa, sem refazer o que já fez.').format(head,what,where[0].lower()+where[1:])


def _hours(hours):
    hours=ceiling_hours() if hours is None else hours
    return ('{0:g}'.format(hours)).replace('.',',')


def label_text(data,elapsed,next_in=None,note=None):
    lines=['{0} continua no servidor.'.format(operation_label(data)),stage_text(data)]
    phase=phase_text(data)
    if phase: lines.append(phase)
    waiting='Esperando há '+elapsed_text(elapsed)+'.'
    if next_in is not None: waiting+=' Nova consulta em '+elapsed_text(next_in)+'.'
    lines.append(waiting)
    if note: lines.append(note)
    lines.append('Parar de esperar não cancela a operação: ela segue no servidor.')
    return '\n'.join(lines)


def active():
    """A espera aberta agora (para as provas e a captura de tela), ou None."""
    return _state['active']


def last():
    """A última espera encerrada (para as provas: as etapas vistas e os pedidos), ou None."""
    return _state['last']


def _response(status,url,content,headers,reason=None):
    import requests
    from requests.structures import CaseInsensitiveDict
    response=requests.Response()
    response.status_code=int(status)
    response._content=content
    response._content_consumed=True
    response.headers=CaseInsensitiveDict(headers or {})
    response.url=url
    response.reason=reason or ''
    response.encoding=requests.utils.get_encoding_from_headers(response.headers) or 'utf-8'
    return response


def _bytes(body):
    if body is None: return b''
    if isinstance(body,bytes): return body
    if isinstance(body,str): return body.encode('utf-8')
    return json.dumps(body).encode('utf-8')


def wait(response,method,url,body=None,headers=None,renew_login=None,verify_ssl=True,timeout=180,parent=None,started=None):
    """Repete o pedido enquanto o SAP responder o 409 de andamento da mesma operação.

    `response` é a resposta do primeiro pedido (o 409); `headers` uma função que
    devolve os cabeçalhos de cada pedido (o token pode mudar); `renew_login` a
    função que refaz o login no 401 (True quando renovou). Devolve a resposta
    que não é andamento (sucesso, recusa ou erro, para quem chama decidir),
    levanta `WaitStopped` quando a espera para, e
    `requests.exceptions.ConnectionError` quando o servidor deixa de responder.
    Uma espera dentro de outra não abre: a resposta volta como veio."""
    if _state['active'] is not None: return response
    data=in_progress_data(response)
    if data is None: return response
    waiter=_Waiter(data,method,url,_bytes(body),headers,renew_login,verify_ssl,timeout,parent,started)
    return waiter.run()


def _qt():
    from qgis.PyQt import QtCore,QtNetwork,QtWidgets
    return QtCore,QtNetwork,QtWidgets


class _Waiter:
    def __init__(self,data,method,url,body,headers,renew_login,verify_ssl,timeout,parent,started):
        QtCore,QtNetwork,QtWidgets=_qt()
        self.data=data; self.method=str(method).upper(); self.url=url; self.body=body; self.parent=parent
        self.headers=headers if callable(headers) else (lambda value=dict(headers or {}):value)
        self.renew_login=renew_login; self.verify_ssl=verify_ssl; self.timeout=timeout
        self.started=time.monotonic() if started is None else started
        self.hours=ceiling_hours(); self.ceiling=self.hours*3600.0
        self.schedule_iter=intervals()
        self.reply=None; self.result=None; self.error=None; self.done=False
        self.failures=0; self.renewed=False; self.next_at=None; self.note=None
        self.attempts=0; self.stages=[]
        self.manager=QtNetwork.QNetworkAccessManager()
        self.manager.setProxy(QtNetwork.QNetworkProxy(QtNetwork.QNetworkProxy.ProxyType.NoProxy))
        dialog=QtWidgets.QProgressDialog(parent)
        dialog.setObjectName(OBJECT_NAME)
        dialog.setWindowTitle('Operação em andamento no servidor')
        dialog.setCancelButtonText('Parar de esperar')
        dialog.setWindowModality(QtCore.Qt.WindowModality.ApplicationModal)
        dialog.setAutoClose(False); dialog.setAutoReset(False); dialog.setMinimumDuration(0)
        dialog.setMinimumWidth(520)
        dialog.canceled.connect(self.stop)
        self.dialog=dialog
        self.retry=QtCore.QTimer(); self.retry.setSingleShot(True); self.retry.timeout.connect(self.send)
        self.clock=QtCore.QTimer(); self.clock.setInterval(1000); self.clock.timeout.connect(self.tick)
        self.loop=QtCore.QEventLoop()

    # O ciclo ---------------------------------------------------------------------

    def run(self):
        QtCore,QtNetwork,QtWidgets=_qt()
        _state['active']=self
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.CursorShape.ArrowCursor)
        try:
            self.record(); self.schedule(); self.show(); self.dialog.show(); self.clock.start()
            self.loop.exec()
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()
            self.clock.stop(); self.retry.stop()
            try: self.dialog.canceled.disconnect(self.stop)
            except (TypeError,RuntimeError): pass
            self.dialog.hide(); self.dialog.deleteLater()
            self.manager.deleteLater()
            _state['active']=None; _state['last']=self
        if isinstance(self.error,WaitStopped):
            QtWidgets.QMessageBox.warning(self.parent,'Operação continua no servidor',self.error.message)
        if self.error is not None: raise self.error
        return self.result

    def schedule(self):
        delay=next(self.schedule_iter)
        self.next_at=time.monotonic()+delay
        self.retry.start(int(delay*1000))

    def send(self):
        QtCore,QtNetwork,QtWidgets=_qt()
        if self.done: return
        self.next_at=None
        request=QtNetwork.QNetworkRequest(QtCore.QUrl(self.url))
        for key,value in (self.headers() or {}).items():
            if value is None: continue
            request.setRawHeader(str(key).encode('latin-1'),str(value).encode('latin-1'))
        request.setTransferTimeout(int(self.timeout*1000))
        self.attempts+=1
        reply=self.manager.sendCustomRequest(request,self.method.encode('ascii'),QtCore.QByteArray(self.body))
        if not self.verify_ssl: reply.sslErrors.connect(lambda errors,reply=reply:reply.ignoreSslErrors())
        reply.finished.connect(lambda reply=reply:self.arrived(reply))
        self.reply=reply
        self.show()

    def arrived(self,reply):
        QtCore,QtNetwork,QtWidgets=_qt()
        if reply is self.reply: self.reply=None
        if self.done:
            reply.deleteLater(); return
        status=reply.attribute(QtNetwork.QNetworkRequest.Attribute.HttpStatusCodeAttribute)
        if status is None:
            problem=reply.errorString(); reply.deleteLater()
            self.failures+=1
            if self.failures>=NETWORK_FAILURES:
                import requests
                self.error=requests.exceptions.ConnectionError(
                    'O servidor SAP não respondeu durante a espera ({0}). A operação pode continuar no servidor: '
                    'clique de novo no mesmo botão para conferir.'.format(problem))
                return self.finish()
            self.note='O servidor não respondeu ({0}); nova tentativa.'.format(problem)
            self.schedule(); self.show(); return
        self.failures=0; self.note=None
        content=bytes(reply.readAll())
        headers={bytes(k).decode('latin-1'):bytes(v).decode('latin-1') for k,v in reply.rawHeaderPairs()}
        reason=reply.attribute(QtNetwork.QNetworkRequest.Attribute.HttpReasonPhraseAttribute)
        reply.deleteLater()
        response=_response(status,self.url,content,headers,reason)
        if status==401 and callable(self.renew_login) and not self.renewed:
            self.renewed=True
            renewed=False
            try: renewed=bool(self.renew_login())
            except Exception: renewed=False
            if renewed: return self.send()
        elif status!=401:
            self.renewed=False
        data=in_progress_data(response)
        if data is not None and repeats(data.get('operacao'),self.url):
            self.data=data; self.record(); self.schedule(); self.show(); return
        self.result=response
        self.finish()

    def tick(self):
        if self.done: return
        if time.monotonic()-self.started>=self.ceiling:
            return self.stop('teto')
        self.show()

    def stop(self,reason='parou'):
        if self.done: return
        reason=reason if reason in ('parou','teto') else 'parou'
        self.error=WaitStopped(stopped_text(self.data,reason,self.hours),self.data,reason)
        self.finish()

    def finish(self):
        self.done=True
        self.retry.stop(); self.clock.stop()
        reply,self.reply=self.reply,None
        if reply is not None:
            # O pedido em curso sai junto: abortado, a conexão fecha agora.
            reply.abort(); reply.deleteLater()
        self.loop.quit()

    # A barra ---------------------------------------------------------------------

    def record(self):
        self.stages.append(stage_text(self.data))

    def show(self):
        if self.done: return
        data=self.data or {}
        number,total=data.get('etapa_numero'),data.get('etapas_total')
        if isinstance(number,int) and isinstance(total,int) and total>0:
            # A etapa em curso conta pela metade: "Etapa 2 de 4" marca 3/8.
            self.dialog.setRange(0,2*total); self.dialog.setValue(min(2*total-1,max(1,2*(number-1)+1)))
        else:
            self.dialog.setRange(0,0)
        next_in=None if self.next_at is None else max(0.0,self.next_at-time.monotonic())
        self.dialog.setLabelText(label_text(data,time.monotonic()-self.started,next_in,self.note))
