"""The announcement, Monika's decision and the palace conversations."""
from contextlib import closing
import sqlite3
from .story_images import WALNUT as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'betrothal'
h=bytes.fromhex
# Entry, speaker index, flags, menu choice, party count, next instruction.
ROUTES={
    'duke':(0x424,7,'bd=0','',1,''),
    'visit':(0x424,7,'bd=0','',1,''),
    'fate':(0x42a,7,'bd=1 be=6','0',1,''),
    'escape':(0x42a,7,'bd=1 be=6','1',1,'0b39'),
    'elope':(0x42a,7,'bd=1 be=0','1',1,'0b39'),
    'julian':(0x432,0,'80=8 be=6','',1,'0b39'),
    'both':(0x432,0,'80=8 be=6','',1,'0b39'),
    'escort':(0x428,0,'88=0 bd=1 80=8','',1,'0427'),
    'greet':(0x42a,7,'bd=0 be=0','',1,''),
    'wait':(0x42a,7,'bd=0 be=8','',1,''),
    'wedding':(0x425,7,'bd=1','0',1,'0427'),
    'bride':(0x425,7,'bd=1','0',1,'0427'),
    'quiet':(0x428,0,'88=0 bd=1','',1,''),
    'guard':(0x428,0,'88=0 bd=8 80=2','',1,''),
    'hair':(0x432,6,'9e=0 af=0','',1,''),
    'short':(0x432,6,'9e=0 af=1','',1,''),
    'stay':(0x432,6,'9e=3 af=0 35=a','',2,''),
    'walk':(0x432,6,'9e=1 af=0','0',1,'0b39'),
    'strict':(0x432,6,'9e=1 af=1','1',1,''),
    'full':(0x432,6,'9e=3 af=0','',6,''),
    'yes':(0x432,1,'','0',1,'0b39'),
    'no':(0x432,4,'','1',1,''),
    'lord':(0x432,3,'35=a','',3,''),
    'party':(0x432,5,'','',6,''),
}
CUSTOM={'visit':'WWWWWWWW','bride':'WWWWWWWW','escape':'Luna','elope':'WWWWWWWW','julian':'WWWWWWWW',
        'walk':'WWWWWWWW','short':'Luna','yes':'WWWWWWWW','no':'Luna','wait':'WWWWWWWW'}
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
    if i==0x424:
        extra.update(RS_TOWN_VISIT='1')
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x424:('51236w 51245w 51251w:2 51259w 51261w 51266w 51281w '
           '51295w 51304w 51321w 51328w 51336w 51356w'),
    0x426:'51400s 51412w 51424w 51447s 51458w 51462w 51486w 51498s 51511s 51524w 51546s 51556w 51575w',
    0x428:'51680s 51684s',0x42f:'51801s',
    0x430:'51811w 51822w 51835m 51837m 51843w 51853w',
    0x431:'51901w',
    0x432:'51920w:2 51942w:2 51966m 51968m 51975w 51981w',
    0x433:'52001w',0x434:'52012w 52020w 52022w',0x435:'52028w',
    0x436:'52033w 52033p 52047m 52049m',0x437:'52070w',0x438:'52079s',
}
LINES={i:tuple(dict.fromkeys(int(x.split(':')[0][:-1])for x in s.split()if not x.startswith('52020')))for i,s in INDEX.items()}
LINES[0x42f]=(51796,51801)
CHOICES=(51835,51837,51966,51968,52047,52049)
GLYPHS={0x231a:'表',0x23a7:'悟',0x22b0:'派',0x23a9:'式',0x23aa:'責',0x2373:'任',0x22e0:'掛',0x2269:'望'}
NAMES_BY_ID={0:'Julian',5:'Mikhail',6:'Monika',7:'Katarina'}


def native(ops,glyphs):
    text=[]
    for x in ops:
        if x.glyph:
            text.append(glyphs[x.code])
        elif x.code==0x39 and x.args==(0,):
            text.append('[*member $00]')
        elif x.code in (0x3b,0x4a):
            text.append('[*'+('place' if x.code==0x3b else 'NPCname')+f' ${x.args[0]:02X}]')
        else:
            check(x.code in (36,44),'Non-text command')
    return ''.join(text)


