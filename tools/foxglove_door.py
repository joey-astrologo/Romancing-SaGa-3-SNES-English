"""Pidona's locked entrance while the early story is active."""
from contextlib import closing
import json
import sqlite3
from . import foxglove_muse as m
from .remaster import check

r,f,p,h=m.r,m.f,m.p,m.h
ROOT=r.WORK/'foxglove/door'
FIRST,STOP=0x75a800,0x75ada0
LINES={0x54c:(66177,36787)}
QUESTION='Is this door broken?'
GUESTS=('julian','thomas','mikhail','khalid','female')
ANSWERS=("Ugh. It won't open.","Wow. The door's stuck.",'Open, damn you!','Argh. Stupid door.',"It won't budge.")


def source(cart):
    # BB6 supplies the final particle on the question. B9B calls B9C or
    # B9D for two of the answers. The spoken period is in the caller.
    check(cart[0x380d58:0x380d61]==h('7eb703113240fe4c05')and
          cart[0x3b7019:0x3b702b]==h('4b004d282173796378690bb6eb2c240b9be7')and
          cart[0x3cdac1:0x3cdadf]==h('33a9470b9c33a9220b9d585f81e820b956655220b95665527b20b9567d65')and
          cart[0x3cdc45:0x3cdc4c]==h('33a9472e2e562e'),'Changed locked door')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=f.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        lines={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            'select line,ja_cells,en_cells from messages where line in (66177,36787)')}
    def part(tokens,key):
        i=tokens.index('*'+key)
        check(tokens[i+2]=='*end'+key,'Changed speaker')
        return tokens[i+1]
    def encode(s):
        return b''.join(rev[c]for c in s)
    jp,en=lines[66177]
    for key,tail in (('male',h('56')),('female',b'')):
        check(part(en,key)==QUESTION and encode(part(jp,key))==cart[0x3b701d:0x3b7023]+tail+h('eb'),
              'Unexpected question')
    jp,en=lines[36787]
    for i,hero in enumerate(GUESTS):
        start,end={2:(0x3cdada,0x3cdadf),4:(0x3cdad4,0x3cdada)}.get(i,(0x3cdacb,0x3cdad4))
        check(part(en,hero)==ANSWERS[i]and encode(part(jp,hero))==cart[start:end]+h('e7'),'Unexpected answer')


def event(cart):
    check(r.sha(cart)==m.d.SHA,'Expected Delphinium')
    source(cart)
    stock=r.rom_bytes()
    check(any(x<=FIRST<STOP<=y for x,y in p.free(p.n.read()))and
          cart[FIRST:STOP]==stock[FIRST-0x400000:STOP-0x400000],'Occupied Pidona door')
    data=bytearray(h('4b004d28'))
    marks,paths=[],{}
    def pc():
        return FIRST+len(data)
    def row(text,role):
        at=len(marks)
        count=(f.batch.width(text)+15)//16
        for block in m.t.a.alyssum.f.a.cartridge.encode_blocks(text,count,f.batch.FONT,limit=8):
            marks.append(pc())
            data.extend(block)
        paths[role]=marks[at:]
    row(QUESTION,None)
    data.extend(h('4e0150')*4)
    pause=pc()
    data.extend(h('2c24'))
    for i,answer in enumerate(ANSWERS):
        data.extend([0x33,0xa9,17*i if i<4 else 0x47,0x4e,2,0x4e,0])
        begin=len(data)
        row(answer,i)
        data[begin-1]=len(data)-begin
    end=pc()
    data.append(0)
    slot=f.slot(0x54c)
    check(pc()<=STOP and cart[slot:slot+5]==bytes(5),'Occupied 54C')
    at=p.HIGH+(FIRST-0x758000)//8
    bits=bytearray((len(data)+7)//8)
    for x in marks:
        bits[(x-FIRST)//8]|=1<<(x%8)
    check(cart[at:at+len(bits)]==bytes(len(bits)),'Occupied door markers')
    edits=[(slot,f.event_direct.SLOT.pack(FIRST&65535,0x75,end&65535)),(FIRST,bytes(data)),(at,bytes(bits))]
    return dict(marks=marks,events={0x54c:(FIRST,end)},paths=paths,edits=edits,pause=pause)


def build(cart):
    return p.q.yew.join(cart,cart,event(cart)['edits'])
