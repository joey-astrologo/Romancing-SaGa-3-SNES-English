"""Turn back toward the other passenger when trying to leave the ship alone."""
from contextlib import closing
from functools import lru_cache
import json
import sqlite3
from . import larkspur_shipwreck as shore
from .remaster import check

r,p,f,h=shore.r,shore.p,shore.f,shore.h
ROOT=r.WORK/'larkspur-warning'
FIRST,STOP=0x733778,0x7339a8
BOUNDS={0x4bc:(0x43fc,0x4412),0x4bd:(0x4412,0x4420)}
STEAM={0x4bc:48441,0x4bd:48452}
LINES=tuple(STEAM.values())
TEXT={48441:"Lady Monika!|Fear not—I'll be right there!",48452:"Where's Julian?"}
TAIL=h('2c2a480003804e001720')


@lru_cache(maxsize=1)
def parent():
    return shore.build(shore.parent())


def source(base):
    check(base[0x3b4386:0x3b439c]==h('3380af4e0310002e3336ac4e0204bc3330ac4e0204bd'),
          'Changed solo callers')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        for n,k in STEAM.items():
            check(base[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied warning selector')
            a,z=BOUNDS[n]
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(k,)).fetchone())
            actor,name=(6,'Monika')if n==0x4bc else(0,'Julian')
            at,raw,eng=db.execute("select offset,raw,unity_en from slots where category='characters' and slot=?",
                                  (actor,)).fetchone()
            check(eng==name and base[at:at+len(raw)]==raw,'Different passenger')
            tag=f'*NPCname ${actor:02X}'
            check(ja[0]==tag and ''.join(en).replace(tag,name)==TEXT[k].replace('|',' ')+'*pause',
                  'Different Steam warning')
            encoded=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(ja))
            check(encoded.endswith(b'\x2c')and base[0x3b0000+a:0x3b0000+z]==encoded[:-1]+TAIL,
                  'Different solo command')


def event(base):
    check(r.sha(base)==shore.SHA,'Wrong landing')
    source(base)
    check((FIRST,STOP)in p.free(p.b.read())and base[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],
          'Occupied stair allocation')
    events,edits,marks,paths,waits={}, {}, [], {}, {}
    data=bytearray()
    for n,k in STEAM.items():
        start=FIRST+len(data)
        at=len(marks)
        for i,row in enumerate(TEXT[k].split('|')):
            if i:
                data.append(0x24)
            for block in shore.storm.ship.old.glyphs(row,14):
                marks.append(FIRST+len(data))
                data.extend(block)
        paths[k,0]=marks[at:]
        waits[k,0]=FIRST+len(data)
        data.extend(TAIL)
        end=FIRST+len(data)
        events[n]=(start,end)
        edits[f.slot(n)]=f.event_direct.SLOT.pack(start&65535,0x73,end&65535)
        data.append(0)
    check(FIRST+len(data)<=STOP,'Stair warning overflow')
    edits[FIRST]=bytes(data)
    for addr,mask in p.map_edits(base,FIRST,FIRST+len(data)-1,marks):
        check(addr not in edits,'Overlapping warning marks')
        edits[addr]=mask
    return dict(edits=sorted(edits.items()),marks=marks,paths=paths,events=events,waits=waits,lines=LINES)


def build(base):
    return p.c.q.yew.join(base,base,event(base)['edits'])


SHA='354cbe0486830f7e4aa5e0f6ca8107dc7f062679a2459af6bd92ee037e19932e'
FINAL=ROOT/SHA[:8]
