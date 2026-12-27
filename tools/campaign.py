"""Mikhail's field reports, the defense of the outpost and Fullbright's rewards."""
from contextlib import closing
import sqlite3
from .story_images import PAPAYA as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal,fairies,story_space as space
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'campaign'
h=bytes.fromhex
NAMES={59:'Pappenheim',67:'Bradley',68:'Collins',69:'Patton',86:'Edwin'}
BRIEFS=dict(swamp=0xab1,gate=0xab4,forces=0xab9,morale=0xabc,air=0xabe,
            soldiers=0xac1,baron=0xac3,forest=0xac5,terrain=0xac8)
INDEX={i:str(n)+'w'for i,n in zip(BRIEFS.values(),(18925,18974,19095,19149,19194,19296,19333,19370,19415))}
INDEX.update({0xab3:'18958w',0xab6:'19007w 19012m 19015m 19018m',0xab8:'19071w',
              0xabb:'19124w 19132w',0xabd:'19174w',0xac0:'19220s',0xac9:'19431w',0xaca:'19442w',
              0xadd:'76251w 76260w',0xade:'76283w 76287w 76301w',0xadf:'76324w 76336w'})
LINES={i:tuple(int(x[:-1])for x in spec.split())for i,spec in INDEX.items()}
CHOICES=(19012,19015,19018)
FLAGS=('b3=2','b3=3','b3=5','b3=6','88=1','a5=1','a5=3','a5=5','a5=f')
CASES={k:(0xaac,'2','88=0 a5=0 b3=0 '+flag,1)for k,flag in zip(BRIEFS,FLAGS)}
CASES['standby']=(0xaac,'3','88=0 a5=0 b3=2',1)
for key,i in [('charge',0xab3),('reinforce',0xab8),('retreat',0xabb),('loanne',0xac0),('victory',0xac9),('loss',0xaca),('treaty',0xabd)]:
    CASES[key]=(i,'','b3=0 72=0',1)
CASES['west']=(0xac9,'','b3=0 72=8',1)
CASES['peace']=(0xabd,'','b3=0 72=8',1)
for j,name in enumerate(('balanced','collins','patton')):
    CASES[name]=(0xab6,str(j),'b3=0 72=8',1)
for key,i,flag in [('league',0xade,0),('war',0xade,5),('goods',0xadf,0)]:
    CASES[key]=(i,'',f'47=0 8c={flag} dc=1 d9=f',1)
STOPS={'loanne':'3570'}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/('report-'+key if key in BRIEFS else key)


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,pick,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK=pick or '0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3900',
               RS_TOWN_CAMPAIGN=key)
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    if i in (0xade,0xadf,0xabd):
        extra.update(RS_TOWN_WALLET='175',RS_TOWN_SAVINGS='0')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


def groups(cart):
    check(r.sha(cart)==base.SHA,'Campaign parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        for k,v in {0x21a3:'列',0x23c1:'到',0x23c4:'征',0x22d2:'功',0x22c2:'制'}.items():
            check(glyphs.setdefault(k,v)==v,'Campaign glyph')
        for slot,name in NAMES.items():
            a,raw,en=db.execute("select offset,raw,unity_en from slots where category='characters' and slot=?",(slot,)).fetchone()
            check(cart[a:a+8]==raw and en==name,'Officer name')
        for i in INDEX:
            rows=[]
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=rows,pre
                    continue
                jp=betrothal.native(ops,glyphs)
                ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
                check(residents.japanese(jp)==residents.japanese(ja)!='','Campaign source '+str(n))
                for slot,name in NAMES.items():
                    en=en.replace(f'[*NPCname ${slot:02X}]',name)
                row,=betrothal.render(n,mode,[(None,ja,en)])
                post=h('2c')if ops[-1].code==44 else b''
                if i in BRIEFS.values():
                    check(pre==h('095f2f')+(i+1).to_bytes(2,'big')+h('0ab04e022e2e'),'Sitrep choices')
                    pre+=h('4f1d')
                if n in (18958,19124):
                    check(pre[-2]==77,'Campaign panel')
                    pre=pre[:-2]+h('4f1d')+pre[-1:]
                if n==19007:
                    check(pre.endswith(h('4d0961')),'Outpost command')
                    pre=pre[:-3]+h('4f1d0961')
                if n in CHOICES:
                    check(len(row['pages'])==len(row['pages'][0])==1,'Officer choice')
                    post=h('24') if n!=CHOICES[-1] else b''
                if n in (76251,76287):
                    # The Abyss League opening ends in a newline. Both outcomes
                    # follow it with a complete reply in the same panel.
                    pre+=residents.NEXT
                if n in (76260,76301,76336):
                    check(pre==h('2a3c0501231e04'),'Award')
                    pre=h('2a4f1d3c0001221e04')
                    text=en.strip(' ⏸\n')
                    row['pages']=((' '*round((224-batch.width(text))/8)+text,),)
                row.update(pre=pre,post=post)
                rows.append(row)
    return result


BANKS={k:tuple(list(INDEX)[j::len(space.EXTRA)]) for j,k in enumerate(space.EXTRA)}


def changes(cart):
    pending=groups(cart)
    initial=space.expand(cart)
    installed=checkpoint.compose(cart,base.SHA,initial)
    survey=field_blocks.cartridge_audit.survey(installed)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(pending.pop(i))for i in ids}
        edits.extend(field_blocks.edits(installed,scripts,bank=bank,survey=survey))
    check(not pending,'Unplaced campaign script')
    return space.merge(cart,initial,edits)


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
