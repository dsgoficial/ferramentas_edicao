"""O que a ferramenta de conflito desenha nos mapas e a edição do resultado no mapa.

`ComparisonView` desenha num mapa (o da tela de conflitos e, espelhado, o mapa
principal do QGIS) as versões de um item em três modos, como o visualizador
de diferenças do plugin Kart para QGIS (diffviewer.py):
- "sobrepor": as duas versões em bandas, com um controle que cruza a opacidade
  da minha e da outra (o modo padrão);
- "cortina": uma linha vertical arrastável (`SwipeTool`) mostra a minha edição
  à esquerda e a outra à direita, cada uma recortada pela posição da linha
  (`OverlayItem`, pintado com recorte pelo x do mapa);
- "vértices": cada vértice marcado como acrescentado, removido ou mantido.
As setas de sentido (drenagem, curva de nível) vêm por cima em qualquer modo.

`MapEdit` leva a geometria do resultado para uma camada temporária no projeto,
com o snapping ligado nas camadas da atividade, e devolve o que o operador
editou com as ferramentas normais do QGIS e do DsgTools.

`presence_layer` monta a camada "Presença no bloco" (só leitura).
"""
import math

from qgis.PyQt.QtCore import QObject,QPointF,QRectF,Qt,pyqtSignal
from qgis.PyQt.QtGui import QBrush,QColor,QPainterPath,QPen,QPolygonF
from qgis.core import (Qgis,QgsFeature,QgsField,QgsFillSymbol,QgsGeometry,QgsMessageLog,
    QgsPalLayerSettings,QgsPointXY,QgsProject,QgsVectorLayer,QgsVectorLayerSimpleLabeling)
from qgis.gui import QgsMapCanvasItem,QgsMapTool,QgsRubberBand

from . import nucleo

LOG_TAG='SAP Versionamento'
MODES=(('overlay','Sobrepor'),('swipe','Cortina'),('vertices','Vértices'))
STYLES={'mine':((31,94,204),2,Qt.PenStyle.DashLine),'theirs':((214,110,20),2,Qt.PenStyle.DotLine),
        'result':((26,140,60),3,Qt.PenStyle.SolidLine),'extra':((128,60,170),2,Qt.PenStyle.DashDotLine)}
VERTEX_STYLES={'added':((200,0,160),'acrescentado: magenta'),'removed':((215,25,28),'removido: vermelho'),
               'kept':((110,110,110),'mantido: cinza')}
VERTEX_PAIRS=(('base','theirs','O que a outra edição mudou'),('base','mine','O que a minha edição mudou'),
              ('mine','theirs','Minha contra a outra'))
PRESENCE_PROPERTY='dsgversioning/presenca'
PRESENCE_NAME='Presença no bloco'
EDIT_LAYER_PROPERTY='dsgversioning/edicao_conflito'


def _color(rgb,alpha=255):
    color=QColor(*rgb); color.setAlpha(int(max(0,min(255,alpha)))); return color


