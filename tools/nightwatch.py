"""The attack on the Vanguard inn and the retreat from the battlefield."""
from contextlib import closing
import sqlite3
from .story_images import APRICOT as base
from . import field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal,fairies,checkpoint
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'nightwatch'
h=bytes.fromhex
INDEX={0x86e:'40355s',0x870:'40489s:2',0xbd6:'37605s',0xbd7:'37610s',0xbd8:'37615s',0xbd9:'37620s',0x3b:'73559s'}
LINES={i:(int(x.split(':')[0][:-1]),)for i,x in INDEX.items()}
BANKS={'62':tuple(INDEX)}
CHOICES=()
CASES={k:(0x86e,'',f'a9={k[-1]} 97=3',1 if k.startswith('one') else 2)
       for k in ('duo0','duo1','duo2','duo4','duo7','one3')}


RESUME_OFFSET={'retreat':79}
CASES['retreat']=(0x3b,'','ad=7',1)


def folder(cart,k):
    return ROOT/r.sha(cart)[:8]/k


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,_,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK='0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_TIMED='1',
               RS_TOWN_LAST='19',RS_TOWN_NEXT='0f',RS_TOWN_LIMIT='4900')
    if key=='retreat':
        extra.update(RS_TOWN_RETREAT='1',RS_TOWN_LAST='2a',RS_TOWN_NEXT='17')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


def groups(cart):
    check(r.sha(cart)==base.SHA,'Night watch parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        for i in INDEX:
            if i==0x86e:
                # The second pause follows a call to one of four party replies.
                entry,forms=town.archive()
                e=entry[i]
                orig=town.event_rebuild.encode(e,forms)
                check(cart[e['start']:e['start']+len(orig)]==orig,'Inn event')
                code,runs=town.split(e,forms)
                ops,pause=runs
                pre,mid,tail=code
                check(mid.endswith(h('0bd6')) and len(pause)==1 and pause[0].code==44,'Inn reply')
                tail=mid+b'\x2c'+tail
                n,mode=40355,'s'
            else:
                (n,mode,pre,ops),(_,_,tail,_)=captain.passages(i,cart,INDEX)
            if n==40489:
                ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
                answers=voices.variants(cart,dict(line=n,ja=ja,en=en),ops,glyphs,{})
            else:
                answers=betrothal.source(db,n,ops,glyphs,None)
            rows=betrothal.render(n,mode,answers)
            if n in (40489,73559):
                for row in rows:
                    text=row['en'].strip()
                    check(batch.width(text)<=144,'Wide callout')
                    row.update(pages=((' '*round((144-batch.width(text))/8)+text,),),auto_wrap=True)
                    if row['roles']:
                        row['pre']=b''
                if len(rows)>1:
                    voices.dispatch(rows)
                pre+=h('24')
            rows[0]['pre']=pre+rows[0]['pre']
            if ops[-1].code==44:
                rows[-1]['post']=b'\x2c'
            result[i]=rows,tail
    return result


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups(cart).items()},bank='62')


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
