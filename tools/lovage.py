"""Ellen and Khalid in Loanne, including the movement between two remarks."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import sumac_run as previous
from .remaster import check

s=previous.s
r,h=s.r,s.h
ROOT=r.WORK/'lovage'
START,STOP=0x53f450,0x53f800
NATIVE={0x474:(0x3b2847,0x3b28f5),0x475:(0x3b28f5,0x3b28fc)}
RANGES={49492:(0x2857,0x2875),49499:(0x2876,0x289d),49509:(0x289e,0x28b0),
        49514:(0x28b8,0x28bd),49517:(0x28c5,0x28da),49526:(0x28dd,0x28f5),49536:(0x28f7,0x28fc)}
LINES={
    49492:(("Everyone's scattered","to the four winds,","yet you're still here."),
           ("You can't possibly","have nowhere better","to be.")),
    49499:(("I don't recall asking","your opinion."),("Of all the chairs here,","you had to pick the","one next to mine.")),
    49509:(("Keep making that face","and it'll get stuck","that way."),),
    49514:(("Enough hurling barbs.","Let's get down","to business."),),
    49517:(("My travels take me","north, and I want you","to come along."),),
    49526:(("I don't have to take","orders from you."),("I make my own","decisions.")),49536:(("Yo!",),)}


def parent():
    base=(previous.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==previous.SHA,'Changed Sumac')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 49492 and 49536 order by line').fetchall()
        rev=s.c.t.sfc.reverse({h(x):v for x,v in db.execute('select code,glyph from glyphs')})
    rev.update({'へ':h('9e'),'一':h('e5')})
    check([n for n,_,_ in rows]==list(LINES)==list(RANGES),'Changed Steam records')
    for n,j,e in rows:
        lo,hi=RANGES[n]
        raw=b''.join(s.c.t.sfc.control(x)or rev[x]for x in s.c.t.sfc.symbols(json.loads(j)))
        check(raw==base[0x3b0000+lo:0x3b0000+hi],'Changed SFC line '+str(n))
        parts=''.join(json.loads(e)).replace('*newline',' ').split('*pause')
        pages=[' '.join(group)for group in LINES[n]]
        if n==49492:
            pages=[' '.join(pages)]
        check([' '.join(x.split())for x in parts if x.strip()]==pages,'Changed Steam line '+str(n))


def guard(base):
    stock=r.rom_bytes()
    check(r.sha(base[START:STOP])=='cd10e03e6919c18bdf1de2c445ab6c313de29383c0c423934ad6665ff5de7b85'
          and base[START:STOP]==base[START-0x400000:STOP-0x400000]==stock[START-0x400000:STOP-0x400000],
          'Occupied script storage')
    check(base[0x67a50a:0x67a50c]==h('7cee')and base[0x67a21c:0x67a220]==h('bf009869')and
          r.sha(base[s.p.BIT:s.p.BIT+0x900])=='40c6112a0dd22eacdfbee1a2b0e0ac65caf72726c0e3ce9e8855e5693ebd6bea',
          'Wrong marker dispatch')
    for n,(lo,hi)in NATIVE.items():
        slot=s.c.t.c.home.slot(n)
        check(base[slot:slot+5]==bytes(5)and base[lo:hi]==stock[lo:hi],'Changed native script')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x53))',base,re.S):
        check(not START<=int.from_bytes(m[1],'little')<STOP,'Occupied reference')
    for n in range(3072):
        lo,bank,hi=s.a.event_direct.SLOT.unpack_from(base,s.c.t.c.home.slot(n))
        check(bank!=0x53 or hi<START%65536 or lo>=STOP%65536,'Event overlap')


def event(base):
    guard(base)
    source(base)
    data,edits,events,marks,waits=bytearray(),[],{},[],{}
    motion=[]
    bits=bytearray((STOP-START)//8)
    def pc():
        return START+len(data)
    def native(lo,hi):
        data.extend(base[0x3b0000+lo:0x3b0000+hi])
    def emit(n):
        for page,rows in enumerate(LINES[n]):
            if page:
                data.append(0x24)
            for i,text in enumerate(rows):
                if i:
                    data.append(0x24)
                if n==49536:
                    text='  '+text
                count=(s.a.batch.width(text)+15)//16
                for j,block in enumerate(s.a.cartridge.encode_blocks(text,count,s.a.batch.FONT,limit=8)):
                    if n==49509 and i==2 and j==2:
                        motion.append(pc())
                        native(0x28b0,0x28b8)
                    marks.append(pc())
                    bits[(pc()-START)//8]|=1<<(pc()%8)
                    data.extend(block)
            if n==49509:
                # Two blocks and two native skips keep the original four
                # operations between the movement commands, without a stall.
                data.extend(h('4e0150')*2)
                motion.append(pc())
                native(0x28bd,0x28c5)
            if n==49536:
                return
            waits[k].append(pc())
            data.append(0x2c)
    for k in NATIVE:
        first=pc()
        waits[k]=[]
        if k==0x475:
            native(0x28f5,0x28f9)
            emit(49536)
        else:
            native(0x2847,0x2857)
            emit(49492)
            native(0x2875,0x2876)
            emit(49499)
            native(0x289d,0x289e)
            emit(49509)
            data.append(0x24)
            emit(49514)
            data.append(0x24)
            emit(49517)
            native(0x28d9,0x28dd)
            emit(49526)
        events[k]=(first,pc())
        edits.append((s.c.t.c.home.slot(k),s.a.event_direct.SLOT.pack(first&65535,0x53,pc()&65535)))
        data.append(0)
    check(pc()<=STOP,'Lovage allocation')
    edits.extend([(START,bytes(data)),(s.p.BIT+(START-0x53b900)//8,bytes(bits)),
                  (0x67a50a,struct.pack('<H',pc()-1&65535))])
    return dict(events=events,marks=marks,waits=waits,edits=edits,motion=motion)


def build(base):
    return s.c.t.s.t.q.c.yew.join(base,base,event(base)['edits'])
