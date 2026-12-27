"""Loanne, advice in Myules and the doors of Castle Leonid."""
from contextlib import closing
import sqlite3
from .story_images import OAK as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'court'
h=bytes.fromhex
ROUTES={
    'nora':(0x50a,6,'','',2,'4101'),
    'ring':(0x583,0,'','',1,'2a17'),
    'intercept':(0x419,0,'36=a','',2,'4000'),
    'sister':(0x421,7,'','',1,''),
    'wide':(0x421,7,'','',1,''),
    'male':(0x458,0,'88=0 80=8 36=c','',1,'2a48'),
    'female':(0x458,7,'88=0 80=8 36=c','',1,'2a48'),
    'yo':(0x476,1,'','',1,''),
    'advice':(0x4d5,0,'','',1,'0f00'),
    'gate':(0x4d7,0,'38=1','',1,'2a48'),
    'door':(0x4d7,5,'38=2','',1,'2a48'),
    'princess':(0x4d7,7,'38=2','',1,'2a48'),
    'grail':(0x4e8,0,'','',1,'1736'),
}
CUSTOM={'wide':'WWWWWWWW'}
NAMES={k:CUSTOM.get(k,voices.NAMES[v[1]]) for k,v in ROUTES.items()}
CASES={k:(i,p,f'30=0 35=0 37=0 {flags} a9={role}',count)for k,(i,role,flags,p,count,_)in ROUTES.items()}
STOPS={k:v[-1]for k,v in ROUTES.items()if v[-1]}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    from .chicory_assist import encoded
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,pick,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    actor=voices.ACTORS[ROUTES[key][1]]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK=pick or '0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4100',
               RS_TOWN_LEADER=str(actor),RS_TOWN_NAME=encoded(actor,CUSTOM.get(key,'stock')).hex())
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={0x50a:'64356s',0x583:'52963s',0x419:'50952s 50974s',0x421:'51157w::3900',0x458:'48698w::3900',0x476:'49541s',
       0x4d5:'58387s',0x4d7:'45501s 45501p 45514s:2',0x4e8:'46296s'}
LINES={i:tuple(dict.fromkeys(int(x.split(':')[0][:-1])for x in spec.split()))for i,spec in INDEX.items()}
CHOICES=()


def groups(cart):
    check(r.sha(cart)==base.SHA,'Court parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        check(glyphs.setdefault(0x214b,'構')=='構','Nora glyph')
        for i in INDEX:
            rows=[]
            carry=b''
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    if i==0x50a:
                        check(pre==h('2b202a48000300eb01172036490337c02b204101ec011720'),'Nora departure')
                        pre=h('2b70')+pre[2:]
                    result[i]=rows,pre
                    continue
                if mode=='p':
                    check(pre==h('4f0f4f4e073338124e022e2e') and [op.code for op in ops]==[44],'Castle gate')
                    carry=pre+h('2c')
                    continue
                if n in (48698,45514):
                    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
                    answers=voices.variants(cart,dict(line=n,ja=ja.replace('[*member $00]','@'),en=en),ops,glyphs,
                            {(45514,7):('仕方ありませんわ','仕方ないわ')},bindings={h('3900'):'@'})
                else:
                    answers=betrothal.source(db,n,ops,glyphs,None)
                block=betrothal.render(n,mode,answers)
                if n==49541:
                    block[0]['pages']=(('  Yo!',),)
                if n==51157:
                    check(pre==b'','Member speech')
                    pre=h('4f1d')
                if n==48698:
                    pre+=h('4f1d')
                if n==52963:
                    check(pre.endswith(h('3c0505a3')),'Ring window')
                    block[0]['pages']=((' '*round((144-batch.width('The ring...'))/8)+'The ring...',),)
                if n==46296:
                    check(pre.endswith(h('3c0501231e04')),'Grail window')
                    block[0]['pages']=(tuple(' '*round((144-batch.width(line))/8)+line for line in block[0]['pages'][0]),)
                block[0]['pre']=carry+pre+block[0]['pre']
                block[-1]['post']=h('2c')if ops[-1].code==44 else b''
                rows.extend(block)
                carry=b''
    return result


BANKS={'67':(0x458,0x421),'4D':(0x476,0x4d5,0x4e8,0x50a,0x583),'73':(0x419,0x4d7)}


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i))for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey))
    check(not remaining,'Unplaced court script')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
