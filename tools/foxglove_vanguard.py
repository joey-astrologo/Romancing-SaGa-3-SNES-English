"""Vanguard residents, tavern and alternate reports after the murders and launch."""
from contextlib import closing
import json
import sqlite3
from . import cosmos as p,larkspur_pool as bank,cassava as parent,cartridge
from .remaster import check

r,f,h=parent.r,parent.town.f,p.h
ROOT=r.WORK/'foxglove/vanguard'
ACTORS={0x606:0x385355,0x608:0x38518e,0x609:0x385185,0x60a:0x385195,
        0x60b:0x38519c,0x60c:0x3851a3,0x60d:0x385216,0x60e:0x38522e,
        0x60f:0x385457,0x617:0x3852aa,0x5ec:0x3852a3,0x5ed:0x385295}
REGIONS=((0x73e3d0,0x73e6d8,(0x603,0x604,0x605)),
         (0x73e6f8,0x73ea70,(0x606,0x608,0x60a)),
         (0x73eae0,0x73f018,(0x609,0x60b,0x60c)),
         (0x73f030,0x73f1f0,(0x60d,0x60e)),
         (0x73f6f0,0x73fb70,(0x60f,0x617,0x5ec,0x5ed)))
LINES={0x5ec:((77346,0,66),),0x5ed:((77364,11,20),(77367,23,32),(77369,33,43),(77371,44,52)),
       0x603:((78225,1,27),),0x604:((78232,1,23),),0x605:((78239,1,17),),0x606:((78246,1,17),),
       0x608:((78263,5,38),),0x609:((78271,5,60),),0x60a:((78281,5,49),),0x60b:((78292,1,46),),
       0x60c:((78303,6,30),),0x60d:((78312,1,25),),0x60e:((78321,1,36),),0x60f:((78337,16,38),),
       0x617:((78503,6,49),)}
WIDE=(77346,78263,78271,78281)
MAP={0x60a:(35,'350684'),0x60c:(20,'350488')}


def source(cart):
    stock=r.rom_bytes()
    scripts={n:(x,y)for n,_,x,y in f.sfc.event_ranges(stock)}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        messages=list(db.execute('select line,ja_cells,en_cells from messages where line between 78225 and 78343 '
                                 'or line=78503 or line between 77346 and 77371 order by line'))
    rev.update({'洋':h('235b'),'へ':h('9e'),'説':h('213d')})
    for n,at in ACTORS.items():
        check(cart[at:at+2]==n.to_bytes(2,'little'),'Different actor '+hex(n))
    spans={}
    for n in LINES:
        a,b=scripts[n]
        check(cart[a:b]==stock[a:b],'Changed source')
        spans.update({line:(a+i,a+j)for line,i,j in LINES[n]})
    check([line for line,_,_ in messages]==list(spans),'Changed Steam records')
    pages={}
    for line,ja,en in messages:
        cells=json.loads(ja)
        if line in (77367,77369):
            check(cells.pop()=='*newline','Changed choice break')
        if line in (78281,78303):
            check(cells.pop()=='*pause','Expected automatic end')
        a,b=spans[line]
        raw=b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols(cells))
        check(cart[a:b].replace(b'\x24',b'')==raw.replace(b'\x24',b''),f'Wrong Japanese {line} {cart[a:b].hex()} {raw.hex()}')
        text=''.join(json.loads(en)).replace('*newline',' ')
        pieces=[' '.join(part.split())for part in text.split('*pause')if part.strip()]
        pages[line]=tuple(f.wrap(part,line in WIDE)for part in pieces)
        check([' '.join(body)for body in pages[line]]==pieces,'Lost words')
    return pages,spans,scripts


def event(cart):
    check(r.sha(cart)==parent.SHA,'Expected Cassava')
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
                        limit=13 if line in WIDE else 8
                        count=(f.batch.width(row)+15)//16
                        for block in cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit):
                            marks.append(pc())
                            data.extend(block)
                    if n in MAP:
                        # The map-unlock command has gameplay effects even before
                        # the final page is dismissed. Keep its dispatch tick.
                        ticks,cmd=MAP[n]
                        actual=len(marks)-k+len(body)-1
                        check(actual<=ticks and len(list(f.sfc.tokenize(cart[a:b])))==ticks
                              and cart[lo:hi]==h(cmd),'Different map discovery')
                        data.extend(h('4e0150')*(ticks-actual))
                    if line in (77367,77369):
                        data.append(0x24)
                    paths[line,i]=marks[k:]
                    waits[line,i]=pc()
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
