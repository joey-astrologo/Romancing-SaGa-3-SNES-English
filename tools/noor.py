"""Khalid’s memory in Sinon and the rumor about the City of Kings."""
from contextlib import closing
import sqlite3
from .story_images import WINTERGREEN as base
from . import checkpoint,field_blocks,batch,residents,town_choices as town,captain,marjoram_tavern as m
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'noor'
h=bytes.fromhex
OPENING={'khalid':'stock','edited':'Luna','wide':'WWWWWWWW'}
NAMES={'rumor':'stock','short':'I','long':'WWWWWWWW','again':'stock'}
CASES={k:(0x70d,'',('1a=2' if k=='again' else '1a=0')+' a9=3',1) for k in NAMES}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def inputs(name):
    keys={t:m.juniper_forest.inputs(t,'khalid','wait') for t in range(910)}
    delay=0
    if name!='stock':
        actions,delay=m.rename(name)
        for a,b,key in actions:
            for t in range(a+1,b+1):
                keys[t]=key
    return ' '.join(f'{t}={k}' for t,k in sorted(keys.items()) if k is not None),910+delay


def capture(cart,key):
    from . import teak_trade,residents_check
    from .chicory_assist import encoded
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    if key in OPENING:
        a,b=residents_check.bounds(cart,0x847)
        keys,ready=inputs(OPENING[key])
        extra=dict(RS_NOOR_START=f'{a:X}',RS_NOOR_END=f'{b:X}',RS_NOOR_KEYS=keys,RS_NOOR_READY=str(ready))
        if key=='edited':
            extra['RS_NOOR_HOLD']='1'
        teak_trade.capture(path,cart,script='noor.lua',extra=extra)
        return
    i,_,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3800',RS_TOWN_LEADER='4',
               RS_TOWN_NAME=encoded(4,NAMES[key]).hex())
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={0x70d:'46762s 46767s 46775w 46789s 46791s 46796w 46814s'}
# Steam moved the second speaker's sentence into 46762. Count the text once.
LINES={0x847:m.LINES,0x70d:(46762,46775,46789,46791,46796,46814)}
BANK='61'


def memory(cart):
    records=m.source(cart)
    m.wording(records)
    cursor=m.STOCK
    result=[]
    for n,record in records.items():
        pre=cart[cursor:record['start']]
        cursor=record['end']
        if n==59384:
            check(pre.endswith(h('4f1b29')),'First call')
            pre=pre[:-3]+h('4f1a29')
        if n==59418:
            pre+=h('4f1a')
        if n==59425:
            pre+=h('4f1b')
        if n in (59386,59420):
            pre+=h('24')
        if n in (59332,59339,59352,59470,59476,59488,59502,59512):
            check(pre in (h('28'),h('29'),b''),'Unexpected change of speaker')
            pre+=h('4f40')
        if n in (59541,59545):
            check(pre==h('2b20'),'Closing delay')
            pre=h('4f40')
        if n==59534:
            check(pre.endswith(h('2b1029')),'Last call')
            pre=pre[:-3]+h('2b2c29')
        if n==59445:
            check(pre.startswith(h('2b20')),'Thought hold')
            # Let Khalid finish his thought during part of the silent hold.
            check(pre.startswith(h('2b202a2b28')),'Silent hold')
            pre=h('2b382a2b10')+pre[5:]
        timed=59384<=n<=59445
        pages=m.PAGES[n]
        if n==59437:
            pages=(('Did something...','Did something','happen to her?'),)
        if n==59445:
            pages=(('@!',),)
        width=7 if n in (59384,59386,59399,59405,59412,59418,59420,59425,59430) else 9
        en=record['english'].replace('*newline',' ').replace('*pause','⏸')
        if n==59445:
            en=en.replace('Khalid','@')
        result.append(dict(line=n,number=n,pre=pre,post=b'' if timed else h('2c'),
                           pages=pages,ja=record['ja'],en=en,mode='s',width=width,height=3,
                           auto_wrap=n!=59445 and any(batch.width(v)>128 for p in pages for v in p)))
    check(cart[cursor:m.END]==h('2b081e53174b2b08110432084a'),'Sinon handoff')
    return result,cart[cursor:m.END]


def rumor(cart):
    result=[]
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        check(db.execute("select unity_en from slots where category='places' and slot=38").fetchone()==('City of Kings',),
              'Gate location')
        for n,mode,pre,ops in captain.passages(0x70d,cart,INDEX):
            if n is None:
                return result,pre
            binding={46762:{'*NPCname $04':(h('4a04'),'@')},46775:{'*NPCname $04':(h('4a04'),'@')},
                     46796:{'*place $26':(h('3b26'),'City of Kings')}}
            row=town.source_row(db,glyphs,n,ops,bindings=binding.get(n))
            text=row['en']
            if n==46762:
                text,greeting=text.split('⏸')
            if n==46767:
                check(text=='⏸','Steam greeting split')
                text=greeting.strip()
            if n==46775:
                check(text.count('?')==1,'Rumor pause')
                text=text.replace('?','?⏸')
            if n==46791:
                pre+=h('24')
            if n==46814:
                check(text.count('?')==1,'Denial pause')
                text=text.replace('?','?⏸')
                pre+=h('4f40')
            width,height=(14,4)if mode=='w'else(9,3)
            wide=residents.pages(text.replace('@','WWWWWWWW'),width,height)
            pages=tuple(tuple(s.replace('WWWWWWWW','@')for s in page)for page in wide)
            if n==46775:
                pages=(('@, have you','heard the rumors?'),pages[1])
            post=h('2c') if ops[-1].code==44 else b''
            check(len(pages)-1+bool(post)==sum(op.code==44 for op in ops),'Input count '+str(n))
            row.update(number=46762 if n==46767 else n,en=text,width=width,height=height,
                       mode=mode,pre=pre,post=post,pages=pages)
            result.append(row)


def groups(cart):
    check(r.sha(cart)==base.SHA,'Wrong parent')
    return {0x847:memory(cart),0x70d:rumor(cart)}


def changes(cart):
    scripts={i:town.compile_group(g) for i,g in groups(cart).items()}
    return field_blocks.edits(cart,scripts,bank=BANK,replaces={0x847:h('a26942ee6c')})


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
