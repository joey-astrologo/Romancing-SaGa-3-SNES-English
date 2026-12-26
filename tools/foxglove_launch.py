"""The alternate Vanguard harbor options at anchor and near World's End."""
import json
import sqlite3
from contextlib import closing
from . import foxglove_vanguard_run as previous,cartridge
from .remaster import check

v=previous.t
r,h,f,p,bank=v.r,v.h,v.f,v.p,v.bank
ROOT=r.WORK/'foxglove/launch'
FIRST,STOP=0x73e4f0,0x73e6d8
LINES={0x611:(78390,78394,78396),0x612:(78410,78415,78419)}
TEXT={0x611:('Hopping on?','Board.','Leave.'),0x612:('Jumping on?', "To World's End.",'Leave.')}


def parent():
    return v.build(v.parent.read())


def source(cart):
    stock=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        records={i:(json.loads(j),json.loads(e))for i,j,e in db.execute(
             'select line,ja_cells,en_cells from messages where line between 78390 and 78419')}
        a,original,place=db.execute("select offset,raw,unity_en from slots where category='places'and slot=35").fetchone()
    check(place=="World's End" and cart[a:a+10]==original==h('20f921b5636921925050'),'Changed fixed destination')
    rev.update({'*place $23':h('3b23'),'へ':h('9e')})
    tails={}
    for n,_,a,b in f.sfc.event_ranges(stock):
        if n not in LINES:
            continue
        jp=[]
        for line,text,suffix in zip(LINES[n],TEXT[n],('*pause','*newline','')):
            cells,words=records[line]
            check(''.join(words).replace('*place $23',place)==text+suffix,'Changed Steam port message')
            jp.append(b''.join(f.sfc.control(c)or rev[c]for c in f.sfc.symbols([c for c in cells if not c.startswith(';')])))
        start=h('4d')+jp[0]+h('282526')+jp[1]+h('26')+jp[2]
        check(cart[a:b]==stock[a:b]and stock[a:b].startswith(start+h('272a2a2f4e022e2e')),'Changed port script')
        tails[n]=stock[a+len(start):b]
    return tails


def event(cart):
    check(r.sha(cart)==previous.SHA,'Expected Vanguard')
    tails=source(cart)
    check(any(a<=FIRST<STOP<=b for a,b in bank.free(bank.b.read()))and
          cart[FIRST:STOP]==r.rom_bytes()[FIRST-0x400000:STOP-0x400000],'Occupied launch area')
    for n in range(3072):
        lo,num,hi=f.event_direct.SLOT.unpack_from(cart,f.slot(n))
        if num==0x73:
            check(0x730000+hi<FIRST or 0x730000+lo>=STOP,'Selector overlap')
    data=bytearray()
    edits,events,marks,paths,waits=[],{},[],{},{}
    def pc():
        return FIRST+len(data)
    def text(s):
        length=(f.batch.width(s)+15)//16
        for block in cartridge.encode_blocks(s,length,f.batch.FONT,limit=8):
            marks.append(pc())
            data.extend(block)
        return length
    def align(steps):
        check(steps>=0,'Menu timing overrun')
        data.extend(h('4e0150')*steps)
    for n,(ask,first,second)in TEXT.items():
        check(cart[f.slot(n):f.slot(n)+5]==bytes(5),'Existing port')
        start,i=pc(),len(marks)
        data.append(0x4d)
        align(5-text(ask))
        at=pc()
        data.extend(h('2c282526'))
        count=text(first)
        data.extend(h('2426'))
        count+=text(second)
        # Native 3B 23 inserts five Japanese characters from the location table,
        # plus a return tick, before the destination's directional suffix.
        align((6 if n==0x611 else 12)-count)
        waits[n]=(at,pc())
        paths[n]=marks[i:]
        data.extend(tails[n])
        events[n]=(start,pc())
        edits.append((f.slot(n),f.event_direct.SLOT.pack(start&65535,0x73,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Port overflow')
    edits.append((FIRST,bytes(data)))
    edits.extend(bank.map_edits(cart,FIRST,pc()-1,marks))
    return dict(edits=edits,events=events,marks=marks,waits=waits,paths=paths)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
