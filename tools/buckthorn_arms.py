"""Isolated unarmed-command study on the controller approach to Monika."""
import re
import sqlite3
from contextlib import closing
from . import balsam_ten as t
from .remaster import check

b,r,h=t.b,t.r,t.h
ROOT=r.WORK/'buckthorn-arms'
SHA='c2902f231fbc693f101817a7abba3d2901e33ad499af27a3bd56703bd852688e'
FINAL=ROOT/'balanced'
SLOTS=((0xed7180,53),(0xed771c,138),(0x68c796,112),(0x6ac728,152),(0x6ae888,152),
       (0x6d3d40,176),(0x6d4e82,174),(0x6ecaa4,220))
PRIOR=((0x68c200,241,'61dfb34b6a5b224383be461cada92f79473f2afe479b070f30a702dc219ff894'),
       (0x688600,48,'c87d69c02e958d9a25bfc0d1aca3e86782c7626af232065364c3ed094a1a2778'),
       (0x686b00,512,'6e3b4ec3bd292034e62a5439be77bd493f8cc7aa5e0fd4f3bcd6274ed21b09f2'),
       (0x6871f8,65,'95ba6e4eef860cf76c8b0be11d30a6d147abc9b9ca76b2b4c64903eabf01c6e9'),
       (0x2d6270,64,'85abfd2725fa5adef242ce7eb01adea24b916333e2b00e1ce1bd0d92bf79d8fd'),
       (0x2a0ee0,160,'26d5f4a5dde7bbbcdbae3e31f6b925612ff93a776907497524ed23690bc6e10a'),
       (0x68c700,128,'e79539113bb51f7f0c5eed92e670bf3328d05e2e65c7340b948a413d8fa4d8a7'))


def parent():
    cart=(t.ROOT/'test.sfc').read_bytes()
    check(r.sha(cart)==t.SHA,'Expected repaired sword trial')
    return cart


def free(image):
    stock=r.rom_bytes()
    for loc,n in SLOTS:
        lo=loc%4194304
        check(stock[lo:lo+n]==image[lo:lo+n],'Changed stock '+hex(loc))
        if loc>>16==0xed:
            check(stock[lo:lo+n]==b'\xff'*n,'Occupied fast bytes')
        elif len(image)>4194304:
            check(image[loc:loc+n]==stock[lo:lo+n],'Occupied mirror '+hex(loc))
    for match in re.finditer(rb'(?=(..[\xed\x68\x6a\x6d\x6e]))',image,re.S):
        addr=int.from_bytes(match[1],'little')
        check(not any(lo<=addr<lo+n for lo,n in SLOTS),'Pointer to '+hex(addr))
    if len(image)>4194304:
        for start,bank,end in b.d.c.d.a.f.event_direct.SLOT.iter_unpack(image[0x410000:0x413c00]):
            check(not any((bank<<16|start)<lo+n and (bank<<16)+(end or 65536)>lo for lo,n in SLOTS),
                  'Event overlap')


def guard(cart):
    free(cart)
    for pc,n,digest in PRIOR:
        check(r.sha(cart[pc:pc+n])==digest,'Changed weapons '+hex(pc))
    check(cart[0x3d9804:0x3d9808]==h('0d001000') and cart[0x3d980e:0x3d9812]==h('28002a00'),
          'Changed variable lengths')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        check(db.execute("SELECT ja,en FROM strings WHERE category='skills' AND id=1").fetchall()==[('パンチ','Punch')]
              and cart[0x3d9a0d:0x3d9a10]==h('dfae92'),'Changed Punch')
        check(db.execute("SELECT decoded,archive_ja,archive_en,raw FROM slots WHERE category='skills' AND slot=151"
                         " AND offset=?",(0x3d2da6,)).fetchall()==[('サミング','サミング','Eye Gouge',cart[0x3d2da6:0x3d2db0])],
              'Changed skill 151')


def block(*parts):
    code=bytearray()
    labels={}
    jumps=[]
    for text in parts:
        if text.startswith('.'):
            labels[text[1:]]=len(code)
        elif '@' in text:
            before,label=text.split('@')
            code+=h(before)
            jumps.append((len(code),label))
            code.append(0)
        else:
            code+=h(text)
    for index,label in jumps:
        shift=labels[label]-index-1
        check(-128<=shift<128,'Branch overflow')
        code[index]=shift&255
    return bytes(code)


def gates():
    first=block('af1bd57e c94a d0@normal','af1cd57e c90b c220 f0@palace','80@width',
                '.normal','c9a1 f0@special','c220 eaea','.width','a580 c90700 5ce90eea',
                '.palace','2480 2c8000 5c1c8668','.special','c220 5c28c76a')
    second=block('af1bd57e c94a f0@palace','90@lower','c9a1 f0@special','4c7062',
                 '.lower','c93c f0@square','ea c220 a580 c90700 5ce90eea',
                 '.palace','c220 af1bd57e c94a0b d0@other','eaeaeaea 5c1c8668',
                 '.other','eaea a580 c90700 5ce90eea',
                 '.square','af1cd57e c90b c220 d0@unmatched','da ea 5c118268',
                 '.unmatched','2480 a580 c90700 5ce90eea',
                 '.special','c220 a580 c90700 d0@short','ea 5ceb0eea',
                 # The fallback paths through Parry and the wider lists need
                 # the original timing even when Julian changes weapons.
                 '.short','90@low','eaeaea 5ce8a35b',
                 '.low','a5aa c9d42c b0@high','eaeaea 5c9062ed',
                 '.high','8000 5c88e86a')
    return first,second

