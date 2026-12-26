"""Dahlia B with a narrow target gate and a cycle-matched Lobo fallback."""
from . import dahlia as d
from .remaster import check

PARENT=d.PARENT
SHA='5e0899fb47bfe3d1df025c3a35eabc4c155d65006889d42ccabe45aa1665f7d7'
REJECTED='304cf5242848a0f9a6e6de663c6165e03dea9bc26c5c18db7237dbf0c00103b5'
ROOT=d.r.WORK/'dahlia-fix'/'narrow'


def edits(image):
    d.guard(image)
    h=d.h
    # C2:44D6 precedes PLX, STX and the three long calls into ED:6070.
    # CMP #0 sets carry for the unsigned page subtraction. PLX overwrites
    # N/Z. The high-byte CMP sets fresh carry before either continuation.
    check(image[0x244d5:0x244df]==h('68 89ff fa 86aa 22804dea') and
          image[0x2a4d80:0x2a4d84]==h('22504bea'),'Changed target entry')
    # Route $0B00..11FF, preserving the native path for Faye ($1200).
    gate=[(0x244d6,h('c900')),(0x2d6074,h('e90b c907 90'))]
    _,jump,reader,tiles=d.target(True,400,39766)
    pc,body=reader
    # Keep the unsigned branch itself. Its extra cycle on low addresses
    # is intentional. Tune the low path to restore Lobo's exact CPU phase.
    old=d.s.padding(174)+h('18a566e2205cf1aafe')
    new=d.s.padding(168)+h('18a566e2205cf1aafe')
    check(len(old)==len(new)and body.count(old)==1,'Changed low continuation')
    body=body.replace(old,new)
    check(d.r.sha(body)=='7b25a145b6e5e8955c43304535c92179f6073b1137396fb98bf2b2fc9f073f77',
          'Changed B reader')
    return sorted(gate+[jump,(pc,body),tiles]+d.lower(True,27964))


def apply(image):
    cart=d.yew.join(image,image,edits(image))
    if d.r.sha(image)==PARENT:
        check(d.r.sha(cart)==SHA,'Unexpected Dahlia B cartridge')
    return cart
