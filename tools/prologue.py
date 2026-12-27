"""The four automatic Morastrum panels use FF:3971 instead of the field interpreter."""
from contextlib import closing
import sqlite3
from struct import pack
from . import mimosa as base,checkpoint,latin,batch,name_entry,event_direct,teak_trade
from .remaster import check
r=base.r
ROOT=r.WORK/'attract'
LINES=(15685,15707,15731,15756)
IDS=range(0x805,0x809)
TABLE=0x7588
PAGES="""\
Once every 300 years,
the Rise of Morastrum—an event
where the dark star blocks out the sun—
threatens the very existence of our world.

All born in that year are doomed
to perish before its end.
Whether man or beast, none have
a chance at survival.
/
However, there came a time
when a sole child did survive.
He was entranced by the power of death,
using it to conquer the world.

He came to be known as the Archfiend,
opening the Abyss Gates and unleashing
the Sinistrals: the four lords of the Abyss.
Yet one day, he simply vanished.
/
From that time on, the Sinistrals
crushed the world under their heel.
Another 300 years passed,
and again a child defied fate.
She did not give in to the same powers
that controlled the Archfiend, and
came to be known as the Matriarch.
With the aid of mighty allies,
she drove the Sinistrals back into the pit
from whence they came and sealed
the gates behind them.
/
It has been nearly two decades since
the previous rising of Morastrum,
and 300-odd years since the appearance
of the Matriarch. Humanity now stands
at the fulcrum between hope and despair.

Will there be another child of destiny?
Will the child be righteous, evil, or another
force that the world cannot fathom?
""".strip().split('\n/\n')


def sources(cart):
    check(len(PAGES)==len(IDS)==len(LINES)==4,"Prologue screens")
    original=cart[0x3c093d:0x3c0bd7]
    check(r.sha(original)=='199fa54d1805aa5584c2c2e38953d096f89cfcc706a85f580fcd72bae4d2a43d','Prologue source')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyph={bytes.fromhex(k):s for k,s in db.execute('select code,glyph from glyphs')}
        # The SFC shares the long vowel bar with 一 and reuses the kana shapes.
        glyph.update({bytes.fromhex(k):s for k,s in [('214e','隠'),('2385','坊'),('2298','然'),('228e','四'),('24','\n')]})
        same=str.maketrans('一べへ','ーベヘ')
        for event,line,page in zip(IDS,LINES,PAGES):
            a,z=db.execute('select start,end from pointers where event_id=?',(event,)).fetchone()
            label,ja,en=db.execute('select label,ja,en from messages where line=?',(line,)).fetchone()
            original=''
            while a<z:
                b=cart[a:a+(2 if cart[a]<36 else 1)]
                original+=glyph[b]
                a+=len(b)
            check(label==f'mes{event:X}' and original.split()==ja.translate(same).split(),'Prologue Japanese')
            check(page.replace('—\n','—').split()==en.split() and len(page.splitlines())<=11,'Prologue English')


def points(page):
    ink=set()
    for y,s in enumerate(page.splitlines(),1):
        if s:
            p,w=latin.compose(s,batch.FONT)
            check(w<=232,'Wide prologue row '+s)
            ink.update(((256-w)//2+x,16*y+j)for x,j in p)
    return ink


def blocks(page):
    ink=points(page)
    edge={(x+i,y+j)for x,y in ink for i in (-1,0,1)for j in (-1,0,1)}
    cells={}
    for x,y in edge:
        key=x//16,y//16
        tile=cells.setdefault(key,bytearray(64))
        pos=x%16//8*16+y%16//8*32+y%8*2
        tile[pos]|=128>>(x%8)
        if (x,y)in ink:
            tile[pos+1]|=128>>(x%8)
    for row in range(1,1+len(page.splitlines())):
        yield [bytes(cells.get((x,row),bytes(64)))for x in range(1+max((x for x,y in cells if y==row),default=-1))]


def layout(cart):
    sources(cart)
    check(all(k!=0x59 for _,k,_ in event_direct.SLOT.iter_unpack(cart[0x410000:0x413c00])),'Prologue bank')
    free=checkpoint.mirror_gaps(r.rom_bytes(),cart,0x59,TABLE,TABLE+1024,reserved=((0x6c00,0x6e00),))
    parts={}
    def put(data):
        a=checkpoint.fit(free,len(data))
        parts[0x590000+a]=data
        return a
    tiles={}
    for event,page in zip(IDS,PAGES):
        script=bytearray()
        for row in blocks(page):
            script.append(0x24)
            for tile in row:
                if tile not in tiles:
                    tiles[tile]=len(tiles)
                script.extend(pack('>H',0x2000+tiles[tile]))
        p=put(bytes(script))
        parts[0x410000+5*event]=event_direct.SLOT.pack(p,0x59,p+len(script))
    check(len(tiles)<=512,'Prologue directory size')
    parts[0x590000+TABLE]=b''.join(pack('<H',put(tile))for tile in tiles)
    code=name_entry.assemble('prologue')
    check(len(code)<=0x3aa6-0x39e9 and cart.count(bytes.fromhex('20e939'),0x3f0000,0x400000)==1,'Prologue caller')
    parts[0x3f39e9]=code
    return parts


def changes(cart):
    check(r.sha(cart)==base.SHA,'Prologue parent')
    return [(pc,bytes(len(data)) if pc>>16==0x41 else cart[pc:pc+len(data)],data) for pc,data in layout(cart).items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folder(cart,skip=0):
    return ROOT/r.sha(cart)[:8]/str(skip)


def capture(cart,skip=0):
    teak_trade.capture(folder(cart,skip),cart,script='prologue.lua',extra={'RS_SKIP':str(skip)})
