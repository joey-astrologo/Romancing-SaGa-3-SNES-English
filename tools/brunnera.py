"""Archfiend Palace enemy panels on Thomas and Charl's trip to rescue Gon."""
from contextlib import closing
import re
import sqlite3
from . import carnation as parent, dogrose as d, battle_response
from .remaster import check

r,h,w=d.r,d.h,d.word
ROOT=r.WORK/'brunnera'
# Group, slot, native offset, source spelling, local Steam title.
SOURCES=(('enemies',112,0xe00,'かまいたち','Kamaitachi'),
         ('enemies',224,0x1180,'鬼火','Firespit'),
         ('enemies',64,0xc80,'ゴブリン','Goblin'),
         ('enemy_skills',179,0x38be,'セルフバーニング','Self-immolation'),
         ('enemy_skills',170,0x3864,'ウインドダート','Wind Dart'))
SRC=(0x1800,0x1b40,0x1c00,0x1940,0x64e0)
DST=(0xa830,0xb480,0x8430,0x8440,0x8430)
SPARE=(
    (0x5ed358,0x5ed359,'7d8c5da7fd418379048e430b33dc8ffcda739e44326b8a5d647dc0ad81ed2157'),
    (0x6e0f10,0x6e1f00,'dc663056fd187fbf902667abcb6848d5d4ed2d5c4d27e3d63f3b106c25976086'),
    (0x2d6201,0x2d625f,'d0627d2d3d1a206be03ef699559483a4f2bb57e7be548b0af351cf55a24fd08a'),
    (0x5ecb7c,0x5ecb80,'a5b24aceb2bd20a7ff69013e68121a487ef45ed27471393025059eb885cd1c7f'),
    (0x5ecb95,0x5ecb9d,'44bfb2afdb1f6c2405714f0c5959fafd7ff1ae8bea7d5ce7b4eb1919df5dfc5c'),
    (0x5ea172,0x5ea173,'6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d'),
    (0x5e6c16,0x5e6c19,'64f63a47dde13228e9f2187aa1ac92a621336d0176dee20a1877148ca9b85f62'),
)
PRIOR=(
    (0x5eb300,0x5eb3cd,'166385e02e5d6a4564a58c34c331f92fb3e1e02089834f80c811fd7d9528450d'),
    (0x5ecb00,0x5ecba1,'24410e1eaafde2089f0b24caa57260e25db755f876ae3da86abe0af201fb150d'),
    (0x5ea100,0x5ea173,'3b3df178974e6f6b164eefa877ed3f46b0d987d970b5c2135247390f352822fa'),
    (0x5ed300,0x5ed360,'d1b00864a47ea918aa8b6eead1e0fb84b99edd713bd65765e4e887072578a323'),
    (0x5e6200,0x5e62d0,'916934001929648bca0439b04e2e79693ef6616ca5d95ce84a75605e3117d173'),
    (0x5e6b80,0x5e6c10,'af09f17dc5e25e98e7837fa9068eecb98e921494a15c2f7a27898f2f9dc87531'),
    (0x618d50,0x618dd0,'61e99d534528bff4ae02632b7add8739c8701c394226dc6d6a0a6d1ca3681f08'),
    (0x2d6188,0x2d61b0,'77e3c6695e20cd3e1980fba2ce53f44ecb9c975cd8f03b150a3d5bff1276584f'),
    (0x3eaada,0x3eab34,'737ca163a011c9666849215cd968dc24d7192f14066bca0af44987558f89aa15'),
    (0x5eb600,0x5eb621,'9f926e3056eaf56e0ae5753d386bdfb47f0e967dfdf9ad52492b488a87a0430c'),
    (0x5e64e0,0x5e66a0,'e276d536ca255e23e71b0d8f81df2b514f4eee48801f496f89b0cbe2c9f75328'),
    (0x3eb585,0x3eb5d0,'95a747b13714f50138914f2ce56abc7aae64d966b242e52d6e51fc73ca332d49'),
    (0x3fecb6,0x3fecd0,'ef3e9c27571091f952efb0c6d14fc95c0c777649986cad5dd6e520b1d656a718'),
    (0x2cc72,0x2cc7c,'91f38f96c69330dcdef6ff0378018b41189e17009a93af9205aae387e4e4b969'),
    (0x2c9d2,0x2c9e6,'e79378f6344e711e9550af20e7b1ef355e5512b72088bbd0070f227b7d0b01c9'),
    (0x244c1,0x244df,'5619bd54a13478dd83d78d8d315b73f91d2e41b387f871f86973c1cf3701776b'),
)


