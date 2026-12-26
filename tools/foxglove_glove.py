"""Specialize the common 801 receipt only at 56B's fixed Silver Glove call."""
import sqlite3
import json
from contextlib import closing
from . import foxglove_bag as bag
from .remaster import check

g,r,p,f,h=bag.g,bag.r,bag.p,bag.f,bag.h
ROOT=bag.ROOT/'glove'
FIRST,STOP=0x75c970,0x75cfb8
LINES={0x56b:(15550,16739,16811,16854)}
NAME='Silver Glove'
RECEIPTS=(
    ('Nice, a Silver Glove!',),
    ('Outstanding,','a Silver Glove!'),
    ('Ah, a Silver Glove!','Great!'),
    ('Oh, a Silver Glove!',),
    ('Ooh, a Silver Glove!',),
    ('Yay! A Silver Glove!',),
    ('A Silver Glove...','Could prove useful.'),
    ('A Silver Glove!',"Just what I've been",'looking for.'))
CAP=(
    ('Silver Glove,','I already have enough.'),
    ('Silver Glove.','I feel I have enough...'),
    ('Silver Glove.','I have plenty already.'),
    ('Silver Glove!',"I have enough, you'd think",'I was a collector...'),
    ('Silver Glove.',"I don't need any more."),
    ('Silver Glove,','I got enough for a','small town already.'),
    ('Silver Glove,','I have plenty already.'),
    ('Silver Glove.',"I don't need any more."))


def source(cart):
    bag.source(cart)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        pos,raw,label=db.execute("select offset,raw,unity_en from slots where category='items' and slot=191").fetchone()
        check(cart[pos:pos+8]==raw and label==NAME,'Changed Glove')
        msgs={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line in (15550,16811,16854)')}
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev.setdefault('ぱ',h('2267'))
    def encode(words):
        return b''.join(rev[c]for c in words)
    check(cart[0x3c08ef:0x3c0907]==h('4b0042010b560b554d283a01')+encode('は')+h('24')+
          encode('もういっぱい')+h('0b85e7')and cart[0x3cca73:0x3cca7b]==h('4d283a010b85ea47'),
          'Changed generic receipt')
    for result,lines in ((RECEIPTS,(16811,16854)),(CAP,(15550,))):
        jp,en=([s for n in lines for s in msgs[n][i]if s]for i in (0,1))
        check(jp[-1:]==['*pause']or lines==(15550,),'No native wait')
        for i,actor in enumerate(bag.chest.ROLES):
            tail=('だ','だな','だな','だぜ','ね','ね','ね','ですわ')[i]
            row=jp[jp.index('*'+actor)+1:jp.index('*end'+actor)]
            expected=['*item $01',tail+'！']if result is RECEIPTS else['*item $01','は','*newline','もういっぱい'+tail+'。']
            check(row==expected,'Unexpected Japanese chest message')
            row=en[en.index('*'+actor)+1:en.index('*end'+actor)]
            text=''.join({'*item $01':NAME,'*ART $01':'a ','*upperART $01':'A '}.get(s.strip(),s)for s in row)
            check(text.strip()==' '.join(result[i]),'Changed Steam item or wording')


def event(cart):
    check(r.sha(cart)==g.SHA,'Expected Geranium')
    source(cart)
    stock=r.rom_bytes()
    check(any(x<=FIRST<STOP<=y for x,y in p.free(p.n.read()))and
          cart[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'Occupied glove area')
    data=bytearray(cart[0x3b7fb2:0x3b7fcf])
    # Match the 32 08 01 dispatch tick before doing the same grant.
    data.extend(h('464b004201'))
    marks,paths=[],{}
    def pc():
        return FIRST+len(data)
    def jump():
        data.extend(h('4e00'))
        return len(data)
    def land(skip):
        check(0<len(data)-skip<=255,'Glove relay out of range')
        data[skip-1]=len(data)-skip
    def emit(text):
        count=(f.batch.width(text)+15)//16
        for block in bag.chest.m.t.a.alyssum.f.a.cartridge.encode_blocks(text,count,f.batch.FONT,limit=9):
            marks.append(pc())
            data.extend(block)
        return count
    # The 42 command selects award, full bag or capped stack.
    data.extend(h('4e04'))
    pending={'full':jump(),'cap':jump()}
    for outcome,rows in (('award',RECEIPTS),('full',bag.REFUSAL),('cap',CAP)):
        if outcome!='award':
            land(pending.pop(outcome))
        data.extend(h('4d28'))
        if outcome=='award':
            # 47 marks the chest as taken. The Japanese item and its
            # voice suffix precede this write. Keep the write on the
            # original tick, then draw the longer English receipt.
            data.extend(h('33a9464e044e01464633a9034e024e014633a9334e024e01464646464647'))
        if outcome=='full':
            at=len(marks)
            emit('A Silver Glove!')
            paths['prefix']=marks[at:]
            data.append(0x24)
        for role,words in enumerate(rows):
            if outcome=='cap' and role==7:
                check(words==rows[4],'Different shared refusal')
                paths[outcome,role]=paths[outcome,4]
                continue
            shared=None
            if outcome=='cap' and role==4:
                data.extend(h('33a977'))
                shared=jump()
            data.extend((0x33,0xa9,17*role))
            route=jump()
            skip=jump()
            if pending and len(data)-min(pending.values())>142:
                for dest,where in pending.items():
                    land(where)
                    pending[dest]=jump()
            land(route)
            if shared is not None:
                land(shared)
            start=len(marks)
            for i,text in enumerate(words):
                blocks=emit(text)
                if i==len(words)-1:
                    check(blocks<=8,'Last row scrolls')
                elif blocks<9:
                    data.append(0x24)
            paths[outcome,role]=marks[start:]
            land(skip)
        if outcome=='award':
            data.append(0x2e)
        elif outcome=='full':
            data.extend(h('177f2e'))
    end=pc()
    data.append(0)
    check(pc()<=STOP,'Overflow '+hex(pc()))
    slot=f.slot(0x56b)
    check(cart[slot:slot+5]==bytes(5),'Occupied 56B selector')
    at=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for addr in marks:
        bits[(addr-FIRST)//8]|=1<<(addr%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied glove bits')
    edits=[(slot,f.event_direct.SLOT.pack(FIRST&65535,0x75,end&65535)),(FIRST,bytes(data)),(at,bytes(bits))]
    return dict(events={0x56b:(FIRST,end)},marks=marks,paths=paths,edits=edits)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
