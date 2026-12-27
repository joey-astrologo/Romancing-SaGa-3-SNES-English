"""Automatic epilogues, from the protagonist selector to the final fades."""
from . import thistle as base,field_blocks,town_choices as town,residents,fairies,batch,checkpoint
from .remaster import check

r=base.r
ROOT=r.WORK/'epilogue'
h=bytes.fromhex
CASES={
    'return':(7,'35=0','stock'),
    'proposal':(7,'35=a','WWWWWWWW'),
    'release':(0,'36=0 31=0','stock'),
    'home':(0,'36=0 31=a','Luna'),
    'baron':(0,'36=a','Li'),
    'ellen':(1,'30=0','stock'),
    'sarah':(2,'31=0','Luna'),
    'sinon':(3,'dc=0','stock'),
    'trade':(3,'dc=6','WWWWWWWW'),
    'miracle':(4,'1a=2 db=0','stock'),
    'memory':(4,'1a=0 db=0','stock'),
    'duke':(5,'f0=c','stock'),
    'king':(5,'f0=f','stock'),
    'shadow':(5,'f0=b','stock'),
    'monika':(6,'30=0','Luna'),
    'marriage':(6,'30=a','WWWWWWWW'),
    'sisters':(2,'31=a','Li'),'song':(1,'','WWWWWWWW'),
}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    from .chicory_assist import encoded
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    actor,flags,name=CASES[key]
    i=0xb1b if key=='song' else 0xaf2
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_FLAGS='31=0 32=0 33=0 34=0 35=0 36=0 37=0 '+flags,
               RS_TOWN_TIMED='1',RS_TOWN_EPILOGUE=key,RS_TOWN_LIMIT='5400',
               RS_TOWN_LEADER=str(actor),RS_TOWN_NAME=encoded(actor,name).hex())
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


# Native window type and the number of text runs interrupted by name lookups.
INDEX={
    0xaf2:'32261s 32272s:1:3900 32278s 32289w 32294w:2',
    0xaf3:'32310w:1:3900 32321b 32328w 32338b 32345w 32352w 32357w:1:3900 32361w 32367s',
    0xaf4:'32392s 32401s',
    0xaf5:'32421s 32437w 32449s 32455w 32461w 32467w 32475s 32487s 32493s',
    0xaf6:'32519s:1:3900 32526s 32541s:2 32556s:2 32564s 32572s 32575s 32582s',
    0xaf7:'32609s 32627s 32630s 32637s',
    0xaf8:'32665s 32683s 32686s 32698w 32701w 32711s 32714s',
    0xaf9:'32732w 32739w 32749s',
    0xafa:'32760s 32767w:2 32777w 32783w',
    0xafb:'32800w 32805w 32807w:2 32836s 32841s:1:3900 32851s',
    0xafc:'32861w:2 32868w 32873w 32883s',
    0xafd:'32914w:3 32939s:3',0xafe:'32964w 32979s',
    0xaff:'33008s:1:3900 33021w 33028w',
    0xb1b:'34163p 34168p:2 34175p 34182p 34189p 34194p',
}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in specs.split())for i,specs in INDEX.items()}
LINES[0xafd]=(32914,32922,32939,32947)
NAMES=('Julian','Ellen','Sarah','Thomas','Khalid','Mikhail','Monika','Katarina')
ORIGINAL={0xaf3:h('127942787a'),0xaf5:h('587a43aa7b')}
ALTERNATES={32421:(0,6),32437:(0,6),32455:(0,6),32493:(0,6),32609:(2,1)}
# Only these lines are inside a panel the previous speaker still owns.
CLEAR={32278,32294,32352,32357,32461,32556,32630,32686,32701,32783,32807,32868,32873,33028}
DOWN={32361,32575,32714,32805}
TITLE=0xa3f