def source(db,n,ops,glyphs,leader):
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    jp=native(ops,glyphs)
    if n in (51920,51942):
        def pair(text):
            result=voices.tagged(text.replace('[*member $00]','@'))
            check(len(result)==2,'Escort greeting')
            return result
        a,b=pair(ja),pair(en)
        check(all(residents.japanese(x)==residents.japanese(jp.replace('[*member $00]','@'))for x in a),
              'Escort Japanese')
        return [(range(j*4,j*4+4),ja_part,en_part)for j,(ja_part,en_part)in enumerate(zip(a,b))]
    if n==51575:
        jp+='。'
    check(residents.japanese(jp)==residents.japanese(ja)!='',f'{n} {jp} / {ja}')
    en=en.replace('[*member $00]','@')
    for slot,name in NAMES_BY_ID.items():
        en=en.replace(f'[*NPCname ${slot:02X}]','@'if slot==leader else name)
    return [(None,ja,town.resolve(en))]


def render(n,mode,answers,*,joins=None):
    width,height=(14,4)if mode in ('w','m')else(9,3)
    rows=[]
    for roles,ja,en in answers:
        pages=residents.pages(en.replace('@','WWWWWWWW'),width,height)
        pages=tuple(tuple(line.replace('WWWWWWWW','@')for line in page)for page in pages)
        if n==51901:
            pages=(('I cannot thank you enough,','@.' if '@'in en else 'Julian.'),pages[1])
        if n in (51920,51942):
            who='Sir'if roles[0]==0 else 'Miss'
            pages=((f'Oh, {who} @,','well met.'),)if n==51920 else (
                (f'{who} @,','would you be so kind as to','escort me outside?'),)
        if n==51524:
            pages=(('@ has been betrothed.',),('I would ask you to escort her','to Zweig for the ceremony.'))
        if n in (51400,51498):
            text=en.strip()
            pages=((' '*round((96-batch.width(text))/8)+text,),)
        line=(n,roles[0])if roles else (n,'@'in en)if n==51901 else n
        rows.append(dict(line=line,number=n,roles=roles,ja=ja,en=en,mode=mode,width=width,height=height,
                         pages=pages,pre=b'',post=b''))
    if joins is not None:
        for row in rows:
            check(len(joins)==len(row['pages'])-1,'Page transitions')
            row['joins']=joins
    if len(rows)>1:
        voices.dispatch(rows)
    return rows


def size(rows):
    return len(town.compile_group((rows,b'')).data)


