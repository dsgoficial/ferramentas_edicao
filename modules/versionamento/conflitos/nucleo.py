"""Regras da tela de conflitos, sem widget.

O tipo de conflito vem dos motivos que o serviço grava em cada item
(controle_acervo, versionamento/nucleo/src/lib.rs: `concurrent_insert`,
`delete_update`, `concurrent_update`, `concurrent_geometry_update`;
polygon.rs: `concurrent_hole_insert`; direction.rs: `direction_*`;
backend/sync/src/exchange.rs: `deprecate_update`, `deprecate_delete`,
`concurrent_deprecation`, `parent_left_selection`, `merge_left_selection`;
merge.rs: `invalid_*_geometry`, `core_error:*`). O campo `$existence` é o da
existência da feição, `$feature` o da feição inteira.

A justificativa é obrigatória sempre que o resultado descarta a edição do
outro lado (decisão do chefe de 2026-12-03): campo ou geometria em que o outro
mudou em relação ao original e o resultado não ficou com o valor dele, a
exclusão de uma feição que o outro editou ou incluiu, e manter a feição que o
outro excluiu.

As datas do serviço chegam em ISO UTC e se mostram no horário de Brasília
(UTC-3, sem horário de verão desde 2019).
"""
import math
import re
from datetime import datetime,timedelta,timezone

from qgis.core import Qgis,QgsGeometry

from .. import provider as versioning
from .. import values

GEOMETRY=versioning.GEOMETRY_KEY
FEATURE='$feature'
EXISTENCE='$existence'

# Tipos de conflito, na ordem de prioridade: o primeiro que um item tem é o
# tipo dele na árvore e decide o painel próprio.
KINDS={
    'linhagem':'Linhagem (divisão, fusão, depreciação)',
    'inclusao':'Inclusão concorrente',
    'exclusao':'Exclusão contra edição',
    'sentido':'Sentido de linha',
    'invalida':'Geometria inválida',
    'furo':'Furo concorrente',
    'geometria':'Geometria concorrente',
    'edicao':'Edição concorrente',
    'selecao':'Fora da seleção da atividade',
    'nucleo':'Não composto pelo núcleo de merge',
    'outro':'Outro conflito',
}
DEPRECATION_REASONS=('deprecate_update','deprecate_delete','concurrent_deprecation')
# O `kind` de cada conflito do item (o `reason` até o primeiro ':', contrato do
# servidor de 2026-12-03) e o tipo da tela que ele dá.
KIND_OF={
    'concurrent_insert':'inclusao','delete_update':'exclusao',
    'deprecate_update':'linhagem','deprecate_delete':'linhagem','concurrent_deprecation':'linhagem',
    'direction_reversed':'sentido','direction_conflict':'sentido','direction_unverifiable':'sentido',
    'invalid_input_geometry':'invalida','invalid_result_geometry':'invalida','invalid_result_precision':'invalida',
    'concurrent_hole_insert':'furo','hole_delete_update':'furo',
    'concurrent_geometry_update':'geometria','point_position_conflict':'geometria','overlapping_segment_edits':'geometria',
    'geometry_type_conflict':'geometria','no_common_anchor':'geometria','ambiguous_orientation':'geometria',
    'parent_left_selection':'selecao','merge_left_selection':'selecao',
    'core_error':'nucleo',
}
# Tipos que trocam a grade por campo por um painel próprio.
PANEL_KINDS=('exclusao','inclusao','linhagem')

STATUS_TEXT={'conflict':'pendente','resolved':'resolvido','merged':'composição automática'}
MONTHS=('JAN','FEV','MAR','ABR','MAI','JUN','JUL','AGO','SET','OUT','NOV','DEZ')
BRASILIA=timezone(timedelta(hours=-3),'BRT')

DISCARD_REASON_REQUIRED='Informe a justificativa: o resultado descarta a edição do outro lado'
DIRECTION_PROBLEM=('O sentido da linha está invertido em relação ao original: trecho de drenagem e curva de nível '
                   'guardam o sentido. Use "Inverter o resultado" ou escolha a outra geometria.')


# Tipo de conflito ---------------------------------------------------------------

