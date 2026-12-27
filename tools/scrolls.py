"""The four fusion scrolls, field rewards, lodgings and family conversations."""
from contextlib import closing
import sqlite3
from .story_images import LYCHEE as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal,fairies
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'scrolls'
h=bytes.fromhex
SCROLLS=('galaxy','flare','wall','tempest')
INDEX={0x99f+j:f'{69418+75*j}w:2' for j in range(4)}
INDEX.update({0x997:'69287s',0x999:'69336s',0xae0:'76355w 76364w 76372w',0xae3:'76439w::0b75',
              0x768:'14854s 14879s',0x769:'14891s 14921s',
              0x87b:'40852w 40856m 40858m',0x87c:'40880s 40886m 40888m',
              0x487:'50262s 50272s 50280s 50288w 50305w 50319s 50333s',
              0x722:'63418s 63429w 63431w 63447w 63460s 63464s 63470s'})
LINES={i:tuple(int(x.split(':')[0][:-1])for x in spec.split())for i,spec in INDEX.items()}
CHOICES=(40856,40858,40886,40888)
CASES=dict(muse=(0x768,'','3f=a',1),charl=(0x769,'','40=a 3f=0',1),both=(0x769,'','40=a 3f=a',1),
           absent=(0x768,'','3f=0',1),alone=(0x769,'','40=0',1),
           reward=(0xae0,'','47=0 dc=1 d9=f',1),cargo=(0x997,'','04=0',1),goods=(0x999,'','0e=0',1),
           sisters=(0x487,'','32=c',4),sinon=(0x722,'','36=c 80=a',2))
STOPS={}
for j,k in enumerate(SCROLLS):
    for role in (j,7-j):
        key=k+str(role)
        CASES[key]=(0x99f+j,'',f'c3=0 a9={role}',1)
        STOPS[key]=f'09{0x90+j:02x}'
for role in range(8):
    CASES['job'+str(role)]=(0xae3,'',f'd9=f dc={1+2*(role%3)} a9={role}',1)
for i,k in [(0x87b,'ake'),(0x87c,'village')]:
    CASES[k]=(i,'0','',1)
    CASES[k+'no']=(i,'1','',1)
    STOPS[k]='4f0d'


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/('arrival-'+key if key in ('goods','cargo')else key)


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,pick,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK=pick or '0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4100',
               RS_TOWN_SCROLLS=key)
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    if i in (0xae0,0x997,0x999):
        extra.update(RS_TOWN_WALLET='175',RS_TOWN_SAVINGS='0')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


SPELLS={69418:'Galaxy!',69493:'Crimson Flare!',69568:'Light Wall!',69643:'Tempest!'}
REPLACE={0x487:h('5d7b44957c'),0x722:h('6f7844027a')}
BANKS={'46':(0x99f,0x997,0x768),'48':(0x9a0,0x999,0x769),'4A':(0x9a1,0xae0,0x87b),
       '56':(0x9a2,0xae3,0x87c),'6C':(0x487,0x722)}


def translate(cart,db,glyphs,n,mode,ops):
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    if n in SPELLS or n==76439:
        differences={}
        if n==76439:
            # Ellen uses the SFC's informal first person. Steam writes 私.
            differences[n,5]=('あたし','私')
            check(ja.count('。[*end')==8,'Job punctuation')
            ja=ja.replace('。[*end','[*end')
        versions=voices.variants(cart,dict(line=n,ja=ja,en=en),ops,glyphs,differences)
        if n in SPELLS:
            end=SPELLS[n]
            check(all(e.endswith(' '+end) for _,_,e in versions),'Scroll name')
            versions=[(roles,j,e[:-len(end)]+'⏸'+end) for roles,j,e in versions]
        return betrothal.render(n,mode,versions,joins=(h('2c24'),) if n in SPELLS else None)
    jp=betrothal.native(ops,glyphs)
    if n==50305:
        jp=jp.replace('ないのよあんた','ないのよ。あんた')
    check(residents.japanese(jp)==residents.japanese(ja)!='','Source '+str(n))
    if n==76372:
        check(en.count('[*newline*]')==1,'Wilmington break')
        en=en.replace('[*newline*]',' ')
    if n==50262:
        en=town.resolve(en)
    return betrothal.render(n,mode,[(None,ja,en)])


def groups(cart):
    check(r.sha(cart)==base.SHA,'Scroll parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        glyphs.update({0x2275:'義',0x23a3:'勉'})
        for i in INDEX:
            rows=[]
            *passages,(_,_,tail,_)=captain.passages(i,cart,INDEX)
            for n,mode,pre,ops in passages:
                if n==76439:
                    # The Japanese sentence ends in a final call to B85.
                    entries,forms=town.archive()
                    words=voices.decode(entries[i]['ops'],forms)
                    last=next(x for x in words if x.pc==ops[-1].end)
                    check(last.encode()==tail[:2]==h('0b85'),'Job helpers')
                    ops.append(last)
                    tail=tail[2:]
                part=translate(cart,db,glyphs,n,mode,ops)
                post=h('2c') if ops[-1].code==44 else b''
                if n in SPELLS:
                    check(pre==h('474b004d28'),'Scroll window')
                    pre=h('474b004f1d28')
                if n==40852:
                    check(pre==h('10024f244b004d28'),'Ake menu')
                    pre=pre[:-2]+h('4f1d28')
                    post=h('24')
                if n==50272:
                    check(ops[-2].code==44 and ops[-1].code==36,'Ellen pause')
                    post=h('2c24')
                if n==76364:
                    check(pre==h('2a3c0501231e04'),'Merchant reward')
                    pre=h('2a4f1d3c0001221e04')
                    part[0]['pages']=((' '*9+part[0]['en'].strip(' ⏸\n'),),)
                if n==76372:
                    pre+=h('4f1d')
                if n in CHOICES:
                    check(len(part[0]['pages'])==len(part[0]['pages'][0])==1,'Rest option')
                    post=h('24') if n in (40856,40886) else b''
                if n==63429:
                    part[0]['cues']={1:h('2b20')}
                if n==63431:
                    check(pre==h('2b20'),'Stammer')
                    pre=residents.NEXT
                part[0]['pre']=pre+part[0]['pre']
                part[-1]['post']=post
                rows.extend(part)
            result[i]=rows,tail
    return result


def changes(cart):
    source=groups(cart)
    survey=field_blocks.cartridge_audit.survey(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(source.pop(i))for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey,
                                       replaces={i:REPLACE[i]for i in ids if i in REPLACE}))
    check(not source,'Lost scene')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
