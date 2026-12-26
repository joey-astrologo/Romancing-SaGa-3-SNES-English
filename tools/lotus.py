"""Katarina meets Mikhail and Khalid outside the throne room."""
import json
import re
import sqlite3
import struct
from contextlib import closing
from . import lilac_run as prior, dill_layout, name_entry, sfc, yew
from .remaster import check

r,a,h=prior.q.r,prior.q.engine,bytes.fromhex
ROOT=r.WORK/'lotus-meeting'
LO,HI=0x3b0e78,0x3b0f4b
NATIVE={0x414:(LO,HI)}
SLOT=prior.q.home.slot(0x414)
START,END=0x539018,0x539358
MASK=dill_layout.MASK+(START-dill_layout.START)//8
ACTORS={7:'8791a996',4:'9ba9e5d9',0xfd:'21162166',0x30:'cfd984b0ae'}
PAGES={
    63000:(('Milord!!',),),
    63013:(('Katarina!', 'Are you all right?'),),
    63019:(("Yes, Sire... Who's...?",),),
    63024:(('Ah, him?',),("He's the one and only",'Tornado.')),
    63032:(("I'm Khalid.",'Pleased to meet you.'),),
    63039:(("It's an honor. Glad to",'have you on our side.'),),
    63046:(('Baron Godwin likely has','his rotund posterior on','the throne as we speak!'),),
    63060:(("Let's finish this!",),)
}
RECORDS=list(PAGES)
AREAS=[(START,END,'269a56a91696309dc6e0bb4e3a4bbfc7e2e6404566b2703c23ca8cbb58f9c36f'),
       (0x67e0fc,0x67e100,'3436481009465f9db002cf95e60be5e0f813cd579e479dc9c79170cd4f81ce4e'),
       (0x67e160,0x67e200,'dce3969d05f368820cbeb3d810d0c64f5a60adfb1b7dac3f1f34d27891d1329b'),
       (0x67e320,0x67e660,'8693dae6c660123650807e2781308fb8557f2aa78cf92d52ab0aa3512d60171b'),
       (0x67ee60,0x67ef60,'e1a0b53ae72ec0f587217fda356d2f4fff871c435ee7d2ac6748cc2c9a73e0a0')]


def parent():
    b=(prior.ROOT/'test.sfc').read_bytes()
    check(r.sha(b)==prior.SHA,'Wrong Lilac')
    return b


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line between 63000 and 63066 order by line').fetchall()
        rev=sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev['*member $00']=h('3900')
    check([n for n,j,e in rows]==RECORDS+[63066],'Missing reunion lines')
    refs={}
    for n,j,e in rows:
        raw=b''.join(sfc.control(c)or rev[c]for c in sfc.symbols([s for s in json.loads(j)if not s.startswith(';')]))
        text=''.join(json.loads(e)).replace('*newline',' ')
        if n==63066:
            check(text=='*pause'and raw==base[0x3b0f2b:0x3b0f2c]==h('2c'),'Missing last pause')
            continue
        for token,name in [('*member $00','Katarina'),('*NPCname $04','Khalid'),('*NPCname $FD','Baron'),('*NPCname $30','Godwin')]:
            text=text.replace(token,name)
        check(base.count(raw,LO,HI)==1 and [' '.join(s.split())for s in text.strip().removesuffix('*pause').split('*pause')]==
              [' '.join(lines)for lines in PAGES[n]],'Different reunion line '+str(n))
        at=base.index(raw,LO,HI)
        refs[n]=at,at+len(raw)
    return refs


def guard(b):
    stock=r.rom_bytes()
    check(b[LO:HI]==stock[LO:HI]and b[SLOT:SLOT+5]==bytes(5)and tuple(sfc.event_ranges(stock))[0x414][2:]==(LO,HI),
          'Changed reunion')
    check(b[0x5d6020:0x5d6024]==h('5c1f5841')and b[0x5dcf30:0x5dcf32]==h('6098')and
          r.sha(b[0x67a220:0x67a340])=='1235dbe9dc3dc49cb9ac1df224b7a7a1dce0a3d6158254d377da7cd2043f74b4'and
          r.sha(b[0x67e080:0x67e0fb])=='5c095e13158034924aee19a8cd1b96a88539deb99999e88825ec816623f6a219'and
          not any(b[MASK:MASK+(END-START)//8]),'Changed reunion readers')
    for k,raw in ACTORS.items():
        check(b[0x3d1480+8*k:0x3d1488+8*k]==h(raw).ljust(8,b'P'),'Different reunion name')
    for lo,hi,sha in AREAS:
        check(b[lo:hi]==stock[lo-0x400000:hi-0x400000]and r.sha(b[lo:hi])==sha,'Occupied reunion area')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67]))',b,re.S):
        check(not any(l<=int.from_bytes(m[1],'little')<z for l,z,_ in AREAS),'Long reference '+hex(m.start()))
    for i in range(3072):
        lo,k,hi=a.event_direct.SLOT.unpack_from(b,prior.q.home.slot(i))
        check((k<<16|hi)<START or (k<<16|lo)>=END,'Reunion overlap')