def reason_kind(field,reason,kind=None):
    """Tipo de um conflito (`field`, `reason`, `kind`) do item. O `kind` do servidor
    vale primeiro; sem ele (servidor anterior), o `reason` até o primeiro ':'."""
    stem=str(kind or str(reason or '').split(':',1)[0])
    if stem in KIND_OF: return KIND_OF[stem]
    if stem=='concurrent_update': return 'geometria' if field==GEOMETRY else 'edicao'
    text=str(reason or '')
    if text in DEPRECATION_REASONS: return 'linhagem'
    if text=='concurrent_insert': return 'inclusao'
    if text=='delete_update': return 'exclusao'
    if text.startswith('direction_'): return 'sentido'
    if text.startswith(('invalid_result_geometry','invalid_input_geometry')): return 'invalida'
    if text=='concurrent_hole_insert': return 'furo'
    if text in ('parent_left_selection','merge_left_selection'): return 'selecao'
    if text.startswith('core_error'): return 'nucleo'
    if field==GEOMETRY: return 'geometria'
    if field in (FEATURE,EXISTENCE): return 'outro'
    return 'edicao'


def item_kinds(item):
    """Tipos de conflito de um item, na ordem de `KINDS` (o primeiro é o tipo do item)."""
    kinds=set()
    if item.get('only_absent'): kinds.add('linhagem')
    for conflict in item.get('conflicts') or []:
        kinds.add(reason_kind(conflict.get('field'),conflict.get('reason'),conflict.get('kind')))
    if not kinds&{'linhagem','inclusao','exclusao'}:
        # Pelos estados, quando o motivo não diz (servidor que só manda `$feature`).
        base=item.get('base'); ours=item.get('ours'); theirs=item.get('theirs')
        if base is None and ours is not None and theirs is not None and item.get('conflicts'):
            kinds.add('inclusao')
        elif base is not None and (ours is None)!=(theirs is None):
            kinds.add('exclusao')
    if len(kinds)>1: kinds.discard('outro')
    if not kinds: kinds.add('outro')
    order=list(KINDS)
    return sorted(kinds,key=order.index)


def item_kind(item):
    return item_kinds(item)[0]


def conflict_fields(item):
    """Campos em conflito do item (`$geometry` incluído; `$feature` e `$existence` não)."""
    out=[]
    for conflict in item.get('conflicts') or []:
        field=conflict.get('field')
        if field in (FEATURE,EXISTENCE) or field in out: continue
        out.append(field)
    return out


def is_pending(item):
    return item.get('status')=='conflict'


def is_reviewed(item):
    return bool((item.get('review') or {}).get('reviewed'))


def status_text(item):
    """"pendente", "resolvido", com ", revisado" quando o item foi marcado."""
    text=STATUS_TEXT.get(item.get('status'),str(item.get('status')))
    if is_reviewed(item): text+=', revisado'
    return text


def item_key(item):
    return (str(item.get('dataset')),str(item.get('feature_id')))


def item_matches(item,dataset=None,kind=None,field=None,pending_only=False):
    """O item passa no filtro (classe, tipo de conflito, campo em conflito, só pendentes)."""
    if pending_only and not is_pending(item): return False
    if dataset and item.get('dataset')!=dataset: return False
    if kind and kind not in item_kinds(item): return False
    if field and field not in conflict_fields(item): return False
    return True


# Rótulos e datas ------------------------------------------------------------------

def parse_instant(text):
    """datetime com fuso de um texto ISO 8601 (sem fuso é UTC), ou None."""
    if not text: return None
    if isinstance(text,datetime): moment=text
    else:
        raw=str(text).strip()
        match=re.match(r'^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}(?::\d{2})?)(\.\d+)?\s*(Z|[+-]\d{2}:?\d{2})?$',raw)
        if not match: return None
        day,clock,fraction,zone=match.groups()
        if len(clock)==5: clock+=':00'
        fraction=(fraction or '.0')[1:7].ljust(6,'0')
        zone=zone or 'Z'
        if zone=='Z': zone='+00:00'
        elif ':' not in zone: zone=zone[:3]+':'+zone[3:]
        try: moment=datetime.fromisoformat(day+'T'+clock+'.'+fraction+zone)
        except ValueError: return None
    if moment.tzinfo is None: moment=moment.replace(tzinfo=timezone.utc)
    return moment


