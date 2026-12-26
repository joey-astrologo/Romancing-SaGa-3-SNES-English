"""Yarmouth after the eviction, the traders and the Lance map grant."""
from contextlib import closing
import json
import sqlite3
from . import carnation as parent, lupine as y
from .remaster import check

r,h,f,p=y.r,y.h,y.f,y.p
ROOT=r.WORK/'hyacinth'
FIRST,STOP=0x751228,0x7516a8
LINES={0x624:78990,0x625:79001,0x626:79006,0x627:79013}
ACTORS={0x624:0x384f7d,0x625:0x385061,0x626:0x384f84}
HEAD={0x624:'34d9040627',0x625:'34d9020acc4d',0x626:'4d',0x627:''}
PAGES={78990:(('Some troublemaker calling himself','Robin keeps interfering','in our business.'),),
       79001:(('Robin...',),),
       79006:(('Most of our trading','takes place with Lance,'),('located to the','northeast.')),
       79013:(("D-don't look at me! It was my son!",),)}


def source(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        msgs={i:(json.loads(j),json.loads(e))for i,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 78990 and 79013')}
    check(set(msgs)==set(LINES.values()),'Unexpected messages')
    for n,addr in ACTORS.items():
        check(cart[addr:addr+2]==n.to_bytes(2,'little'),'Wrong speaker')
    for n,_,lo,end in f.sfc.event_ranges(r.rom_bytes()):
        if n not in LINES:
            continue
        line=LINES[n]
        jp,en=msgs[line]
        if n==0x626:
            check(jp.pop()=='*pause'and jp.pop(1)=='*newline','Different implicit stop')
        data=h(HEAD[n])+b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(jp))
        if n==0x624:
            # The Japanese engine automatically wraps before the closing sentence.
            check(data[-10]==0x24,'Different wrap')
            data=data[:-10]+data[-9:]
        if n==0x626:
            data+=h('350c81')
        check(data==cart[lo:end],'Unexpected native text '+str(line))
        parts=[' '.join(s.split())for s in ''.join(en).replace('*newline',' ').split('*pause')if s.strip()]
        check(parts==[' '.join(rows)for rows in PAGES[line]],'Different Steam wording')


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Carnation')
    source(cart)
    check((FIRST,STOP)in p.free(y.b.n.read())and cart[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],
          'Occupied field region')
    data=bytearray()
    edits,marks,events,waits=[],[],{},{}
    def pc():
        return FIRST+len(data)
    for n,line in LINES.items():
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Existing selector')
        start=pc()
        data.extend(h(HEAD[n]))
        waits[n]=[]
        limit=8 if n in (0x625,0x626)else 13
        for i,page in enumerate(PAGES[line]):
            if i:
                data.extend(h('2c4f40'))
            for j,row in enumerate(page):
                if j:
                    data.append(0x24)
                count=(f.batch.width(row)+15)//16
                check(0<count<=limit,'Overflow '+row)
                for block in y.b.n.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit):
                    marks.append(pc())
                    data.extend(block)
            if n==0x626 and not i:
                data.extend(h('4e0150')*3+h('350c81'))
            waits[n].append(pc())
        events[n]=(start,pc())
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Overflow')
    offset=p.LOW+(FIRST-0x750000)//8
    bits=bytearray((len(data)+7)//8)
    for m in marks:
        bits[(m-FIRST)//8]|=1<<(m%8)
    check(cart[offset:offset+len(bits)]==bytes(len(bits)),'Used lower bitmap')
    edits.extend([(offset,bytes(bits)),(FIRST,bytes(data))])
    return dict(edits=edits,events=events,marks=marks,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
