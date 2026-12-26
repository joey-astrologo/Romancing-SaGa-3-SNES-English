"""A Wrapper turn and target selection in Sarah's forest encounter."""
from contextlib import closing
import re
import sqlite3
from . import anemone as a, bluebell_battle as b
from .remaster import check

v,h,r=b.v,b.h,a.r
p,wait=v.w.p,v.q.s.c.q.wait
word,transfer=p.word,p.s.q.transfer
ROOT=r.WORK/'dogrose'
PARENT='b23a108e345b3c130f002abeafced23eac9b0f2ffb73d6f896ba95a59c440be1'
SPARE=(
    (0x6d5640,0x6d5800,'23451edc3cbbfc57c8ab6a72bb530ed85c3ac04d522430d7bc888b642b4d4e76'),
    (0x6da300,0x6da800,'ddb27b9474d9c2e91f1b3d979b61205c1b453268c9b31ad4433c7e825490af92'),
    (0x2d6188,0x2d6200,'9088fee917e5a748c2f0b4f5458c1cbdabbd696291c69be6e605bae0ef779e8f'),
    (0x5eb3bb,0x5eb3bf,'df3f619804a92fdb4057192dc43dd748ea778adc52bc498ce80524c014b81119'))
PRIOR=(
    (0x5eb300,0x5eb3cd,'aa5d6651f566ab8d014d8996b71d48ee0aac70fb7ba9dde8a5adad0417e651c5'),
    (0x5ed300,0x5ed358,'1565238a68224499812a4d1110be9518245b0901b602da2374aedbae690b09ac'),
    (0x6da900,0x6da9a2,'685a85fc127bdf7c1a0bab67040146d8d762df1892c70ff9bd2b456a9c123623'),
    (0x618d50,0x618dd0,'d5f5ed2d13e8d32638210b8c3675e261c2a961e1d9f1c8171a9c97db84f59b81'),
    (0x6da000,0x6da0a2,'a4be149b14db3052fb42ffef0392d30ff5058233863dd91ad7ed8adacfb6e402'),
    (0x5eb600,0x5eb652,'271e72fdaa9e4900433ebe91939b7b0997f08fdc9b02023a83c0ce7a6ebfe661'),
    (0x3eaada,0x3eaaf0,'c7b408ef51865754bd44c515d14be4974d83d96813de9a1b534f7d032e3a20b4'))
OWNERS=tuple(range(0x153d,0x157a,15))
ACTIVE=((0,0x3850,0xfd,0x1597,0x105,0,0xb44,10),
        (0,0x3850,0xfd,0x15a6,0x105,0,0xb44,10),
        (3,0xf00,0xfd,0x1597,0x120b,5,0xb44,8),
        (3,0xf00,0xfd,0x15a6,0x1909,5,0xb44,8),
        *((2,0xf00,0xfd,owner,0x105,4,0xb44,8)for owner in OWNERS))


def guard(image):
    for pc,end,digest in (*PRIOR,*SPARE):
        check(r.sha(image[pc:end])==digest,f'Changed title storage or reader {pc:06X}')
    original=r.rom_bytes()
    for lo,hi,_ in SPARE:
        pos=lo%0x400000
        check(image[lo:hi]==image[pos:pos+hi-lo]==original[pos:pos+hi-lo],'Changed mirror')
    check(image[0x618dbf:0x618dd0]==bytes(17)and image[0x2d6188:0x2d6200]==b'\xff'*120,
          'Battle padding occupied')
    check(image[0x2cc76:0x2cc7c]==h('86aa22205efa')and image[0x2c9e2:0x2c9e6]==h('2204fbff')and
          image[0x244db:0x244df]==h('22804dea'),'Different battle callers')
    spans=[(0x618dbf,0x618dc3),*((lo+0xc00000,hi+0xc00000)if lo<0x400000 else(lo,hi)for lo,hi,_ in SPARE)]
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x5e\x61\x6d\xed]))',image,re.S):
        check(not any(a<=int.from_bytes(match[1],'little')<z for a,z in spans),'Earlier direct access')
    directory=a.f.event_direct
    table=directory.directory.TABLE
    for lo,bank,hi in directory.SLOT.iter_unpack(image[table:table+directory.SIZE]):
        if not bank:
            continue
        start=bank<<16|lo
        end=(bank<<16)+(hi or 0x10000)
        check(not any(a<end and start<z for a,z in spans),'Event collision')
    for ptr in (0x6da302,0x6da440,0x6da4e2,0x6da600,0x6da6b0,0x6da6f0,0x6da770,
                0x6d5640,0x6d5740,0x6d56c0,
                0xed6188,0x618dbf,0x5eb3bb):
        check(ptr.to_bytes(3,'little')not in image,f'Prior pointer to {ptr:06X}')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for key,slot,pc,size,ja,title in (('enemies',144,0x3d0f00,8,'ラッパー','Wrapper'),
                                           ('enemy_skills',168,0x3d3850,10,'強酸','Acid')):
            row=db.execute('select offset,raw,decoded,archive_ja,archive_en from slots where category=? and slot=?',
                           (key,slot)).fetchone()
            check(row==(pc,image[pc:pc+size],ja,ja,title),'Unconfirmed battle source '+title)


def acid():
    body=v.fill('Acid',32,32,30,64)
    return b''.join(h('fc85fc86')*4+body[i:i+64]for i in (0,64))


