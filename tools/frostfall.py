"""Frostburg, Gwayne's farewell and the Holy Grail."""
from .story_images import KIWI as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal,fairies
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'frostfall'
h=bytes.fromhex
INDEX={0x097:'71007s 71017s 71027s 71035s 71042s 71069w',0x6e6:'39416w 39442w 39447w',
       0x4e6:'46204s 46226w 46241w'}
LINES={i:tuple(int(x[:-1])for x in spec.split())for i,spec in INDEX.items()}
CHOICES=()
CASES={'snow':(0x097,'','4f=7 fd=0',1),'duel':(0x6e6,'','96=c 70=0 71=0',1),
       'return':(0x6e6,'','96=c 70=0 71=0 72=0',1),
       'grail':(0x4e6,'','38=2',1),'full':(0x4e6,'','38=2',1),'cap':(0x4e6,'','38=2',1)}
BATTLE=CASES['duel']
STOPS={'duel':'191a','return':'1e68','grail':'1736','full':'1736'}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,pick,flags,count=BATTLE if key=='fight' else CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK=pick or '0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4400',
               RS_TOWN_FROST=key)
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    if i==0x4e6:
        extra.update(RS_TOWN_WALLET='175',RS_TOWN_SAVINGS='0')
        if key=='full':
            extra['RS_TOWN_FULL']='1'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


REPLACE={0x097:h('787a42c57b'),0x6e6:h('027a445d7b'),0x4e6:h('8e7d423d7e')}
BANKS={'62':tuple(INDEX)}


def groups(cart):
    from contextlib import closing
    import sqlite3
    check(r.sha(cart)==base.SHA,'Frostburg parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        for i in INDEX:
            rows=[]
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=rows,pre
                    continue
                row,=betrothal.render(n,mode,betrothal.source(db,n,ops,glyphs,None))
                if n==71069:
                    check(pre.endswith(h('4f3002044f3006004f301000')),'Welcome')
                    row.update(auto_wrap=True,width=9,height=3,mode='s',pages=(('   Welcome to Frostburg!',),))
                if n==39416:
                    check(pre==h('174d3c0501a3'),'Challenge')
                    pre=h('4f1d174d3c0001a2')
                if n==39442:
                    check(pre.startswith(h('3570813571812b48')),'Duel wait')
                    pre=pre[:7]+bytes([120])+pre[8:]
                if n==46204:
                    row.update(pages=(('You are truly impressive!',),),auto_wrap=True)
                if n in (46226,46241):
                    check(pre.endswith(h('3c0501234f300704')),'Grail panel')
                    # The third grant result jumps to event 123, encoded in
                    # the old window position. Keep that pair at offset +4.
                    bridge=h('4e020123') if n==46241 else b''
                    pre=pre[:-8]+bridge+h('4f1d3c0001224f300704')
                    row['joins']=(h('2c24'),)
                if mode=='w' and n!=71069:
                    row['pages']=tuple(tuple(' '*round((224-batch.width(line))/8)+line for line in page)for page in row['pages'])
                    row['auto_wrap']=True
                row.update(pre=pre,post=h('2c')if ops[-1].code==44 else b'')
                rows.append(row)
    return result


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g)for i,g in groups(cart).items()},bank='62',replaces=REPLACE)


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
