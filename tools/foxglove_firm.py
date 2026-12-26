"""Fullbright's proposal upstairs after returning to Pidona from Gon's rescue."""
from contextlib import closing
import sqlite3
import json
from . import foxglove_orders as orders
from .remaster import check

r,f,h,p,flax=orders.r,orders.f,orders.t.h,orders.p,orders.flax
ROOT=orders.t.ROOT.parent/'firm'
REGIONS={0x542:(0x75d4e8,0x75dd18),0x543:(0x753080,0x753b38),0x544:(0x75d000,0x75d100),
         0x545:(0x75d100,0x75d200)}
LINES={
 0x542:((65873,0x6b9d,0x6bb9),(65884,0x6bba,0x6bd4),(65893,0x6bd7,0x6c52),(65912,0x6c53,0x6c64),
        (65917,0x6c65,0x6cbd),(65933,0x6cc1,0x6cc7),(65935,0x6cc9,0x6cd0)),
 0x543:((65954,0x6ce5,0x6e88),(66021,0x6e8c,0x6e91),(66023,0x6e93,0x6e99),(66039,0x6eaf,0x6f47)),
 0x544:((66077,0x6f57,0x6f5f),),0x545:((66083,0x6f60,0x6f67),)}
OPTIONS=(65933,65935,66021,66023)
LAST=(65884,66039,66077,66083,*OPTIONS)
BOUNDS={0x542:(0x6b61,0x6ce3),0x543:(0x6ce3,0x6f56),0x544:(0x6f56,0x6f5f),0x545:(0x6f5f,0x6f6d)}


def words(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        messages=db.execute('select line,ja_cells,en_cells from messages where line between 65873 and 66083 order by line').fetchall()
    rev.update({'*NPCname $03':h('4a03'),'一':h('e5'),'信':h('21fe'),'番':h('2222'),
                '没':h('2378'),'統':h('2297'),'表':h('231a'),'べ':h('dd'),'隠':h('214e')})
    index={n:(a,b)for items in LINES.values()for n,a,b in items}
    check([n for n,_,_ in messages]==list(index),'Unexpected Steam lines')
    result={}
    for n,j,e in messages:
        a,b=index[n]
        raw=cart[0x3b0000+a:0x3b0000+b]
        cells=list(filter(None,json.loads(j)))
        if n in (65933,66021):
            check(cells.pop()=='*newline','Menu break')
        if n in (65884,66039,66083):
            check(cells.pop()=='*pause','Implicit stop')
        match=b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols(cells))
        check(match.replace(b'\x24',b'')==raw.replace(b'\x24',b''),f'Wrong Japanese {n}')
        text=''.join(json.loads(e)).replace('*NPCname $03','@').replace('*newline',' ')
        parts=[' '.join(page.split())for page in text.split('*pause')if page.strip()]
        result[n]=[]
        for part in parts:
            if n==65873:
                rows=('So you must be @.',"I'm Fullbright XXIII.")
            else:
                rows=f.wrap(part,n not in (*OPTIONS,66077,66083))
            check(' '.join(rows)==part,'Lost words '+str(n))
            result[n].append(rows)
    return result


def event(cart):
    check(r.sha(cart)==flax.SHA,'Expected Flax')
    stock=r.rom_bytes()
    free=p.free(p.n.read())
    check(cart[0x381116:0x381118]==h('4205')and cart[0x3b6b61:0x3b6f6d]==stock[0x3b6b61:0x3b6f6d],
          'Changed merchant')
    rows=words(cart)
    marks,events,edits,pieces,waits=[],{},[],{},{}
    for script,items in LINES.items():
        start,stop=REGIONS[script]
        check(any(a<=start<stop<=b for a,b in free)and
              cart[start:stop]==stock[start-0x400000:stop-0x400000],'Occupied dialogue')
        data=bytearray()
        def pc():
            return start+len(data)
        def write(n,page,body,stock_name=False):
            limit=8 if n in (*OPTIONS,66077,66083)else 14
            at=len(marks)
            for i,row in enumerate(body):
                if i:
                    data.append(0x24)
                count=(f.batch.width(row.replace('@','WWWWWWWW'))+15)//16
                check(0<count<=limit,'Wide merchant speech '+row)
                if '@'in row:
                    template=bytes(255 if x=='@'else 128+f.batch.CODES[x]for x in row)
                    blocks=[bytes([0x50+i,0xff])+template for i in range(count)]
                else:
                    blocks=flax.a.cartridge.encode_blocks(row,count,f.batch.FONT,limit=limit)
                for block in blocks:
                    marks.append(pc())
                    data.extend(block)
            pieces[n,page,stock_name]=marks[at:]
        lo,hi=BOUNDS[script]
        for n,a,b in items:
            data.extend(cart[0x3b0000+lo:0x3b0000+a])
            lo=b
            for i,body in enumerate(rows[n]):
                if i:
                    data.extend(h('4f40'))
                if n==65873:
                    # 4A 03 uses Thomas's live name when he leads and his
                    # stock name when the protagonist is somebody else.
                    data.extend(h('3333cc4e024e00'))
                    split=len(data)
                    write(n,i,body[:1])
                    data.extend(h('4e00'))
                    jump=len(data)
                    write(n,i,(body[0].replace('@','Thomas'),),True)
                    data[split-1]=jump-split
                    data[jump-1]=len(data)-jump
                    data.append(0x24)
                    write(n,i+1,body[1:])
                else:
                    write(n,i,body)
                waits[n,i]=pc()
                if i+1<len(rows[n])or n not in LAST:
                    data.append(0x2c)
        data.extend(cart[0x3b0000+lo:0x3b0000+hi])
        check(pc()<stop and cart[f.slot(script):f.slot(script)+5]==bytes(5),
              f'Occupied script or overflow {script:x} {pc():06x}')
        events[script]=(start,pc())
        edits.append((f.slot(script),f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
        offset=(p.LOW if start<0x758000 else p.HIGH)+(start%0x8000)//8
        bits=bytearray((len(data)+7)//8)
        for m in marks:
            if start<=m<pc():
                bits[(m-start)//8]|=1<<(m%8)
        check(cart[offset:offset+len(bits)]==bytes(len(bits)),'Changed bitmap')
        edits.extend([(start,bytes(data)),(offset,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,pieces=pieces,waits=waits,rows=rows)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