def read(db,glyphs,n,ops):
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    if n==32294:
        j,e=db.execute('select ja,en from messages where line=32297').fetchone()
        check(not e.strip() and [x.encode()for x in ops if x.code==43]==[h('2b10')],'Refusal beat')
        ja+=j
    if n==32564:
        check(ja.startswith('[*NPCname $02]'),'Sarah greeting')
        ja=ja.replace('[*NPCname $02]','サラ')
    parts=[]
    for x in ops:
        if x.glyph:
            parts.append(glyphs[x.code])
        elif x.code==0x39:
            check(x.args==(0,),'Ending leader')
            parts.append('[*member $00]')
        elif x.code==0x4a:
            parts.append(f'[*NPCname ${x.args[0]:02X}]')
        elif x.code not in (36,44):
            check(n==32294 and x.encode()==h('2b10'),'Unexpected ending instruction')
    native=''.join(parts)
    check(residents.japanese(native)==residents.japanese(ja)!='',f'Ending {n} {native} / {ja}')
    return ja,en


def english(n,text,actor):
    # AF5 is shared by Julian and Monika. AF7 can also be reached by Sarah.
    text=text.replace('[*member $00]','@')
    for slot in (0,2,5,6):
        text=text.replace(f'[*NPCname ${slot:02X}]','@' if slot==actor else NAMES[slot])
    check('[' not in text and ']' not in text,'Unbound ending name')
    return text


def layout(n,mode,text):
    width,height={'s':(9,3),'w':(14,4),'b':(7,1),'p':(15,12)}[mode]
    if n==32294:
        # The SFC holds the clause before Katarina's refusal for 16 ticks.
        # Keep both clauses on the screen until the final fade.
        pages=(('I know not my place in this world,',),('but it is not at your side.',))
    elif n==32437 and '@' in text:
        pages=(("Mikhail, I've decided I want to","be with @.","I... I want to marry him."),)
    elif n==32421:
        pages=(('@, your efforts','in protecting Monika are laudable.'),) if text.startswith('@') else (
            ('Julian, your efforts in','protecting @','are laudable.'),)
    elif mode=='b':
        pages=town.format_row(dict(line=n,en=text),mode,[])[1]
    else:
        pages=residents.pages(text.replace('@','WWWWWWWW'),width,height)
        if mode=='p':
            from .minstrel import centered
            pages=tuple(centered(page)for page in pages)
        pages=tuple(tuple(s.replace('WWWWWWWW','@')for s in page)for page in pages)
    return width,height,pages


def ticks(page):
    # 2B advances after two frames per tick plus three frames of overhead.
    # Allow a short settling interval and about 15 English characters/second.
    count=len(' '.join(s.strip() for s in page).replace('@','WWWWWWWW'))
    return max(46,min(255,12+2*count))


def delay(page,minimum=0):
    return bytes([43,max(minimum,ticks(page))])


def row(n,mode,ja,en,actor=None):
    text=english(n,en,actor)
    width,height,pages=layout(n,mode,text)
    return dict(number=n,line=n if n not in ALTERNATES else (n,actor),ja=ja,en=text,actor=actor,mode=mode,
                width=width,height=height,pages=pages,pre=b'',post=b'',
                joins=[h('2b1024')] if n==32294 else [delay(p)+h('4f40')for p in pages[:-1]])


def size(rows):
    return len(town.compile_group((rows,b'')).data)


def alternative(rows,predicate):
    first,second=rows
    a,b=size([first]),size([second])
    check(a<=253 and b<=255,f'Ending alternatives {first["line"]} {a}/{b}')
    first['pre']=predicate+bytes([78,2,78,a+2])
    first['post']+=bytes([78,b])
    return rows


def promotion(db,glyphs,n,ops):
    test,=[j for j,x in enumerate(ops)if x.code==0x33]
    jump,=[j for j,x in enumerate(ops)if j>test+1 and x.code==0x4e]
    check(ops[test].encode()==h('33f0ce') and ops[test+1].encode()==h('4e03') and
          ops[jump].args==((4,)if n==32914 else (2,)),'Title selection')
    tail=next(j for j,x in enumerate(ops) if x.pc==ops[jump].end+ops[jump].args[0])
    return [read(db,glyphs,n,ops[:test]+ops[test+2:jump]+ops[tail:]),
            read(db,glyphs,n+8,ops[:test]+ops[jump+1:])]


