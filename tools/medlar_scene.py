"""Leonid's answer about the Grail and the moving forest bubble."""
from contextlib import closing
import json
import sqlite3
from unittest.mock import patch
from . import checkpoint,field_blocks,batch,residents,sfc,teak_trade,larkspur_forest_run as forest
from .story_images import PERSIMMON as base
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'medlar'
LINES={0x4e3:(46151,46173),0x49f:(47110,)}
h=bytes.fromhex
HELPER=0x978
CUE=0x75772e
GRAIL=0x427e3d
CASES=('direct','other','julian','monika')
TICKS={'julian':139521,'monika':140621}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key.replace('monika','princess')


def capture(cart,key):
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    if key in TICKS:
        t=TICKS[key]
        shots=[t-8,t+12,t+28,t+44,t+65]
        if key=='julian':
            forest.q.capture(path,cart,forest.BASE,'lady','stock',forest.plan()[0],shots)
        else:
            with patch.object(forest,'altplan',return_value=(forest.altplan()[0],shots)):
                forest.alternative(path,cart,'stock')
    else:
        _,_,lo,hi=list(sfc.event_ranges(r.rom_bytes()))[0x4e3]
        extra=dict(RS_EVENT='4E3',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK='0',
                   RS_TOWN_FLAGS='a9='+('3' if key=='other' else '0'),RS_TOWN_PARTY='1',
                   RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3500')
        teak_trade.capture(path,cart,script='residents.lua',extra=extra)


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rev=sfc.reverse({h(code):c for code,c in db.execute('select code,glyph from glyphs')})
        raw={};pages={}
        for k in (46151,46173,47110):
            jp,en=db.execute('select ja_cells,en from messages where line=?',(k,)).fetchone()
            raw[k]=b''.join(sfc.control(c) or rev[c] for c in sfc.symbols(json.loads(jp)))
            pages[k]=tuple(' '.join(x.split()) for x in en.split('⏸') if x.strip())
    return raw,pages


def changes(cart):
    raw,pages=source()
    original=cart[GRAIL:GRAIL+144]
    check(original[:10]==h('4b014d2804e52c4f1d29') and original[10:82]==raw[46151],
          'Different Grail question')
    check(cart[CUE:CUE+7]==h('4f33')+raw[47110]+h('2b18'),'Missing forest scream')
    check(pages[47110]==('Eeek!',) and pages[46173]==('Bwa-ha-ha-ha!',),'Changed reactions')
    grail=field_blocks.Script()
    grail.raw(original[:10])
    for i,line in enumerate(pages[46151]):
        if i:
            grail.raw(h('24' if i==1 else '4f40'))
        page,=residents.pages(line,14,4)
        grail.rows(page,14,4)
        grail.raw(h('2c'))
    grail.raw(original[82:97])
    grail.rows(pages[46173],9,3)
    check(grail.data.endswith(original[97:119]),'Grail laugh changed')
    grail.raw(original[119:])
    cry=field_blocks.Script()
    cry.raw(h('4f33'))
    cry.rows(pages[47110],9,3)
    edits=field_blocks.edits(cart,{0x4e3:grail,HELPER:cry},bank='61',replaces={0x4e3:h('3d7e42cd7e')})
    edits.append((CUE,cart[CUE:CUE+7],h('09784e01502b17')))
    return edits


def build(cart):
    return checkpoint.compose(cart,base.SHA,changes(cart))


if __name__=='__main__':
    import sys
    before=base.read()
    cart=before if 'control' in sys.argv else build(before)
    print(r.sha(cart),flush=True)
    for key in CASES:
        capture(cart,key)
