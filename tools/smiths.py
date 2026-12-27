"""Pidona smithing requests and Nora's assignments."""
from . import nightwatch as night
from contextlib import closing
import sqlite3
from . import captain,betrothal,field_blocks,residents,batch,checkpoint
from .remaster import check
from . import field_voices as voices

base,r,town,h=night.base,night.r,night.town,night.h
ROOT=r.WORK/'smiths'
CASES={}
for kind,choice in [('weapon',1),('armor',2)]:
    for full,n in [('',1),('limit',4)]:
        CASES[kind+full]=(0x50f,str(choice),f'49=0 c0=2 c1={n} c2={n}',1)
    flags=f'49={choice} c0=2 c1=5 c2=5 c4=f c5=f c6=f c7=f e4=0 e5=0 e6=0 e7=0 e8=0 e9=0 ea=0 eb=0 ec=0 ed=0 ee=0'
    for pick,desc in [(0,'first'),(5,'skip'),(2,'material'),(2,'supply')]:
        CASES[kind+desc]=(0x50d,str(pick),flags,1)
    late=flags+(' e4=f e5=f e6=f e7=f e3=4' if choice==1 else ' e9=f ea=f eb=f ec=f ed=7 e3=f e0=f e2=f')
    CASES[kind+'late']=(0x50d,'0',late,1)
    empty=flags+' e4=f e5=f e6=f e7=f e8=f e9=f ea=f eb=f ec=f ed=f ee=f'
    CASES[kind+'onlyskip']=(0x50d,'0',empty,1)
    if kind=='weapon':
        CASES['smithsupply']=(0x50b,'2',flags+' aa=0',1)
    row='c4=3 c5=b c8=' if choice==1 else 'c6=b c7=4 c9='
    for key,n in [('progress',1),('take',0),('full',0)]:
        CASES[kind+key]=(0x50d,'',flags+' '+row+str(n),1)


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK=picks or '0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_WALLET='175',RS_TOWN_SAVINGS='0',RS_TOWN_LIMIT='3900',RS_TOWN_SMITH='1')
    if key.endswith('supply'):
        extra.update(RS_TOWN_ITEM='0b' if not key.startswith('armor') else 'f2')
    if key.endswith('skip'):
        extra.update(RS_TOWN_LAST='43')
    if key.endswith('full'):
        extra['RS_TOWN_FULL']='1'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


NORA={0xaa8:'28694w',0xaa9:'28709s',0xaaa:'28719w',0xaab:'28734s'}
LINES={0xa77:(27579,),0xa8f:(28176,),0xa86:(27754,27760),0xaa2:(28401,28406),
       0xa87:(27775,27780),0xaa3:(28423,28428),0xa88:(27800,27807),0xaa4:(28447,28454),
       0xa89:(27821,27828,27840),0xaa5:(28467,28473,28485),0xa8a:(27849,),0xaa6:(28494,),
       0xa8c:(28000,),**{i:(int(v[:-1]),)for i,v in NORA.items()}}
CHOICES=(27579,28176)
BANKS={'46':(0x970,0x971,0x972,0x973,0x974,0x975,0x976),
       '4A':tuple(i for i in LINES if i not in (0xa77,0xa8f))}
WEAPONS=h('3b17350c1c3c49212b33103747183d204a11')
ARMOR=h('b4c564a1d9b55dcb95bbb6af545a65c6a69663cc566aa3')
MATERIALS=h('0b1e29cdf13bf2dcdb7473daa27562aa')
LABELS={0x970:(0,WEAPONS),0x971:(0,ARMOR),0x973:(32,WEAPONS),0x974:(32,ARMOR),
        0x975:(32,WEAPONS+ARMOR),0x976:(33,MATERIALS)}


def original(i):
    entries,forms=town.archive()
    return town.event_rebuild.encode(entries[i],forms)


def call(i):
    return i.to_bytes(2,'big')


def records(db):
    result={}
    for ids in LINES.values():
        for n in ids:
            ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
            result[n]=(ja,en)
    return result


def row(key,words,pre=b'',post=b'',width=14):
    pages=residents.pages(words,width,4)
    check(len(pages)==1,'Smithing page '+str(key))
    return dict(line=key,number=key,ja='',en=words,mode='w',width=width,height=4,
                pages=pages,pre=pre,post=post)


def recipes():
    mapping={}
    for gate in (0xa7d,0xa95):
        for op,(item,*args),_ in town.archive()[0][gate]['ops']:
            if op==0x45:
                product=args[0]
            if op in (-1,-2) and item not in (0xa87,0xaa3):
                x=original(item)
                check(x[0:2]==h('4021') and x[3:5]==h('0a8c'),'Material lookup')
                mapping[product]=x[2]
    check(set(mapping.values())==set(MATERIALS),'Missing material')
    return mapping


