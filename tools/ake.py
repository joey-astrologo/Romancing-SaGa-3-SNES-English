"""Root of Life exchange, Tatyana's return and Ryblov exits."""
from contextlib import closing
import sqlite3
from .story_images import MARULA as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'ake'
h=bytes.fromhex
CASES={
    'empty':(0x6b3,'','d9=0 a9=0',1),
    'trade':(0x6b3,'0','d9=0 a9=0',1),
    'refuse':(0x6b3,'1','d9=0 a9=1',1),
    'full':(0x6b3,'0','d9=0 a9=5',1),
    'roll0':(0x8be,'','d5=4 ac=0',1),
    'crowd':(0x8be,'','d5=4 ac=0',6),
    'road':(0x70e,'','42=a ab=0',2),
    'dock':(0x70f,'','42=a ab=0',2),
    'natural':(0x8be,'','d5=4 ac=0',1),
    'remark':(0x8e7,'','ac=0',1),
    'lord':(0x6b3,'0','d9=0 a9=2',1),
    'sword':(0x6b3,'1','d9=0 a9=3',1),
    **{f'roll{j}':(0x8be,'','d5=4 ac=0',1) for j in range(1,8)},
}
STOPS={'remark':'43'}
NAMES={}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,pick,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK=pick or '0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4100',
               RS_TOWN_AKE=key)
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    if key in ('road','dock'):
        extra['RS_TOWN_ROSTER']='00002112' if key=='road' else '00002812'
    if key=='natural':
        extra['RS_TOWN_ROLL']='-1'
    if key.startswith('roll'):
        extra['RS_TOWN_ROLL']=key[-1]
    if i==0x6b3:
        extra.update(RS_TOWN_WALLET='175',RS_TOWN_SAVINGS='0')
        if key!='empty':
            extra['RS_TOWN_ITEM']='fe'
        if key=='full':
            extra['RS_TOWN_FULL']='1'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x6b3:'41920w:2:3a00 41932w:2:3a00 41957m 41959m 41974s:2',
    0x6b4:'41984w',
    0x8d1:'17955w 17966w::4f2f00',
    0x8d2:'17980s',0x8e7:'18210s',0x70e:'46847s',0x70f:'46883s',
}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in spec.split())for i,spec in INDEX.items()}
CHOICES=(41957,41959)
ITEMS=('Root of Life','Twig of Life')
DRAW=h('4f3f104011084f231011124014214f22131400')


def trade(db,cart,n,ops,glyphs):
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    def names(text):
        return text.replace('[*item $00]',ITEMS[0]).replace('[*item $01]',ITEMS[1])
    if n==41932:
        record=dict(line=n,ja=names(ja.strip()),en=names(en.strip()))
        return voices.variants(cart,record,ops,glyphs,{},bindings={h('3a00'):ITEMS[0]})
    parts=[]
    for op in ops:
        if op.code==0x3a:
            slot,=op.args
            parts.append(f'[*item ${slot:02X}]')
        else:
            parts.append(betrothal.native([op],glyphs))
    jp=''.join(parts)
    if n==41984:
        check(jp=='持ちきれないみたいねまた、来て。','Full bag')
        jp=jp.replace('ねまた','ね。また')
    check(residents.japanese(jp)==residents.japanese(ja),'Trade source '+str(n))
    return [(None,ja,names(en))]


def alias_rows(db,cart,ops,glyphs):
    from .myules_third import aliases
    ja,en=db.execute('select ja,en from messages where line=17966').fetchone()
    tag='[*indirectNPCname $00]'
    check(ops[0].encode()==h('4f2f00') and
          residents.japanese(tag+betrothal.native(ops[1:],glyphs))==residents.japanese(ja),'Alias source')
    prefix,ending=en.split(tag)
    check(prefix.endswith(' ') and ending=='.⏸','Alias punctuation')
    start,=betrothal.render(17966,'w',[(None,ja,prefix.strip())])
    # EF00 holds the original slot. EF20 is temporary and B3A reloads it
    # before the party routine uses it. Never replace the drawn alias ID.
    start.update(pre=DRAW+residents.NEXT,post=h('24412000ef'))
    result=[start]
    for slot,(a,raw,name)in enumerate(aliases()[:8],33):
        check(cart[a:a+8]==raw,'Alias name data')
        row,=betrothal.render(17966,'w',[(None,name,name+'.')])
        size=betrothal.size([row])
        check(0<size<256,'Alias skip')
        row.update(line=(17966,slot),pre=bytes((0x45,0x20,slot,0x4e,2,0x4e,size)))
        result.append(row)
    result[-1]['post']=h('2c')
    return result


def groups(cart):
    check(r.sha(cart)==base.SHA,'Ake parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,0x2327:'渡'}.items():
            check(glyphs.setdefault(k,c)==c,'Ake glyph')
        items=tuple(db.execute("select unity_en from slots where category='items' and slot in (254,232) order by slot desc"))
        check(items==tuple((name,)for name in ITEMS),'Ake items')
        for i in INDEX:
            rows=[]
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=rows,pre
                    continue
                if n==17966:
                    check(pre==DRAW,'Alias draw')
                    rows.extend(alias_rows(db,cart,ops,glyphs))
                    continue
                source=trade(db,cart,n,ops,glyphs)if i in (0x6b3,0x6b4)else betrothal.source(db,n,ops,glyphs,None)
                block=betrothal.render(n,mode,source)
                post=h('2c')if ops[-1].code==44 else b''
                if n==41920:
                    check(pre==h('34d9020ada4100fee8'),'Trade operands')
                    pre+=h('4f1d')
                    block[0]['pages']=(('I could make Twig of Life','if I had Root of Life...'),)
                if n==41932:
                    check(pre==h('4f0ffe4e022e2e4f2428'),'Root check')
                    post=h('24')
                if n==41957:
                    post=h('24')
                if n==41974:
                    check(pre.endswith(h('42014e0406b406b44f57fe4d')),'Grant before consuming')
                    block[0]['pages']=(('Here you go! One','Twig of Life!'),)
                if n==41984:
                    check(pre==h('4d'),'Inventory full')
                    pre=h('4f1d')
                if n==17955:
                    check(pre==h('410019f345000608d24d'),'Recruit capacity')
                    pre=pre[:-1]+h('4f1d')
                block[0]['pre']=pre+block[0]['pre']
                block[-1]['post']=post
                rows.extend(block)
    return result


BANKS={'61':(0x6b3,),'4D':(0x8d1,0x8d2,0x8e7,0x70e,0x70f,0x6b4)}


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i))for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey))
    check(not remaining,'Unplaced Ake script')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
