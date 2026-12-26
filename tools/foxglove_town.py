"""Seven Pidona residents on the alternate visitor trial."""
from . import foxglove_follow_run as prior
from .remaster import check
from contextlib import closing
import sqlite3
import json
import re

v=prior.v
r,g,h,f=v.r,v.g,v.h,v.f
ROOT=g.ROOT/'residents'
GROUPS=((0x4fe450,0x4fe9d0,(0x53a,0x53c,0x53e)),(0x4fec30,0x4ff090,(0x53b,0x53d,0x541)),
        (0x4f9a50,0x4f9c60,(0x540,)))
LINES={0x53a:65763,0x53b:65779,0x53c:65795,0x53d:65804,0x53e:65813,0x540:65831,0x541:65840}
ACTORS={0x53a:0x381000,0x53b:0x381154,0x53c:0x380ff7,0x53d:0x38115d,
        0x53e:0x38114b,0x540:0x380e51,0x541:0x381097}
PAGES={
    65763:(('An astronomer had predicted the','Death Eclipse right before it happened.'),
           ('Sadly, he was burned at the stake','for sowing discord among the','public and his family fled to Lance.')),
    65779:(("If you're looking for a great",'vacation spot, visit Great Arch.'),
           ('They say the infamous','Black Sparrow also hid his','treasure somewhere nearby.')),
    65795:(('After the Divine Order massacred','the Naj Kingdom, many of its','people sought refuge in Ryblov.'),),
    65804:(('The new marquis of','Loanne has a reputation'),('for being both clever','and resourceful.')),
    65813:(('They say a descendant of the','Matriarch has inherited her Royal Ring.'),),
    65831:(('Not all ports go to all cities.',"If there's somewhere you can't find,",
            'maybe a ship is heading there','from a nearby town instead.'),),
    65840:(('Maximus, a leader of the','Divine Order, has been asking','an awful lot of questions about',
            'the relics of the Matriarch.'),)}


def source(base):
    events=list(f.sfc.event_ranges(r.rom_bytes()))
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev.update({'へ':h('9e'),'一':h('e5'),'直':h('21d2'),'越':h('2296')})
        for n,line in LINES.items():
            pos=ACTORS[n]
            check(base[pos:pos+2]==n.to_bytes(2,'little'),'Different Pidona NPC')
            label,j,e=db.execute('select label,ja_cells,en_cells from messages where line=?',(line,)).fetchone()
            check(label==f'pimest{n-0x535:x}','Changed location')
            jp=list(f.sfc.symbols(json.loads(j)))
            if n in (0x53b,0x540):
                check(jp.pop(36 if n==0x53b else 15)=='*newline','Wrong native wrap')
            raw=b''.join(f.sfc.control(c)or rev[c]for c in jp)
            _,_,lo,hi=events[n]
            check((b'\x4d'if n in (0x53b,0x53d)else b'')+raw==base[lo:hi],'Different Japanese '+str(line))
            chunks=[' '.join(part.split())for part in ''.join(json.loads(e)).replace('*newline',' ').split('*pause')if part.strip()]
            check(chunks==[' '.join(page)for page in PAGES[line]],'Wrong English '+str(line))


def event(base):
    check(r.sha(base)==prior.SHA,'Expected visitor trial')
    source(base)
    result=dict(events={},edits=[],marks=[],waits={},paths={})
    for first,stop,group in GROUPS:
        begin=first
        for n in group:
            data=bytearray(b'\x4d'if n==0x53d else b'')
            marks,waits=[],[]
            for i,page in enumerate(PAGES[LINES[n]]):
                if i:
                    data.extend(h('2c4f40'))
                for j,row in enumerate(page):
                    if j:
                        data.append(0x24)
                    raw=h(f.batch.pack(row,8 if n==0x53d else 14)['encoded'])
                    marks.extend(begin+len(data)+m.start()for m in re.finditer(rb'[\x50-\x5f]',raw))
                    data.extend(raw)
                waits.append(begin+len(data))
            check(begin+len(data)<stop,'Town overflow')
            part=g.a.finish(base,n,begin,data,marks)
            result['events'].update(part['events'])
            result['edits'].extend(part['edits'])
            result['marks'].extend(marks)
            result['waits'][n]=waits
            result['paths'][n]=marks
            begin=(begin+len(data)+8)&~7
    g.p.validate_layer(base,result)
    return result


def build(base):
    return g.p.q.yew.join(base,base,event(base)['edits'])
