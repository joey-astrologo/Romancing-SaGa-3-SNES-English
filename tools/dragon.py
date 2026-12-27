"""Gwayne's offer and Sarah's first conversation with the Young Boy."""
from . import goldenrod as base,field_blocks,town_choices as town,residents,fairies,batch,checkpoint
from .remaster import check

r=base.r
ROOT=r.WORK/'dragon'
h=bytes.fromhex
LINES={0x6e7:(39495,39505,39513),0x6e9:(39548,39555,39560,39566,39576,39583,39589,39597),
       0x6ea:(39619,),0x8f:(53427,53439,53446,53448,53452,53458,53462,53464,53473,53489)}
CASES={'challenge':(0x6e7,'','88=0 96=0',1),'warning':(0x6e7,'','88=0 96=1',1),
       'strong':(0x6e7,'','88=1 af=2',1),'offer':(0x6e7,'','88=1 af=0',1),'again':(0x6e7,'','88=1 af=2',1),
       'join':(0x08f,'0','80=7 d3=0 32=c',1),'sarah':(0x08f,'0','80=7 d3=0 32=c',1),'short':(0x08f,'1','80=7 d3=0 32=c',1),
       'long':(0x08f,'0','80=7 d3=0 32=c',6)}
NAMES={'join':'Luna','sarah':'Sarah','short':'Li','long':'WWWWWWWW'}
STOPS={'join':'1720','strong':'1720','challenge':'1720','warning':'1720','sarah':'4000'}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3500')
    if key=='strong':
        extra['RS_TOWN_GWAYNE']='1'
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    if key in NAMES:
        from .chicory_assist import encoded
        name=NAMES[key]
        extra.update(RS_TOWN_LEADER='2',RS_TOWN_NAME=encoded(2,'stock' if name=='Sarah' else name).hex())
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


def prepare(i,code,runs):
    if i==0x8f:
        for j in (11,0):
            check([x.code for x in runs.pop(j)]==[44],'Boy pause')
            code[j]+=h('2c')+code.pop(j+1)
        check(code.pop(2)==h('3900'),'Leader')
        runs[1].append(town.windows.Op(0,0x39,(0,)))
        runs[1].extend(runs.pop(2))
    if i==0x6ea:
        check([x.code for x in runs.pop()]==[44] and code[-2]==h('35af82'),'Dragon flag')
        code[-2:]=[code[-2]+h('2c')+code[-1]]
    return code,runs


def source(db,glyphs,n,ops):
    if n==39548:
        check(glyphs[ops[-2].code]=='。' and ops[-1].code==44,'Gate punctuation')
        ops=ops[:-2]
    bindings={'*member $00':(h('3900'),'@')} if n==53439 else None
    return town.source_row(db,glyphs,n,ops,bindings=bindings)


def layout(row,mode,ops):
    n=row['line']
    text=row['en'].replace('@','WWWWWWWW')
    pre=b''
    post=h('2c') if any(op.code==44 for op in ops[-2:]) else b''
    if n==53458:
        post=h('2c24')
    if n in (53448,53452):
        pre=h('24')
    if n==53462:
        post=h('24')
    pages=residents.pages(text,14 if mode=='w' or mode=='m' else 9,4 if mode=='w' else 3)
    if n==39513:
        row['auto_wrap']=True
        pages=(('If you wish me to desist,','then you will have to do so','by force.'),)
    if n==53439:
        pages=tuple(tuple(line.replace('WWWWWWWW','@')for line in page)for page in pages)
    return pre,pages,post


def groups(cart):
    specs={i:[('m' if n in (53462,53464) else 's' if n in (39495,39505,39513,39576,39619,53427)
               else 'w',n) for n in ids] for i,ids in LINES.items()}
    groups=town.read_groups(cart,base.SHA,specs,fairies.GLYPHS,layout,prepare=prepare,source=source)
    for row in groups[0x8f][0]:
        if row['mode']=='m':
            row['width']=14
    return groups


BANK='61'


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g)for i,g in groups(cart).items()},
                               bank=BANK,replaces={0x6e7:h('9c7e435e7f')})


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
