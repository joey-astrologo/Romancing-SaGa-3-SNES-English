"""English grouped amounts for the business ledger and live auction."""
from . import ageratum as base,checkpoint
from .remaster import check
f,r=base.firms,base.r


LABELS={313:'Value:',314:'Forecast:',49:'-',51:', ',63:'Day ',69:' aurums.'}


def masks(start):
    data=bytearray(11*128)
    for i,s in enumerate('0123456789,'):
        ink,step=f.latin.letter(s,f.batch.FONT)
        check(step==(3 if s==',' else 7),'Trade figure width')
        for shift in range(4):
            for x,y in ink:
                col=x+1+start+shift
                data[i*128+shift*32+y//8*16+col//8*8+y%8]|=128>>(col%8)
    return bytes(data)


def changes(cart):
    check(r.sha(cart)==base.SHA,'Amount parent')
    code=f.name_entry.assemble('trade_money')
    check(len(code)<=0x6e0,'Trade figures')
    parts={0x7000:code,0x7720:masks(0),0x80c0:masks(4)}
    hexbytes=bytes.fromhex
    edits=[(0x43c9a,hexbytes('858c29ff00'),hexbytes('5c00706cea')),
           (0x47352,hexbytes('a00400bd0a'),hexbytes('a000008019')),
           (0x473cb,hexbytes('fabd0800'),hexbytes('5c10706c'))]
    prefix=f.name_entry.assemble('trade_labels',defines=['FUNDS'])
    check(len(prefix)==0x5c7 and prefix.startswith(f.name_entry.assemble('trade_labels')),'Business prefix trampoline')
    parts.update({0x20c0:prefix[-7:],0x88a0:f.encoded('You received '),
                  0x88c0:f.encoded('You put in '),0x88e0:f.encoded('Bid ')})
    original=cart[0x43bb7:0x43c34]
    check(r.sha(original)=='b4957ec71e75843f8bbb03f366f225c9f26c1ef3994010aff67088e6bdf016f5','Old bid reader')
    funds=f.name_entry.assemble('trade_funds')
    check(len(funds)<=len(original),'Contribution routine')
    edits.append((0x43bb7,original[:len(funds)],funds))
    for a,source,call in [(0x44865,'aaaa','20b73b'),(0x449a6,'4faa','20d03b'),(0x44c25,'4faa','20d03b')]:
        old=hexbytes('a90800a2'+source+'20343ca9450020a83a')
        edits.append((a,old,hexbytes(call)+b'\xea'*12))
    q=hexbytes('ad4ef5a200009b20c701a90200a2000a20343ca9360020a83a')
    edits.extend([(0x4c5a4,q,q[-6:]+q[:-6]),
                  (0x4a591,hexbytes('20473d'),hexbytes('20003c')),
                  (0x447b4,hexbytes('a200009b20473da93f008003'),hexbytes('20f03b800d')+b'\xea'*7)])
    for k,(i,text) in enumerate(LABELS.items()):
        ptr=0x87a0+32*k
        parts[ptr]=f.encoded(text)
        edits.append((0x6c6240+2*i,bytes(2),ptr.to_bytes(2,'little')))
    return edits+list(f.guarded(cart,parts))


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def capture(cart):
    folder=f.ROOT/r.sha(cart)[:8]/'boundaries'
    f.teak_trade.capture(folder,cart,script='trade_money.lua',
                         extra={'RS_TRADE_SCRIPT':str(r.TEST/'business.lua')})
