"""Isolated first Pidona business choices using the shared Bold glyphs."""
import re
from . import teak_trade as t,purslane as base,batch,latin,yew,event_direct
from .remaster import check
r=t.r
h=bytes.fromhex
FIRST,LAST=0x6c1100,0x6c1700
# Address, source size, current pen, native return pen and highlight span.
MENU=((0x7d4e,7,0x110,0x14f,0x612,0x6d6,'See Info'),
      (0x7d55,8,0x160,0x197,0x662,0x79e,'Buy Business'),
      (0x7d5d,6,0x1b0,0x1e3,0x732,0x7e6,'Partners & More'))


def w(value):
    return value.to_bytes(2,'little')


def tile(x,y):
    return (x&0x78)+2*(x&0x7f80)+(y&7)+16*(y&8)+64*(y&0x7f0)


def draw(idx,offset,delay):
    _,size,x,pen,start,end,label=MENU[idx]
    if offset:
        start=tile(x+offset,18)
        end=tile(x+offset+batch.width(label)-1,29)+1
    words={}
    for i,j in latin.compose(label,batch.FONT)[0]:
        dx=x+offset+i
        pos=tile(dx,16+j)
        words[pos&~1]=words.get(pos&~1,0)|((128>>(dx%8))<<(8*(pos%2)))
    code=bytearray()
    for addr,raw in sorted(words.items()):
        code+=b'\xa9'+w(raw)+b'\x0d'+w(0x2000+addr)+b'\x8d'+w(0x2000+addr)
    if delay:
        code+=b'\xa2'+w(delay)+h('ca d0 fd')
    for dp,n in ((0xbf,pen),(0xd0,start),(0xd2,end)):
        code+=b'\xa9'+w(n)+bytes([0x85,dp])
    code+=b'\xa0'+w(size)+b'\xa2'+w(13 if idx==1 else 12)+h('a90100 60')
    return bytes(code)


def highlight():
    # Use the same fifteen tile attributes as the native erase loop.
    # The second row retains the original intervals.
    pen=(FIRST&65535)+24
    data=b''.join(w(v) for v in (0x112,0x11a,0x124,0xd2,0xdc,0xe6,4,5,6,5,5,5))
    return data+b'\xbf'+w(pen-24)+h('6c a8 bf')+w(pen-12)+h('6c aa 5ce9c0c4')


OFFSETS=(9,-12,-13)
DELAYS=(7360,5695,5825)


def code_and_entries(offsets=OFFSETS,delays=DELAYS):
    code=bytearray(highlight())
    entries=[]
    # Only C4:C2BF requests this group. Leave the normal message and
    # company functions alone, including on later pages of this same menu.
    for i in range(3):
        entries.append(FIRST+len(code))
        code+=draw(i,offsets[i],delays[i])[:-1]
    # Resume at the remaining three native slots, returning directly to
    # the caller of C4:C2BF. The groups use the same exclusive upper bound.
    code+=h('a91000 a21300 5cc53ac4')
    check(FIRST+len(code)<LAST,'Business label overflow')
    return bytes(code),entries


def build(cart,offsets=OFFSETS,delays=DELAYS):
    check(cart[0x4c2d8:0x4c2e2]==h('a90d00 a21300 20c53a 60'),'Changed choice group')
    stock=r.rom_bytes()
    lo,hi=FIRST-4194304,LAST-4194304
    check(cart[FIRST:LAST]==stock[lo:hi]==cart[lo:hi],'Used label space')
    for image in (cart,stock):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x6c))',image,re.S):
            check(not FIRST-8<=int.from_bytes(m[1],'little')<LAST+8,'Potential label operand')
    for start,bank,end in event_direct.SLOT.iter_unpack(cart[0x410000:0x413c00]):
        check(bank!=0x6c or start>=LAST&65535 or (end or 65536)<=FIRST&65535,'Event overlap')
    check(cart[0x4c0e0:0x4c0e9]==h('bf23c4c4 0a a8 a20500') and
          cart[0x4c423:0x4c42f]==h('8900 8e00 9300 6900 6e00 7300'),'Changed menu cursor')
    code,entries=code_and_entries(offsets,delays)
    return yew.join(cart,cart,[(0x4c2d8,h('5c')+entries[0].to_bytes(3,'little')),
                               (0x4c0e0,h('5c18116c')),(FIRST,code)])