def attack(image,post):
    # The previous Ultrasonic Wave validation reaches LDA $9E after
    # 124 master clocks from the first CPX on either cartridge.
    gate=h('e09c37 d012 c9fd d007 c23048 5c0ca96d a6aa285cdaaafe '
           'e05038 f007 8000285cdcaafe 5cf0a66d')
    original=image[0x6da905:0x6da93a]
    code=original.replace(h('c90300'),h('c90200')).replace(h('c93c0b'),h('c9440b'))
    # 1597 and 15A6 share this action at the same position. The
    # four NOPs equalize the CPU cost on both matching paths.
    check(code[:14]==h('c9fdd02cc23048a59ec99715d021'),'Different enemy title')
    code=h('c9fdd037')+code[4:12]+h('f007c9a615d0278004eaeaeaea')+code[14:]
    code+=h('da5a8b')+transfer(0xa440,0x8430,80,0x6d)+transfer(0xa490,0x8630,80,0x6d)
    code+=wait(post)+h('cad0fd ab7a a00f00 fa68286b')
    return [(0x5ed354,h('5c8861ed')),(0x2d6188,gate),(0x6da6f0,code),(0x6da440,acid())]


def lower(image,lead,post,snow):
    # The previous Wrapper position at 1105 still takes its old branch.
    # Here Y holds a different origin and the previous code proved FD,
    # source 0F00 and width 5. Restore A before either continuation.
    code=bytearray(h('c00b12 d000 a49e c09715 d000 c220 af1bd57e c9440b e220 d000 '
                     'a54b c908 d000 a9fd 8006 a9fd5ca0b35e'))
    for site in (3,10,23,29):
        check(code[site]==0xd0,'Lower branch offset')
        code[site+1]=len(code)-6-site-2
    copy=image[0x5eb600:0x5eb636].replace(h('a200bd'),h('a2e2a4')).replace(h('547e5e'),h('547e6d'))
    copy=copy.replace(h('a05a03'),h('a0')+word(lead)).replace(h('a030a4'),h('a090a6')).replace(h('a030a6'),h('a090a8'))
    # Only the origin mismatch goes via the local jump to 5740.
    # Each matching formation has its own centered strip.
    dup=bytes(code).replace(h('c00b12'),h('c00919')).replace(h('c09715'),h('c0a615'))
    code[4]=0x69
    tail=h('cad0fd ab7afa68286b')
    other=copy.replace(h('a2e2a4'),h('a24056')).replace(h('a090a6'),h('a070b4')).replace(h('a090a8'),h('a070b6'))
    return [(0x5eb395,h('25')),(0x5eb3bb,h('5c70a76d')),(0x6da770,bytes(code)+copy+wait(post)+tail),
            (0x6da4e2,v.fill('Wrapper',72,64,64,136)),(0x6da7de,h('4c4057')),
            (0x6d5640,v.fill('Wrapper',56,64,50,122)),(0x6d5740,dup+other+wait(snow)+tail)]


def target(lead,post):
    # CPX/BEQ plus three XBA and two NOP retain the previous 128 clocks.
    # The next 16-bit LDA $66 replaces both accumulator bytes and N/Z.
    gate=bytearray(h('c90400 d000 af1bd57e c9440b d000 a54b 29ff00 c90800 d000 a59e'))
    for owner in OWNERS:
        gate+=h('c9')+word(owner)+h('f000')
    fallback=len(gate)
    gate+=h('5c818d61')
    for i in (3,12,22):
        check(gate[i]==0xd0,'Target fallback offset')
        gate[i+1]=fallback-i-2
    for i in range(len(OWNERS)):
        site=29+5*i
        check(gate[site]==0xf0,'Owner branch offset')
        gate[site+1]=len(gate)-site-2
        gate+=p.s.padding(204-40*i)
        gate+=h('80')+bytes([128-len(gate)-2])
    mask=p.s.cedar.tiles('Wrapper',4)
    n=len(mask)//2
    code=h('a9afa6 8304 e220 a96d 8306 e6aa e672 e672 a0')+word(lead)
    code+=h('88d0fd c220 a95084 8566 8574 aa e220 5cf5aafe')
    code=code.ljust(48,b'\0')+h('08 e664 c230 48 da 5a 8b')
    code+=transfer(0xa302,0x8430,n,0x6d)+transfer(0xa302+n,0x8630,n,0x6d)
    code+=wait(post)+h('cad0fd ab 7a fa 68 28 5c544bea')
    return [(0x618d77,h('e0000f f043 ebebebeaea')),(0x618dbf,h('5c00a66d')),
            (0x6da600,bytes(gate).ljust(128,b'\xea')+code),(0x6da302,mask)]


FIRST_PARAMS=(145832,400,12614,12536,850,29750)
PARAMS=(145832,400,12614,32886,850,29750)
SHA='d5ecb84e0f302b35e9be4568e739f77e5fed4d106a1e4ed65614a9c407e66a6f'
FIRST_SHA='3023caf46121e52b5216f0b403fb4d0c5eb4315a73252bab9e6484878c6e9313'


def edits(image,params=PARAMS):
    guard(image)
    rows=sorted(attack(image,params[0])+lower(image,*params[1:4])+target(*params[4:]))
    last=0
    for pc,chunk in rows:
        check(pc>=last and any(lo<=pc and pc+len(chunk)<=hi for lo,hi,_ in (*PRIOR,*SPARE)),
              'Overlapping battle allocations')
        last=pc+len(chunk)
    return rows


def apply(image,params=PARAMS):
    return p.d.yew.join(image,image,edits(image,params))