def labels(cart,db):
    result={}
    for helper,(variable,ids)in LABELS.items():
        rows=[]
        items=recipes().items() if helper==0x976 else zip(ids,ids)
        for product,item in items:
            a,raw,title=db.execute("select offset,raw,unity_en from slots where category='items' and slot=?",(item,)).fetchone()
            check(title and cart[a:a+len(raw)]==raw,'Smith item')
            text=title
            if helper in (0x973,0x974):
                prefix='' if item in (0xc5,0xbb,0xc6) else 'an ' if title[0] in 'AEIOU' else 'a '
                text=prefix+title+'.'
            if helper==0x975:
                text+='.'
            part=row((helper,product),text,post=b'\x2e',width=9 if variable==0 else 14)
            check(part['pages']==((text,),),'Split equipment name')
            length=len(town.compile_group(([part],b'')).data)
            part['pre']=bytes([0x45,int(variable==0),product,0x4e,2,0x4e,length])
            rows.append(part)
        rows[0]['pre']=h('4f5c')+rows[0]['pre']
        result[helper]=rows,b''
    return result


def groups(cart):
    check(r.sha(cart)==base.SHA,'Smith parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(night.fairies.GLYPHS)
        result=labels(cart,db)
        messages=records(db)
        def text(i):
            first=messages[LINES[i][0]][1]
            if len(LINES[i])>1:
                check(first==messages[LINES[i][1]][1],'Different smith voices')
            return first.strip('⏸\n ')
        for i in NORA:
            (n,mode,pre,ops),(_,_,tail,_)=captain.passages(i,cart,NORA)
            ans=betrothal.source(db,n,ops,glyphs,None)
            result[i]=[row(n,ans[0][2],pre,b'\x2c',14 if mode=='w'else 9)],tail
        check(text(0xa77)==text(0xa8f),'Skip option')
        result[0x972]=[row(27579,text(0xa77),width=9)],b''
        for off in (0,28):
            a=0xa86+off
            x=original(a)
            check(x.endswith(call(a+1)),'Craft start')
            result[a]=[row(LINES[a][0],text(a),residents.NEXT,residents.NEXT)],x[-3:]
            x=original(a+1)
            result[a+1]=[row(LINES[a+1][0],text(a+1))],x[x.index(h('4100')):]
            x=original(a+2)
            intro=text(a+2)
            suffix=' [*ART $20][*item $20].'
            check(intro.endswith(suffix) and x[9:11]==h('3a20'),'Working item')
            result[a+2]=[row(LINES[a+2][0],intro[:-len(suffix)],x[:9],b'\x24'+call(0x973+bool(off)))],x[-3:]
            x=original(a+3)
            product=text(a+3)
            check(product.endswith(' [*item $20]') and x.startswith(h('3a20')),'Completed item')
            grant=h('4220')+call(a+4)
            check(x.count(grant)==1,'Delivery')
            pre=row(LINES[a+3][0],product.removesuffix(' [*item $20]'),post=h('240975')+residents.NEXT+grant)
            failure=LINES[a+3][-1]
            result[a+3]=[pre,row(failure,messages[failure][1].removeprefix('. '))],x[-3:]
            x=original(a+4)
            result[a+4]=[row(LINES[a+4][0],text(a+4).removeprefix('. '))],x[x.index(call(a+5)):]
        want=' [*item $21] '
        first,last=text(0xa8c).split(want)
        check(last.endswith(' [*item $20].'),'Crafting material')
        result[0xa8c]=[row(28000,first,post=h('24097624')),row('craft',last.removesuffix(' [*item $20].'),post=h('240975'))],b''
        return result


def links(cart):
    entries,_=town.archive()
    used={x for e in entries for op,args,_ in e.get('ops',()) if op in (-1,-2,0x30,0x32) for x in args}
    check(all(entries[i].get('empty') and i not in used for i in BANKS['46']),'Occupied helper')
    for i in (0xa76,0xa8e,0xa77,0xa8f):
        a=entries[i]['start']
        data=original(i)
        check(cart[a:a+len(data)]==data,'Menu source')
        if i in (0xa76,0xa8e):
            check(data[18:22]==h('263a0024'),'Item slot')
            yield a+19,h('3a00'),call(0x970+(i==0xa8e))
        else:
            check(data[:9]==h('2620b920c85c655227'),'Cancel slot')
            yield a+1,data[1:5],h('09724e03')


def changes(cart):
    by_id=groups(cart)
    survey=field_blocks.cartridge_audit.survey(cart)
    changes=list(links(cart))
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(by_id.pop(i)) for i in ids}
        changes.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey))
    check(not by_id,'Missing smith group')
    from . import smiths_gate
    return changes+smiths_gate.edits(cart,changes)


def combined(cart):
    return changes(cart)+night.changes(cart)


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,combined(cart))
