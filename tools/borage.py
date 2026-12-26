"""Two palace guards after Julian accepts the Princess Guard offer."""
from contextlib import closing
import json
import sqlite3
from . import yew,chicory_check as prior
from .remaster import check

c=prior.c
s,r=c.s,c.r
PARENT=prior.SHA
ROOT=r.WORK/'borage-guards'
NATIVE={0x44b:(0x3b1df8,0x3b1e23),0x44c:(0x3b1e23,0x3b1e46)}
REGIONS={0x44b:(0x53e418,0x53e500,'ac81e76306fdd8debc63f7d7aae04559403824b6c5063f910e35814612f8ad51'),
         0x44c:(0x53dd98,0x53de08,'57cda4f19d4af821315666802a3d4cf62f835e54f18e0119162172353e994090')}
LINES={0x44b:('@,','be sure to keep Lady','# safe.'),0x44c:("Are you sure you're","up for this?")}
RECORDS=[52387,52409]
PREFIX=c.h('3335ac04443336ac04443337ac04453330cc4e020450')


def parent():
    cart=(prior.ROOT/'test.sfc').read_bytes()
    check(r.sha(cart)==PARENT,'Different Chicory')
    return cart


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (?,?) order by line',RECORDS).fetchall()
        rev=s.c.t.sfc.reverse({c.h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        names=db.execute("select slot,raw,unity_en from slots where category='characters' and slot in (0,6) order by slot").fetchall()
    check(names==[(i,base[0x3d1480+i*8:0x3d1488+i*8],c.NAMES[i])for i in (0,6)],'Different names')
    check([n for n,_,_ in rows]==RECORDS,'Missing guard')
    for k,(n,j,e)in zip(NATIVE,rows):
        jp=s.c.t.sfc.symbols([x for x in json.loads(j)if not x.startswith(';')])
        raw=b''.join(s.c.t.sfc.control(x)or rev[x]for x in jp)
        text=''.join({'*NPCname $00':'@','*NPCname $06':'#'}.get(x,x)for x in json.loads(e))
        check(' '.join(LINES[k])==text and base[slice(*NATIVE[k])]==PREFIX+(b''if k==0x44b else b'M')+raw,
              'Different guard '+str(n))


def event(base):
    c.guard_storage(base,NATIVE,REGIONS,'3efc','e7134b4cad938342515c866ebca6dd1156cede1663559e308e42e8ba1eed93e5')
    source(base)
    marks,edits,events=[],[],{}
    def block(blob):
        check(len(data)+len(blob)<stop-start,'Guard overflow')
        bits[len(data)//8]|=1<<(len(data)%8)
        marks.append(start+len(data))
        data.extend(blob)
    def draw(text):
        count=(s.a.batch.width(text)+15)//16
        check(count<=limit,'Long guard line')
        for blob in s.a.cartridge.encode_blocks(text,count,s.a.batch.FONT,limit=limit):
            block(blob)
    for k,(start,stop,_)in REGIONS.items():
        limit=14 if k==0x44b else 8
        data=bytearray(PREFIX)
        if k==0x44c:
            data.append(0x4d)
        bits=bytearray((stop-start)//8)
        for i,line in enumerate(LINES[k]):
            if i:
                data.append(0x24)
            if '@'in line or '#'in line:
                c.draw_name(data,line.replace('#','@'),6 if '#'in line else 0,limit,draw,block)
            else:
                draw(line)
        end=start+len(data)
        events[k]=(start,end)
        edits.extend([(s.c.t.c.home.slot(k),s.a.event_direct.SLOT.pack(start&65535,0x53,end&65535)),
                      (start,bytes(data)+b'\0'),(s.p.BIT+(start-0x53b900)//8,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks)


def build(base):
    return yew.join(base,base,event(base)['edits'])
