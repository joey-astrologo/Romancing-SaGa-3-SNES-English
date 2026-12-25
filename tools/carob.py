"""Julian visits Sarah in Loanne. Event 493 is also called from Ellen's table."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import mint_commands as mint,cumin_travel as t
from .remaster import check

a,r,h=t.a,t.r,t.h
ROOT=r.WORK/'carob'
NATIVE={0x483:(0x3b2d64,0x3b2da7),0x493:(0x3b33bd,0x3b33d3)}
REGIONS=((0x53e250,0x53e2e0,'133bc7e28d325054e70db664556a66e70f4372fbabaf7c06ad66dc03049c3e55'),
         (0x53e300,0x53e400,'6080fb6785aae68f6d2aa07906e2f72f50aacba0c1f021a7d9464ee8e76c2c26'),
         (0x67ab23,0x67ab60,'b90c943081139272661fec8d7f93f36b0afc1978e1035e858f859cee5ff60cf7'))
LINES={49976:('Julian,','what is it you plan','on doing now?'),49986:('Want to come?',),
       49990:('Take care.',),49998:('Yes. I would be','happy to.'),50701:("I'm still hashing",'out the details...')}
RANGES={49976:(0x3b2d65,0x3b2d74),49986:(0x3b2d78,0x3b2d7c),49990:(0x3b2d7d,0x3b2d82),
        49998:(0x3b2d8b,0x3b2d97),50701:(0x3b33c8,0x3b33d3)}


def parent():
    base=mint.build(mint.image())
    check(r.sha(base)==mint.SHA,'Wrong Mint')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (49976,49986,49990,49998,50701) order by line').fetchall()
        rev=t.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
        slots=db.execute("select raw,unity_en from slots where category='characters' and slot in (0,250) order by slot").fetchall()
    check(slots==[(base[0x3d1480:0x3d1488],'Julian'),(base[0x3d1c50:0x3d1c58],'Want to come?')]
          and [n for n,_,_ in rows]==list(LINES),'Changed character slots or text')
    rev.update({'*member $00':h('3900'),'一':h('e5')})
    enmap={'*member $00':slots[0][1],'*NPCname $FA':slots[1][1],'*pause':'','*newline':''}
    for n,ja,en in rows:
        jp=b''.join(t.sfc.control(x)or rev[x]for x in t.sfc.symbols([x for x in json.loads(ja)if not x.startswith(';')]))
        check(jp==base[slice(*RANGES[n])]and ''.join(enmap.get(x,x)for x in json.loads(en))==' '.join(LINES[n]),
              'Steam or SFC mismatch '+str(n))


def guard(base):
    stock=r.rom_bytes()
    check(base[0x67a50a:0x67a50c]==h('bae1'),'Changed mark range')
    for k,(lo,hi)in NATIVE.items():
        slot=t.c.home.slot(k)
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Different script or slot')
    for lo,hi,pin in REGIONS:
        check(r.sha(base[lo:hi])==pin and base[lo:hi]==stock[lo-0x400000:hi-0x400000]==base[lo-0x400000:hi-0x400000],
              'Occupied space '+hex(lo))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67]))',base,re.S):
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for lo,hi,_ in REGIONS),'Occupied reference')
    for n in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,t.c.home.slot(n))
        check(bank!=0x53 or hi<0xe218 or lo>=0xe400,'Event overlap')


def event(base):
    guard(base)
    source(base)
    edits,marks,events=[],[],{}
    bits=bytearray(0x67ab60-0x67ab23)
    def block(blob):
        p=start+len(data)
        marks.append(p)
        bits[(p-0x53e218)//8]|=1<<(p%8)
        data.extend(blob)
    def line(text):
        count=(a.batch.width(text)+15)//16
        check(count<=8,'Long line '+text)
        for blob in a.cartridge.encode_blocks(text,count,a.batch.FONT,limit=8):
            block(blob)
    def finish(k,limit):
        end=start+len(data)
        check(end<limit,'Carob script too large')
        edits.extend([(start,bytes(data)+b'\0'),(t.c.home.slot(k),a.event_direct.SLOT.pack(start&65535,0x53,end&65535))])
        events[k]=(start,end)

    start=0x53e250
    data=bytearray(base[0x3b33bd:0x3b33c8])
    line(LINES[50701][0])
    data.append(0x24)
    line(LINES[50701][1])
    # Match the two other plan replies. The following menu scrolls one row.
    data.extend(h("2c24"))
    finish(0x493,0x53e2e0)
    start=0x53e300
    data=bytearray(base[0x3b2d64:0x3b2d65])
    # The name and comma share the same row. 4F 5C selects the live template
    # if the party leader has been renamed.
    data.extend(h('4f5c000000'))
    line(LINES[49976][0])
    data.extend(h('4e00'))
    branch=len(data)
    data[4:6]=bytes([branch-6])*2
    for i in range((a.batch.width('WWWWWWWW,')+15)//16):
        block(bytes([0x50+i,0xff,0xfe,128+a.batch.CODES[',']]))
    data[branch-1]=len(data)-branch
    for text in LINES[49976][1:]:
        data.append(0x24)
        line(text)
    data.extend(base[0x3b2d73:0x3b2d78])
    line(LINES[49986][0])
    data.extend(base[0x3b2d7b:0x3b2d7d])
    line(LINES[49990][0])
    data.extend(base[0x3b2d82:0x3b2d8b])
    line(LINES[49998][0])
    data.append(0x24)
    line(LINES[49998][1])
    data.extend(base[0x3b2d96:0x3b2da7])
    finish(0x483,0x53e400)
    edits.extend([(0x67ab23,bytes(bits)),(0x67a50a,struct.pack('<H',events[0x483][1]&65535))])
    return dict(edits=edits,marks=marks,events=events)


def build(base):
    return t.s.t.q.c.yew.join(base,base,event(base)['edits'])
