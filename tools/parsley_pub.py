"""Shared pub conversation and the solo party response."""
from contextlib import closing
import json
import re
import sqlite3
from . import parsley_dialogue as gate, myules_pub as pub, sfc, yew
from .remaster import check

r,a=gate.r,gate.a
ROOT=r.WORK/'parsley-pub'
PARENT='6b9f4364be87c5a7fe85e4754cfb9752a275320850550ec27f302d6b88019575'
SHA='27986117bddc977f338097fe28d7ace76ab969fb1a30c048e727ceaebd2c2eb5'
SOLO="There's nobody here."
REPLY='I make out all right.'
BANTER={
    'male':("Bet you've got an",'endless parade of','customers.'),
    'sarah':('Your customers','must be enchanted','with your wares.'),
    'ellen':('You must be doing','well for yourself.'),
    'catalina':('Keeping busy?',),
    'monica':('How is business?',),
}
PARTS=('male',)*4+('sarah','ellen','catalina','monica')
SLOTS={0xb30:0x535498,0xb33:0x535228,0xb34:0x535158}
PART_CALLS=(0x039,0x0f6,0x49c,0x4cf,0x503,0x59e,0x5ca,0x5ef,0x62e,0x666,0x670,0x6f8,0x6fd,0x713,0xa0a)
CHAT_CALLS=(0x083,0x0f4,0x49a,0x4cd,0x59c,0x5c8,0x5ed,0x6fb,0xa08,0xa0c)
AREAS=((0x535158,0x535400,'772dd4eaa56a02724454fb51f13c56b7d01d65e314e49c4587eab7a89595de1f'),
       (0x535498,0x535640,'7400faf8ef13143c708bd2f1cef944ed46b8bf7c276f7be5ee7a44cce11f775e'))


def parent():
    image=gate.build(gate.parent.read())
    check(r.sha(image)==PARENT,'Unexpected gate parent')
    return image


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("select line,ja_cells,en_cells from messages where line in (16101,16152,16169,16172) order by line").fetchall()
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
    rev['景']=bytes.fromhex('23eb')
    def encode(line):
        return b''.join(rev[c]for c in line)
    ja={n:json.loads(j) for n,j,e in rows}
    en={n:json.loads(e) for n,j,e in rows}
    b=r.rom_bytes()
    check(ja[16101][1:]==['*pause']and en[16101]==[SOLO,'*pause']and
          encode(ja[16101][0])==b[0x3cc6ae:0x3cc6b7] and b[0x3cc6b7]==0x43,'Wrong solo response')
    check(encode(ja[16172][0])==b[0x3cc710:0x3cc718] and en[16172]==[REPLY],'Wrong reply')
    check(ja[16169]==[';？']and en[16169]==[''] and b[0x3cc70d:0x3cc710]==bytes.fromhex('0be0eb')and
          b[0x3cdeb0:0x3cdebd]==bytes.fromhex('33a903c22e33a9462e2ec55d56'),'Different BE0 endings')
    for i,(speaker,lines)in enumerate(BANTER.items()):
        prefix,actual,end=ja[16152][3*i:3*i+3]
        suffix={'male':b[0x3cdeb3:0x3cdeb4],'monica':b[0x3cdeba:0x3cdebd]}.get(speaker,b'')
        check(prefix=='*'+speaker and end=='*end'+speaker and
              encode(actual)==b[0x3cc706:0x3cc70d]+suffix+b'\xeb' and
              en[16152][3*i:3*i+3]==[prefix,' '.join(lines),end],'Different speaker '+speaker)
    return en