def validate(img):
    for a,b,digest in (*SPARE,*PRIOR):
        check(r.sha(img[a:b])==digest,'Different battle storage or readers '+hex(a))
    stock=r.rom_bytes()
    for a,b,_ in SPARE:
        start=a%4194304
        check(img[a:b]==img[start:start+b-a]==stock[start:start+b-a],'Changed mirror')
    check(img[0x2d6201:0x2d625f]==b'\xff'*94,'Occupied battle padding')
    spans=[(a|0xc00000,b|0xc00000)if a<4194304 else(a,b)for a,b,_ in SPARE]
    spans.extend(((0x618dcb,0x618dcf),(0x5eb31b,0x5eb31f)))
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x5e\x61\x6e\xed]))',img,re.S):
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for lo,hi in spans),'Existing long reference')
    for slot,bank,end in d.a.f.event_direct.SLOT.iter_unpack(img[0x410000:0x413c00]):
        check(not any((bank<<16|slot)<hi and (bank<<16)+(end or 65536)>lo for lo,hi in spans),'Active event data')
    for ptr in (0xed6201,0xed6220,0x5ecb1f,0x5ecb37,0x5ed305,0x5eb31b,0x5ecb7c,0x5ecb95,0x5ecb99,
                0x5e6c16,0x618dcb,0x6e1100,0x6e1200,0x6e1300,0x6e14a0,0x6e1580,0x6e1600,
                0x6e1800,0x6e18a0,0x6e1940,0x6e1a30,0x6e1b40,0x6e1ba0,0x6e1c00,0x6e1c90):
        check(ptr.to_bytes(3,'little')not in img,'Previous pointer '+hex(ptr))
    for p in (0x5eb31b,0x5ecb7c,0x5ecb95,0x5ecb99,0x5e6c16,0x618dcb):
        bank=p&0xff0000
        check(h('4c')+w(p-bank)not in img[bank:bank+65536],'Local jump')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as sql:
        for group,slot,ptr,jp,name in SOURCES:
            a=0x3d0000+ptr
            record=sql.execute('SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category=? AND slot=?',
                               (group,slot)).fetchone()
            size=8 if group=='enemies'else 10
            check(record==(a,jp,jp,name,img[a:a+size]),'Unexpected source '+name)
    # D300's sole caller is the A16F relay moved below. The miss tail
    # at D354 and one further mirror byte can now serve this fallback.
    bank=img[0x5e0000:0x5f0000]
    for addr in (0xd300,0xd350,0xd351,0xd354,0xd358,0xb318,0xcb00,0xcb0a,0xcb0e):
        positions=[m.start()for m in re.finditer(b'[\x4c\x20]'+re.escape(w(addr)),bank)]
        check(positions=={0xd300:[0xa16f],0xb318:[0xb3a0],0xcb00:[0xb318]}.get(addr,[])
              and w(addr)+h('5e')not in img,'Another battle reader entry')
    check(mask(4)==img[0x5e64e0:0x5e66a0],'Changed Wind Dart')


def guard(items,fallback):
    """An accepted pair takes equal time on both alternatives."""
    code=bytearray()
    bad=[]
    for key,value in items:
        code+=h(key)
        if isinstance(value,tuple):
            code+=h('c9')+w(value[0])+h('f007 c9')+w(value[1])+h('d000 8004 eaeaeaea')
            bad.append(len(code)-8)
        else:
            code+=h('c9')+w(value)+h('d000')
            bad.append(len(code)-2)
    code+=h('80')+bytes([len(fallback)])
    for pos in bad:
        check(code[pos]==0xd0 and len(code)-pos-2<=127,'Miss branch out of reach')
        code[pos+1]=len(code)-pos-2
    return bytes(code)+fallback


