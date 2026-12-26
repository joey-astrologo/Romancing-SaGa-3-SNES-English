"""Pidona’s specialty foods, the tavern menu and the clerk's Maximus tip."""
import json
import sqlite3
from contextlib import closing
from . import foxglove_streets as town
from .remaster import check

r,f,h,p,alyssum=town.r,town.f,town.h,town.p,town.alyssum
ROOT=town.ROOT.parent/'pub'
FIRST,STOP=0x75e2a0,0x75e7e0
LINES={0x500:(63753,),0x501:(63770,63773,63775,63777,63788)}
LAYOUT={
 63753:(("If you're looking for","Maximus, he went","to Ryblov."),),
 63770:(('Welcome to the','My Pidona.'),),
 63773:(("What's new?",),),63775:(('Part with ally.',),),63777:(('Banter.',),),
 63788:(('Care for a Pidona',"specialty? We've",'got Archfiend Buns,'),
        ('Archfiend Cookies,','and Abyss Drops.'),("I've even a few ballads",'about the Sinistrals!'))}
BOUNDS={63753:(0x555b,0x556c),63770:(0x557a,0x5583),63773:(0x5586,0x558f),
        63775:(0x5590,0x559a),63777:(0x559b,0x55a3),63788:(0x55b5,0x55f7)}
SCRIPTS={0x500:(0x555a,0x556f),0x501:(0x556f,0x55f7)}


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        msgs=db.execute('select line,ja_cells,en_cells from messages where line between 63753 and 63788 order by line').fetchall()
        pos,raw,name=db.execute("select offset,raw,unity_en from slots where category='places' and slot=3").fetchone()
    check(name=='Ryblov' and raw==cart[pos:pos+10]==h('a9dcac9d505050505050'),'Wrong place')
    rev.update({'*place $03':h('3b03'),'へ':h('9e'),'べ':h('dd'),'四':h('228e')})
    check([n for n,j,e in msgs]==list(LAYOUT),'Unexpected lines')
    for n,j,e in msgs:
        a,b=BOUNDS[n]
        cells=json.loads(j)
        if n==63753:
            check(cells.pop()=='*pause'and cells.pop(3)==';リブロフ','Changed location token')
        if n==63788:
            cells=list(filter(None,cells))
            check(cells.pop(-2)=='*newline','Changed automatic break')
        native=b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols(cells))
        check(cart[0x3b0000+a:0x3b0000+b]==native,'Unmatched Japanese '+str(n))
        words=''.join(json.loads(e)).replace('*place $03',name).replace('*newline',' ')
        check([s.strip()for s in words.split('*pause')if s.strip()]==[' '.join(rows)for rows in LAYOUT[n]],
              'Unmatched English '+str(n))
    return name


def event(cart):
    check(r.sha(cart)==alyssum.SHA,'Expected Alyssum')
    stock=r.rom_bytes()
    source(cart)
    check(cart[0x380e35:0x380e37]==h('0105')and cart[0x531e28:0x531e2d]==h('33ce330500')and
          cart[0x3b555a:0x3b567f]==stock[0x3b555a:0x3b567f],'Changed Pidona handoff')
    check(any(a<=FIRST<STOP<=b for a,b in p.free(p.n.read()))and
          cart[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'Occupied pub region')
    marks,events,paths,edits,waits=[],{},{},[],{}
    data=bytearray()
    def pc():
        return FIRST+len(data)
    for n,lines in LINES.items():
        start=pc()
        lo,hi=SCRIPTS[n]
        for line in lines:
            a,b=BOUNDS[line]
            data.extend(cart[0x3b0000+lo:0x3b0000+a])
            lo=b
            waits[line]=[]
            paths[line]=[]
            for i,page in enumerate(LAYOUT[line]):
                if i:
                    data.extend(h('2c4f40'))
                for j,row in enumerate(page):
                    if j:
                        data.append(0x24)
                    count=(f.batch.width(row)+15)//16
                    for block in alyssum.f.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=8):
                        paths[line].append(pc())
                        marks.append(pc())
                        data.extend(block)
                if line in (63773,63775):
                    data.append(0x24)
                # Match the original grant and first menu clock.
                pad=(2,4,4)[i] if line==63788 else {63753:2,63777:4}.get(line,0)
                data.extend(h('4e0150')*pad)
                waits[line].append(pc())
        data.extend(cart[0x3b0000+lo:0x3b0000+hi])
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied event')
        events[n]=(start,pc())
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Pub overflow')
    at=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied pub selector map')
    edits.extend([(FIRST,bytes(data)),(at,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,paths=paths,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
