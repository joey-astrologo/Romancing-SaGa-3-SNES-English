"""Pidona street directions, political news and the shared late Order sighting."""
from contextlib import closing
import json
import sqlite3
from . import foxglove_firm as firm,alyssum
from .remaster import check

r,f,h,p=firm.r,firm.f,firm.h,firm.p
ROOT=firm.ROOT.parent/'streets'
FIRST,STOP=0x75e088,0x75e7e0
ROUTES=(0x535,0x536,0x537)
LINES={0x535:65722,0x536:65731,0x537:65740,0x539:65756,0x53f:65822}
LAYOUT={
    65722:(("The port's to the east,",'with the old town','lying to the west,'),
            ('and the new town','up the road ahead.')),
    65731:(("Why can't Ludwig just be king already?",),),
    65740:(('To the west of town is','the Archfiend Palace.'),),
    65756:(('The Divine Order','in Pidona has started'),('some kind of','recruitment drive.')),
    65822:(('Mendicants of the','Divine Order headed','toward the port.'),)}
ACTORS={0x535:0x380c1a,0x536:0x380c2a,0x537:0x380c23,0x539:0x380c90}


def source(cart):
    stock=r.rom_bytes()
    spans={n:(a,b)for n,_,a,b in f.sfc.event_ranges(stock)if n in LINES}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        msgs={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 65722 and 65822')}
    rev.update({'へ':h('9e'),'港':h('22d8'),'徒':h('2190')})
    for n,pc in ACTORS.items():
        check(cart[pc:pc+2]==n.to_bytes(2,'little'),'Changed resident')
    result={}
    for n,line in LINES.items():
        ja,en=[list(filter(None,cells))for cells in msgs[line]]
        if n in (0x535,0x539):
            check(ja.pop(1)=='*newline','Expected implicit wrap')
        prefix=(h('33ce33053f')if n in ROUTES else b'')+(b''if n==0x536 else h('4d'))
        if n==0x53f:
            check(ja.pop()=='*pause'and en.pop()=='*pause','Unexpected final stop')
        raw=b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols(ja))
        a,b=spans[n]
        check(cart[a:b]==stock[a:b]==prefix+raw,'Changed street line '+str(line))
        parts=[s.strip()for s in ''.join(en).split('*pause')]
        check(parts==[' '.join(rows)for rows in LAYOUT[line]],'Wrong Steam wording')
        result[n]=prefix
    return result


def event(cart):
    check(r.sha(cart)==alyssum.SHA,'Expected Alyssum')
    stock=r.rom_bytes()
    check((FIRST,STOP)in p.free(p.n.read())and cart[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],
          'Occupied street pool')
    data=bytearray()
    marks,edits,events,paths,waits=[],[],{},{},{}
    for n,prefix in source(cart).items():
        start=FIRST+len(data)
        data.extend(prefix)
        limit=14 if n==0x536 else 8
        paths[n]=[]
        waits[n]=[]
        for j,rows in enumerate(LAYOUT[LINES[n]]):
            if j:
                data.extend(h('2c4f40'))
            for i,row in enumerate(rows):
                if i:
                    data.append(0x24)
                count=(f.batch.width(row)+15)//16
                check(0<count<=limit,'Wide line')
                for block in alyssum.f.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit):
                    marks.append(FIRST+len(data))
                    paths[n].append(marks[-1])
                    data.extend(block)
            waits[n].append(FIRST+len(data))
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied resident')
        end=FIRST+len(data)
        events[n]=(start,end)
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,end&65535)))
        data.append(0)
    check(FIRST+len(data)<=STOP,'Overflow')
    at=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied resident map')
    edits.extend([(FIRST,bytes(data)),(at,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,paths=paths,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