def brasilia_text(text):
    """"02 DEZ 14:10" no horário de Brasília, de um instante ISO UTC; '' sem instante."""
    moment=parse_instant(text)
    if moment is None: return ''
    local=moment.astimezone(BRASILIA)
    return '%02d %s %02d:%02d'%(local.day,MONTHS[local.month-1],local.hour,local.minute)


def brasilia_full(text):
    """"02 DEZ 2026 14:10" no horário de Brasília; '' sem instante."""
    moment=parse_instant(text)
    if moment is None: return ''
    local=moment.astimezone(BRASILIA)
    return '%02d %s %d %02d:%02d'%(local.day,MONTHS[local.month-1],local.year,local.hour,local.minute)


def edition_label(meta,fallback='Outra edição'):
    """"Edição de <nome>, <dd MMM HH:mm>" do `*_meta` de um lado (`nome` pelo SAP, `actor` pelo serviço)."""
    if not isinstance(meta,dict): return fallback
    name=str(meta.get('nome') or meta.get('actor') or '').strip()
    when=brasilia_text(meta.get('at'))
    if not name and not when: return fallback
    return 'Edição de '+(name or 'outro operador')+(', '+when if when else '')


def side_labels(item,item_sides):
    """{'mine','theirs','base'}: os rótulos dos lados de um item, nunca ours/theirs."""
    other=item_sides[1]
    return {'mine':'Minha edição','theirs':edition_label(item.get(other+'_meta')),'base':'Original'}


# "Ficar com as duas" (contrato do versionamento no SAP 3.0, seção 14): o serviço
# diz qual lado ganha o identificador novo, em ours/theirs da sessão. Por regra
# é o `theirs`; é o `ours` quando o `theirs` está fora da seleção do repositório
# de destino (decisão do chefe de 2026-12-06). Na tela, o lado é o do operador.

def both_renumbered(item,item_sides):
    """'mine' ou 'theirs' (do operador): o lado que "ficar com as duas" renumera,
    pelo `both_renumbers` do item; sem a chave (serviço anterior à capacidade
    `resolve_both_side`), o `theirs` da sessão, o único que ele renumerava. None
    quando o item diz que nenhum (ficar com as duas não se aplica)."""
    side=item.get('both_renumbers') if 'both_renumbers' in item else 'theirs'
    if side not in ('ours','theirs'): return None
    return 'mine' if side==item_sides[0] else 'theirs'


def both_text(item,item_sides):
    """O texto do painel da inclusão concorrente, com o lado que ganha identificador novo."""
    head='As duas edições incluíram uma feição nova com a mesma identidade. Fique com uma, com a outra, ou com as duas'
    renumbered=both_renumbered(item,item_sides)
    if renumbered=='mine':
        return head+': a sua ganha identificador novo, e a outra fica com esta identidade.'
    if renumbered=='theirs':
        return head+': a outra ganha identificador novo, e a sua fica com esta identidade.'
    return head+' (uma delas ganha identificador novo).'


def renumbered_text(renumbered,item_sides,feature_id=None):
    """O que a resposta do "ficar com as duas" fez (`renumbered: {from, to, side}`), ou ''."""
    if not isinstance(renumbered,dict) or not renumbered.get('to'): return ''
    original=str(renumbered.get('from') or feature_id)
    side=renumbered.get('side')
    if side in ('ours','theirs'):
        mine=side==item_sides[0]
        return (' A {0} entrou com o identificador novo {1}, e a {2} ficou com {3}.'.format(
            'sua edição' if mine else 'outra edição',renumbered['to'],'outra' if mine else 'sua',original))
    return ' A feição '+original+' entrou também com o identificador novo '+str(renumbered['to'])+'.'


# Descarte da edição do outro ------------------------------------------------------------

def _names(*states):
    out=[]
    for state in states:
        for name in ((state or {}).get('properties') or {}):
            if name not in out: out.append(name)
    return out


