"""Sarah and Thomas in the kitchen, event 84B."""
import json
import re
import sqlite3
import struct
import sys
from contextlib import closing
from unittest.mock import patch
from . import basil as b, name_entry, tavern_84c as tav
from .remaster import check

r,a,road=b.r,b.sinon.a,b.road
ROOT=r.WORK/'thyme-kitchen'
START,END=0x538400,0x538a10
MASK=0x5d6200
SLOT=b.sinon.g.f.TABLE+5*0x84b
JP=(6898,6959,6989,7019,7049,7108,7168)
EN=(6899,6939,6989,7019,7035,7060,7085,7109,7169)
SHOTS=EN+(7220,)
AREAS={START:(END,'dddc99d0705031ac153340748d7b23a5bcd1c415e4d00553fc82e0d792aa5aa9'),
       0x5d5fb0:(0x5d66d0,'5844dac574b6d4ce0af69b199b544f6df9bf77ad17f63cfec2de0f0e11741218')}
LO,HI=0x3c1b63,0x3c1c67
NATIVE='50de866b5d094b01cdb891b12b7811805b4c5199e112fe36d500d64d7ec65782'


def tape(buttons=EN):
    data=bytearray(b.sinon.tape('english'))

    data[6899:7173]=bytes([255])*274
    for frame in buttons:
        data[frame:frame+4]=bytes([road.core.A])*4
    return bytes(data)


def run(path,image,*,buttons=EN,points=SHOTS,mode='kitchen',state=''):
    road.g.h._capture(path,image,r.sha(image),mode,json.dumps(buttons),json.dumps(points),str(state),
                      module='tools.thyme_kitchen')


def worker(digest,mode,buttons,points,state):
    keys=tape(json.loads(buttons)) if json.loads(buttons) else b.sinon.tape('english')
    shots=tuple(json.loads(points))
    windows={'kitchen':(6485,max(shots)),'save':(6485,7220),'start':(0,max(shots))}
    with patch.object(road,'SHOTS',shots),patch.dict(road.WINDOWS,windows),patch.object(road,'readable',return_value=keys):
        road.worker(digest,'read-'+mode,state)


if __name__=='__main__':
    worker(*sys.argv[1:])

PAGES={
    59928:(('Thomas,','you really can do',"everything, can't you?"),),
    59978:(("Well, it's tradition for the men in the",'Bent family to be raised multi-talented.'),
           ("We don't believe in making the women",'cook and clean while we go out',
            'winning glory on the field of battle.'),
           ('My grandfather really','drilled that notion into me.')),
    59993:(('Drilled?',),("Surely there's a nicer",'word you can use.')),
    60008:(("Well, it's the truth.",),('He is legitimately','terrifying.')),
    60021:(('I wonder how',"Julian's doing..."),)
}


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute('select line,label,ja_cells,en_cells from messages where line between 59928 and 60021 order by line').fetchall()
        rev=tav.sfc.reverse({bytes.fromhex(code):glyph for code,glyph in db.execute('SELECT code,glyph FROM glyphs')})
    # These two glyph matches are local to the Bent family line. The
    # reviewed event and source hashes guard against using them elsewhere.
    rev.update({'統':bytes.fromhex('2297'),'一':bytes.fromhex('e5')})
    original=r.rom_bytes()
    def encode(cells):
        return b''.join(tav.sfc.control(c)or rev[c] for c in tav.sfc.symbols(cells))
    ja={line:json.loads(raw) for line,_,raw,_ in rows}
    first=ja[59928]
    # Both branches join before the particle. Steam breaks the Thomas
    # variant once more. The cartridge skips over the two-byte nickname.
    lead=encode(first[1:first.index('*endthomas')]+['*pause']).replace(b'\x24',b'',1)
    nick=encode(first[first.index('*sarah')+1:first.index('*endsarah')]+['*pause'])
    check(lead==original[0x3c1b7d:0x3c1b7f]+original[0x3c1b83:0x3c1b93] and
          nick==original[0x3c1b81:0x3c1b93],'Wrong kitchen name fork')
    tradition=encode(ja[59978]).replace(bytes.fromhex('24e52123'),bytes.fromhex('e52123'))
    check(tradition==original[0x3c1ba9:0x3c1bf9],'Wrong family reply')
    for key,lo,hi in [(59975,0x1ba2,0x1ba4),(59977,0x1ba6,0x1ba9),(59993,0x1bfa,0x1c18),
                      (60008,0x1c2a,0x1c3e),(60021,0x1c52,0x1c61)]:
        raw=encode(ja[key])
        if key==59993:
            raw=raw.replace(b'\x24',b'')
        check(raw==original[0x3c0000+lo:0x3c0000+hi],f'Wrong Japanese kitchen text at {key}')
    check(r.sha(json.dumps(rows).encode())=='7cd4618c535e6febd0c302e6ca40a88d0ee74db8ab650cb03615b809828ffe4d',
          'Changed kitchen alignment')
    for key,_,_,en in rows:
        cells=[x for x in json.loads(en) if x]
        if key in (59975,59977):
            check(not cells,'New family name text')
            continue
        if key==59928:
            check(cells[5]==' '.join(PAGES[key][0]).replace('Thomas','Tom'),'Wrong Tom branch')
            cells=cells[1:3]+cells[-1:]
        sentence=''.join(cells).replace('*newline',' ').replace('*NPCname $03','Thomas').replace('*NPCname $00','Julian')
        check([' '.join(v.split())for v in sentence.split('*pause')]==[' '.join(v)for v in PAGES[key]]+[''],
              f'Kitchen text differs at {key}')


