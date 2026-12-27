"""Dream realm inventory cleanup, independent timing experiment."""
import sqlite3
import json
from contextlib import closing
from . import foxglove_muse as m
from .remaster import check

p,f,r,h=m.p,m.f,m.r,m.h
ROOT=r.WORK/'foxglove/items'
FIRST,STOP=0x75ef58,0x75f5f0
IDS=(0xdf,0xef,0xbf)
NAMES=('Dream Gem',"Tapir's Teardrop",'Silver Glove')
WORDS={68005:('The items you collected','in the dream realm','begin to disappear...'),
       68014:(NAMES[0],),68023:(NAMES[1],),68032:(NAMES[2],),68036:(NAMES[2],'does not fade away!')}


def source(cart):
    ranges={68005:(0x80cf,0x80e7),68014:(0x80f5,0x80fb),68023:(0x8107,0x810d),
            68032:(0x8119,0x811f),68036:(0x8123,0x812f)}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        rev['*item $00']=h('3a00')
        lines=db.execute('select line,ja_cells,en_cells from messages where line between 68005 and 68036 order by line').fetchall()
        for item,name in zip(IDS,NAMES):
            pos,raw,eng=db.execute("select offset,raw,unity_en from slots where category='items' and slot=?",(item,)).fetchone()
            check(cart[pos:pos+8]==raw and name==eng,'Changed dream item '+name)
    check([n for n,_,_ in lines]==list(WORDS),'Different inventory records')
    for line,j,e in lines:
        a,b=ranges[line]
        native=b''.join(f.sfc.control(z)or rev[z]for z in f.sfc.symbols(json.loads(j)))
        check(cart[0x3b0000+a:0x3b0000+b]==native,'Unmatched Japanese '+str(line))
        words=''.join(json.loads(e)).replace('*newline','').replace('*pause','').strip()
        check(words.replace('*item $00',WORDS[line][0])==' '.join(WORDS[line]),'Wrong dream text')


def center(text):
    return ' '*max(0,(144-f.batch.width(text)+4)//8)+text


def script(cart,hold):
    """Build relocatable bytes and marker offsets for the five dream records."""
    from .field_blocks import Script
    check(hold in (32,80,112),'Wrong dream trial')
    source(cart)
    stock=r.rom_bytes()
    check(cart[0x3b80c7:0x3b8182]==stock[0x3b80c7:0x3b8182]and cart[0x3b7fad:0x3b7fb2]==h('057236b70e'),
          'Changed post-dream call')
    marks,paths=[],{}
    data=bytearray(cart[0x3b80c7:0x3b80cf])
    def pc():
        return len(data)
    def draw(line,budget=0):
        at=len(marks)
        for i,row in enumerate(WORDS[line]):
            if i and (line,i)!=(68005,1):
                data.append(0x24)
            text=center(row)
            count=(f.batch.width(text)+15)//16
            for block in m.t.a.alyssum.f.a.cartridge.encode_blocks(text,count,f.batch.FONT,limit=9):
                marks.append(pc())
                data.extend(block)
        paths[line]=marks[at:]
        if budget:
            check(len(paths[line])<=budget,'Long inventory row')
            data.extend(h('4e0150')*(budget-len(paths[line])))
    draw(68005)
    data.extend([0x2b,hold,0x4f,0x40])
    for item,line,budget in zip(IDS,(68014,68023,68032),(10,11,9)):
        data.extend([0x40,0,item,0x4f,0x0f,item,0x4e,2,0x4e,0])
        begin=len(data)
        draw(line,budget)
        if item!=0xbf:
            data[begin-1]=len(data)-begin
            data.extend(h('242b40'))
        else:
            data.extend(h('2b404f40'))
            draw(68036)
            data[begin-1]=len(data)-begin
    data.extend(cart[0x3b812e:0x3b8182])
    result=Script()
    result.raw(data)
    result.marks=marks
    return result,paths


def event(cart,*,hold=32):
    check(r.sha(cart)==m.d.SHA,'Wrong dream trial')
    stock=r.rom_bytes()
    check(any(x<=FIRST<STOP<=y for x,y in p.free(p.n.read()))and
          cart[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'Occupied dream block')
    body,offsets=script(cart,hold)
    data=body.data+b'\0'
    marks=[FIRST+j for j in body.marks]
    paths={k:[FIRST+j for j in row]for k,row in offsets.items()}
    end=FIRST+len(body.data)
    slot=f.slot(0x572)
    check(end+1<=STOP and cart[slot:slot+5]==bytes(5),'Occupied 572')
    at=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for x in marks:
        bits[(x-FIRST)//8]|=1<<(x%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied dream markers')
    edits=[(slot,f.event_direct.SLOT.pack(FIRST&65535,0x75,end&65535)),(FIRST,bytes(data)),(at,bytes(bits))]
    return dict(marks=marks,events={0x572:(FIRST,end)},paths=paths,edits=edits)


def build(cart,*,hold=32):
    return p.q.yew.join(cart,cart,event(cart,hold=hold)['edits'])
