"""Shared dismissal list with live party names and Tatyana's refusal."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import parsley_pub as p, rosemary, name_entry, latin
from .remaster import check

a,r=p.a,p.r
ROOT=r.WORK/'tarragon-party'
PARENT='d621d2ee3397d213145a8dd2c942b6c1f6072f9e0ce4634057181b17ee3cccc0'
SLOTS={0xb2d:0x5354d8,0xb32:0x535360}
CANCEL='On second thought...'
REFUSALS={16132:('    Not in your','  wildest dreams!'),16139:('     I insist on','       staying.'),
          16146:('       No way!',)}
AREAS=((0x535360,0x5353f8,'3dc7cbbd6674e1aa9afdd9934a7b26ab75f79e3cf23d9c742cde4e015e0940cb'),
       (0x5354d8,0x535538,'3e01cb7ca12812d7bbea81ccb959f7ccb790d2558f1f3e8a04e9eb7003bfd182'),
       (0x691000,0x691800,'11b7824ef5cdb827fd76ad7927667961e909bbf44ec75e806f07a92c48292f3f'),
       (0x691b80,0x692200,'3012813940cba6fddcd6e23814606e96735f974547ec1ca4859fa5a4b30b4b56'),
       (0x6923a0,0x692b00,'82cc9b44f6a04800942f1c78caa7f0927eec7a764a02f77ce28c219098dd6a71'),
       (0x692b40,0x693300,'c3df9cc58f13e631d5758cea9583b4e4bc220d27aa4c8b3deaf84195f261f375'),
       (0x693bc0,0x694980,'0d23e96c66b431f18cf302e1ab8e785f9b63d078ab01541c78c5a73ba679ddef'))


def parent():
    cart=p.build(rosemary.read())
    check(r.sha(cart)==PARENT,'Wrong pub base')
    return cart


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows={n:(json.loads(j),json.loads(e))for n,j,e in db.execute(
            "select line,ja_cells,en_cells from messages where line between 16008 and 16146")}
        rev=p.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
        names=db.execute("select slot,raw,unity_en from slots where category='characters' and slot<42 order by slot").fetchall()
    b=r.rom_bytes()
    for n,text,addr in ((16008,CANCEL,0x3cc600),(16132,REFUSALS[16132],0x3cc6e4),
                        (16139,REFUSALS[16139],0x3cc6f2),(16146,REFUSALS[16146],0x3cc700)):
        ja,en=rows[n]
        raw=b''.join(rev[c]for c in ja[0])
        check(b[addr:addr+len(raw)]==raw and en==[text if n==16008 else ' '.join(s.strip()for s in text)],
              f'Wrong Steam match {n}')
    for j in range(5):
        z=0x3cc63f+j*9
        check(rows[16035+5*j]==([f'*member ${j+1:02}','*newline'],)*2 and
              b[z:z+3]==bytes([0x39,j+1,0x24]),'Different member command')
    check(r.sha(repr(names).encode())=='6128a5cf90781018b1e47a53273c13dc2a6160a77e82073314e7f02eca04d3d3'
          and len(names)==42 and all(i==slot and b[0x3d1480+8*i:0x3d1488+8*i]==raw
          for i,(slot,raw,_)in enumerate(names)),'Different member table')
    return names


def masks():
    table=bytearray()
    areas=[(x,y)for x,y,_ in AREAS[3:]]
    edits=[]
    index=0
    pos=areas[0][0]
    for slot,raw,name in source():
        n=(a.batch.width(name)+15)//16
        glyphs=a.name_window.default_masks(name,a.batch.FONT,n)
        if pos+len(glyphs)>areas[index][1]:
            index+=1
            check(index<len(areas),'Out of pub masks')
            pos=areas[index][0]
        edits.append((pos,glyphs))
        table.extend(raw+struct.pack('<4H',pos&65535,0xd56d+len(raw.rstrip(b'P')),n,0))
        pos+=len(glyphs)
    code=name_entry.assemble('rosemary_pub_names')
    check(len(code)==404 and len(table)==42*16,'Bad pub name code')
    return [(0x691000,code),(0x691200,bytes(table)),*edits]


def guard(base):
    rom=r.rom_bytes()
    for lo,hi,digest in AREAS:
        check(r.sha(base[lo:hi])==digest and
              base[lo:hi]==base[lo-0x400000:hi-0x400000]==rom[lo-0x400000:hi-0x400000],
              'Occupied member data')
    for lo,hi,digest in ((0x3cc5fd,0x3cc666,'802363c6d9357f908b120672182f4ea53e11793949c86823c5edc6fa36bff9a6'),
                         (0x3cc6b8,0x3cc705,'f1ab8fdcb76790a986dfe83c6f838c8c6a9d9b03dc5787fcc4984f7b884fed4b'),
                         (0x537a10,0x537a32,'f79f36c22ac4cc83cf0cabfc01943b05f96fd888610cf34f1712cb7922a7a54c'),
                         (0x3d1480,0x3d15d0,'ca868c6f31e684f41b7b77042e34bd1862d59885d4df223e1d5e319c550f4051')):
        check(r.sha(base[lo:hi])==digest,'Changed party script or name fallback')
    for n in range(3072):
        start,bank,end=a.event_direct.SLOT.unpack_from(base,p.gate.TABLE+5*n)
        if n in (*SLOTS,0xb2e,0xb31):
            check((start,bank,end)==(0,0,0),'Changed member selector')
        check(bank!=0x53 or not any(lo<=0x530000+end and 0x530000+start<hi for lo,hi,_ in AREAS[:2]),
              'Member script overlap')
    spans=[(lo,hi)for lo,hi,_ in AREAS]
    for lo,hi,_ in AREAS[:2]:
        first,last=p.gate.marker(lo),p.gate.marker(hi)
        check(not any(base[first:last]),'Occupied name marker')
        spans.append((first,last))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x54\x69]))',base,re.S):
        addr=int.from_bytes(m[1],'little')
        check(not any(x<=addr<y for x,y in spans),'New long reference to party data')


def center():
    # Seven spaces would put the midpoint one pixel right of the bubble.
    text=REFUSALS[16146][0]
    positions=[]
    x=-1
    for c in text:
        advance=latin.letter(c,a.batch.FONT)[1]
        positions.append((x,x+advance,128+tuple(a.batch.FONT).index(c)))
        x+=advance
    for left in range(0,x,16):
        cells=[(i,v)for i,end,v in positions if i<left+16 and end>=left]
        check(left-15<=cells[0][0]<=left,'Unencodable offset')
        yield bytes([0x50+left-cells[0][0],*(v for _,v in cells)])


def event(base,*,layout='center'):
    guard(base)
    edits=masks()
    events={}
    marks=[]
    for n,start in SLOTS.items():
        data=bytearray()
        def add(t):
            cells=(a.batch.width(t)+15)//16
            for b in a.cartridge.encode_blocks(t,cells,a.batch.FONT,limit=8):
                marks.append(start+len(data))
                data.extend(b)
        if n==0xb2d:
            data.extend(base[0x3cc5fd:0x3cc600])
            add(CANCEL)
            data.extend(base[0x3cc605:0x3cc636])
            check(start+len(data)==0x53552d,'Wrong menu limit')
        else:
            data.extend(base[0x3cc6dd:0x3cc700])
            skip=len(data)-1
            if layout=='center':
                for block in center():
                    marks.append(start+len(data))
                    data.extend(block)
            else:
                check(layout in ('left','near'),'Unknown refusal layout')
                add(('' if layout=='left' else ' '*5)+REFUSALS[16146][0].strip())
            data[skip]=len(data)-skip-1
            data.append(0x2e)
        end=start+len(data)
        check(any(x<=start<end<y for x,y,_ in AREAS[:2]),f'No space for {n:03X} ({end:06X})')
        events[n]=(start,end)
        edits.extend(((start,bytes(data)+b'\0'),(p.gate.TABLE+5*n,a.event_direct.SLOT.pack(start&65535,0x53,end&65535))))
    bits={}
    for k in marks:
        pc=p.gate.marker(k)
        bits[pc]=bits.get(pc,0)|(1<<(k%8))
    edits.extend((k,bytes([v]))for k,v in sorted(bits.items()))
    # Leave 53:7A16's depth-three palace hit on the original cycle path.
    # Shallower misses jump to an identical stock fallback in the local gap.
    check(base[0x537a00:0x537a10]==bytes.fromhex('a2 00 00 80 24')+bytes(11),'Occupied local jump')
    edits.extend(((0x537a05,base[0x537a1d:0x537a21]), (0x537a15,b'\xef'),
                  (0x537a1d,bytes.fromhex('5c 00 10 69'))))
    return dict(edits=edits,events=events,marks=sorted(marks))


def build(base,*,layout='center'):
    return p.yew.join(base,base,event(base,layout=layout)['edits'])