def discarded_fields(item,item_sides,result,delete=False):
    """O que o resultado descarta da edição do OUTRO lado ([] quando nada).

    Campo ou geometria que o outro mudou em relação ao original e que o
    resultado não guarda; a exclusão de feição que o outro editou ou incluiu
    ('feição'); manter a feição que o outro excluiu ('exclusão')."""
    other=item.get(item_sides[1]); base=item.get('base')
    if delete or result is None:
        if other is None: return []
        if base is not None and all(versioning.same_value(versioning.state_value(other,n),versioning.state_value(base,n))
                                    for n in _names(other,base)+[GEOMETRY]):
            return []
        return ['feição']
    if other is None:
        return ['exclusão'] if base is not None else []
    out=[]
    for name in _names(other,base)+[GEOMETRY]:
        theirs=versioning.state_value(other,name)
        if base is not None and versioning.same_value(theirs,versioning.state_value(base,name)): continue
        if versioning.same_value(versioning.state_value(result,name),theirs): continue
        out.append('geometria' if name==GEOMETRY else name)
    return out


def discard_text(discarded,other_label='a outra edição'):
    return (DISCARD_REASON_REQUIRED+' ('+other_label+') em '+', '.join(discarded)+
            '. A decisão fica no histórico com ela.')


# Linhas: sentido e vértices ------------------------------------------------------------

def direction_protected_class(name):
    """Classe que guarda o sentido da linha (como `direction_protected_class` do serviço, merge.rs)."""
    stem=str(name or '').rsplit('.',1)[-1].lower()
    return any(stem==s or stem==s+'_l' or stem.endswith('_'+s+'_l') for s in ('trecho_drenagem','curva_nivel'))


def line_parts(geojson):
    if not isinstance(geojson,dict): return []
    kind=geojson.get('type'); coordinates=geojson.get('coordinates') or []
    if kind=='LineString': return [coordinates]
    if kind=='MultiLineString': return list(coordinates)
    return []


def reverse_lines(geojson):
    """A mesma linha percorrida ao contrário (as partes também em ordem inversa)."""
    kind=(geojson or {}).get('type')
    if kind=='LineString':
        return {'type':kind,'coordinates':[list(p) for p in reversed(geojson['coordinates'])]}
    if kind=='MultiLineString':
        return {'type':kind,'coordinates':[[list(p) for p in reversed(part)] for part in reversed(geojson['coordinates'])]}
    raise ValueError('Só geometria de linha se inverte.')


def _distance(a,b):
    return math.hypot(float(a[0])-float(b[0]),float(a[1])-float(b[1]))


def _signed_area(ring):
    return sum(float(a[0])*float(b[1])-float(b[0])*float(a[1]) for a,b in zip(ring,ring[1:]))/2.0


def reversed_against(base,result):
    """True quando a linha do resultado corre ao contrário do original.

    Cada parte do resultado vota pela parte do original de pontas mais
    próximas: invertida quando as pontas casam trocadas (na linha fechada,
    quando o giro muda de sinal). É a primeira barreira; o serviço confere de
    novo pelas correspondências de vértices (direction.rs)."""
    before=[p for p in line_parts(base) if len(p)>=2]; after=[p for p in line_parts(result) if len(p)>=2]
    if not before or not after: return False
    votes=0
    for part in after:
        start,end=part[0],part[-1]; best=None
        for other in before:
            if _distance(start,end)==0 and _distance(other[0],other[-1])==0:
                distance=min(_distance(start,p) for p in other)
                flipped=(_signed_area(part)>0)!=(_signed_area(other)>0)
            else:
                same=_distance(start,other[0])+_distance(end,other[-1]); swapped=_distance(start,other[-1])+_distance(end,other[0])
                distance=min(same,swapped); flipped=swapped<same
            if best is None or distance<best[0]: best=(distance,flipped)
        votes+=1 if best[1] else -1
    return votes>0


def vertices(geojson):
    """Vértices (x, y) de uma geometria GeoJSON, na ordem."""
    out=[]
    def walk(coordinates):
        if coordinates and not isinstance(coordinates[0],list):
            out.append((float(coordinates[0]),float(coordinates[1])))
        else:
            for part in coordinates or []: walk(part)
    if isinstance(geojson,dict): walk(geojson.get('coordinates'))
    return out


def vertex_diff(before,after,digits=9):
    """(acrescentados, removidos, mantidos): vértices de `after` que `before` não tinha,
    os de `before` que sumiram, e os que ficaram (comparados com `digits` casas)."""
    def key(point): return (round(point[0],digits),round(point[1],digits))
    old=list(dict.fromkeys(before)); new=list(dict.fromkeys(after))
    old_keys={key(p) for p in old}; new_keys={key(p) for p in new}
    added=[p for p in new if key(p) not in old_keys]
    removed=[p for p in old if key(p) not in new_keys]
    kept=[p for p in new if key(p) in old_keys]
    return added,removed,kept


