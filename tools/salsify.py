"""Seated throne dialogue in event 908 and room for ordinary text in bank 53."""
from contextlib import closing
import json
import re
import sqlite3
from . import yew,cress_check as prior
from .remaster import check

c=prior.c
r,s,h=c.r,c.s,c.c.h
PARENT=prior.SHA
ROOT=r.WORK/'salsify-throne'
NATIVE={0x908:(0x3c576a,0x3c57aa)}
LINE='So this is the throne.'
REPLIES=("It's quite comfortable.","It's quite comfortable.","It's quite comfortable.",
         "I could get used to this.","It's pretty comfy.","Not too shabby.","It's pretty comfy.","It's pretty comfy.")
RECORDS=[53547,53553]
LOW,OLD,HIGH=0x539c00,0x53a7b0,0x53b360
TABLE=0x6ac000
START,STOP=0x53a8e8,0x53aa00
AREAS=((START,STOP,'2db37c98bc92d2f16de4b880a436f196ea2d423e51e4c1bd9269e4804d9c9a95'),
       (TABLE,TABLE+0x300,'64b6b52282e336d5eaaed2118e474ca3316ae23dacadf8f9a238bdca1eb97c91'))


def parent():
    base=(prior.ROOT/'test.sfc').read_bytes()
    check(r.sha(base)==PARENT,'Wrong Cress')
    return base


def source(base):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('select line,ja_cells,en_cells from messages where line in (?,?) order by line',RECORDS).fetchall()
        rev=s.c.t.sfc.reverse({h(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check([n for n,_,_ in rows]==RECORDS,'Missing throne text')
    for (n,j,e),(lo,hi)in zip(rows,((0x3c577f,0x3c578a),(0x3c5794,0x3c57a1))):
        jp=s.c.t.sfc.symbols([x for x in json.loads(j)if x])
        raw=b''.join(s.c.t.sfc.control(x)or rev[x]for x in jp)
        check(raw==base[lo:hi],'Changed Japanese text '+str(n))
        text=[x for x in json.loads(e)if x]
        if n==53547:
            check(text==[LINE,'*pause','*newline'],'Wrong throne opening')
        else:
            check(text[-1]=='*pause'and len(text)==25,'Missing reply')
            for role,actor in enumerate(s.c.t.show.ROLES):
                i=text.index('*'+actor)
                check(text[i+1:i+3]==[REPLIES[role],'*end'+actor],'Wrong throne voice '+actor)


def guard(base):
    stock=r.rom_bytes()
    a,z=NATIVE[0x908]
    slot=s.c.t.c.home.slot(0x908)
    check(base[slot:slot+5]==bytes(5)and base[a:z]==stock[a:z]and
          r.sha(base[a:z])=='3665e8d2478a61e2a392cada2763a225a6e91cb65f36635b654f8c1a3ed63407','Changed 908')
    check(r.sha(base[0x5d1000:0x5d1034])=='ffebd8647a9255771a86f30286607c3deee6aae26834f80bc3c14677628b9d90'
          and base.count(h('00115d'))==1 and r.sha(base[0x5d1100:0x5d1276])==
          '7aca3b06aa36d8dc8cdda3a576519296a51e52156bc36236a655f6ebc3fb209b','Changed bitmap reader')
    for lo,hi,digest in AREAS:
        check(r.sha(base[lo:hi])==digest and base[lo:hi]==base[lo-0x400000:hi-0x400000]==
              stock[lo-0x400000:hi-0x400000],'Occupied throne region')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x6a]))',base,re.S):
        check(all(not lo<=int.from_bytes(m[1],'little')<hi for lo,hi,_ in AREAS),'Occupied throne reference')
    for n in range(3072):
        lo,bank,hi=s.a.event_direct.SLOT.unpack_from(base,s.c.t.c.home.slot(n))
        check(all((bank<<16|hi)<a or (bank<<16|lo)>=z for a,z,_ in AREAS),'Event overlap')


def event(base):
    guard(base)
    source(base)
    bits=bytearray((HIGH-LOW)//8)
    bits[:(OLD-LOW)//8]=base[0x5d1100:0x5d1276]
    data=bytearray(base[0x3c576a:0x3c577f])
    marks=[]
    def pc():
        return START+len(data)
    def emit(line):
        count=(s.a.batch.width(line)+15)//16
        check(count<=8,'Throne reply too long')
        for block in s.a.cartridge.encode_blocks(line,count,s.a.batch.FONT,limit=8):
            marks.append(pc())
            bits[(pc()-LOW)//8]|=1<<(pc()%8)
            data.extend(block)
    emit(LINE)
    first=pc()
    data.extend(base[0x3c5788:0x3c5794])
    jumps={}
    for role in (3,4,5,6,7):
        data.extend([0x33,0xa9,role*17,0x4e,0])
        jumps[role]=len(data)
    starts,exits={},[]
    for role in (0,4,5,3):
        starts[REPLIES[role]]=pc()
        emit(REPLIES[role])
        if role!=3:
            data.extend(h('4e00'))
            exits.append(len(data))
    for role,offset in jumps.items():
        data[offset-1]=starts[REPLIES[role]]-START-offset
    for offset in exits:
        data[offset-1]=len(data)-offset
    second=pc()
    data.extend(base[0x3c57a0:0x3c57aa])
    check(pc()<STOP,'Throne overflow')
    edits=[(0x5d1006,h('60b3')),(0x5d1021,TABLE.to_bytes(3,'little')),(TABLE,bytes(bits)),
           (s.c.t.c.home.slot(0x908),s.a.event_direct.SLOT.pack(START&65535,0x53,pc()&65535)),
           (START,bytes(data)+b'\0')]
    return dict(edits=edits,marks=marks,events={0x908:(START,pc())},waits=(first,second),starts=starts)


def build(base):
    return yew.join(base,base,event(base)['edits'])
