"""The Show of Wonders entrance, admission and audience reactions."""
from contextlib import closing
import sqlite3
from .story_images import ACORN as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'wonders'
h=bytes.fromhex
CASES={
    'sign':(0x8ed,'','',1),
    'pitch':(0x8ee,'','ad=f',1),
    'first':(0x8ef,'','ad=1',1),
    'paid':(0x8f0,'','ad=f',1),
    'buy':(0x8f0,'0','ad=0',1),
    'exact':(0x8f0,'0','ad=0',1),
    'decline':(0x8f0,'1','ad=0',1),
    'short':(0x8f0,'','ad=0',1),
    'fairy':(0x8f1,'','9c=0',1),
    'crowd':(0x8f2,'','',1),
    'bystander':(0x903,'','',1),
    'exit':(0x685,'0','a9=0',1),
    'stay':(0x685,'1','a9=7',1),
    'figurine':(0x686,'','9d=4',1),
    'full':(0x686,'','9d=4',1),
    'spot':(0x6c9,'1','de=0 a9=3',1),
    'basecamp':(0x6c9,'0','de=0 a9=2',1),
    'climb':(0x6c9,'1','de=0 a9=5',1),
    'again':(0x6c9,'1','de=1 a9=0',1),
    'refuse':(0x8f7,'','',1),
}
STOPS={'exit':'1614','basecamp':'163f'}
WALLETS={'figurine':175,'full':175,'buy':250,'exact':10,'short':9,'decline':250,'paid':5}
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
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4100')
    if i in (0x8ee,0x8f1,0x8f2):
        extra['RS_TOWN_WONDERS']='1'
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    if key=='full':
        extra['RS_TOWN_FULL']='1'
    if key in WALLETS:
        extra.update(RS_TOWN_WALLET=str(WALLETS[key]),RS_TOWN_SAVINGS='0')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x8ed:'18247w',0x8ee:'18263w',0x8ef:'18286s',0x8f0:'18296s 18308m 18310m',
    0x8f1:'18331s 18339s 18352s 18357s 18363s 18368s',
    0x8f2:'18378s 18385s 18388s',0x8f5:'18441s',0x8f7:'18450s',0x903:'18698s',
    0x685:'38816w:2 38848m 38850m',0x686:'38907w 38876w',0x6c9:'74407w:2',
}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in spec.split())for i,spec in INDEX.items()}
CHOICES=(18308,18310,38848,38850)
PRIOR={0x8f1:h('e27c43d07d'),0x8f2:h('237f42657f')}
CENTER={18352:96,18357:96,18363:144,18368:144,18385:96,18388:96,18698:96}


def centered(text,width):
    text=text.strip()
    return ' '*round((width-batch.width(text))/8)+text


def translation(db,cart,n,ops,glyphs):
    if n in (38816,74407,38876,38907):
        ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
        if n==74407:
            check(en.count('[*khalid]A good a spot as any.')==1,'Camp source')
            en=en.replace('[*khalid]A good a spot as any.','[*khalid]As good a spot as any.')
        if n in (38816,74407):
            return voices.variants(cart,dict(line=n,ja=ja.strip(),en=en.strip()),ops,glyphs,{})
        # This script loads a fixed D7 immediately before the item grant.
        name,=db.execute("select unity_en from slots where category='items' and slot=215").fetchone()
        check(name=='Dolphin Figurine' and en.count('[*item $00]')==1,'Dolphin item')
        native='[*item $00]'+betrothal.native(ops,glyphs)
        check(residents.japanese(native)==residents.japanese(ja),'Dolphin source')
        return [(None,ja,en.replace('[*item $00]',name))]
    return betrothal.source(db,n,ops,glyphs,None)


def groups(cart):
    check(r.sha(cart)==base.SHA,'Wonders parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,0x2298:'然',0x23b1:'驚',0x23b9:'語'}.items():
            check(glyphs.setdefault(k,c)==c,'Wonders glyph')
        for i in INDEX:
            rows=[]
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=rows,pre
                    continue
                block=betrothal.render(n,mode,translation(db,cart,n,ops,glyphs))
                post=h('2c')if ops[-1].code==44 else b''
                if n in CENTER:
                    row=block[0]
                    row['pages']=((centered(row['en'],CENTER[n]),),)
                    if CENTER[n]==96:
                        row.update(width=6,height=2)
                    if n in (18363,18368):
                        check(ops[0].code==36,'Cheer offset')
                        pre+=h('24')
                if n==18247:
                    lines=block[0]['en'].strip().splitlines()
                    check(len(lines)==4,'Poster rows')
                    block[0]['pages']=(tuple(centered(x,224)for x in lines),)
                if n==18263:
                    check(pre==h('36ad0011d34b0129'),'Town crier')
                    pre=pre[:-1]+h('4f1d29')
                    block[0]['pages']=(('Come one! Come all!','Be startled and amazed','for only 10 aurums!'),
                                       ('If you have not seen our show,','you have not lived!'),
                                       ('Bring your partner!','Bring your kids!','Enjoy the show!'))
                if n==18339:
                    block[0]['pages']=(('Is...is it alive?', "It's not even moving."),)
                if n==18450:
                    block[0]['pages']=(('Better not.',"Wouldn't be worth",'the trouble.'),)
                if n in (18308,38848):
                    post=h('24')
                if n==38816:
                    check(pre==h('4b004d28'),'Exit window')
                    pre=h('4b004f1d28')
                    post=h('2c24')
                if n==74407:
                    check(pre==h('4b004d2833de004e0206cb37de'),'First camp')
                    pre=h('4b004f1d2833de004e0206cb37de')
                    post=h('2c24')
                if n==38907:
                    check(pre==h('339d0306834000d73c0501233a0042004e0c'),'Figurine grant')
                    length=betrothal.size(block)+1
                    pre=h('339d0306834000d73c00012242004e')+bytes([length])
                if n==38876:
                    check(pre==h('2e1e04'),'Figurine success')
                block[0]['pre']=pre+block[0]['pre']
                block[-1]['post']=post
                rows.extend(block)
    return result


BANKS={'4D':(0x8ed,0x8ee,0x8ef,0x8f0,0x8f1,0x8f2,0x8f5,0x8f7,0x903,0x686,0x6c9),
       '71':(0x685,)}


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i))for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey,
                                        replaces={i:PRIOR[i]for i in ids if i in PRIOR}))
    check(not remaining,'Unplaced show script')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
