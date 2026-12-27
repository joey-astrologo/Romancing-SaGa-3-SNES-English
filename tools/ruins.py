"""Pidona ruins, the hunter and returning companions."""
from contextlib import closing
import sqlite3
from .story_images import PECAN as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'ruins'
h=bytes.fromhex
ROUTES={
    'warm':(0x99,3,'','0',1,'4f0d'),
    'cold':(0x99,4,'','1',1,''),
    'rest':(0x9a,0,'','0',1,'4f0d'),
    'skip':(0x9a,7,'','1',1,''),
    'monika':(0x588,7,'','',1,'2a17'),
    'empty':(0x588,3,'','',1,'2a17'),
    'woods':(0x58c,7,'fd=1','',6,''),
    'lord':(0x58c,2,'fd=1','',6,''),
    'julian':(0x84,0,'','1',1,''),
    'lost':(0x8c,1,'','',6,''),

    'ship':(0x8c,0,'','0',1,'0b39'),
    'kat':(0x8c,6,'31=0','',1,''),
    'wreck':(0x8c,5,'','1',1,''),
    'alloces':(0x581,0,'','',2,'4f07'),
    'hunter':(0x58c,0,'fd=1','',6,''),
    'stone':(0x588,1,'','',1,'2a17'),
    'sister':(0x84,5,'','0',1,'0b39'),
    'sarah':(0x84,7,'','1',1,''),
    'ellen':(0x87,2,'','0',1,'0b39'),
    'elder':(0x87,4,'','1',1,''),
    'party':(0x87,6,'','',6,''),
    'pub':(0x82,1,'','',1,'43'),
}
CUSTOM={'wreck':'WWWWWWWW','sarah':'WWWWWWWW','elder':'Luna'}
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
    if i in (0x581,0x99,0x9a):
        extra.update(RS_TOWN_RUINS='1')
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x581:'52933w',
    0x588:'53020w:2 53048w 53057w 53060w 53063w',
    0x590:'80701w:3',
    0x82:'68409s',
    0x84:'53151s::0085 53115p 53122m 53124m',
    0x87:'53209s::0088 53186p 53193m 53195m',
    0x8c:'53353s::3900 53365s 53373w 53385w 53389p 53392m 53394m',
    0x99:'71096w:2 71132m 71134m',
    0x9a:'71163m 71165m',
}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in spec.split()if not x.endswith('p'))for i,spec in INDEX.items()}
CHOICES=tuple(int(x[:-1]) for spec in INDEX.values()for x in spec.split()if x.endswith('m'))
SHIP=h('3337cc4e024e073331cc4e0200ed4d')


def greetings(cart,n,ops,ja,en):
    """The two returning sisters each have seven possible party leaders."""
    import re
    sarah=n==53151
    entries,forms=town.archive()
    for i,s in ((0x85,'3331cc0086390033a922ed2e3336cced2e3337cc5b7d2e2e'),
                (0x86,'552152617e7d'),(0x88,'390033a922ed2e3336cced2e3337cc5b7d2e2e')):
        a=entries[i]['start']
        check(town.event_rebuild.encode(entries[i],forms)==h(s)==cart[a:a+len(h(s))]
              and cart[0x410000+i*5:0x410005+i*5]==bytes(5),'Sister helper')
    check(b''.join(x.encode()for x in ops)==h('0085ea'if sarah else '0088ea'),'Sister call')
    def split(text):
        parts=re.findall(r'\[\*(\w+)\](.*?)\[\*end\1\]',text.replace('[*member $00]','@'))
        check(len(parts)==7 and ''.join(f'[*{k}]{v}[*end{k}]'for k,v in parts)==text.replace('[*member $00]','@'),
              'Incomplete greeting')
        return dict(parts)
    jp,english=map(split,(ja,en))
    absent=4 if sarah else 5
    check(set(jp)==set(english)==set(voices.TAGS)-{voices.TAGS[absent]},'Sister roles')
    rows=[]
    for j,tag in enumerate(voices.TAGS):
        expected={2:'@様！',6:'@さん！',7:'@様！'}.get(j,'@！')
        if sarah and j==5:
            expected='お姉ちゃん！'
        # The sister cannot recruit herself. The SFC helper uses a plain
        # leader name in this slot. Reuse Julian's unadorned template.
        check(jp.get(tag,jp['julian'])==expected,'Sister source '+tag)
        rows.append((range(j,j+1),expected,english.get(tag,english['julian'])))
    return rows


def translation(db,cart,n,ops,glyphs):
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    if n in (53151,53209):
        return greetings(cart,n,ops,ja,en)
    if n in (53020,80701,53353,71096):
        record=dict(line=n,ja=ja.replace('[*member $00]','@'),en=en.replace('[*member $00]','@'))
        return voices.variants(cart,record,ops,glyphs,{},bindings={h('3900'):'@'})
    answer,=betrothal.source(db,n,ops,glyphs,None)
    if n==53392:
        check(en.strip()=="e've got to get going.",'Missing W')
        return [(None,ja,'W'+en.strip())]
    if n==53373:
        check(en.count('I saw here,')==1,'Ship transposition')
        return [(None,ja,en.replace('I saw here,','I was here,'))]
    return [answer]


def groups(cart):
    check(r.sha(cart)==base.SHA,'Ruins parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        for i in INDEX:
            rows=[]
            carry=b''
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    if i==0x588:
                        check(pre==h('2b202a174e35b584'),'Tablet end')
                        pre=h('2b38')+pre[2:]
                    result[i]=rows,pre
                    continue
                if mode=='p':
                    check(pre==h('410019f34500062e2e') and [x.code for x in ops]==[44],'Party count')
                    carry=pre+h('2c')
                    continue
                block=betrothal.render(n,mode,translation(db,cart,n,ops,glyphs))
                post=h('2c')if ops[-1].code==44 else b''
                if n==53353:
                    check(pre==h('3337cc3331cc4d'),'Ship flags')
                    pre=SHIP
                if n==53385:
                    check(pre==h('4d28'),'Julian reply')
                    pre=h('4f1d28')
                if n==53020:
                    pre=h('4f1d')
                if n==53048:
                    pre+=h('24')
                if n in (53057,53060,53063):
                    if n==53057:
                        check(pre==h('2a47174d3c050123'),'Tablet window')
                        pre=h('2a47174d3c0001a2')
                    else:
                        check(pre==h('2b20'),'Inscription delay')
                        pre=h('2b38'if n==53063 else '2b20')+h('24')
                    line=block[0]['en'].strip()
                    block[0]['pages']=((' '*round((224-batch.width(line))/8)+line,),)
                if n in (52933,80701):
                    check(pre.endswith(h('28')),'Lead voice')
                    pre=pre[:-1]+h('4f1d28')
                if n==71096:
                    check(pre==h('10004b004d28'),'Warm room')
                    pre=h('10004b004f1d28')
                    post=h('2c24')
                if n in (53122,53193,53392,71132,71163):
                    post=h('24')
                block[0]['pre']=carry+pre+block[0]['pre']
                block[-1]['post']=post
                rows.extend(block)
                carry=b''
    return result


BANKS={'61':(0x590,0x588),'6D':(0x8c,),'67':(0x84,),'7D':(0x87,),'4D':(0x82,0x581,0x99,0x9a)}


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i))for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey))
    check(not remaining,'Unplaced ruins script')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
