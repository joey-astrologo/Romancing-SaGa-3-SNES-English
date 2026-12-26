"""Two additional five-cell sword commands. This does not widen short lists."""
from contextlib import closing
import re
import sqlite3
from . import caraway_commands as cc, daphne as x, dogrose as d
from .remaster import check

r,w,h=cc.r,x.word,bytes.fromhex
SKILLS=((18,0x2874,2,'失礼剣','Brusque Slice',0x9bc0,57076),
        (17,0x286a,3,'かすみ二段','Artful Slash',0x9d20,57096))
SPARE=((0x68c300,0x68c306,'1a2863e3935d3170c53822d0d8a678fc5c6e856a09ddc9607b021db6362f146f'),
       (0x6a9a00,0x6a9e80,'de05e6f50ed884bbaf56d2464c9f2153383b4b26f946db00ff430446b5c8bcb7'),
       (0x2d6270,0x2d62c0,'6d92a8ea911d0d96dad7f2d76f2647e8b612e645140157668298db20a9412d4b'))
PRIOR=((0x68c200,0x68c2d8,'6768fb47085bbe5feb26d096975478d4d9b75ef96622357f7811b23b8c285c81'),
       (0x19e503,0x19e52f,'3190355b8710f6d3c3e2817b1d77875e8c914358d4463196a8e9422cf9f71d9a'),
       (0x6d8212,0x6d8220,'7f5d73c270e5c366879292e3e39700efa0dd3dbcb5b139cc917db60109c73f58'),
       (0x686b00,0x686d00,'d16b774004273b583ba43ce4084aaee83ddcc5c3dc5e536d0946764b91f3d3e0'),
       (0x6871f8,0x6872be,'522c7ff36f2834074a96e7f55428c661d58cd399d8759f635660aba532d80ea8'),
       (0x2a0ee0,0x2a0f80,'26d5f4a5dde7bbbcdbae3e31f6b925612ff93a776907497524ed23690bc6e10a'),
       (0x3fe140,0x3fe1a0,'6c609ab43f502749ff5bf082529fd483179666d6e7866dd5d02a49b81c3b03aa'))


def validate(img):
    for a,b,digest in (*SPARE,*PRIOR):
        check(r.sha(img[a:b])==digest,'Changed reader or storage '+hex(a))
    stock=r.rom_bytes()
    for a,b,_ in SPARE:
        lo=a%4194304
        check(img[a:b]==img[lo:lo+b-a]==stock[lo:lo+b-a],'Changed mirror')
    check(stock[0x19e519:0x19e52f]==b'\xff'*22 and img[0x19e51a:0x19e52f]==bytes(21)
          and img[0x2d6270:0x2d62c0]==b'\xff'*80 and img[0x6a903b:0x6a9040]==b'\xea'*5,'Changed padding')
    spans=[(0xd9e519,0xd9e52f),(0xed6270,0xed62c0),(0x68c300,0x68c306),(0x6a9a00,0x6a9e80)]
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x68\x6a\xd9\xed]))',img,re.S):
        check(not any(a<=int.from_bytes(m[1],'little')<b for a,b in spans),'Existing direct reference')
    for slot,bank,end in d.a.f.event_direct.SLOT.iter_unpack(img[0x410000:0x413c00]):
        check(not any((bank<<16|slot)<b and (bank<<16)+(end or 65536)>a for a,b in spans),'Active event')
    for ptr in (0xd9e51a,0x68c300,0xed6270,0x6a9a00,0x6a9a20,0x6a9ae0,0x6a9b80,0x6a9bc0,0x6a9d20):
        check(ptr.to_bytes(3,'little')not in img,'Existing pointer '+hex(ptr))
    check(img.count(h('006b68'))==1 and img.count(h('12826d'))==1,'Changed cancel users')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for slot,ptr,_,jp,en,_,_ in SKILLS:
            pc=0x3d0000+ptr
            data=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category='skills' AND slot=?",(slot,)).fetchone()
            check(data==(pc,jp,jp,en,img[pc:pc+10]),'Changed Steam source '+en)


def row_code(index):
    _,ptr,row,_,_,addr,delay=SKILLS[index]
    code=bytearray()
    branches=[]
    for dp,value in ((0xac,0xfd),(0x4b,10),(0x2a,row),(0x7e,0x404+row*512),(0x80,5)):
        code+=bytes([0xa5,dp])+(h('29ff00')if dp in (0xac,0x4b,0x2a)else b'')+h('c9')+w(value)+h('d000')
        branches.append(len(code)-1)
    for off in branches:
        code[off]=len(code)+1-off
    code+=h('8006 68285cdaaafe')
    # Render after skipping one glyph (a two-byte ideograph or one kana).
    # Keep the Japanese reader's return value, Y and width counter.
    count=2 if ptr==0x2874 else 1
    code+=h('da')+x.wait(delay)+h('cad0fd e220')+h('e6aa')*count
    code+=h('e67ee67e 22daaafe c67ec67e e664')+h('c6aa')*count+h('c230485a8b')
    for n in range(2):
        code+=x.transfer(addr+176*n,0x8a30+1024*row+512*n,176,0x6a)
    code+=h('ab7a68fa83016828a6aa6b')
    return bytes(code)


def edits(img):
    validate(img)
    # Higher event bytes (including 4E) need the original sword reader.
    # Match all three width exits at their existing master clock. The last
    # piece here is the earlier four-cell dispatcher, including Aim and Knee.
    old=h('c220 a580 c90700 d004 5ceb0eea 9006 eaea5ce8a35b a5aa c9d42c b01b eaeaeaea')
    old+=img[0x19e503:0x19e51a]+h('eaea5c40a56a')
    # On 3C test the high byte directly. On the lower events the D9 branch
    # handles only $2861..$2874 and the exact addresses are confirmed in 6A.
    # Knee enters two NOPs in D9 plus the last two of the original five.
    gate=h('b00d ea 5c46e1ff 00000000 5c14816d f009 c97528 900a 5c6ee1ff eaea5c3e906a 5c009a6a')
    parts=[(0x68c283,h('b07b c93c f042')),(0x68c2cb,h('af1cd57ec90bc220d0b6')),
           (0x68c300,h('89ff5c7062ed')),(0x2d6270,old),(0x19e50b,gate),
           (0x6a9a00,h('c97428d0034c209ac96a28d0034ce09a68285cdaaafe')),
           (0x6a9a20,row_code(0)),(0x6a9ae0,row_code(1)),
           (0x686bd4,h('0080')),(0x686be8,h('0080')),(0x6d821a,h('5c809b6a')),
           (0x6a9b80,h('af1bd57e29ff00c94b00b005a5aa4c009a68285cdaaafe'))]
    for _,_,_,_,en,addr,_ in SKILLS:
        parts.append((0x6a0000+addr,cc.strips(en,176)))
    parts.sort()
    check(all(a+len(raw)<=b for (a,raw),(b,_)in zip(parts,parts[1:]))and len(old)<=80,'Overlapping code')
    return parts


def apply(img):
    return d.p.d.yew.join(img,img,edits(img))
