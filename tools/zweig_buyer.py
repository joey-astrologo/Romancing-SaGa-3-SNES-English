"""The animal buyer at the Zestful Zweig. Keep every offer calculation native."""
from contextlib import closing
import sqlite3
import json
from . import violet as parent,cartridge
from .remaster import check

r,p,f,h=parent.r,parent.gate.p,parent.gate.f,parent.gate.h
ROOT=r.WORK/'zweig-buyer'
LOW,HIGH=0x75ef58,0x75f5f0
LINES={0x5a6:(81136,),0x5a7:(81160,81175,81177,81179),0x5a8:(81188,81190),0x5a9:(81198,81200),
       0x5ab:(81231,81237,81243,81245,81247),0x5ac:(81257,)}
SELL,ASK,REFUSE="Sold!","Not at that price.","It's not for sale."
ROWS={81136:("Been hearin' tales of strange","animals 'round these parts.","I'll buy any that you can catch!"),
      81160:("That is quite the unusual creature.","Would you sell it to me for","@ aurums?"),
      81175:(SELL,),81177:(ASK,),81179:(REFUSE,),81188:(SELL,),81190:(REFUSE,),
      81198:(ASK,),81200:(REFUSE,),81231:('Not enough!?',),81237:("How 'bout @?",),
      81243:(SELL,),81245:(ASK,),81247:(REFUSE,),81257:('Bah! Forget it then!',)}
PRICE=h('3eef01')


def source(cart):
    check(r.sha(cart[0x3b8b58:0x3b8cab])=='379b4ab53f6fc1c901a4aad4346ed165cbf7baaceff41a0b535f33ea093d3ecd'
          and cart[0x3844ed:0x3844ef]==h('a605'),'Changed buyer logic')
    ranges={n:cart[a:b]for n,_,a,b in f.sfc.event_ranges(r.rom_bytes())if n in LINES}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev['*longNumber #EF01']=PRICE
        messages={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line between 81136 and 81257')}
    check(set(messages)==set(ROWS),'Wrong Steam lines')
    pieces={}
    for n,lines in LINES.items():
        rest=ranges[n]
        parts=[]
        for k in lines:
            j,e=messages[k]
            en=''.join(e).replace('*newline',' ').replace('*pause',' ').replace('*longNumber #EF01','@')
            check(' '.join(en.split())==' '.join(ROWS[k]),'Changed words '+str(k))
            raw=b''.join(f.sfc.control(x)or rev[x]for x in f.sfc.symbols(j))
            if k in (81136,81160,81231,81237,81257):
                check(raw[-1]==(0x24 if k==81231 else 0x2c),'Wrong native line ending')
                raw=raw[:-1]
            pos=rest.index(raw)
            parts.append((rest[:pos],k))
            rest=rest[pos+len(raw):]
        pieces[n]=(parts,rest)
    return pieces


def event(cart,*,dynamic=False):
    check(r.sha(cart)==parent.SHA,'Expected Violet')
    pieces=source(cart)
    check((LOW,HIGH)in p.free(parent.f.n.read())and cart[LOW:HIGH]==r.rom_bytes()[LOW-0x400000:HIGH-0x400000],
          'Occupied buyer')
    data=bytearray()
    events,paths,marks,edits={},{},[],[]
    def pc():
        return LOW+len(data)
    for n,(parts,tail)in pieces.items():
        start=pc()
        for prefix,k in parts:
            data.extend(prefix)
            paths[k]=[]
            for i,text in enumerate(ROWS[k]):
                if i:
                    data.extend(h('2c24')if k==81160 and i==1 else h('24'))
                if dynamic and '@'in text:
                    cells=(f.batch.width(text.replace('@','00000'))+15)//16
                    template=bytes(253 if c=='@'else 128+f.batch.CODES[c]for c in text)
                    for index in range(cells):
                        marks.append(pc())
                        paths[k].append(pc())
                        data.extend(bytes([80+index,255])+template)
                    continue
                for q,chunk in enumerate(text.split('@')):
                    if q:
                        data.extend(PRICE)
                    if not chunk:
                        continue
                    cells=(f.batch.width(chunk)+15)//16
                    for block in cartridge.encode_blocks(chunk,cells,f.batch.FONT,limit=13):
                        marks.append(pc())
                        paths[k].append(pc())
                        data.extend(block)
            if k in (81175,81177,81188,81198,81243,81245):
                data.append(0x24)
        data.extend(tail)
        events[n]=(start,pc())
        slot=f.slot(n)
        check(cart[slot:slot+5]==bytes(5),'Used selector')
        edits.append((slot,f.event_direct.SLOT.pack(start&65535,0x75,pc()&65535)))
        data.append(0)
    check(pc()<=HIGH,'Buyer overflow')
    at=p.HIGH+(LOW-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for addr in marks:
        bits[(addr-LOW)//8]|=1<<(addr%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Used markers')
    edits.extend([(LOW,bytes(data)),(at,bytes(bits))])
    return dict(marks=marks,events=events,edits=edits,paths=paths)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
