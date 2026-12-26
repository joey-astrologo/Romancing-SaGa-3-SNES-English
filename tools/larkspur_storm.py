"""Reunion after the cargo scene, before the evacuation."""
from contextlib import closing
from functools import lru_cache
import json
import sqlite3
from . import larkspur_guardian as guardian,larkspur_ship as ship
from .remaster import check

r,p,f,h=ship.r,ship.p,ship.f,ship.h
ROOT=r.WORK/'larkspur-storm'
REGIONS={0x4bf:(0x732d70,0x732f78),0x4be:(0x733048,0x733390)}
BOUNDS={0x4be:(0x4420,0x4458),0x4bf:(0x4458,0x449d)}
STARTS={48463:0x4420,48473:0x4438,48491:0x4459,48496:0x4468,48503:0x447b}
TEXT={
    48463:"Lady #! Monsters have|found their way on board.",
    48473:"You're not|safe here. None of us are. Our only|recourse is to leave...immediately./",
    48491:"@!|What's the matter?",
    48496:"Monsters have found their way on board.",
    48503:"We're not safe here.|Our only recourse is to|leave...immediately./"}
LINES=tuple(TEXT)


@lru_cache(maxsize=1)
def parent():
    return guardian.build(guardian.parent.read())


def source(base):
    raw=r.rom_bytes()
    for n,(a,z)in BOUNDS.items():
        check(base[0x3b0000+a:0x3b0000+z]==raw[0x3b0000+a:0x3b0000+z],'Changed Japanese script')
        check(base[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied ship selector')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        for k,text in TEXT.items():
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(k,)).fetchone())
            eng=''.join(en).replace('*NPCname $06','#').replace('*NPCname $00','@')
            check(eng.replace('*pause','/').replace('*newline',' ').strip()==text.replace('|',' '),
                  'Wrong Steam record '+str(k))
            jp=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols([v for v in ja if not v.startswith(';')]))
            if k==48473:
                jp=jp.replace(h('e824ee57'),h('e8ee57'))
            at=STARTS[k]
            check(raw[0x3b0000+at:0x3b0000+at+len(jp)]==jp,'Wrong Japanese '+str(k))
            result[k]=(at,at+len(jp))
    return result


def event(base):
    check(r.sha(base)==guardian.SHA,'Wrong guardian voyage')
    spans=source(base)
    events,edits,marks,paths,waits={}, {}, [], {}, {}
    for n,(first,limit)in REGIONS.items():
        check((first,limit)in p.free(p.b.read())and base[first:limit]==r.rom_bytes()[first-0x400000:limit-0x400000],
              'Occupied ship allocation')
        at=len(marks)
        data=bytearray()
        def pc():
            return first+len(data)
        low,end=BOUNDS[n]
        for k,(a,z)in spans.items():
            if not low<=a<end:
                continue
            gap=base[0x3b0000+low:0x3b0000+a]
            if k==48496:
                check(gap==h('28'),'Changed bottom window')
                gap=h('4f1d28')
            data.extend(gap)
            begin=len(marks)
            for i,row in enumerate(TEXT[k].rstrip('/').split('|')):
                if i:
                    data.append(0x24)
                for block in ship.old.glyphs(row,9 if k==48491 else 14,'@'if '@'in row else'#'if '#'in row else''):
                    marks.append(pc())
                    data.extend(block)
            paths[k,0]=marks[begin:]
            if TEXT[k].endswith('/'):
                waits[k,0]=pc()
                data.append(0x2c)
            low=z
        data.extend(base[0x3b0000+low:0x3b0000+end])
        events[n]=(first,pc())
        edits[f.slot(n)]=f.event_direct.SLOT.pack(first&65535,0x73,pc()&65535)
        data.append(0)
        check(pc()<=limit,'Ship overflow '+hex(pc()))
        edits[first]=bytes(data)
        for addr,mask in p.map_edits(base,first,pc()-1,marks[at:]):
            check(addr not in edits,'Overlapping marker bytes')
            edits[addr]=mask
    return dict(edits=sorted(edits.items()),marks=marks,paths=paths,events=events,waits=waits,lines=LINES)


def build(base):
    return p.c.q.yew.join(base,base,event(base)['edits'])


SHA='4b1b8bd539fb571d89f79568e4931aab69e454670288b8a3ac4632148e4403ea'
FINAL=ROOT/SHA[:8]
