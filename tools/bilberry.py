"""SFC diagnostic labels, confined to event BFB. Leave its caller untouched."""
from . import checkpoint,field_blocks,teak_trade,windows
from .story_images import DAMSON as base
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'bilberry'
h=bytes.fromhex
BANK='48'
ID=0xbfb
NATIVE=0x3cdfb8
END=0x3ce019
CASES=('00','01','10','11')


def script(cart):
    stock=r.rom_bytes()
    check(cart[NATIVE:END+16]==stock[NATIVE:END+16] and
          cart[0xb7b1:0xb847]==stock[0xb7b1:0xb847] and
          cart[0xb83a:0xb844]==h('a9fb0b858de22020221b'),'Diagnostic event source')
    check(windows.dimensions(cart,0x20)==(12,10),'Diagnostic window')
    s=field_blocks.Script()
    pos=NATIVE
    def replace(raw,text):
        nonlocal pos
        original=h(raw)
        start=cart.index(original,pos,END)
        s.raw(cart[pos:start])
        blocks=s.row(text,12)
        # The first displayed flag byte depends on the frame of the read.
        # A skipped filler preserves one interpreter tick without drawing.
        check(blocks<=len(original),'Diagnostic label overflow')
        s.raw(h('4e0150')*(len(original)-blocks))
        pos=start+len(original)
    replace('c5c781ba','Debug')
    replace('557d','On')
    replace('556c','Off')
    replace('50506e','Map')
    replace('c764785056526b','Avoid battles')
    replace('557d','On')
    replace('556c','Off')
    replace('505150','Tile')
    s.raw(cart[pos:END])
    check(s.data[-33:]==stock[END-33:END],'Binary fields')
    return s


def changes(cart):
    return field_blocks.edits(cart,{ID:script(cart)},bank=BANK)


def build(cart):
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folder(cart,key):
    return ROOT/'sinon'/r.sha(cart)[:8]/key


def capture(cart,key):
    path=folder(cart,key)
    if not (path/'sha256.txt').exists():
        teak_trade.capture(path,cart,script='diagnostic_menu.lua',extra=dict(RS_DIAGNOSTIC=key))


if __name__=='__main__':
    before=base.read()
    cart=build(before)
    print(r.sha(cart),flush=True)
    for image in (before,cart):
        for key in CASES:
            capture(image,key)