def guard(base):
    original=r.rom_bytes()
    check(r.sha(base[LO:HI])==NATIVE and base[LO:HI]==original[LO:HI] and base[SLOT:SLOT+5]==bytes(5),
          'Unexpected kitchen status')
    for start,(end,digest) in AREAS.items():
        check(r.sha(base[start:end])==digest and base[start:end]==original[start-0x400000:end-0x400000],
              'Occupied kitchen mirror')
    for k in range(3072):
        left,bank,right=a.event_direct.SLOT.unpack_from(base,b.sinon.g.f.TABLE+5*k)
        check(not bank or all(((bank<<16)|left)>=hi or ((bank<<16)|right)<lo for lo,(hi,_)in AREAS.items()),
              'Prior event occupies kitchen allocation')
    for image in (original,base):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x5d]))',image,re.S):
            dest=int.from_bytes(m[1],'little')
            check(not any(lo<=dest<hi for lo,(hi,_) in AREAS.items()),'Possible reference into kitchen data')


def event(base):
    guard(base)
    source()
    data=bytearray()
    faces=bytearray()
    names,marks,pauses=[],[],[]
    def pc():
        return START+len(data)
    def emit(text):
        cells=b.sinon.castle.encode(text)
        if text in ('Thomas,',"Julian's doing..."):
            actor=3 if text=='Thomas,' else 0
            raw=bytes.fromhex(tav.TOKENS[actor][1])
            pos=0x3d1480+8*actor
            check(base[pos:pos+5]==raw+b'P','Changed native name')
            data.extend((0x4a,actor))
            names.append(struct.pack('<H',pc()&65535)+raw)
            faces.extend(a.name_window.default_masks(text,a.batch.FONT,max(4,len(cells)))[:256])
            cells=cells[4:]
        for cell in cells:
            marks.append(pc())
            data.extend(cell)
    def wait():
        pauses.append(pc())
        data.append(0x2c)
    data.extend(base[LO:0x3c1b7c])
    branch=len(data)
    data.append(0)
    emit('Thomas,')
    data.append(0x4e)
    short=len(data)
    data.append(0)
    data[branch]=len(data)-branch-1
    emit('Tom,')
    data[short]=len(data)-short-1
    for row in PAGES[59928][0][1:]:
        data.append(0x24)
        emit(row)
    wait()
    # The Japanese pronoun / surname fork has a single shared English sentence.
    spans={59978:(0x1b93,0x1b9b),59993:(0x1bf9,0x1bfa),60008:(0x1c18,0x1c2a),60021:(0x1c3e,0x1c52)}
    for line,(lo,hi) in spans.items():
        data.extend(base[0x3c0000+lo:0x3c0000+hi])
        for page,rows in enumerate(PAGES[line]):
            for j,text in enumerate(rows):
                if j or page:
                    data.append(0x24)
                check(a.batch.width(text)<=(208 if line==59978 else 128),'Kitchen overflow')
                emit(text)
            wait()
    data.extend(base[0x3c1c61:HI])
    limit=pc()
    check(limit<END and len(pauses)==9 and len(faces)==512,'Invalid kitchen layout')
    mask=bytearray((END-START)//8)
    for v in marks:
        i,k=divmod(v-START,8)
        mask[i]|=1<<k
    code=name_entry.assemble('thyme_kitchen')
    check(len(code)<=256,'Kitchen ASM too large')
    edits=[(SLOT,b.sinon.castle.slot_data(START,limit)),(START,bytes(data)+b'\0'),(MASK,bytes(mask)),
           (0x5d6000,code),(0x5d6100,struct.pack('<H',limit&65535)+b''.join(names)),(0x5d6300,bytes(faces))]
    for at,old,new in [(0x5d1003,'9024','902f'),(0x5d1034,'00000000','5c00605d'),
                       (0x5d3068,'5c2a2154','5c40605d'),(0x5d30ed,'5cc087ef','5cc0605d')]:
        check(base[at:at+4][:len(bytes.fromhex(old))]==bytes.fromhex(old),f'Wrong prior hook {at:X}')
        edits.append((at,bytes.fromhex(new)))
    return dict(events={0x84b:(START,limit)},marks=marks,pauses=pauses,edits=edits)


def build(base):
    return b.q.a.join(base,base,event(base)['edits'])
