"""Back after the temporary Defend title uses a separate call."""
from . import jasmine as j, name_entry
from .remaster import check
import re


def edits(image):
    code=name_entry.assemble('jasmine_cancel')
    lo,hi=0x687200,0x6872c0
    check(j.r.sha(image[0x6a9140:0x6a9170])=='2f134e2a561001769c06b2b68282a0c6c1f32db0af6c213a8b058fbf865e9ffe'and
          image[0x6a915a:0x6a9160]==j.h('68285cdaaafe'),'Changed cancel path')
    check(j.r.sha(image[lo:hi])=='6f94a46fa71b013e9d3340aea1cb97c1a6bfafd9d433481195140ea7d7f6a1e1'and
          image[lo:hi]==image[lo-0x400000:hi-0x400000]==j.r.rom_bytes()[lo-0x400000:hi-0x400000]and
          len(code)<=hi-lo,'Occupied cancel routine')
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x68))',image,re.S):
        check(not lo<=int.from_bytes(m[1],'little')<hi,'Existing reference')
    for pos in range(0x410000,0x413c00,5):
        start=int.from_bytes(image[pos:pos+3],'little')
        end=start+int.from_bytes(image[pos+3:pos+5],'little')
        check(not(lo<end and start<hi),'Event overlap')
    return [(lo,code),(0x6a915a,j.h('5c007268'))]


SHA='653e5f2f17d5e1266b32506dd2028e8e268e07faf548048acaac268148e62da7'


def combined(b):
    return sorted(j.edits(b)+edits(b))


def apply(b):
    cart=j.yew.join(b,b,combined(b))
    if j.r.sha(b)==j.PARENT:
        check(j.r.sha(cart)==SHA,'Changed Jasmine restore')
    return cart
