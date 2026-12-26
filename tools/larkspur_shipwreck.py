"""Arrival after the ship encounter. Keep the pilot text and its padding."""
from contextlib import closing
from functools import lru_cache
import json
import sqlite3
from . import larkspur_storm as storm
from .remaster import check

r,p,f,h=storm.r,storm.p,storm.f,storm.h
ROOT=r.WORK/'larkspur-shipwreck'
REGIONS={0x4c0:(0x733c00,0x734050),0x4c1:(0x733450,0x733760)}
BOUNDS={0x4c0:(0x449d,0x45ca),0x4c1:(0x45ca,0x45fa)}
STARTS={48529:0x44af,48539:0x44c9,48542:0x44d0,48548:0x44ef,48556:0x450d,
        48575:0x4538,48586:0x454d,48595:0x4567,48606:0x45a1,48644:0x45e7,48646:0x45f0}
TEXT={
    48529:"Are you finally awake,|m'dear?/",
    48539:"Where...am I...?/",
    48542:"Faros, young lady.|I was quite surprised when|you washed up ashore yesterday./",
    48548:"You have my deepest gratitude|for looking after me./",
    48556:"Good deeds are someday repaid in kind.|But you've suffered quite the|knock on the head.|Take all the time you need./",
    48575:"Julian.../",
    48586:"Why did you save|that girl?/",
    48595:"You really have peas for brains, don't|you? That girl clearly comes from money.|If she feels indebted to us, we'll be|rewarded!/",
    48606:"Oh! I get it now!/",
    48644:"Lady Monika...",
    48646:"I don't see her anywhere.../"}
OLD={48529:(0x4271c5,0x4271f7,0),48575:(0x427273,0x42728a,3),
     48595:(0x4272b3,0x427386,1),48606:(0x42738c,0x4273a8,0)}
LINES=tuple(k for k in TEXT if k not in OLD)


@lru_cache(maxsize=1)
def parent():
    return storm.build(storm.parent())


def source(base):
    raw=r.rom_bytes()
    for n,(a,z)in BOUNDS.items():
        check(base[0x3b0000+a:0x3b0000+z]==raw[0x3b0000+a:0x3b0000+z],'Changed Japanese script')
        expected=(0x71b3,0x42,0x73cc)if n==0x4c0 else(0,0,0)
        check(f.event_direct.SLOT.unpack_from(base,f.slot(n))==expected,'Changed arrival selector')
    check(r.sha(base[0x4271b3:0x4273cc])=='d291a6baf8eb5a88ebac1228649e428a55a559e259a4d849dd97994b29d6807c',
          'Changed previous translation')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        for k,text in TEXT.items():
            ja,en=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=?',(k,)).fetchone())
            eng=''.join(en)
            check(eng.endswith('*pause')==text.endswith('/') and
                  ' '.join(eng.replace('*pause',' ').replace('*newline',' ').split())==text.rstrip('/').replace('|',' '),
                  'Wrong Steam record '+str(k))
            jp=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols([v for v in ja if not v.startswith(';')]))
            if k in (48548,48556):
                jp=jp[1:]
            if k==48548:
                jp=jp.replace(h('c52455'),h('c555'))
            if k==48586:
                jp=jp.replace(h('24'),b'')
            at=STARTS[k]
            check(raw[0x3b0000+at:0x3b0000+at+len(jp)]==jp,'Wrong Japanese '+str(k))
            result[k]=(at,at+len(jp))
    return result


def event(base):
    check(r.sha(base)==storm.SHA,'Wrong storm')
    spans=source(base)
    events,edits,marks,paths,waits={}, {}, [], {}, {}
    for n,(first,limit)in REGIONS.items():
        check((first,limit)in p.free(p.b.read())and base[first:limit]==r.rom_bytes()[first-0x400000:limit-0x400000],
              'Occupied arrival allocation')
        at=len(marks)
        data=bytearray()
        def pc():
            return first+len(data)
        low,end=BOUNDS[n]
        for k,(a,z)in spans.items():
            if not low<=a<end:
                continue
            gap=base[0x3b0000+low:0x3b0000+a]
            if k==48542:
                check(gap==h('29'),'Changed reply')
                gap=h('4f1d29')
            if k==48575:
                check(gap.endswith(h('4f2428')),'Changed farewell window')
                gap=gap[:-3]+h('4d4f2428')
            if k==48646:
                check(gap==h('2b40'),'Changed pause')
                gap+=h('24')
            data.extend(gap)
            begin=len(marks)
            width=14 if k in(48542,48548,48556,48595,48644,48646)else 9
            rows=TEXT[k].rstrip('/').split('|')
            for i,row in enumerate(rows):
                if i and f.batch.width(rows[i-1])<=16*(width-1):
                    data.append(0x24)
                for block in storm.ship.old.glyphs(row,width):
                    marks.append(pc())
                    data.extend(block)
            paths[k,0]=marks[begin:]
            if k in OLD:
                x,y,pad=OLD[k]
                data.extend(h('4e0150')*pad)
                check(data[marks[begin]-first:]==base[x:y],'Changed pilot '+str(k))
            if TEXT[k].endswith('/'):
                waits[k,0]=pc()
                data.append(0x2c)
            low=z
        data.extend(base[0x3b0000+low:0x3b0000+end])
        events[n]=(first,pc())
        edits[f.slot(n)]=f.event_direct.SLOT.pack(first&65535,0x73,pc()&65535)
        data.append(0)
        check(pc()<=limit,'Arrival overflow '+hex(pc()))
        edits[first]=bytes(data)
        for addr,mask in p.map_edits(base,first,pc()-1,marks[at:]):
            check(addr not in edits,'Overlapping marker bytes')
            edits[addr]=mask
    return dict(edits=sorted(edits.items()),marks=marks,paths=paths,events=events,waits=waits,lines=LINES)


def build(base):
    return p.c.q.yew.join(base,base,event(base)['edits'])


SHA='217742a436c404bdf026899e59e0aadbebede65e634e5664315f6376a95ed0de'
FINAL=ROOT/SHA[:8]