# Validação do resultado ----------------------------------------------------------------

def geometry_of(geojson):
    """QgsGeometry de um GeoJSON da API, ou None."""
    if not geojson: return None
    point=geojson.get('coordinates')
    while isinstance(point,list) and point and isinstance(point[0],list): point=point[0]
    z=isinstance(point,list) and len(point)>2
    geometry=QgsGeometry()
    geometry.fromWkb(values.geojson_to_wkb(geojson,bool(z)))
    return None if geometry.isNull() else geometry


def api_geometry(geometry,spec):
    """GeoJSON da API de uma QgsGeometry, no tipo e na dimensão da classe (`spec`)."""
    if geometry is None or geometry.isNull() or geometry.isEmpty():
        raise ValueError('A geometria editada está vazia.')
    candidate=QgsGeometry(geometry)
    expected=str((spec or {}).get('geometry_type') or '')
    if expected.startswith('Multi') and not candidate.isMultipart():
        candidate.convertToMultiType()
    elif expected and not expected.startswith('Multi') and candidate.isMultipart():
        if not candidate.convertToSingleType():
            raise ValueError('A classe aceita uma parte só ('+expected+'): junte as partes ou apague as sobras.')
    try:
        from qgis.core import QgsWkbTypes
        wanted_z=bool((spec or {}).get('z'))
        if QgsWkbTypes.hasM(candidate.wkbType()): candidate.get().dropMValue()
        if QgsWkbTypes.hasZ(candidate.wkbType()) and not wanted_z: candidate.get().dropZValue()
        elif wanted_z and not QgsWkbTypes.hasZ(candidate.wkbType()): candidate.get().addZValue(0)
    except AttributeError:
        pass
    geojson,_=values.wkb_to_geojson(bytes(candidate.asWkb()))
    return geojson


def validate_result(dataset,spec,result,base=None):
    """Problemas do resultado antes de gravar ([] quando nada): geometria válida
    (GEOS), tipo da classe, anéis e furos, sentido de drenagem e curva de nível."""
    if result is None: return []
    geojson=result.get('geometry'); expected=str((spec or {}).get('geometry_type') or '')
    if not geojson:
        return []
    problems=[]
    kind=geojson.get('type')
    if expected and kind!=expected:
        problems.append('O tipo da geometria do resultado ('+str(kind)+') não é o da classe ('+expected+').')
    polygons=[]
    if kind=='Polygon': polygons=[geojson.get('coordinates') or []]
    elif kind=='MultiPolygon': polygons=list(geojson.get('coordinates') or [])
    for index,polygon in enumerate(polygons,1):
        if not polygon: problems.append('O polígono '+str(index)+' não tem anel.'); continue
        for ring_index,ring in enumerate(polygon):
            which='o contorno' if ring_index==0 else 'o furo '+str(ring_index)
            where=(' do polígono '+str(index) if len(polygons)>1 else '')
            if len(ring)<4: problems.append(which.capitalize()+where+' tem menos de 4 vértices.')
            elif _distance(ring[0],ring[-1])!=0: problems.append(which.capitalize()+where+' não está fechado.')
    for index,part in enumerate(line_parts(geojson),1):
        if len({(round(float(p[0]),12),round(float(p[1]),12)) for p in part})<2:
            problems.append('A linha'+(' '+str(index) if len(line_parts(geojson))>1 else '')+' tem menos de 2 vértices distintos.')
    try:
        geometry=geometry_of(geojson)
    except (ValueError,KeyError,TypeError) as error:
        geometry=None; problems.append('Geometria ilegível: '+str(error))
    if geometry is not None and not problems and not geometry.isGeosValid():
        reasons=[e.what() for e in geometry.validateGeometry(Qgis.GeometryValidationEngine.Geos)[:3]]
        problems.append('Geometria inválida'+(': '+'; '.join(reasons) if reasons else '')+'.')
    if direction_protected_class(dataset) and base is not None and base.get('geometry'):
        if reversed_against(base.get('geometry'),geojson): problems.append(DIRECTION_PROBLEM)
    return problems