def scene(i,cart,db,glyphs,groups):
    from . import captain
    specs=list(captain.passages(i,cart,INDEX))
    rows=[]
    for j in range(len(specs)-1):
        n,mode,pre,ops=specs[j]
        nxt,fmt,after,seq=specs[j+1]
        if n==32541:
            check(after.startswith(h('4800038355001720')),'Homecoming gesture')
            action,after=after[:8],after[8:]
        elif n==32493:
            check(after.startswith(h('4800038349001720')),'Wedding gesture')
            action,after=after[:8],after[8:]
        elif n in (32609,32665):
            check(after.startswith(h('2b10480003824b001720')),'Sisters gesture')
            action,after=after[:10],after[10:]
        else:
            action=b''
        check(after[:1]==h('2b'),f'No ending beat {n}')
        specs[j+1]=nxt,fmt,after[2:],seq
        if n==32421:
            check(pre.endswith(h('4d29')),'Investiture')
            pre=pre[:-2]+h('4f1d29')
            mode='w'
        if n in CLEAR:
            pre+=h('4f40')
        if n in DOWN:
            pre+=h('24')
        if n==34163:
            pre+=h('2424')
        if n==34168:
            pre+=h('2424')
        if n in (34182,34194):
            pre+=h('24')
        if n in (34175,34189):
            pre=h('4f402424')
        if i==0xafd:
            king,duke=promotion(db,glyphs,n,ops)
            block=[row(n+8,mode,*duke),row(n,mode,*king)]
        else:
            ja,en=read(db,glyphs,n,ops)
            block=[row(n,mode,ja,en,a) for a in ALTERNATES.get(n,((2,)if n in (32665,32701) else (None,)))]
        for x in block:
            x['post']=action+delay((x['en'],) if n==32294 else x['pages'][-1],after[1])
        if n==32914:
            # The king's address exceeds the 255-byte relative skip range.
            groups[TITLE]=[block[1]],b''
            block=block[:1]
            length=size(block)
            check(length<=253,'Duke speech skip')
            block[0]['pre']=h('33f0ce4e024e')+bytes([length+2])
            block[0]['post']+=h('4e020a3f')
        elif n==32939:
            alternative(block,h('33f0ce'))
        elif len(block)==2:
            alternative(block,bytes([51,48+block[0]['actor'],204]))
        block[0]['pre']=pre+block[0]['pre']
        rows.extend(block)
    groups[i]=rows,specs[-1][2]


def groups(cart):
    from contextlib import closing
    import sqlite3
    check(r.sha(cart)==base.SHA,'Wrong epilogue parent')
    entries,_=town.archive()
    check(entries[TITLE].get('empty')and not any(TITLE in args for entry in entries
          for op,args,_ in entry.get('ops',[]) if op in (-1,-2,0x30,0x32)),'Occupied title helper')
    groups={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,**fairies.GLYPHS,0x2373:'任',0x2298:'然',0x22b0:'派',0x22a1:'政'}.items():
            check(glyphs.setdefault(k,c)==c,'Epilogue glyph')
        check(tuple(v for v, in db.execute("select unity_en from slots where category='characters' and slot<8 order by slot"))==NAMES,'Ending names')
        for i in INDEX:
            scene(i,cart,db,glyphs,groups)
    return groups


BANKS={'67':(0xaf5,0xaf2,0xaf3),'6D':(0xb1b,0xafa,0xaf8),'61':(0xafd,0xaf6,0xaf7),
       '75':(0xaff,0xaf4,0xafe,0xafb),'4D':(0xaf9,0xafc,TITLE)}


def changes(cart):
    data=groups(cart)
    survey=field_blocks.cartridge_audit.survey(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(data.pop(i))for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey,
                                replaces={i:ORIGINAL[i] for i in ids if i in ORIGINAL}))
    check(not data,'Unplaced ending scene')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
