"""The two independent enemy panels in the Evil Ogre fight."""
import re
from . import azalea_run as m, nutmeg_ogre as n, sorrel_targets as s, yew, name_entry
from .remaster import check

r,h,word=m.r,bytes.fromhex,s.word
PARENT=m.SHA
ROOT=r.WORK/'dahlia'
AREAS=((0x5ecb70,0x5ecb80,'eabb12682fb038f61741291e6abc4a025d553dfe736ecccd657026fb3f89a1a6'),
       (0x5eb030,0x5eb280,'8ed1a3c496eaee2d587e4154098ddb513f36efc2960fb299c27533e7b88fa466'),
       (0x618d50,0x619060,'eb0ee8f7e12ef95a54baf797959b48412f06d214c39da9a0b84d047a038fb33a'))


def parent():
    b=(m.ROOT/'test.sfc').read_bytes()
    check(r.sha(b)==PARENT,'Expected Azalea')
    return b


def sizes(wide):
    return (144,64)if wide else (128,48)


def upper(wide):
    # Interior starts at x=30. The final six columns hold the right edge.
    # Shift its corner two pixels further into the last tile than the SFC.
    width,_,ink,outline=n.pixels(wide)
    mid,cap=sizes(wide)
    out=bytearray(mid*2)
    for y in range(16):
        for x in range(mid//2):
            val=1 if (x-2,y)in ink else 3 if (x-2,y)in outline else 2*((x+y)&1)
            if x<6:
                val=3 if x in (0,5)else 1
            if x>=6+width:
                val=3 if x in (6+width,11+width)else 1
            pos=(y//8)*mid+16*(x//8)+(y%8)*2
            bit=128>>(x%8)
            if val&1:
                out[pos]|=bit
            if val&2:
                out[pos+1]|=bit
    for rows in (h('0000000000000000ffffff00ff00ffff'),h('ffffff00ff00ffff0000000000000000')):
        out+=rows*(cap//16-1)
        corner=h('0000000000000000c0c0f030f808fc04')if not rows[0]else h('fc04f808f030c0c00000000000000000')
        out+=bytes(((u&3)<<6)|(v>>2)for u,v in zip(rows,corner))
    return bytes(out)


def guard(b):
    stock=r.rom_bytes()
    n.q.z.identities(b)
    for start,end,digest in AREAS:
        check(b[start:end]==b[start-0x400000:end-0x400000]==stock[start-0x400000:end-0x400000]and
              r.sha(b[start:end])==digest,'Occupied panel area')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x61\x5e]))',b,re.S):
        check(not any(start<=int.from_bytes(match[1],'little')<end for start,end,_ in AREAS),'Existing panel reference')
    for i in range(0x410000,0x413c00,5):
        pc=int.from_bytes(b[i:i+3],'little')
        end=pc+int.from_bytes(b[i+3:i+5],'little')
        check(not any(pc<hi and lo<end for lo,hi,_ in AREAS),'Existing event')
    check(b[0x3fecc0:0x3fecc4]==h('5c00b35e')and b[0x5eb318:0x5eb31b]==h('4c00cb')and
          b[0x5ecb00:0x5ecb67]==name_entry.assemble('clove_extra')and
          b[0x5eb3c5:0x5eb3cd]==h('da48a51d5cc4ecff'),'Changed Clove dispatch')
    for pc,data in s.recipe(s.PAUSE,s.ACTIVE):
        check(b[pc:pc+len(data)]==data,'Changed Sorrel dispatch '+hex(pc))


def lower(wide,delay):
    # Enter only on Clove's existing X = 0B78 branch. Failed guards
    # go to the native continuation, never back to the dispatcher.
    gate=h('c9fd d005 a47e 4c30b0 4cc5b3')
    code=name_entry.assemble('nutmeg_ogre',defines=('WIDE',)if wide else ())
    check(code.count(h('5cc0ecff'))==1,'Changed lower fallback')
    code=code.replace(h('5cc0ecff'),h('4cc5b3ea'))
    offset=code.rindex(h('547e5e'))+3
    code=code[:offset]+s.wait.wait(delay)+code[code.index(h('cad0fd'),offset):]
    return [(0x5ecb04,h('6b')),(0x5ecb70,gate),(0x5eb030,code),(0x5eb100,n.tiles(wide))]


def target(wide,lead,delay):
    # Share Sorrel's upper grid path. Keep the non-Ogre continuation
    # within its existing delay budget.
    resume=h('18a566e2205cf1aafe')
    other=s.padding(168)+resume
    fallback=h('e00010 90')+bytes([len(other)])+other+s.padding(174)+resume
    gate=h('e0780b f0')+bytes([len(fallback)])+fallback
    gate+=h('c90200 f003 4c0483')
    # As in Sorrel, skip one native glyph, then finish the remaining
    # glyph before the border transfer. Both Ogre glyphs use two bytes.
    code=h('a9cf8d8304 e220 a961 8306 e6aa e6aa e672 e672')
    code+=h('a0')+word(lead)+h('88d0fd c220 a95084 8566 8574 aa e220 5cf5aafe')
    check(len(gate)+len(code)<=128,'Long target guard')
    body=(gate+code).ljust(128,b'\0')+h('08 e664 c230 48 da 5a 8b')
    mid,cap=sizes(wide)
    addr=0x8e80
    for dest,size in [(0x8430,mid),(0x8630,mid),(0x8280,cap),(0x8880,cap)]:
        body+=s.q.transfer(addr,dest,size,0x61)
        addr+=size
    body+=s.wait.wait(delay)+h('cad0fd ab7afa6828 5c544bea')
    check(len(body)<=0x130,'Long target reader')
    return [(0x2d6075,h('e4c900')),(0x6182cf,h('508d')),(0x618d50,body),(0x618e80,upper(wide))]


PARAMS=((43116,31292),(39766,27964))


def build(b,wide,*,lead=400,delay=None,low=None):
    if delay is None:
        delay=PARAMS[wide][0]
    if low is None:
        low=PARAMS[wide][1]
    guard(b)
    return yew.join(b,b,lower(wide,low)+target(wide,lead,delay))
