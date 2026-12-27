"""The fourth Abyss Gate. Keep the two departures and the original party tests."""
from contextlib import closing
import sqlite3
from . import snowberry as base, field_blocks, town_choices as town, residents, fairies, batch, checkpoint
from . import captain,field_voices as voices
from .abyss import ACTORS
from .remaster import check

r=base.r
ROOT=r.WORK/'fourth'
h=bytes.fromhex
# Event, voice, live name, scene flags, handoff before the next action.
ROUTES={
    'call':(0x74e,0,'WWWWWWWW','32=8',''),
    'sister':(0x74e,5,'stock','32=8',''),
    'highness':(0x74e,2,'stock','32=8',''),
    'lady':(0x74e,7,'stock','32=8',''),
    'boy':(0x74f,4,'Li','39=8 bf=1',''),
    'stranger':(0x74f,4,'stock','39=8 bf=0',''),
    'tyrese':(0x74f,4,'WWWWWWWW','39=8 bf=8',''),
    'destiny':(0x758,0,'stock','32=8','174e'),
    'leave':(0x756,4,'stock','39=a','4820'),
    'julian':(0x757,0,'WWWWWWWW','32=a 39=0','4820'),
    'ellen':(0x757,5,'stock','32=a 39=0','4820'),
    'lord':(0x757,2,'stock','32=a 39=0','4820'),
    'monika':(0x757,7,'stock','32=a 39=0','4820'),
    'shout':(0x74d,0,'stock','32=a 39=0','0758'),
    'shock':(0x753,4,'stock','39=a','0758'),
    'sarah':(0x754,0,'stock','32=a 39=8','0758'),
}
TRANSFER=('stow','full')
ROUTES.update({k:ROUTES['leave'] for k in TRANSFER})
CASES={k:(i,'',flags+' a9='+str(role),1 if k in TRANSFER else 2)for k,(i,role,_,flags,_) in ROUTES.items()}
STOPS={k:v[-1] for k,v in ROUTES.items() if v[-1]}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    from .chicory_assist import encoded
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,_,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    _,role,name,_,stop=ROUTES[key]
    actor=ACTORS[role]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4000',RS_TOWN_LEADER=str(actor),
               RS_TOWN_NAME=encoded(actor,name).hex())
    if stop:
        extra.update(RS_TOWN_LAST=stop[:2],RS_TOWN_NEXT=stop[2:])
    if key in TRANSFER:
        extra.update(RS_TOWN_TRANSFER=key,RS_PARTY=str(r.TEST/'party.lua'))
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


ADDRESS='3331cc4e0439004e06'
INDEX={0x74d:'34982b:2',0x74e:'35018b:2 35045s:4:'+ADDRESS,
       0x74f:'35086s 35091s',0x750:'35097s 35102s',0x751:'35108s 35115s:1:3900',
       0x753:'35138b',0x754:'35157b',0x756:'35222w 35231w 35248w 35266w',
       0x757:'35346s 35375s:5',0x758:'35474s'}
ALTERNATES={35045:(35052,35059,35066),35375:(35381,35389,35396)}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in specs.split())for i,specs in INDEX.items()}
for i in (0x74e,0x757):
    LINES[i]+=ALTERNATES[LINES[i][-1]]


