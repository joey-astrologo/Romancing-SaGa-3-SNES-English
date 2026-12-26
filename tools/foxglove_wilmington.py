"""Wilmington street and inn, Fullbright's offers and recruiting options."""
from contextlib import closing
import json
import sqlite3
from . import cosmos as p,larkspur_pool as bank, gentian as parent,cartridge
from .remaster import check

r,f,h=parent.r,parent.town.f,p.h
ROOT=r.WORK/'foxglove/wilmington'
ACTORS={0x725:0x384c23,0x72c:0x384bcc,0x72d:0x384c93,0x72e:0x384bbc,0x72f:0x384bc5}
REGIONS=((0x73cc48,0x73cf78,(0x72c,0x72d,0x72e,0x72f)),
         (0x73d360,0x73d998,(0x725,)),(0x73d9b0,0x73df48,(0x727,)),
         (0x73df68,0x73e318,(0x726,0x728)))
LINES={0x725:((78567,0,26),(78578,30,36),(78590,62,69),(78592,71,76),(78605,93,257),
              (78630,261,265),(78632,267,275),(78640,283,331)),
       0x726:((78653,0,20),),0x727:((78661,2,287),(78705,291,296),(78707,298,302),(78715,311,317)),
       0x728:((78718,1,6),),0x72c:((78763,0,39),),0x72d:((78772,0,32),),
       0x72e:((78779,0,33),),0x72f:((78786,0,29),)}
OPTIONS=(78578,78590,78592,78630,78632,78705,78707,78718)
PAUSES=(78567,78605,78661)


def source(cart):
    stock=r.rom_bytes()
    scripts={n:(x,y)for n,_,x,y in f.sfc.event_ranges(stock)}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        messages=list(db.execute('select line,ja_cells,en_cells from messages where line between 78567 and 78786 order by line'))
        addr,raw,place=db.execute("select offset,raw,unity_en from slots where category='places'and slot=24").fetchone()
    check(place=='Wilmington'and cart[addr:addr+10]==raw==h('84b0aaa1ae95ae505050'),'Changed town')
    rev.update({'*place $18':h('3b18'),'表':h('231a'),'独':h('231e'),'占':h('23ef'),'一':h('e5'),'叩':h('22a0')})
    for n,at in ACTORS.items():
        check(cart[at:at+2]==n.to_bytes(2,'little'),'Different actor')
    spans={}
    for n in range(0x725,0x731):
        a,b=scripts[n]
        check(cart[a:b]==stock[a:b],'Changed source')
        spans.update({line:(a+i,a+j)for line,i,j in LINES.get(n,())})
    check([line for line,_,_ in messages]==list(spans),'Changed Steam records')
    pages={}
    for line,ja,en in messages:
        cells=json.loads(ja)
        if line in (78578,78590,78630,78705):
            check(cells.pop()=='*newline','Changed choice break')
        if line in (78640,78786):
            check(cells.pop()=='*pause','Expected automatic end')
        a,b=spans[line]
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(cells))
        check(cart[a:b].replace(b'\x24',b'')==raw.replace(b'\x24',b''),f'Wrong Japanese {line} {cart[a:b].hex()} {raw.hex()}')
        text=''.join(json.loads(en)).replace('*place $18',place).replace('*newline',' ')
        pieces=[' '.join(part.split())for part in text.split('*pause')if part.strip()]
        pages[line]=tuple(f.wrap(part,line not in OPTIONS)for part in pieces)
        check([' '.join(body)for body in pages[line]]==pieces,'Lost words')
    return pages,spans,scripts


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Gentian')
    pages,spans,scripts=source(cart)
    marks,events,edits,paths,waits=[],{},[],{},{}
    stock=r.rom_bytes()
    free=bank.free(bank.b.read())
    for n in range(3072):
        lo,bank_id,hi=f.event_direct.SLOT.unpack_from(cart,f.slot(n))
        if bank_id==0x73:
            check(all(0x730000+hi<a or 0x730000+lo>=b for a,b,_ in REGIONS),'Existing selector')
    for start,stop,group in REGIONS:
        check(any(a<=start<stop<=b for a,b in free)and
              cart[start:stop]==stock[start-0x400000:stop-0x400000],'Occupied region')
        data=bytearray()
        def pc():
            return start+len(data)
        for n in group:
            first=pc()
            if n==0x726:
                data.extend(h('4f1d'))
            lo,hi=scripts[n]
            for line,_,_ in LINES[n]:
                a,b=spans[line]
                data.extend(cart[lo:a])
                lo=b
                for i,body in enumerate(pages[line]):
                    if i:
                        data.extend(h('2c4f40'))
                    k=len(marks)
                    for j,row in enumerate(body):
                        if j:
                            data.append(0x24)
                        limit=8 if line in OPTIONS else 13
                        count=(f.batch.width(row)+15)//16
                        for block in cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit):
                            marks.append(pc())
                            data.extend(block)
                    paths[line,i]=marks[k:]
                    waits[line,i]=pc()
                if line==78640:
                    # Keep the DC=D change on the native refusal tick.
                    data.extend(h('4e0150')*5)
                    waits[line,i]=pc()
                if line in PAUSES:
                    data.append(0x2c)
            data.extend(cart[lo:hi])
            check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Occupied selector')
            events[n]=(first,pc())
            edits.append((f.slot(n),f.event_direct.SLOT.pack(first&65535,0x73,pc()&65535)))
            data.append(0)
        check(pc()<=stop,'Overflow '+hex(pc()))
        edits.append((start,bytes(data)))
        edits.extend(bank.map_edits(cart,start,pc()-1,[m for m in marks if start<=m<pc()]))
    return dict(marks=marks,events=events,edits=edits,pages=pages,paths=paths,waits=waits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