def event(base):
    guard(base)
    data,table=bytearray(),bytearray()
    bits=bytearray((END-START)//8)
    marks,calls,waits,masks=[],{},[],[]
    def pc():
        return START+len(data)
    def block(v):
        marks.append(pc())
        bits[len(data)//8]|=1<<(len(data)%8)
        data.extend(v)
    def emit(line):
        count=(a.batch.width(line)+15)//16
        blocks=list(a.cartridge.encode_blocks(line,count,a.batch.FONT,limit=9))
        actors={'Katarina!':(7,), "I'm Khalid.":(4,), 'Baron Godwin likely has':(0xfd,0x30)}.get(line)
        if not actors:
            for v in blocks:
                block(v)
            return
        player=actors==(7,)
        if player:
            start=len(data)
            data.extend(h('4f5c070000'))
        shape=a.name_window.default_masks(line,a.batch.FONT,count)
        first=0
        for k in actors:
            raw=h(ACTORS[k])
            size=2 if k==0xfd else len(raw)
            payload=shape[64*first:64*(first+size)]
            if k==0xfd:
                payload=bytes(64)+payload[:64]+bytes(64)+payload[64:]
            addr={7:0x67e320,4:0x67e420,0x30:0x67e520,0xfd:0x67ee60}[k]
            masks.append((addr,payload))
            data.extend([0x39,0]if player else[0x4a,k])
            calls[pc()]=k
            table.extend(struct.pack('<HHH2s2s',pc()%65536,addr%65536,0xd56d+len(raw),raw[:2],raw[-2:]))
            first+=size
        for v in blocks[first:]:
            block(v)
        if player:
            data.extend(h('4e00'))
            branch=len(data)
            data[start+3:start+5]=bytes([branch-start-5])*2
            for i in range((a.batch.width('WWWWWWWW!')+15)//16):
                block(bytes([0x50+i,0xff,0xfe,128+tuple(a.batch.FONT).index('!')]))
            data[branch-1]=len(data)-branch
    cursor=LO
    for n,(begin,end)in source(base).items():
        data.extend(base[cursor:begin])
        if n in (63000,63060):
            data.append(0x24)
        if n==63060:
            data.append(0x50)
        if n in (63039,63046):
            data.extend(h('4f40'))
        for j,lines in enumerate(PAGES[n]):
            for row,line in enumerate(lines):
                if row or j:
                    data.append(0x24)
                emit('   '+line if n==63060 else line)
            if n not in (63000,63060):
                waits.append(pc())
                data.append(0x2c)
        if n in (63000,63060):
            data.extend(h('4e0150')*(6 if n==63000 else 1))
        cursor=end
    check(base[cursor:cursor+11]==h('4000040b394000050b392c'),'Party commands differ')
    waits.append(pc()+10)
    data.extend(base[cursor:HI])
    limit=pc()
    code=name_entry.assemble('lotus')
    check(limit<END and len(code)<=112 and len(table)==40 and len(marks)==len(set(marks)),'Reunion overflow')
    edits=[(SLOT,a.event_direct.SLOT.pack(START%65536,0x53,limit%65536)),(START,bytes(data)),(MASK,bytes(bits)),
           (0x5d6020,h('5c20a267')),(0x67e087,h('74')),(0x67e0fc,h('4c90e1')),
           (0x67e160,bytes(table)+struct.pack('<H',limit%65536)),(0x67e190,code),*masks]
    return dict(events={0x414:(START,limit)},edits=edits,marks=marks,calls=calls,waits=waits)


def build(base):
    return yew.join(base,base,event(base)['edits'])
