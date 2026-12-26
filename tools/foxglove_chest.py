"""Dream chests, with Steam's two item references and all eight voices."""
from contextlib import closing
import json
import sqlite3
from . import cosmos as p,foxglove_items as items
from .remaster import check

m,f,r,h=items.m,items.f,items.r,items.h
ROOT=r.WORK/'foxglove/chest'
FIRST,STOP=0x75aa00,0x75ada0
LINES={0x56c:(67844,)}
ROLES=('julian','thomas','mikhail','khalid','sarah','ellen','catalina','monica')
INTRO=("It's ",'','','Oh, look. ','Oh! ','Nice! ','Great! ','Wow! ')
NAMES=items.NAMES[1::-1]


def source(cart):
    # Both 32 05 6C calls set $01 directly. In the other three byte
    # matches the 05 is already part of a two-byte glyph, 23 05.
    check(cart[0x38153c:0x38153e]==h('6b05')and
          cart[0x3b7fb2:0x3b7fe5]==h('338e004e024e064001ef32056c338e114e024e064001df32056c'
              '4001bf32080142014e040b550b55378e4b004d283a010b85ea')and
          cart[0x3cd984:0x3cd99e]==h('33a9770b8633a946682ec233a912652e33a933c02e2e2ec55d7b'),
          'Changed dream chest commands')
    stock=r.rom_bytes()
    found={n:stock[x:y]for n,_,x,y in f.sfc.event_ranges(stock)if h('056c')in stock[x:y]}
    check(found.pop(0x56b)==cart[0x3b7fb2:0x3b7fd2]and found=={
        0x159+256*i:bytes([0x23,i,0x23,5,0x6c])for i in range(3)},'Unexpected receipt caller')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        for item,name in zip((0xef,0xdf),NAMES):
            pos,raw,en=db.execute("select offset,raw,unity_en from slots where category='items' and slot=?",(item,)).fetchone()
            check(raw==cart[pos:pos+8]and name==en,'Changed award')
        j,e=map(json.loads,db.execute('select ja_cells,en_cells from messages where line=67844').fetchone())
    jp,eng=[],[]
    for i in (0,1,2,3,4,5,7,6):
        key=ROLES[i]
        tail=('だ！','だな！','だな！','だぜ！','ね！','ね！','ね！','ですわ！')[i]
        code=(h('c2'),h('c265'),h('c265'),h('c2c0'),h('68'),h('68'),h('68'),h('c55d7b'))[i]
        check(b''.join(rev[c]for c in tail)==code+b'\xea','Different Japanese voice')
        jp.extend(['*'+key,'*item $01',tail,'*end'+key])
        eng.extend(['*'+key,*([INTRO[i]]if INTRO[i]else[]),
                    '*upperART $01'if i else'*ART $01','*item $01','!','*end'+key])
    check([x for x in j if x]==jp+['*pause']and e==eng+['*pause'],'Unexpected chest translation')


def words(role,stage):
    tail=('A 'if role else'a ')+NAMES[stage]+'!'
    text=INTRO[role]+tail
    return (text,)if f.batch.width(text)<=128 else(INTRO[role].strip(),tail)


def event(cart):
    check(r.sha(cart)==m.d.SHA,'Expected Delphinium')
    source(cart)
    stock=r.rom_bytes()
    check(any(x<=FIRST<STOP<=y for x,y in p.free(p.n.read()))and
          cart[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'Occupied chest block')
    data=bytearray(cart[0x3b7fd2:0x3b7fe0])
    marks,paths=[],{}
    def pc():
        return FIRST+len(data)
    def branch(flag,which):
        data.extend([0x33,flag,which,0x4e,2,0x4e,0])
        return len(data)
    # 37 8E increments the stage before any text. Test the updated
    # 8E rather than inferring the item from the party's inventory.
    for role in (0,1,3,4,5,6,7):
        start=branch(0xa9,0x12 if role==1 else 17*role)
        for stage in (0,1):
            begin=branch(0x8e,17*(stage+1))
            at=len(marks)
            for i,text in enumerate(words(role,stage)):
                if i:
                    data.append(0x24)
                count=(f.batch.width(text)+15)//16
                for block in m.t.a.alyssum.f.a.cartridge.encode_blocks(text,count,f.batch.FONT,limit=8):
                    marks.append(pc())
                    data.extend(block)
            paths[role,stage]=marks[at:]
            if role==1:
                paths[2,stage]=paths[role,stage]
            data[begin-1]=len(data)-begin
        data[start-1]=len(data)-start
    end=pc()
    data.append(0)
    slot=f.slot(0x56c)
    check(pc()<=STOP and cart[slot:slot+5]==bytes(5),'Occupied 56C')
    at=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for x in marks:
        bits[(x-FIRST)//8]|=1<<(x%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied chest markers')
    edits=[(slot,f.event_direct.SLOT.pack(FIRST&65535,0x75,end&65535)),(FIRST,bytes(data)),(at,bytes(bits))]
    return dict(marks=marks,events={0x56c:(FIRST,end)},paths=paths,edits=edits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
