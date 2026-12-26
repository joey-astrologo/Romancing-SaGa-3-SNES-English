"""Yarmouth party headers and target and action labels for Warbat."""
from contextlib import closing
import sqlite3
import re
import struct
from . import oleander_check as oc, dahlia as d
from .remaster import check

r,h,s,word=d.r,d.h,d.s,d.word
ROOT=r.WORK/'pansy'
PARENT='04bb364190dc8378f32ca6e8a099efcb60dc36c8608931b7a93d1f577b26d963'
REGIONS=(
 (0x6d5000,0x6d5800,'5fc9f3aa1b615ce16d8efa5adb11d600c450c730cc1628823d5b9a117e7a3a15'),
 (0x6da000,0x6da800,'11ebfab96bb2f1d2af579cd7eed605a9aefa5386fb40fcb8a316e41b38c58559'),
 (0x5ecb67,0x5ecb6b,'02ea9a0186c72e353b2d22b3dcf691445c7d189f1cfb8b9f255c855ab68cc6f7'),
 (0x1891a3,0x1891a7,'ad95131bc0b799c0b1af477fb14fcf26a6a9f76079e48bf090acb7e8367bfd0e'))
LABELS=((0x15a8,'characters',37,'Souffle'),(0x14e8,'characters',13,'Robin'),(0xb08,'enemies',17,'Warbat'))


def parent():
    b=(oc.ROOT/'test.sfc').read_bytes()
    check(r.sha(b)==PARENT,'Wrong Oleander')
    return b


def guard(b):
    original=r.rom_bytes()
    for pos,end,digest in REGIONS:
        a=pos%4194304
        check(b[pos:end]==b[a:a+end-pos]==original[a:a+end-pos]and r.sha(b[pos:end])==digest,'Occupied label storage')
    for pc,opcode in ((0x237cb,'22c090d8'),(0x244db,'22804dea'),(0x2c9e2,'2204fbff'),(0x5eb318,'4c00cb')):
        check(b[pc:pc+len(h(opcode))]==h(opcode),'Different battle caller')
    for pc,digest in (
            (0x5eb300,'1bbbb0c03539a615b39d57cde5547fe977abad7733bd6bfdbf41da3f70cc4218'),
            (0x3ff900,'d13306a6ea28467a4d6cd7c1da8d726c5fe8a9fb691e31087020f9d4c94d4056'),
            (0x3ffb04,'5d43728f7aa89d7c192cf1447337c108f99ae4b27e1027632df976a550c720d2'),
            (0x2a4d80,'01f057cdd1b0511bba6047fea7c2a178b4e8270aef59af66b10ac5d36b5b97de'),
            (0x3eaada,'a7aa1af9813c19a4cff1d99fa9118233132358f44dda755f8be1c9355a12a108')):
        check(r.sha(b[pc:pc+64])==digest,'Different name reader')
    spans=[(pos,end)for pos,end,_ in REGIONS]+[(0x618dbb,0x618dbf)]
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x6d\x5e\xd8\x61]))',b,re.S):
        addr=int.from_bytes(match[1],'little')
        check(not any(pos<=(addr-0xc00000 if addr>=0xc00000 else addr)<end for pos,end in spans),'Existing label reference')
    for i in range(0x410000,0x413c00,5):
        pc=int.from_bytes(b[i:i+3],'little')
        stop=pc+int.from_bytes(b[i+3:i+5],'little')
        check(not any(pc<end and pos<stop for pos,end in spans),'Event overlap')
    check(r.sha(b[0x1890c0:0x1891a3])=='25cde99b34c80e273d6c0b824b52a38ee2ae1e946da54dee466a87fea86ea49f'and
          r.sha(b[0x618d50:0x618dd0])=='3375a630529e3269b73acf920574878e9c1138943bf21ca46765fbeb9be4dda3'and
          r.sha(b[0x5ecb00:0x5ecb70])=='c165adbf1c37e7a8de3e17b86c797743e414e78916888032132e42adac0cb214',
          'Changed previous readers')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for src,category,slot,title in LABELS:
            pc=0x3d0000+src
            found=db.execute('SELECT category,slot,decoded=archive_ja,archive_en,raw FROM slots WHERE offset=?',(pc,)).fetchall()
            check(found==[(category,slot,1,title,b[pc:pc+8])],'Changed record '+title)


def headers(delays):
    table=b''
    masks=b''
    for (_,_,_,name),actor,delay in zip(LABELS,(0x154c,0x155b),delays):
        table+=struct.pack('<HHH',actor,delay,0x5200+len(masks))
        masks+=s.cedar.tiles(name,3)
    code=d.name_entry.assemble('pansy')
    check(len(code)<=256 and len(masks)==448,'Wrong header length')
    return [(0x18912e,h('74')),(0x1891a3,h('5c00506d')),(0x6d5000,code),(0x6d5100,table),(0x6d5200,masks)]


def upper(lead,delay):
    # Keep exactly 168 clocks on every earlier low nonmatch.
    gate=h('e0080b f044')+s.padding(128)
    check(len(gate)==15,'Changed padding')
    # Size, event, record length and all three active target owners.
    enter=h('c90500 d0 24 af1bd57e c93c0b d0 1b a54b 29ff00 c90800 d011 a59e c93d15 f00e c94c15 f011 c95b15 f016 5c818d61')
    # Equalize all three owner branches. The first skips two compare/branches,
    # the second skips one. Use a read-only BIT on the current width.
    check(len(enter)==45,'Owner branch layout')
    enter+=h('eaea 8000 8000 800b 2480 8007')
    enter=enter.ljust(64,b'\xea')
    code=h('a96fa0 8304 e220 a96d 8306 e6aa e672 e672')
    code+=h('a0')+word(lead)+h('88d0fd c220 a95084 8566 8574 aa e220 5cf5aafe')
    mask=s.cedar.tiles('Warbat',5)
    n=len(mask)//2
    code=code.ljust(48,b'\0')+h('08 e664 c230 48 da 5a 8b')
    code+=s.q.transfer(0xa100,0x8430,n,0x6d)+s.q.transfer(0xa100+n,0x8630,n,0x6d)
    code+=s.wait.wait(delay)+h('cad0fd ab 7a fa 68 28 5c544bea')
    return [(0x618d72,gate),(0x618dbb,h('5c00a06d')),(0x6da000,enter+code),(0x6da100,mask)]


def lower_mask():
    name='Warbat'
    ink,edge=oc.c.points(name)
    gap=(84-(max(x for x,y in ink)-min(x for x,y in ink)+1))//2
    dx=22+gap-24-min(x for x,y in ink)
    pixels=bytearray(320)
    for y in range(16):
        for x in range(80):
            p=x-dx,y
            v=1 if p in ink else 3 if p in edge else 2*((x+y)&1)
            k=y//8*160+x//8*16+(y%8)*2
            for i in range(2):
                pixels[k+i]|=((v>>i)&1)<<(7-x%8)
    return bytes(pixels)


def lower(lead,wait):
    code=d.name_entry.assemble('pansy_lower')
    code=code.replace(h('eeee'),word(lead)).replace(h('dddd'),word(wait))
    return [(0x5ecb1e,h('48')),(0x5ecb67,h('5c00546d')),(0x6d5400,code),(0x6d5500,lower_mask())]


WAITS=(1348,1349,866,25768,858,767)


def edits(b,waits=WAITS):
    guard(b)
    return sorted(headers(waits[:2])+upper(*waits[2:4])+lower(*waits[4:]))


def apply(b,waits=WAITS):
    return d.yew.join(b,b,edits(b,waits))