class OverlayItem(QgsMapCanvasItem):
    """Pinta no mapa a cortina (minha à esquerda, outra à direita da linha) e as setas de sentido."""
    def __init__(self,canvas):
        super().__init__(canvas)
        self.view_canvas=canvas; self.swipe=None; self.left=None; self.right=None; self.arrows=[]
        self.setZValue(30)
        self.updatePosition()

    def updatePosition(self):
        try: self.setRect(self.view_canvas.extent())
        except (RuntimeError,AttributeError): pass

    def _local(self,point):
        return self.toCanvasCoordinates(QgsPointXY(point))-self.pos()

    def _path(self,geometry):
        path=QPainterPath()
        if geometry is None or geometry.isNull(): return path
        kind=geometry.type()
        if kind==Qgis.GeometryType.Polygon:
            polygons=geometry.asMultiPolygon() if geometry.isMultipart() else [geometry.asPolygon()]
            for polygon in polygons:
                for ring in polygon:
                    path.addPolygon(QPolygonF([self._local(p) for p in ring])); path.closeSubpath()
        elif kind==Qgis.GeometryType.Line:
            lines=geometry.asMultiPolyline() if geometry.isMultipart() else [geometry.asPolyline()]
            for line in lines:
                if not line: continue
                path.moveTo(self._local(line[0]))
                for point in line[1:]: path.lineTo(self._local(point))
        elif kind==Qgis.GeometryType.Point:
            points=geometry.asMultiPoint() if geometry.isMultipart() else [geometry.asPoint()]
            for point in points: path.addEllipse(self._local(point),5,5)
        return path

    def _draw(self,painter,geometry,key):
        if geometry is None: return
        rgb,width,style=STYLES[key]
        pen=QPen(_color(rgb)); pen.setWidth(width+1); pen.setStyle(style); painter.setPen(pen)
        painter.setBrush(QBrush(_color(rgb,60)) if geometry.type()!=Qgis.GeometryType.Line else Qt.BrushStyle.NoBrush)
        painter.drawPath(self._path(geometry))

    def _draw_arrows(self,painter,geometry,rgb):
        if geometry is None or geometry.type()!=Qgis.GeometryType.Line: return
        pen=QPen(_color(rgb)); pen.setWidth(2); painter.setPen(pen)
        lines=geometry.asMultiPolyline() if geometry.isMultipart() else [geometry.asPolyline()]
        for line in lines:
            if len(line)<2: continue
            step=max(1,(len(line)-1)//8)
            for index in range(0,len(line)-1,step):
                a=self._local(line[index]); b=self._local(line[index+1])
                dx=b.x()-a.x(); dy=b.y()-a.y()
                if math.hypot(dx,dy)<14: continue
                angle=math.atan2(dy,dx); middle=QPointF((a.x()+b.x())/2,(a.y()+b.y())/2)
                for side in (math.pi*5/6,-math.pi*5/6):
                    tip=QPointF(middle.x()+9*math.cos(angle+side),middle.y()+9*math.sin(angle+side))
                    painter.drawLine(middle,tip)

    def paint(self,painter,option=None,widget=None):
        if painter is None: return
        width=float(self.view_canvas.width()); height=float(self.view_canvas.height()); origin=self.pos()
        painter.save()
        try:
            if self.swipe is not None:
                x=self.swipe*width
                painter.save(); painter.setClipRect(QRectF(-origin.x(),-origin.y(),x,height))
                self._draw(painter,self.left,'mine'); painter.restore()
                painter.save(); painter.setClipRect(QRectF(x-origin.x(),-origin.y(),width-x,height))
                self._draw(painter,self.right,'theirs'); painter.restore()
                pen=QPen(QColor(40,40,40)); pen.setWidth(2); painter.setPen(pen); painter.setBrush(QBrush(QColor(255,255,255)))
                painter.drawLine(QPointF(x-origin.x(),-origin.y()),QPointF(x-origin.x(),height-origin.y()))
                painter.drawEllipse(QPointF(x-origin.x(),height/2-origin.y()),7,7)
            for geometry,rgb in self.arrows: self._draw_arrows(painter,geometry,rgb)
        finally:
            painter.restore()


class SwipeTool(QgsMapTool):
    """Ferramenta da cortina: clicar ou arrastar no mapa move a linha vertical."""
    def __init__(self,canvas,moved):
        super().__init__(canvas); self.moved=moved; self.dragging=False

    def _move(self,event):
        width=max(1,self.canvas().width())
        self.moved(min(1.0,max(0.0,event.pos().x()/float(width))))

    def canvasPressEvent(self,event): self.dragging=True; self._move(event)

    def canvasMoveEvent(self,event):
        if self.dragging: self._move(event)

    def canvasReleaseEvent(self,event): self._move(event); self.dragging=False


class ComparisonView:
    """As versões de um item num mapa: bandas, cortina, vértices e setas."""
    def __init__(self,canvas):
        self.canvas=canvas; self.mode='overlay'; self.opacity=50; self.swipe=0.5; self.arrows=False
        self.pair=VERTEX_PAIRS[0][:2]; self.geometries={}; self.extra=[]
        self.bands={}
        for key in ('mine','theirs','result'):
            self.bands[key]=self._band(key,Qgis.GeometryType.Line)
        self.extra_band=self._band('extra',Qgis.GeometryType.Line)
        self.vertex_bands={}
        for key,(rgb,_) in VERTEX_STYLES.items():
            band=QgsRubberBand(canvas,Qgis.GeometryType.Point); band.setColor(_color(rgb)); band.setStrokeColor(_color(rgb))
            band.setFillColor(_color(rgb,200)); band.setWidth(2)
            try: band.setIcon(QgsRubberBand.IconType.ICON_CIRCLE if key!='removed' else QgsRubberBand.IconType.ICON_X); band.setIconSize(10)
            except AttributeError: pass
            self.vertex_bands[key]=band
        self.item=OverlayItem(canvas)
        self.tool=None; self.previous_tool=None

    def _band(self,key,kind):
        rgb,width,style=STYLES[key]
        band=QgsRubberBand(self.canvas,kind)
        band.setStrokeColor(_color(rgb)); band.setFillColor(_color(rgb,45)); band.setWidth(width); band.setLineStyle(style)
        try: band.setIcon(QgsRubberBand.IconType.ICON_CIRCLE); band.setIconSize(9)
        except AttributeError: pass
        return band

    def counts(self):
        """Vértices desenhados por categoria no modo "vértices" (para a legenda e a prova)."""
        return {key:band.numberOfVertices() for key,band in self.vertex_bands.items()}

    def show(self,geometries,extra=None):
        """`geometries` {'mine','theirs','result','base': QgsGeometry no SRC deste mapa ou None}."""
        self.geometries={k:v for k,v in (geometries or {}).items() if v is not None}
        if extra is not None: self.extra=list(extra)
        self.redraw()

    def redraw(self):
        alphas={'mine':255,'theirs':255,'result':255}
        if self.mode=='overlay':
            fraction=self.opacity/100.0
            alphas['mine']=255*min(1.0,2*(1-fraction)); alphas['theirs']=255*min(1.0,2*fraction)
        for key,band in self.bands.items():
            band.reset(Qgis.GeometryType.Line)
            geometry=self.geometries.get(key)
            if geometry is None: continue
            if self.mode=='swipe' and key in ('mine','theirs'): continue
            rgb,_,_=STYLES[key]
            alpha=alphas[key]*(0.35 if self.mode=='vertices' and key!='result' else 1.0)
            band.setStrokeColor(_color(rgb,alpha)); band.setFillColor(_color(rgb,alpha*45/255))
            band.reset(geometry.type()); band.setToGeometry(geometry,None)
        self.extra_band.reset(Qgis.GeometryType.Line)
        for geometry in self.extra:
            if geometry is None: continue
            self.extra_band.addGeometry(geometry,None)
        for band in self.vertex_bands.values(): band.reset(Qgis.GeometryType.Point)
        if self.mode=='vertices':
            before,after=self._pair()
            if before is not None or after is not None:
                old=[(p.x(),p.y()) for p in before.vertices()] if before is not None else []
                new=[(p.x(),p.y()) for p in after.vertices()] if after is not None else []
                for key,points in zip(('added','removed','kept'),nucleo.vertex_diff(old,new,6)):
                    for x,y in points: self.vertex_bands[key].addPoint(QgsPointXY(x,y),False)
                    self.vertex_bands[key].updatePosition(); self.vertex_bands[key].update()
        self.item.swipe=self.swipe if self.mode=='swipe' else None
        self.item.left=self.geometries.get('mine'); self.item.right=self.geometries.get('theirs')
        self.item.arrows=[]
        if self.arrows:
            for key in ('mine','theirs','result'):
                if self.geometries.get(key) is not None: self.item.arrows.append((self.geometries[key],STYLES[key][0]))
        self.item.updatePosition(); self.item.update()
        try: self.canvas.refresh()
        except RuntimeError: pass

    def _pair(self):
        first,second=self.pair
        before=self.geometries.get(first); after=self.geometries.get(second)
        if before is None and first=='base': before=self.geometries.get('mine' if second=='theirs' else 'theirs')
        return before,after

    def set_mode(self,mode):
        self.mode=mode if mode in dict(MODES) else 'overlay'
        if self.mode=='swipe': self.activate_tool()
        else: self.release_tool()
        self.redraw()

    def set_opacity(self,value):
        self.opacity=max(0,min(100,int(value))); self.redraw()

    def set_swipe(self,fraction):
        self.swipe=max(0.0,min(1.0,float(fraction))); self.redraw()

    def set_pair(self,first,second):
        self.pair=(first,second); self.redraw()

    def set_arrows(self,on):
        self.arrows=bool(on); self.redraw()

    def activate_tool(self,moved=None):
        if self.tool is not None: return
        try:
            self.previous_tool=self.canvas.mapTool()
            self.tool=SwipeTool(self.canvas,moved or self.set_swipe); self.canvas.setMapTool(self.tool)
        except RuntimeError:
            self.tool=None

    def release_tool(self):
        if self.tool is None: return
        try:
            self.canvas.unsetMapTool(self.tool)
            if self.previous_tool is not None: self.canvas.setMapTool(self.previous_tool)
        except RuntimeError: pass
        self.tool=None; self.previous_tool=None

    def clear(self):
        self.geometries={}; self.extra=[]; self.redraw()

    def remove(self):
        """Tira bandas, cortina e ferramenta do mapa (o mapa principal fica como estava)."""
        self.release_tool()
        for band in list(self.bands.values())+list(self.vertex_bands.values())+[self.extra_band]:
            try: band.reset(Qgis.GeometryType.Line); self.canvas.scene().removeItem(band)
            except (RuntimeError,AttributeError): pass
        try: self.canvas.scene().removeItem(self.item)
        except (RuntimeError,AttributeError): pass
        try: self.canvas.refresh()
        except RuntimeError: pass


# Editar no mapa -------------------------------------------------------------------------

def _geometry_name(spec):
    kind=str((spec or {}).get('geometry_type') or 'Polygon')
    return kind+('Z' if (spec or {}).get('z') else '')


class MapEdit(QObject):
    """A geometria do resultado numa camada temporária do projeto, em edição.

    O snapping do projeto passa a valer nas camadas da atividade e na própria
    camada temporária (a configuração anterior volta em `close`). `finished`
    (True para "Usar esta geometria") sai pelos botões da barra de mensagens."""
    finished=pyqtSignal(bool)

    def __init__(self,iface,spec,geojson,title,snap_layers=()):
        super().__init__()
        self.iface=iface; self.spec=spec or {}; self.bar_item=None; self.closed=False
        srid=self.spec.get('srid')
        crs='EPSG:'+str(int(srid)) if srid else 'EPSG:4326'
        self.layer=QgsVectorLayer(_geometry_name(self.spec)+'?crs='+crs,'Resultado do conflito · '+str(title),'memory')
        self.layer.setCustomProperty(EDIT_LAYER_PROPERTY,True)
        if geojson:
            feature=QgsFeature(self.layer.fields())
            feature.setGeometry(nucleo.geometry_of(geojson))
            self.layer.dataProvider().addFeatures([feature])
        try:
            symbol=QgsFillSymbol.createSimple({'color':'26,140,60,50','outline_color':'26,140,60','outline_width':'0.8'})
            if self.layer.geometryType()==Qgis.GeometryType.Polygon: self.layer.renderer().setSymbol(symbol)
        except Exception:
            pass
        project=QgsProject.instance()
        # O snapping de antes é lido ANTES de pôr a camada no projeto: o QGIS acrescenta
        # toda camada nova à configuração de snapping, e a cópia lida depois traria a
        # camada temporária de volta em `close`, já removida do projeto.
        self.previous_snapping=project.snappingConfig()
        project.addMapLayer(self.layer)
        self.snap_layers=[layer for layer in snap_layers if layer is not None]
        self._configure_snapping()
        self.layer.startEditing()
        if iface is not None:
            try: iface.setActiveLayer(self.layer)
            except Exception: pass
            try: iface.actionVertexTool().trigger()
            except Exception: pass
            self._bar()

    def _configure_snapping(self):
        try:
            from qgis.core import QgsSnappingConfig
            project=QgsProject.instance()
            config=QgsSnappingConfig(project.snappingConfig())
            config.setEnabled(True)
            config.setMode(Qgis.SnappingMode.AdvancedConfiguration)
            kinds=Qgis.SnappingType.Vertex|Qgis.SnappingType.Segment
            for layer in self.snap_layers+[self.layer]:
                settings=QgsSnappingConfig.IndividualLayerSettings(True,kinds,12,Qgis.MapToolUnit.Pixels)
                config.setIndividualLayerSettings(layer,settings)
            project.setSnappingConfig(config)
        except Exception as error:
            QgsMessageLog.logMessage('Snapping da edição do conflito não configurado: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)

    def _bar(self):
        try:
            from qgis.PyQt.QtWidgets import QPushButton
            bar=self.iface.messageBar()
            item=bar.createMessage('Conflito','Edite a geometria na camada "'+self.layer.name()+'" com as ferramentas do QGIS e clique '
                                   'em "Usar esta geometria" para voltar à tela de conflitos.')
            use=QPushButton('Usar esta geometria'); use.setObjectName('conflictMapUse')
            use.clicked.connect(lambda _=False:self.finish(True))
            cancel=QPushButton('Cancelar a edição'); cancel.setObjectName('conflictMapCancel')
            cancel.clicked.connect(lambda _=False:self.finish(False))
            item.layout().addWidget(use); item.layout().addWidget(cancel)
            bar.pushWidget(item,Qgis.MessageLevel.Info,0)
            self.bar_item=item
        except Exception as error:
            QgsMessageLog.logMessage('Barra da edição do conflito não montada: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)

    def geometry(self):
        """A geometria editada (as feições da camada juntas numa só), ou None."""
        parts=[QgsGeometry(f.geometry()) for f in self.layer.getFeatures() if f.hasGeometry() and not f.geometry().isEmpty()]
        if not parts: return None
        if len(parts)==1: return parts[0]
        return QgsGeometry.collectGeometry(parts)

    def result(self):
        """GeoJSON da API da geometria editada, no tipo da classe."""
        geometry=self.geometry()
        if geometry is None: raise ValueError('A camada de edição ficou sem geometria: desenhe a feição ou cancele a edição.')
        return nucleo.api_geometry(geometry,self.spec)

    def finish(self,use):
        if self.closed: return
        self.finished.emit(bool(use))

    def close(self):
        """Remove a camada temporária e a barra, e devolve o snapping de antes."""
        if self.closed: return
        self.closed=True
        project=QgsProject.instance()
        try:
            if self.layer.isEditable(): self.layer.rollBack()
            project.removeMapLayer(self.layer.id())
        except RuntimeError:
            pass
        try: project.setSnappingConfig(self.previous_snapping)
        except Exception: pass
        if self.bar_item is not None and self.iface is not None:
            try: self.iface.messageBar().popWidget(self.bar_item)
            except Exception: pass


# Presença no bloco ----------------------------------------------------------------------

def presence_features(collection):
    """Feições (GeoJSON) da resposta da presença: FeatureCollection, lista, ou `{dados: ...}`."""
    if isinstance(collection,dict) and 'dados' in collection: collection=collection['dados']
    if isinstance(collection,dict): return list(collection.get('features') or [])
    return list(collection or [])


def presence_layer(collection,layer=None):
    """A camada "Presença no bloco" (UTs do bloco com edição não integrada), nova ou
    `layer` com as feições trocadas. Só leitura, com o nome do operador no rótulo."""
    if layer is None:
        layer=QgsVectorLayer('MultiPolygon?crs=EPSG:4326','Presença no bloco','memory')
        from qgis.PyQt.QtCore import QMetaType
        provider=layer.dataProvider()
        provider.addAttributes([QgsField('ut_id',QMetaType.Type.LongLong),QgsField('operador',QMetaType.Type.QString),
                                QgsField('atividade_id',QMetaType.Type.LongLong),QgsField('n_salvamentos',QMetaType.Type.LongLong),
                                QgsField('ultimo_salvamento',QMetaType.Type.QString)])
        layer.updateFields()
        layer.setCustomProperty(PRESENCE_PROPERTY,True)
        try:
            layer.renderer().setSymbol(QgsFillSymbol.createSimple({'color':'255,140,0,35','outline_color':'230,110,0',
                                                                   'outline_width':'0.7','outline_style':'dash'}))
            settings=QgsPalLayerSettings(); settings.fieldName='operador'; settings.enabled=True
            layer.setLabeling(QgsVectorLayerSimpleLabeling(settings)); layer.setLabelsEnabled(True)
        except Exception as error:
            QgsMessageLog.logMessage('Estilo da presença não aplicado: '+str(error),LOG_TAG,Qgis.MessageLevel.Warning)
    layer.setReadOnly(False)
    provider=layer.dataProvider()
    provider.truncate()
    features=[]
    for item in presence_features(collection):
        properties=item.get('properties') or {}
        geometry=nucleo.geometry_of(item.get('geometry')) if item.get('geometry') else None
        if geometry is None: continue
        if not geometry.isMultipart(): geometry.convertToMultiType()
        feature=QgsFeature(layer.fields()); feature.setGeometry(geometry)
        operator=properties.get('operador') or properties.get('operador_nome') or properties.get('nome') or ''
        feature.setAttributes([properties.get('ut_id'),str(operator),properties.get('atividade_id'),properties.get('n_salvamentos'),
                               nucleo.brasilia_full(properties.get('ultimo_salvamento')) or properties.get('ultimo_salvamento')])
        features.append(feature)
    provider.addFeatures(features)
    layer.updateExtents(); layer.setReadOnly(True); layer.triggerRepaint()
    return layer


def find_presence_layer():
    for layer in QgsProject.instance().mapLayers().values():
        if isinstance(layer,QgsVectorLayer) and layer.customProperty(PRESENCE_PROPERTY):
            return layer
    return None
