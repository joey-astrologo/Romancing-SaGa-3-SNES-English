"""Katarina's locked palace doors and the three Loanne guard responses."""
from contextlib import closing
import json
import re
import sqlite3
from . import yew,mallow_check as prior
from .remaster import check

m=prior.m
r,h,s,p=m.r,m.h,m.s,m.p
ROOT=r.WORK/'clover-palace'
PARENT=prior.SHA
NATIVE={0x402:(0x3b08fa,0x3b090a),0x415:(0x3b0f4b,0x3b0f59),
        0x416:(0x3b0f59,0x3b0f65),0x417:(0x3b0f65,0x3b0f70)}
RECORDS=[62420,63087,63094,63099]
LINES={0x402:('Hmm... It seems','to be locked.'),0x415:('Long live the marquis!',),
       0x416:('Fight with honor, cowards!',),0x417:('Somebody...','...anybody...help!')}
START,STOP=0x53ac38,0x53ad00
READERS=((0x6ac000,0x6ac2ec,'07a84e657b89d3cb94a976860fe96afa91c818dc3ac8624563aa65e19d3f1a72'),
         (0x6ac300,0x6ac340,'fc8f106381e68be6d6e9e43b37e63ea901f03367c3ac3e477bf56bbbf996498c'),
         (0x5d1000,0x5d1034,'291262c677d518a4e5d8c7c6a615c0e632a7af9223866f0d0fd4ac2b7aba4653'),
         (0x5d3000,0x5d3180,'3cfadc37f9f4ea279c0fc839bfa8312ffaaa481e418023cb03f452f3f081be20'))


def parent():
    cart=(prior.ROOT/'test.sfc').read_bytes()
    check(r.sha(cart)==PARENT,'Wrong Mallow')
    return cart


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (?,?,?,?) order by line',RECORDS).fetchall()
        rev=s.c.t.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check([n for n,_,_ in rows]==RECORDS,'Missing palace record')
    for k,(n,j,e)in zip(NATIVE,rows):
        raw=b''.join(s.c.t.sfc.control(x)or rev[x]for x in s.c.t.sfc.symbols(json.loads(j)))
        prefix=h('4d4f2428'if k==0x402 else '4d')
        words=''.join(' 'if x=='*newline'else x for x in json.loads(e)).strip()
        check(base[slice(*NATIVE[k])]==prefix+raw and words==' '.join(LINES[k]),'Different palace line '+str(n))


def guard(base):
    stock=r.rom_bytes()
    check(all(r.sha(base[lo:hi])==digest for lo,hi,digest in READERS),'Changed text reader')
    check(r.sha(base[START:STOP])=='5514081723acff69e8740f407a1975230ebd2d44f08171daaf50fbde820f4df6' and
          base[START:STOP]==base[START-0x400000:STOP-0x400000]==stock[START-0x400000:STOP-0x400000],
          'Occupied palace area')
    check(not any(base[p.TABLE+(START-p.LOW)//8:p.TABLE+(STOP-p.LOW)//8]),'Occupied palace marker')
    for k,(lo,hi)in NATIVE.items():
        slot=s.c.t.c.home.slot(k)
        check(base[lo:hi]==stock[lo:hi] and base[slot:slot+5]==bytes(5),'Occupied palace event')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x53))',base,re.S):
        check(not START<=int.from_bytes(match[1],'little')<STOP,'Occupied palace reference')
    for n in range(3072):
        a,bank,z=s.a.event_direct.SLOT.unpack_from(base,s.c.t.c.home.slot(n))
        check((bank<<16|z)<START or (bank<<16|a)>=STOP,'Event overlap')


def event(base):
    guard(base)
    source(base)
    data=bytearray()
    bits=bytearray((STOP-START)//8)
    edits,events,marks=[],{},[]
    for k,(lo,_)in NATIVE.items():
        start=START+len(data)
        data.extend(base[lo:lo+(4 if k in (0x402,0x415)else 1)])
        for i,line in enumerate(LINES[k]):
            if i:
                data.append(0x24)
            count=(s.a.batch.width(line)+15)//16
            for block in s.a.cartridge.encode_blocks(line,count,s.a.batch.FONT,limit=9 if k==0x416 else 8):
                check(START+len(data)+len(block)<STOP,'Palace text overflow')
                marks.append(START+len(data))
                bits[len(data)//8]|=1<<(len(data)%8)
                data.extend(block)
        end=START+len(data)
        events[k]=(start,end)
        edits.append((s.c.t.c.home.slot(k),s.a.event_direct.SLOT.pack(start%65536,0x53,end%65536)))
        data.append(0)
    edits.extend([(START,bytes(data)),(p.TABLE+(START-p.LOW)//8,bytes(bits))])
    return dict(edits=edits,events=events,marks=marks)


def build(base):
    return yew.join(base,base,event(base)['edits'])
