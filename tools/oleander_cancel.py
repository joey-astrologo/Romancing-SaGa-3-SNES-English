"""Yarmouth Defend cancellation on top of the guarded main draw."""
import re
import struct
from . import oleander as o
from .remaster import check

r,h=o.r,o.h
WAITS=(1693,1602,1603,1600,1230)


def edits(b,waits=WAITS):
    q=o.q
    result=dict(o.edits(b))
    q.region(b,0x688000,0x688200,'ae337389b0cfaacb76250e75fd2c48431516855d6d35ae575f1c2be2f0aba865')
    q.region(b,0x686f00,0x686f80,'36ae6faef3c242ad93c5ca577134ba3ac9f147dca2213882fcdb67cb026a6fb9')
    check(r.sha(b[0x687000:0x687200])=='2c4ab67233eeaa3b6698bc49ee81eb89da918f231f2bfc84764ec0b4caab334d' and
          r.sha(b[0x686b00:0x686d00])=='24bfa632076eb7120fe19de58a14b6582958dafe0189231a3c61fbf459874fb7' and
          r.sha(b[0x687200:0x6872be])=='bdf22c0b0516b2cc65e9f80cb82e52bea9e2d26f3eb215b8340b074da8c76236',
          'Changed cancellation')
    refs=[m.start()for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..\x68))',b,re.S)
          if 0x687000<=int.from_bytes(m[1],'little')<0x687200]
    check(refs==[0x688624]and b[0x688624:0x688628]==h('bf007068'),'New pointer to palace table')
    # Move all 256 words without rebuilding them. Keep the 8-bit Square
    # LUT at the old address and use the remainder for its cancel code.
    result[0x688000]=b[0x687000:0x687200]
    result[0x688626]=h('80')
    result[0x687000]=result.pop(0x688100)
    result[0x688210]=result[0x688210].replace(h('bf008168'),h('bf007068'))
    # Earlier hits check B4A. On the new source bytes which missed,
    # ensure fallthrough at B4A by pointing to an unrelated FD03F0 row.
    for src,*_ in o.ROWS.values():
        pc=0x686b00+2*(src%256)
        if not any(b[pc:pc+2]):
            check(b[0x687501]!=src%256,'Wrong sentinel')
            result[pc]=h('0100')
    # The conditional branch at 7219 can reach 71FD. The active B4A
    # path, including all its stack addresses, remains unchanged.
    result[0x68721a]=h('e2')
    result[0x6871fd]=h('4c0071')
    # At this point A is the event, P, A and X have already been saved.
    entry=h('c93c0b d0 1a a5aa 29ff00 aa bf007068 29ff00 f0 0b aa a5ac 29ff00 c9fd00 f0 07')
    native=entry.index(h('f007'))+2
    check(native==31 and 5+entry[4]==20+entry[19]==native,'Bad cancel miss')
    code=entry+b[0x687225:0x6872be]
    for i in range(0,18,2):
        src=(0x687500+i).to_bytes(3,'little')
        check(code.count(src)==1,'Missing address')
        code=code.replace(src,(0x686f00+i).to_bytes(3,'little'))
    # All of the new commands begin with a single byte glyph.
    code=code.replace(h('e02500'),h('e00000'))
    check(len(code)<253 and code.count(h('e00000'))==2,'Bad gate')
    result[0x687100]=code
    rows=bytearray(result[0x688300])
    check(len(waits)==len(o.ROWS),'Missing delay')
    for i,wait in enumerate(waits):
        check(0<wait<2048,'Invalid wait')
        struct.pack_into('<H',rows,1+18*i+16,wait)
    result[0x686f00]=bytes(rows)
    return sorted(result.items())


def apply(b,waits=WAITS):
    return o.q.yew.join(b,b,edits(b,waits))