GATES=(0x6ac728,0x6ae888)
STARTS=(0x6ac768,0x6ae8d0)
TITLE=('Punch','Eye Gouge')
SRC=(0x9a0d,0x2da6)
WIDTH=(112,128)


def word(v):
    return v.to_bytes(2,'little')


def routine(i):
    # Guard both rows before changing either address.
    code=['af1bd57e c9a104 d0@fallback','a5aa c9'+word(SRC[i]).hex()+' d0@fallback',
          'a57e c9'+word(0x404+512*i).hex()+' d0@fallback','a580 c90400 d0@fallback',
          'a54b 29ff00 c90a00 d0@fallback']
    code+=['a5ac 29ff00 c9fd00 d0@fallback']
    if i:
        code+=['a52a 29ff00 c90100 d0@fallback']
    return block(*code,'4c'+word(STARTS[i]&65535).hex()if i else '5ca4ca6e','.fallback',
                 'a580 c90700 5ce90eea'if not i else'a580 c90700 5c7762ed')


def renderer(i,n):
    source=(0xea0800,0xea0870)if not i else(0x6d3d40,0x6d4e82)
    code=(b'' if i else h('eaea'))+h('da a2')+word(n)+h('cad0fd e220')
    # Punch uses a variable-length entry. Ask for two kana after skipping
    # the first one. Restore directory index 2 and leave the caller's $8A.
    if not i:code+=h('a9078565')
    code+=h('e6aa e67ee67e 22daaafe c67ec67e e664 c6aa')
    if not i:code+=h('a9028565248aeaa5ac')
    code+=h('c230485a8b')
    for j,pc in enumerate(source):
        code+=b.d.c.x.transfer(pc&65535,0x8a30+1024*i+512*j,WIDTH[i],pc>>16)
    return code+h('ab7a68fa83016828a6aa6b')


def restore(wait):
    code=block('af1bd57e c9a104 d0@miss','a580 c90400 d0@miss',
               'a5ac 29ff00 c9fd00 d0@miss',
               'a5aa c90d9a d0@second','a57e c90404 d0@miss','a52a 29ff00 d0@miss',
               '5cd8ca6e',
               '.second','c9a62d d0@miss','a54b 29ff00 c90a00 d0@miss','a57e c90406 d0@miss','a52a 29ff00 c90100 d0@miss',
               '80008000 a2'+word(wait[1]).hex()+' 5cd4e86a','.miss','fa68285cdaaafe')
    return code


def parts(cart,n=(1800,1725),wait=(1769,1706)):
    first,second=gates()
    check(cart[0x2a0800:0x2a08e0]==b.d.c.cc.strips(TITLE[0],112),'Changed Punch tiles')
    eye=b.d.c.cc.strips(TITLE[1],128)
    gate=block('a565 29ff00 c90200 d0@miss','a51e 891000 f0@miss','5c68c76a',
               '.miss','a580 c90700 5ce90eea')
    returned=block('a565 29ff00 c90200 d0@miss','a51e 891000 f0@miss',
                   # The list reports lengths 8 and 10 after Flee and Defend.
                   # Spend the same clocks on either return.
                   'a54b 29fd00 c90800 d0@miss','c90800 d0@miss',
                   'a2'+word(wait[0]).hex()+' 5c6ec76a','.miss','fa68285cdaaafe')
    spans=[(0x6ecaa4,gate),(0x6ecad8,returned),(0x68c277,h('5c8071ed')),(0x68c2d8,h('5c1c77ed')),
           (0x2d7180,first),(0x2d771c,second),
           (0x686b1a,h('0100')),(0x686c4c,h('0100')),(0x68c70e,h('2f')),
           (0x68c73e,h('8056')),(0x68c796,restore(wait)),
           (0x6d3d40,eye[:128]),(0x6d4e82,eye[128:])]
    for i in (0,1):
        spans.extend([(GATES[i],routine(i)),(STARTS[i],renderer(i,n[i]))])
    spans.sort()
    check(all(a+len(data)<=z for (a,data),(z,_)in zip(spans,spans[1:])),'Overlap')
    return spans


def edits(cart):
    guard(cart)
    changes=parts(cart)
    occupied={0x686b1a:2,0x686c4c:2,0x68c277:4,0x68c2d8:4,0x68c70e:1,0x68c73e:2}
    for addr,raw in changes:
        check(occupied.get(addr)==len(raw)or any((lo%4194304 if lo>>16==0xed else lo)<=addr and
              addr+len(raw)<=(lo%4194304 if lo>>16==0xed else lo)+n for lo,n in SLOTS),'Overflow')
    return changes


def apply(cart):
    return b.d.yew.join(cart,cart,edits(cart))