def groups(cart):
    check(r.sha(cart)==base.SHA,'Palace parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,**GLYPHS}.items():
            check(glyphs.setdefault(k,c)==c,'Palace glyph')
        for slot,expected in NAMES_BY_ID.items():
            name,=db.execute("select unity_en from slots where category='characters' and slot=?",(slot,)).fetchone()
            check(name==expected,'Palace name')
        for i in INDEX:
            rows=[]
            leader=6 if i in (0x424,0x426,0x42f,0x430) else 7 if 0x433<=i<=0x438 else None
            extra=b''
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=rows,extra+pre
                    continue
                if mode=='p':
                    check(pre==h('410019f34500062e2e') and [x.code for x in ops]==[44],'Full party return')
                    extra=pre+h('2c')
                    continue
                if n==52020:
                    check(pre==h('0435') and native(ops,glyphs)=='‥‥' and
                          db.execute('select en from messages where line=52020').fetchone()==('',),'Reunion beat')
                    extra=pre
                    continue
                if n==51801:
                    check(pre==h('33bd1104304d390033be8f2b20'),'Julian greeting')
                    call=voices.decode([(0x39,[0],0)],town.archive()[1])
                    hello=render(51796,'s',source(db,51796,call,glyphs,leader))
                    hello[0]['pre']=pre[:6]
                    rows.extend(hello)
                    pre=pre[8:]+h('24')
                block=render(n,mode,source(db,n,ops,glyphs,leader))
                post=h('2c')if ops[-1].code==44 else b''
                if n==51236:
                    check(pre==h('4d'),'Duke introduction')
                    pre=h('4f1d')
                if n in (51261,51266,51321,51336):
                    pre+=h('4f40')
                if n==51281:
                    check(pre.endswith(h('4d3c051323')),'Duke entrance')
                    pre=pre[:-5]+h('4f1d3c001122')
                if n in (51295,51304,51356):
                    check(pre.endswith(h('29')),'Visit speaker')
                    pre=pre[:-1]+h('4f1d3c0001a2')
                if n==51304:
                    check([x.code for x in ops[-2:]]==[44,36],'Duke wait')
                    post=h('2c')
                if n==51356:
                    # Close both audience panels in the dark. Avoid leaving
                    # Monika's greeting below Mikhail's formal proposal.
                    check(pre.startswith(h('4f0d2b40112d')),'Audience exit')
                    pre=pre[:4]+h('2a2a')+pre[4:]
                if n==51328:
                    check(pre==h('4d28'),'Presentation')
                    pre=h('4f1d3c001122')
                if n in (51424,51458,51486,51556):
                    check(pre.endswith(h('29')),'Council window')
                    pre=pre[:-1]+h('4f1d3c0001a2')
                if n in (51447,51546):
                    check(pre.endswith(h('29')),'Duke reply')
                    pre=pre[:-1]+h('3c04018e')
                if n==51462:
                    pre+=h('24')
                if n==51575:
                    pre+=h('4f1d')
                if n in (51680,51975):
                    check(pre.endswith(h('4e03')),'Ellipsis branch')
                    pre=pre[:-1]+bytes([size(block)+1])
                if n==51811:
                    pre=h('4f1d')+pre
                if n==51843:
                    check(pre.endswith(h('28')),'Monika plea')
                    pre=pre[:-1]+h('4f1d28')
                if n==51901:
                    check(pre==h('33be072e2e2a2a4d4f243330cc4e0128'),'Shared escape reply')
                    live=render(n,mode,source(db,n,ops,glyphs,0))
                    live[0]['post']=post
                    block[0]['pre']=h('28')
                    block[0]['post']=post
                    pre=h('33be072e2e2a2a4f1d4f243330cc4e')+bytes([size(block)+2])
                    block[0]['post']+=bytes([0x4e,size(live)])
                    block.extend(live)
                if n==51920:
                    check(pre.endswith(h('4d')),'Royal greeting')
                    pre=pre[:-1]+h('4f1d')
                if n==51942:
                    check(ops[0].code==44,'Escort pause')
                    pre+=residents.NEXT
                if n in (51835,51966,52047):
                    check(pre.endswith(h('282526')),'Menu')
                    pre=pre[:-3]+h('4f1d282526')
                    post=h('24')
                if n==52012:
                    check(pre==h('359e814d'),'Hair greeting')
                    pre=h('359e814f1d')
                    post=h('2c')
                if n in (52028,52022):
                    pre+=h('24')
                if n==52070:
                    check(pre.startswith(h('4d')),'Hair reply')
                    pre=h('4f1d')+pre[1:]
                    post=residents.NEXT
                block[0]['pre']=extra+pre+block[0]['pre']
                block[-1]['post']=post
                extra=b''
                rows.extend(block)
    # The audience exceeds the remaining contiguous runs. Keep the private
    # exchange in an unused helper and return before the first map transition.
    entries,_=town.archive()
    check(entries[INTRO].get('empty') and not any(
        INTRO in args for entry in entries for op,args,_ in entry.get('ops',())
        if op in (-1,-2,0x30,0x32)),'Occupied audience helper')
    rows,tail=result[0x424]
    cut=next(j for j,row in enumerate(rows)if row['number']==51281)
    result[INTRO]=rows[:cut],b''
    rows[cut]['pre']=INTRO.to_bytes(2,'big')+rows[cut]['pre']
    result[0x424]=rows[cut:],tail
    return result


INTRO=0xa4d
BANKS={'61':(0x426,0x424,INTRO), '4D':(0x428,0x435,0x437,0x438), '7D':(0x430,0x432,0x436),
       '71':(0x42f,0x431,0x433,0x434)}


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i))for i in ids}
        replaces={0x424:h('cc7342bd75')}if 0x424 in ids else {}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey,replaces=replaces))
    check(not remaining,'Unplaced palace script')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