def guard(base):
    rom=r.rom_bytes()
    # Anchor actual command pairs. A raw 0B 33 also occurs inside operands.
    spans=list(sfc.event_ranges(rom))
    for expected,pattern in ((PART_CALLS,rb'\x0b\x30\x3c..\x25\x0b\x2d'),
                             (CHAT_CALLS,rb'\x0b\x33(?:\x3c.{7}|\x29)\x0b\x34')):
        check(tuple(n for n,_,lo,hi in spans if re.search(pattern,base[lo:hi],re.S))==expected,
              'Changed shared pub callers')
    check(base[0x5365e6:0x5365f2]==rom[0x3b48f1:0x3b48fd],'Changed Myules dialogue handoff')
    check(base[0x3cc69e:0x3cc718]==rom[0x3cc69e:0x3cc718] and
          r.sha(base[0x3cc69e:0x3cc718])=='2b775aa8641c54a5c72a8a4a7f026d77130a2afcf7fc19e87c5a7bdd511690fc'and
          base[0x3cdeb0:0x3cdebd]==rom[0x3cdeb0:0x3cdebd],'Wrong pub commands')
    for i in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,gate.TABLE+i*5)
        if i in (*SLOTS,0xbe0):
            check((lo,bank,hi)==(0,0,0),'Pub script already claimed')
        check(bank!=0x53 or not any(x<=0x530000+hi and 0x530000+lo<y for x,y,_ in AREAS),
              'Occupied pub slot')
    for x,y,digest in AREAS:
        check(base[x:y]==base[x-0x400000:y-0x400000]==rom[x-0x400000:y-0x400000] and
              r.sha(base[x:y])==digest and not any(base[gate.marker(x):gate.marker(y)]),'Occupied pub range')


def references(base,events):
    """Allow only the original repeated data, map record and dialogue bytes."""
    rom=r.rom_bytes()
    expected={pos+mirror for pos in (0x21992c,0x26e41a,0x381fae,0x3c4d70) for mirror in (0,0x400000)}
    spans=list(events.values())+[(gate.marker(lo),gate.marker(hi))for lo,hi,_ in AREAS]
    hits={m.start()for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x54]))',base,re.S)
          if any(lo<=int.from_bytes(m[1],'little')<=hi for lo,hi in spans)}
    check(hits==expected and all(base[k-8:k+12]==rom[(k%0x400000)-8:(k%0x400000)+12] for k in hits),
          'Different long reference to pub data')


def event(base):
    source()
    guard(base)
    edits=[]
    marks=[]
    events={}
    starts={}
    for ev,start in SLOTS.items():
        data=bytearray()
        def line(text):
            cells=(a.batch.width(text)+15)//16
            check(cells<=8,'Pub overflow '+text)
            for block in a.cartridge.encode_blocks(text,cells,a.batch.FONT,limit=14):
                marks.append(start+len(data))
                data.extend(block)
        if ev==0xb30:
            data.extend(base[0x3cc69e:0x3cc6ae])
            line(SOLO)
            data.extend(bytes.fromhex('4e0150')*2+b'\x43')
        elif ev==0xb34:
            line(REPLY)
            data.extend(bytes.fromhex('4e0150'))
        else:
            data.append(0x28)
            for speaker,code in (('catalina',0x66),('male',0x03),('sarah',0x44),('ellen',0x55),('monica',None)):
                if code is not None:
                    data.extend([0x33,0xa9,code,0x4e,2,0x4e,0])
                pos=len(data)
                starts[speaker]=start+pos
                for j,text in enumerate(BANTER[speaker]):
                    if j:
                        data.append(0x24)
                    line(text)
                if speaker in ('catalina','ellen','sarah'):
                    data.extend(bytes.fromhex('0be0'))
                data.append(0x2e)
                if code is not None:
                    data[pos-1]=len(data)-pos
        limit=start+len(data)
        check(any(x<=start<limit<y for x,y,_ in AREAS),'Script overflow')
        events[ev]=(start,limit)
        edits.extend(((start,bytes(data)+b'\0'),(gate.TABLE+5*ev,a.event_direct.SLOT.pack(start&65535,0x53,limit&65535))))
    references(base,events)
    bits={}
    for pc in marks:
        pos=gate.marker(pc)
        bits[pos]=bits.get(pos,0)|(1<<(pc%8))
    edits.extend((pos,bytes([v]))for pos,v in sorted(bits.items()))
    return dict(events=events,marks=sorted(marks),edits=edits,starts=starts)


def build(base):
    return yew.join(base,base,event(base)['edits'])