def mask(i):
    name=SOURCES[i][-1]
    if i==0:
        return d.v.fill(name,24,80,22,108)
    if i==1:
        # The last four pixels share a tile with the original right rail.
        z=bytearray(d.v.fill(name,64,48,64,108))
        for j in range(16):
            a=(j//8)*96+80+j%8*2
            z[a]=z[a]&240|15
            z[a+1]=z[a+1]&240|8
        return bytes(z)
    if i==2:
        return d.p.s.cedar.tiles(name,4)
    if i==3:
        return d.v.fill(name,32,120,30,152)
    check(i==4,'Bad strip')
    return battle_response.strip(0x3864)


def copy(i,delay):
    src=SRC[i]
    dst=DST[i]
    size=len(mask(i))//2
    bank=0x6e if i!=4 else 0x5e
    return (d.transfer(src,dst,size,bank)+d.transfer(src+size,dst+512,size,bank)
            +d.wait(delay)+h('cad0fd ab7afa6828'))


def low(i,delay):
    actor,origin,width,event=((0x1597,0x1305,6,(0xb3b,0xb44)),(0x15a6,0x190b,3,0x57d))[i]
    code=h('c220')+guard([('a59e',actor),('a57e',origin),('a580',width),('a54b29ff00',8),
                          ('af1bd57e',event)],h('e220 a9fd 5cc5b35e'))
    # Skip one glyph. The first Firespit glyph consumes two bytes.
    code+=h('e220 a9fd a09001 88d0fd')+h('e8')*(1+i)+h('86aa e67e e67e 22daaafe 08')
    code+=h('ca')*(1+i)+h('86aa c67e c67e e664 c230 48da5a8b')
    return code+copy(i,delay)+h('6b')


def upper(i,delay):
    items=[('a59e',0x15a6 if i==3 else 0x1597),('a580',8 if i==3 else 7),
           ('a54b29ff00',10),('af1bd57e',0x57d if i==3 else (0xb3b,0xb44))]
    # Wind Dart already matched FD, origin and saved A before checking
    # its previous two owners. Only the rejection comes to this reader.
    if i==3:
        code=h('c23048')
        items[0:0]=[('a5ac29ff00',0xfd),('a57e',0x105)]
    else:
        code=b''
    code+=guard(items,h('68285cdaaafe'))
    code+=h('6828 e6aa e67e e67e 22daaafe 08 e664 c6aa c67e c67e a6aa c230 48da5a8b')
    return code+copy(i,delay)+h('6b')


def red(delay):
    code=guard([('',4),('a54b29ff00',8)],h('5c698d61'))
    # Each matching event spends the same number of clocks before
    # loading the party slot. Reuse Dogrose's balanced five owners.
    code+=h('af1bd57e c9440b f00e c93e0b f00e c97d05 f00e 5c698d61 '
            'c90000 f000 c90000 f000')
    owners=d.target(400,40000)[2][1][24:128]
    check(owners.startswith(h('a59e'))and owners.count(h('5c818d61'))==1,'Different owner dispatch')
    code+=owners.replace(h('5c818d61'),h('5c698d61'))
    code+=h('a97f15 8304 e220 a96e 8306 e6aa e672 e672 a09001 88d0fd '
            'c220 a95084 8566 8574 aa e220 5cf5aafe')
    check(len(code)<=224,'Goblin return address')
    return code.ljust(224,b'\x00')+h('08e664c23048da5a8b')+copy(2,delay)+h('5c544bea')


DELAY=(44172,15610,45662,50028,51884)


def edits(img):
    validate(img)
    out={}
    # Clove's upper-level dispatcher already routed FD:1080 and FD:0C80.
    # Send rejected origins directly to their original secondary tests,
    # keeping the two previous clock budgets in FastROM. This frees two
    # four-digit comparisons without extending the unrelated miss path.
    for site in (0x25,0x36,0x45,0x4f,0x59,0x63,0x6f,0x76,0x80):
        offset=img[0x5eb301+site]
        check(img[0x5eb300+site]==0xd0 and site+2+offset-256==0x18,'Secondary origin branch')
        out[0x5eb301+site]=bytes([offset+3])
    out[0x5eb31b]=h('5c0162ed')
    out[0x2d6201]=h('e08010 f010')+h('c5ac')*5+h('8000 5c37cb5e')+h('ea')*6+h('5c1fcb5e')
    out[0x5ecb0e]=h('e0000e f069 e08011 f07d')
    out[0x5ecb7c]=h('5c00116e')
    out[0x5ecb95]=h('5c00126e')
    # CPX, untaken BEQ and BRA replace BIT, JMP and CLC. The following
    # glyph counter compares before testing carry in either mode.
    out[0x618d81]=h('e0800c f045 80e2')
    out[0x618dcb]=h('5ca0146e')
    out[0x5e6bca]=h('4b')
    out[0x5e6c16]=h('4c99cb')
    out[0x5ecb99]=h('5c00136e')
    # Retain the previous source order. Compensate for the longer
    # entry into the FD:3738 match by trimming its padding by 22 clocks.
    out[0x5ea16f]=h('5c2062ed')
    out[0x5ed32e]=h('8000ea a23a05 802a')
    # X at D351 still holds $AA. Reuse it at FE:AADC, bypassing
    # the native LDX and the old JMP. BIT alters only Z before PHX,
    # LDA $AC. This also restores 22 clocks on rejected Spiderweb.
    out[0x5ed351]=h('28ea89005cdcaafe')
    gate=bytearray(h('e03837 d0045c05d35e e09c37 f000 e05038 f000 e0be38 f000 e4aa 28 5cdcaafe'))
    for site,buf in ((12,h('e4aa c9fd d007 c23048 5c0ca96d a6aa285cdaaafe')),
                     (17,h('c5aac5aa 5cf0a66d')),(22,h('5c00166e'))):
        check(gate[site]==0xf0 and len(gate)-site-2<=127,'Upper branch')
        gate[site+1]=len(gate)-site-2
        gate+=buf
    out[0x2d6220]=bytes(gate)
    for i,pc in enumerate((0x1100,0x1200,0x14a0,0x1600,0x1300)):
        out[0x6e0000+pc]=low(i,DELAY[i])if i<2 else red(DELAY[i])if i==2 else upper(i,DELAY[i])
        if i<4:
            out[0x6e0000+SRC[i]]=mask(i)
    last=0
    for pc,buf in sorted(out.items()):
        check(pc>=last and any(a<=pc and pc+len(buf)<=z for a,z,_ in (*SPARE,*PRIOR)),
              'Out of reserved areas or overlapping')
        last=pc+len(buf)
    return sorted(out.items())


def apply(image):
    return d.p.d.yew.join(image,image,edits(image))
