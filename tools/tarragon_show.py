"""Myules Show of Wonders. The eight reactions after opening the birdcage."""
from contextlib import closing
import json
import re
import sqlite3

from . import tarragon_myules as t
from .remaster import check

r,a,sfc=t.r,t.cry.a,t.cry.sfc
ROOT=r.WORK/'tarragon-show'
START,STOP=0x53d468,0x53d6f8
BIT,END=t.cry.marker(START),t.cry.marker(STOP)
LIMIT=0x67a50a
NATIVE={0x902:(0x3c56a6,0x3c56db),0xbc5:(0x3cdcf9,0x3cdd16),0xbc6:(0x3cdd16,0x3cdd1b)}
NAMES=('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')
ROLES=('julian','thomas','mikhail','khalid','sarah','ellen','catalina','monica')
LINES=(
    ('Wha? It just flew','away... A "hello"', "would've been nice."),
    ('Oh... It left without','so much as a word.'),
    ('How rude to fly off','without a word.'),
    ("Must've been","in a hurry."),
    ('It left without','saying anything.'),
    ("Bit rude, just flyin'",'off like that.'),
    ('It just flew off','without a word.'),
    ("That's a bit sad...",'It left without','saying anything.'),
)
h=bytes.fromhex


def source():
    b=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        row=db.execute('select line,label,ja_cells,en_cells from messages where line=18644').fetchone()
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check(row[:2]==(18644,'circs30') and
          r.sha(json.dumps(row).encode())=='a850ac56373556870d81e4212f736ed57e11aa83a5211565b97fdaa1be04f686',
          'Changed Steam record')
    records=list(sfc.event_ranges(b))
    check({n:records[n][2:] for n in NATIVE}==NATIVE and
          r.sha(b[0x3c56a6:0x3c56db])=='0e8b04ae022a4b1147cb47057934b802622eae7406696048595e6b4ff6e7f05d'
          and b[0x3cdcf9:0x3cdd1b]==h('ee8133a9330bc6635c6e816033a900c12e33a912652e33a956752e7b2e616e816065'),
          'Different native speakers')
    for op,caller in [(h('0bc5'),0x902),(h('0bc6'),0xbc5)]:
        check([n for n,_,l,u in records if op in b[l:u]]==[caller],'Unexpected caller')
    jp,en=map(json.loads,row[2:])
    for k,actor in enumerate(ROLES):
        def chunk(seq):
            return seq[seq.index('*'+actor)+1:seq.index('*end'+actor)]
        text=chunk(en)
        check(text[-1]=='*pause'and ' '.join(x for x in text[:-1]if x!='*newline')==' '.join(LINES[k]),
              'Changed Steam words '+actor)
        # BC5 emits 行っ. Khalid's conditional BC6 tail supplies ちまったな.
        raw=b[0x3c56be:0x3c56c5]+b[0x3cdcf9:0x3cdcfb]
        if k==3:
            raw+=b[0x3cdd16:0x3cdd1b]
        else:
            end=(0x3cdd08,0x3cdd0d,0x3cdd0d,None,0x3cdd14,0x3cdd12,0x3cdd12,0x3cdd14)[k]
            raw+=b[0x3cdd00:0x3cdd05]+b[end:end+1]
        packed=b''.join(sfc.control(c)or rev[c] for c in sfc.symbols(chunk(jp)))
        check(packed==raw+b[0x3c56c7:0x3c56c8],'Different SFC match '+actor)
    return b


def slot(n):
    return 0x410000+5*n


def guard(base):
    org=source()
    check(len(base)==0x800000 and all(base[l:u]==org[l:u] and base[slot(n):slot(n)+5]==bytes(5)
          for n,(l,u)in NATIVE.items()),'Different Show of Wonders script or routing')
    check(base[START:STOP]==base[START-0x400000:STOP-0x400000]==org[START-0x400000:STOP-0x400000] and
          r.sha(base[START:STOP])=='0d9a287d93600ef04ce6ad29e447826322ae6029d8a662d3772a156f2b17e0c0'
          and base[0x67a205:0x67a209]==h('cf0aa567') and base[LIMIT:LIMIT+4]==h('63d496d3') and
          base[slot(0x413):slot(0x413)+5]==h('97d35363d4') and
          not any(base[BIT-1:END+1]),'Occupied allocation or changed guard')
    for i in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,slot(i))
        check(bank!=0x53 or hi<START%65536 or lo>=STOP%65536,'Overlapping script')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67]))',base,re.S):
        pc=int.from_bytes(m[1],'little')
        check(not(START<=pc<STOP or BIT<=pc<END),'Reference to Show of Wonders space')


def event(base):
    guard(base)
    data,bits=bytearray(),bytearray(END-BIT)
    marks,events,roles,edits=[],{},{},[]
    def pc():
        return START+len(data)
    def finish(n,begin):
        events[n]=(begin,pc())
        edits.append((slot(n),a.event_direct.SLOT.pack(begin&65535,0x53,pc()&65535)))
        data.append(0)
    def emit(k):
        first=len(marks)
        for j,line in enumerate(LINES[k]):
            if j:
                data.append(0x24)
            count=(a.batch.width(line)+15)//16
            check(0<count<=8,'Long final row '+line)
            for block in a.cartridge.encode_blocks(line,count,a.batch.FONT,limit=8):
                marks.append(pc())
                data.extend(block)
        roles[k]=marks[first:]
    # Keep the speaker anchor, cage animation, nested call and return effects.
    data.extend(base[0x3c56a6:0x3c56be]+base[0x3c56c5:0x3c56c7]+base[0x3c56c8:0x3c56db])
    finish(0x902,START)
    begin=pc()
    # Each non-matching 33 skips one instruction. This dispatch order
    # aligns the final flag writes with Japanese on the six shorter roles.
    jumps={}
    def branch(condition,target):
        data.extend([0x33,0xa9,condition,0x4e,0])
        jumps[target]=len(data)
    def label(target):
        after=jumps.pop(target)
        check(0<len(data)-after<256,'Show branch too far')
        data[after-1]=len(data)-after
    branch(0x16,'short')
    branch(0x77,7)
    emit(0)
    data.append(0x2e)
    label(7)
    emit(7)
    data.append(0x2e)
    label('short')
    branch(0x11,1)
    branch(0x22,2)
    data.extend(base[0x3cdcfb:0x3cdd00])
    branch(0x55,5)
    branch(0x44,4)
    for k in (6,5,4,1,2):
        if k!=6:
            label(k)
        emit(k)
        data.append(0x2e)
    check(not jumps,'Missing role')
    finish(0xbc5,begin)
    begin=pc()
    data.extend(h('4e0150'))
    emit(3)
    finish(0xbc6,begin)
    check(pc()<=STOP,'Cage too large')
    for pos in marks:
        bits[t.cry.marker(pos)-BIT]|=1<<(pos%8)
    edits.extend([(START,bytes(data)),(BIT,bytes(bits)),(LIMIT,(events[0xbc6][1]&65535).to_bytes(2,'little'))])
    return dict(events=events,marks=marks,roles=roles,edits=edits)


def build(base):
    return t.cry.yew.join(base,base,event(base)['edits'])
