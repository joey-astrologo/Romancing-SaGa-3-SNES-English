"""Use the existing renamed-protagonist selector and live text compositor for Sarah."""
import re
from . import primula as p, event_direct
from .remaster import check

h,r=p.h,p.r
FIRST=0x6b0b00
EXIT=p.READER+28


def edits(cart,pc,end):
    p.check_reader(cart)
    loc=0x410000+5*0x47c
    low,bank,high=event_direct.SLOT.unpack_from(cart,loc)
    check(bank==0x4f and end==0x4f0000+high and 0x4f0000+low<=pc<end-5
          and cart[pc:pc+3]==h('4f5c02') and cart[pc+3]==cart[pc+4]!=0,'Wrong Sarah branch')
    check(cart[0x542200:0x54220d]==h('a57a c953 d041 a00100 b778 cd00') and
          cart[0x67a230:0x67a23d]==h('3f6cfeed f00d fa a778 c9ff f00d') and
          cart[EXIT:EXIT+4]==h('5c1f5841'),'Unexpected text dispatcher')
    check(cart[FIRST:FIRST+128]==r.rom_bytes()[FIRST-0x400000:FIRST-0x400000+128],
          'Name hook mirror in use')
    for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x6b))',cart,re.S):
        check(not FIRST-8<=int.from_bytes(m[1],'little')<FIRST+136,'Possible name hook reference')
    for n in range(3072):
        a,b,z=event_direct.SLOT.unpack_from(cart,0x410000+5*n)
        check(b!=0x6b or z<0xb00 or a>=0xb80,'Script in compositor')
    # Only the terminal rejection of the prior 4F 5C handler may be extended.
    hook=0x6b0967
    if cart[hook:hook+4]==h('5c300a6b'):
        hook=0x6b0a87
    check(cart[hook:hook+4]==h('5c8c1cc0'),'Unexpected speaker fallback')
    def word(number):
        return (number&65535).to_bytes(2,'little')
    gate=(h('a57a c94f d016 c220 a578 c9')+word(pc+1)+h('d00b a57b c9')+word(end)+
          h('d004 e220 8006 e220 5c8c1cc0 5c062254'))
    # Replicate the consumed-byte mask setup for bank 4F only. Leave the
    # bank 42/4D return and the kitchen reader's exact timing intact.
    mask=h('48 c220 a578 3a 290700 aa e220 68')
    check(cart[0x41581f:0x41581f+len(mask)]==mask and len(gate)==36,'Wrong mask entry')
    return [(hook,h('5c000b6b')),(FIRST,gate+mask+h('5c30a267')),(EXIT,h('5c240b6b'))]


def install(cart,pc,end):
    return p.q.yew.join(cart,cart,edits(cart,pc,end))


def check_installed(cart):
    first=0x6b0967
    if cart[first:first+4]==h('5c300a6b'):
        first=0x6b0a87
    signature=r.sha(cart[FIRST:FIRST+53])
    standard='32cc259d04ae3aaae552e3105f575a2052c0e35a98cad633c220e74592c0e429'
    # The Pidona label selector extends only the last rejection of the
    # Taftan chain. Pin both the original and extended forms independently.
    chain=r.sha(cart[0x6b0f00:0x6b1100])
    smiths=(chain=='54438a844c360050b9b9acd7ff535f8b6c697733cfa3d544bd109921dc55e4da' and
            r.sha(cart[0x6bce00:0x6bcf18])=='defbdfff31e8afa4a1a666e9bb4cd7436ee44ef613c2572ba0968409274ce4ad')
    taftan=(signature=='769965881a0d457721d9ab50a11aeb1ece486a63031d1a1510d57b8338644d13' and
            (smiths or chain=='ab64df21059b0a4af4e7a215b3774d68cd494df890a5ee5ba4392a4669d36c7d'))
    check(cart[first:first+4]==h('5c000b6b') and cart[EXIT:EXIT+4]==h('5c240b6b') and
          (signature==standard or taftan) and
          cart[0x4f85a1:0x4f85a4]==h('4f5c02') and
          event_direct.SLOT.unpack_from(cart,0x410000+5*0x47c)==(0x83c8,0x4f,0x861c),
          'Missing Quince reader or changed Sarah name branch')
