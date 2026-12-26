"""Id Break and Aim in the two-person party's Archfiend Palace encounters."""
from contextlib import closing
import sqlite3
import re
from . import calendula as c, verbena_robin as v
from .remaster import check

ROOT=c.ROOT.parent/'haworthia'
h,r,d=bytes.fromhex,c.r,v.o.d
# FD source, actor, native origin, width, name, Steam slot, old and new
# punctuation X, left tile, bytes per row, WRAM start and strip offset.
ROWS=((0x2ce8,0x153d,0x0910,9,'Id Break',132,218,194,112,224,0x94e0,0xbe10),
      (0x2c2a,0x154c,0x1112,7,'Aim',113,204,181,120,176,0xa4f0,0xbfd0))
EVENTS=(0xb3b,0xb44,0x57d)
SPANS=((0x2d61b0,0x2d6260,'e0f927b817cce657b4a9967ca2b69f164bd9129f1e5de56c379c4e5f5c4b91c7'),
       (0x6dbe10,0x6dc200,'24c965164e41f397879dcd5a509c1ee44893c0f1bde9ec8cb040aa37a5f0fabf'),
       (0x6e5440,0x6e56c0,'bfe8780bb6e7b7e7842cd1c180252b2417227c9c8d2307f67e87330abf4fda04'))
PRIOR=((0x5ef8f0,0x5ef91e,'82eeb1a4c25ef4eaecd282791969d771467ddb54da434714939895436b77f1c0'),
       (0x2a0f80,0x2a0fc9,'c2edb048f58bdfde4a367f11dea2e22f338e77c382a1c2c6fd7dd8cbc9d4f9a5'),
       (0x19e546,0x19e58c,'019937ab60af97e57b4aa70524b950d018fa0305d84583d25f83ce0402972a9b'),
       (0x5ede7b,0x5ede91,'7d3268bf4ab1705d0919f9b15b635ef7e22da01cf9c94712fca1b845c7467fbd'),
       (0x5ef9c0,0x5ef9fa,'3e84dd5736324cb0fb3a3392af5d7186ec8f5824cf0357119a006e813ee38ed2'),
       (0x2cc00,0x2cc3b,'05bd4ea24f31d15c7810b7fe4aa1450bea04e23893531d0537e3d28ff890ceb2'))


def guard(image):
    original=r.rom_bytes()
    for lo,hi,digest in (*SPANS,*PRIOR):
        check(r.sha(image[lo:hi])==digest,'Changed reader '+hex(lo))
    for a,b,_ in SPANS:
        lo=a%4194304
        check(image[a:b]==image[lo:lo+b-a]==original[lo:lo+b-a],'Changed mirror')
    check(image[0x2d61b0:0x2d6260]==b'\xff'*176,'Occupied FastROM')
    reserved=((0xed61b0,0xed6260),*(row[:2]for row in SPANS[1:]))
    for addr in (0xed61b0,0x6dbe10,0x6dbfd0,0x6e5440,0x6e5500,0x6e5560,0x6e55c0):
        check(addr.to_bytes(3,'little')not in image,'Existing destination')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x6d\x6e\xed]))',image,re.S):
        check(not any(lo<=int.from_bytes(match[1],'little')<hi for lo,hi in reserved),'Active long address')
    for offset,bank,end in c.d.d.a.f.event_direct.SLOT.iter_unpack(image[0x410000:0x413c00]):
        check(not any((bank<<16|offset)<hi and (bank<<16)+(end or 65536)>lo for lo,hi in reserved),'Event overlap')
    check(image.count(h('f0f85e'))==1 and image[0x2a0fc5:0x2a0fc9]==h('5cf0f85e'),'Other gate callers')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as sql:
        for row,jp in zip(ROWS,('イド・ブレイク','エイミング')):
            off=0x3d0000+row[0]
            record=sql.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category='skills' AND slot=?",(row[5],)).fetchone()
            check(record==(off,jp,jp,row[4],image[off:off+10]),'Changed name')


def link(code,addr,target):
    count=target-addr-2
    check(-128<=count<=127 and code[addr]in (0x80,0xf0,0xd0),'Branch out of range')
    code[addr+1]=count&255


def pivot():
    # Reuse the original entry conditions. Keep the long branch to
    # D9:E57A at the same time, including the unrelated spell sources.
    code=bytearray(h('c9d02b f000 c9942b f000 8911d4 f000 c97e28 f000 '
                     '293dff c9282c f000 a304 5c7ae5d9'))
    for branch,block in ((3,'5cf0f85e'),(8,'af1bd57e c93c0b d00b eaeaeac5aa a5aa 5c10b26d c5aa5c91de5e'),
                         (13,'ea5c0ff95e'),(18,'eaeac5aa5c4be5d9'),(26,'5c40546e')):
        link(code,branch,len(code))
        code+=h(block)
    return bytes(code)


def gate():
    code=bytearray()
    failure=[]
    def test(instruction):
        code.extend(h(instruction))
        failure.append(len(code))
        code.extend(h('d000'))
    for z in ('a5ac29ff00c9fd00','a304c91dcc','a305c9ccc2','a54b29ff00c90a00'):
        test(z)
    code+=h('af1bd57e c93b0b f00c c9440b f009 c97d05 d000 8006 ebeb eaeaeaea')
    failure.append(len(code)-10)
    code+=h('a5aa c9e82c f000')
    dispatch=len(code)-2
    def select(i):
        ptr,owner,origin,width=ROWS[i][:4]
        for dp,value in ((0xaa,ptr),(0x9e,owner),(0x7e,origin),(0x80,width)):
            test('a5'+f'{dp:02x}'+'c9'+value.to_bytes(2,'little').hex())
        code.extend(h('20c0554c')+bytes([96*i,0x55]))
    select(1)
    link(code,dispatch,len(code))
    select(0)
    for b in failure:
        link(code,b,len(code))
    code+=h('a5aa5c7ae5d9')
    check(len(code)<=192,'Guard overflow')
    return bytes(code)


WAIT=(229248,153348)


def chunks(image,waits):
    changes=[(0x2a0fc5,h('5cb061ed')),(0x5ef8f0,h('5c19f95e')),(0x2d61b0,pivot()),(0x6e5440,gate()),
             (0x6e55c0,h('a936cc8306e220')+image[0x5ef9c0:0x5ef9fa])]
    for i,row in enumerate(ROWS):
        n,dst,src=row[-3:]
        code=h('da5a8b')+b''.join(d.q.transfer(src+j*n,dst+j*512,n,0x6d)for j in (0,1))
        code+=d.q.s.c.q.wait(waits[i])+h('cad0fd ab7afa68286b')
        changes.extend(((0x6e5500+i*96,code),(0x6d0000+src,d.tiles(row))))
    end=0
    for off,data in sorted(changes):
        check(off>=end and any(a<=off and off+len(data)<=b for a,b,_ in (*SPANS,*PRIOR)),'Overlapping code')
        end=off+len(data)
    return sorted(changes)


def edits(image,waits=WAIT):
    guard(image)
    return chunks(image,waits)


def apply(image,waits=WAIT):
    return v.o.yew.join(image,image,edits(image,waits))