def source(db,glyphs,n,ops):
    def fetch(number):
        return db.execute('select ja,en from messages where line=?',(number,)).fetchone()
    raw=b''.join(x.encode()for x in ops)
    if n in ALTERNATES:
        # The native honorific is a single glyph followed by 4D. Keep
        # the same tests of 31, 35 and 36 against the leader value C.
        left,right=('','\n助けて‥‥⏸') if n==35045 else ('さよなら、\n','⏸')
        main=h(ADDRESS+'552152617e7d3335cced4d3336cced4d')
        check(raw.count(main)==1 and glyphs[0xed]=='様','Address logic')
        def text(data):
            return ''.join(glyphs[x.code] if x.glyph else {36:'\n',44:'⏸'}[x.code] for x in data)
        at=next(j for j,x in enumerate(ops) if x.code==0x33)
        end=next(j for j,x in enumerate(ops) if x.code==0x4d and ops[j-2].args==(0x36,0xcc))
        check(text(ops[:at])==left and text(ops[end+1:])==right and text(ops[at+4:at+9])=='お姉ちゃん','Address source')
        for number,value in zip((n,*ALTERNATES[n]),('[*member $00]','お姉ちゃん','[*member $00]様','[*member $00]様')):
            ja,en=fetch(number)
            check(ja==left+value+right,'Address '+str(number))
            yield number,ja,en.replace('[*member $00]','@')
    elif n==34982:
        ja,en=fetch(n)
        check(raw==h('8ca83336064e01edeaea') and ja=='[*oppmonica][*NPCname $02]様！！[*endoppmonica][*oppmonicaelse][*NPCname $02]！！[*endoppmonicaelse]'
              and en=='[*oppmonica][*NPCname $02]![*endoppmonica][*oppmonicaelse][*NPCname $02]![*endoppmonicaelse]','Shared shout')
        yield n,'サラ（様）！！','Sarah!'
    elif n==35018:
        ja,en=fetch(n)
        check(raw==h('508ca833a9064e01edea2c') and fetch(35033)==('⏸','⏸'),'First call')
        for tagged,simple,title in ((ja,'　サラ！','　サラ様！'),(en,'Sarah!','Miss Sarah!')):
            check(tagged==''.join(f'[*{k}]{title if k=="monica" else simple}[*end{k}]'
                                  for k in ('male','ellen','monica','catalina')),'Call variants')
        yield (n,0),'　サラ！','Sarah!'
        yield (n,7),'　サラ様！','Miss Sarah!'
    elif n==35157:
        check(raw==h('8ca8eaea') and fetch(n)==('[*NPCname $02]！！','[*NPCname $02]!'),'Sarah shout')
        yield n,'サラ！！','Sarah!'
    else:
        bindings={35108:{'*NPCname $20':(h('4a20'),'Tyrese')},35115:{'*member $00':(h('3900'),'@')}}
        row=town.source_row(db,glyphs,n,ops,bindings=bindings.get(n))
        yield n,row['ja'],row['en']


def layout(key,ja,en,mode):
    width,height={'w':(14,4),'s':(9,3),'b':(7,1)}[mode]
    def center(s,pixels):
        return ' '*round((pixels-batch.width(s))/8)+s
    if mode=='b':
        pages=((center(en,96),),)
    elif key==35474:
        check(' '.join(en.split())=='Child of Destiny... Now... Open the gate!','Destiny')
        pages=(tuple(center(x,144)for x in ('Child of Destiny...','Now...','Open the gate!')),)
    else:
        wide=residents.pages(en.replace('@','WWWWWWWW'),width,height)
        pages=tuple(tuple(line.replace('WWWWWWWW','@') for line in page)for page in wide)
    return dict(line=key,number=key[0] if isinstance(key,tuple) else key,ja=ja,en=en,
                mode=mode,pages=pages,pre=b'',post=b'',width=width,height=height)


def branch(n,rows):
    if n==35018:
        # The original checks A9 0..6 to omit the honorific.
        for row,span in zip(rows,(6,0x77)):
            size=len(town.compile_group(([row],b'')).data)
            row['pre']=bytes([0x33,0xa9,span,0x4e,2,0x4e,size])
    elif n in ALTERNATES:
        plain=rows[0]
        size=len(town.compile_group(([plain],b'')).data)
        plain['pre']=b''.join(bytes([0x33,flag,0xcc,0x4e,size+extra])
                              for flag,extra in ((0x31,10),(0x35,5),(0x36,0)))
        for row,flag in zip(rows[1:],(0x31,0x35,0x36)):
            if flag!=0x31:
                row['post']=h('4d')
            size=len(town.compile_group(([row],b'')).data)
            row['pre']=bytes([0x33,flag,0xcc,0x4e,2,0x4e,size])


def groups(cart):
    check(r.sha(cart)==base.SHA,'Fourth gate parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        check(db.execute("select unity_en from slots where category='characters' and slot in (2,32) order by slot").fetchall()
              ==[('Sarah',),('Tyrese',)],'Gate NPCs')
        for i in INDEX:
            rows=[]
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=rows,pre
                    break
                versions=[layout(*args,mode) for args in source(db,glyphs,n,ops)]
                branch(n,versions)
                versions[0]['pre']=pre+versions[0]['pre']
                if ops[-1].code==44:
                    versions[-1]['post']+=h('2c')
                rows.extend(versions)
    return result


BANK='6D'


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups(cart).items()},bank=BANK)


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
