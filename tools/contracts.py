"""Mercenary offers, the storeroom, the dolphin lead and bank transactions."""
import sqlite3
from contextlib import closing
from . import harebell as base,field_blocks,town_choices as town,checkpoint,residents,batch,fairies
from .remaster import check

r=base.r
h=bytes.fromhex
ROOT=r.WORK/'quests'
LINES={0x02f:(73252,73263,73265,73273,73277,73279,73306,73311),0x030:(73320,),
       0x71d:(63284,63295,63297,63305,63309,63311,63339,63343),0x71e:(63351,),
       0x88c:(70268,),0x88d:(70275,70289),0x88e:(70302,),0x890:(70334,),0x897:(70382,),
       0x8a3:(70435,),0x8a4:(70449,),0x8a6:(70467,70485,70504),
       0x8a7:(70516,70520,70522),0x8a8:(70557,)}
CASES={}
for side,i in [('stanley',0x2f),('faros',0x71d)]:
    for label,pick,v in [('victory','0',8),('defeat','0',0),('pass','1',0)]:
        CASES[side+label]=(i,pick,'df=0 72='+str(v),1)
CASES.update(dolphin=(0x88c,'','9d=2 f3=0',1),poor=(0x88e,'','',1),
             special=(0x890,'','f3=4',1),purchase=(0x88e,'','9d=2',1),sold=(0x897,'','df=0',1),
             anna=(0x8a3,'','f4=0 bc=4',1),
             bank=(0x8a6,'','35=0',1),card=(0x8a6,'','35=0',1),
             full=(0x8a6,'','35=0',1),lord=(0x8a6,'','35=c',1))
FUNDS={'purchase':(2000,0),'card':(500,1000),'full':(500,1000),'poor':(999,0),'limit':(10000,1000),
       'decline':(500,11000),'withdraw':(500,11000),'partial':(500,700)}
for key in ('withdraw','partial','limit','decline'):
    CASES[key]=(0x8a6,{'limit':'','decline':'1'}.get(key,'0'),'35=0',1)
STOPS={'anna':'1716','dolphin':'1b04','special':'1b18'}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    wallet,savings=FUNDS.get(key,(500,0))
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),
               RS_TOWN_PAY='1',RS_TOWN_LIMIT='2400',RS_TOWN_WALLET=str(wallet),RS_TOWN_SAVINGS=str(savings))
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    if (picks and i==0x8a6) or key=='limit':
        extra.update(RS_TOWN_ITEM='F4')
    if key=='full':
        extra.update(RS_TOWN_FULL='1')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


def layout(row,pre,ops):
    n=row['line']
    mode,w,ht='s',9,3
    post=h('2c') if ops[-1].code==44 or n==70268 else b''
    if n in (73252,63284,70467):
        pre+=h('4f1d')
    if n==73306:
        pre=pre[:-1]+h('4f1d29')
    if n in (73252,63284,73306,73311,63339,63343,70467,70485,70504,70557):
        mode,w,ht='w',14,4
    if n in (73263,73265,63295,63297,70520,70522):
        mode,ht='m',1
        post=h('24') if ops[-1].code==36 else b''
    if ops[0].code==44:
        pre+=residents.NEXT
    if n==70268:
        post+=h('4f40')
    return dict(row,mode=mode,width=w,height=ht,pages=residents.pages(row['en'],w,ht),pre=pre,post=post)


def groups(cart):
    check(r.sha(cart)==base.SHA,'Contract parent')
    stock=r.rom_bytes()
    entries,forms=town.archive()
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):c for k,c in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        for i,ids in LINES.items():
            a=entries[i]['start']
            raw=town.event_rebuild.encode(entries[i],forms)
            check(stock[a:a+len(raw)]==raw==cart[a:a+len(raw)],'Native contract script')
            code,runs=town.split(entries[i],forms)
            check(len(runs)==len(ids)==len(code)-1,'Contract count '+hex(i))
            rows=[]
            for n,pre,ops in zip(ids,code,runs):
                if n in (73277,63309):
                    check(db.execute('select ja,en from messages where line=?',(n,)).fetchone()==('⏸','⏸')
                          and [x.code for x in ops]==[44] and pre==h('1e04'),'Payment cue')
                    rows[-1]['post']+=pre+h('2c')
                    continue
                rows.append(layout(town.source_row(db,glyphs,n,ops),pre,ops))
            result[i]=rows,code[-1]
    return result


BANK='67'


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups(cart).items()},bank=BANK)


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
