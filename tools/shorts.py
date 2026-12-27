"""Short conversations and selectable replies in Yarmouth and other towns."""
from . import captain,seagrass as base,fairies,town_choices as town,residents,field_blocks,batch,checkpoint
from .remaster import check

r=base.r
ROOT=r.WORK/'shorts'
h=bytes.fromhex
CASES={
    'pub':(0x634,'','cf=0',1),
    'step':(0x635,'0','cf=0',1),
    'watch':(0x635,'1','cf=0',1),
    'exit':(0x629,'','',1),
    'robin':(0x63c,'0','',1),
    'decline':(0x63c,'1','',3),
    'first':(0x045,'0','',1),
    'second':(0x045,'1 0','',1),
    'third':(0x045,'1 1 0','',1),
    'fight':(0x045,'1 1 1','',1),
    'fake':(0x032,'0','b5=0',1),
    'none':(0x032,'1','b5=0',1),
    'life':(0x032,'0','b5=4',1),
    'death':(0x032,'1','b5=4',1),
    'leave':(0x032,'2','b5=4',1),
    'sea':(0x676,'','',1),
    'fairy':(0x906,'','',1),
    'rest':(0x720,'','36=c 80=a',1),
    'show':(0x8f3,'','',1),
    'empty':(0x0a4,'','4f=a fd=0',1),
    'cold':(0x0a4,'1','4f=a fd=0',1),
    'give':(0x0a4,'0','4f=a fd=0',1),
}


def folder(cart,key):
    if len(cart)==0x400000:
        return ROOT/'stock'/key
    if CASES[key][0] in (0x634,0x635):
        return ROOT/r.sha(cart)[:8]/('room-'+key)
    return ROOT/r.sha(cart)[:8]/('paid-'+key if key in ('first','second','third') else key)


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,party=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags,
               RS_TOWN_PARTY=str(party),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='4100')
    if len(cart)==0x400000:
        check(cart==r.rom_bytes(),'Unexpected stock ROM')
        extra['RS_TOWN_STOCK']='1'
    if key in ('give','cold'):
        extra['RS_TOWN_ITEM']='07'
    if i in (0x634,0x635):
        extra['RS_TOWN_SEAHAWK']='1'
    if i==0x45:
        extra['RS_TOWN_PAY']='1'
    if key in ('first','second','third'):
        extra['RS_TOWN_LAST']='16'
    if key=='fight':
        extra['RS_TOWN_LAST']='19'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x634:'79574w 79579w 79584w 79589w 79594w 79599w 79604w 79609w 79614w 79619w 79624w 79629w 79634w 79641w 79645w 79653w',
    0x635:'79666w 79669w 79673w 79677m 79679m 79689w 79701w 79704w 79707w',
    0x629:'79030s:2',
    0x63b:'80446s',
    0x63c:'80460s:2 80474m 80476m',
    0x045:'73934s 73940m 73942m 73950s 73954m 73956m 73964s 73970m 73972m 73980s',
    0x032:'73345s 73350s 73361m 73363m 73372s',
    0x033:'73382m 73384m 73386m',
    0x035:'73404s 73407s 73410s',
    0x676:'38247w 38249w 38252w',
    0x906:'18717s 18720s',
    0x720:'63382s 63387s 63390s',
    0x8f3:'18400s 18409s 18412s',
    0x8f4:'18423s:2 18428s',
    0x0a4:'71299w 71312s 71319m 71321m 71329s',
}
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split()) for i,specs in INDEX.items()}
LINES[0x634]+=(79655,)
GLYPHS={0x22c1:'飲',0x2356:'笑',0x2298:'然'}


def source(db,glyphs,n,ops):
    if n==79653:
        # Steam splits the two exclamations in the final shared bubble.
        a=town.source_row(db,glyphs,n,ops[:5])
        b=town.source_row(db,glyphs,79655,ops[5:])
        return dict(a,ja=a['ja']+b['ja'],en=a['en'].strip()+' '+b['en'].strip())
    if n==80460:
        check(ops[3].encode()==h('0b74'),'Plural helper')
        a=town.source_row(db,glyphs,n,ops[:3])
        b=town.source_row(db,glyphs,80464,ops[4:])
        check(b['en'].strip()=='⏸','Robin pause')
        return dict(a,ja=a['ja']+'(達)'+b['ja'],en=a['en']+'⏸')
    if n==79030:
        check(b''.join(x.encode() for x in ops[-3:])==h('48000380480017202c'),'Exit movement')
        ops=ops[:-3]
    if n==18423:
        check(b''.join(x.encode() for x in ops[:6])==h('2c2a2a4b004d28'),'Circus pause')
        ops=ops[6:]
    if n in (18400,18428):
        label,jp,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
        native=''.join(glyphs[x.code] for x in ops if x.glyph)
        check(native+('。' if n==18428 else '')==residents.japanese(jp).replace('。また','また'),
              'Circus Japanese')
        return dict(line=n,label=label,ja=jp,en=en)
    return town.source_row(db,glyphs,n,ops)


def script_rows(i,cart,db,glyphs):
    rows=[]
    for n,mode,pre,ops in captain.passages(i,cart,INDEX):
        if n is None:
            return rows,pre
        row=source(db,glyphs,n,ops)
        en=row['en'].strip()
        w,hgt=(14,4) if mode=='w' or n in (79677,79679) else (9,3)
        post=b'\x2c' if ops[-1].code==44 else b''
        if n in (79574,79666):
            check(pre.startswith(h('4f0d100534cf814e034f0c2e4f0c')),'Pub gate')
            pre=pre[:14]+h('4f1d')+pre[14:]
        if i==0x634 and pre.endswith(h('29')):
            check(pre[-3]==0x4b,'Pub speaker')
            pre=pre[:-3]+h('3c000122')
        if n==79653:
            pre+=h('3c000122')
        if n==79673:
            check([x.code for x in ops[-2:]]==[44,36],'Choice wait')
            post=h('2c')
        if n==71299:
            check(pre.endswith(h('4b0629')),'Snowman bubble')
            pre=pre[:-1]+h('4f1d29')
        if n==80460:
            # The noun suffix is silent in English. Keep the original party-size read.
            entries,forms=town.archive()
            check(town.event_rebuild.encode(entries[0xb74],forms).startswith(h('41f019f34500012e2e')),
                  'Party suffix')
            pre+=h('41f019f3')
        if n==79030:
            post=h('48000380480017202c')
        if n==18423:
            pre+=h('2c2a2a4b004d28')
        if n==38247:
            check(pre==h('4d4f24'),'Sea view')
            pre=h('4f1d4f24')
        if n in (38249,38252,18720,71312,79677):
            if n==79677:
                check(pre==h('2526'),'Pub choice')
                pre=h('242526')
            elif n==71312:
                pre+=h('4f40')
            else:
                pre+=h('24')
        if n in (73950,73964,73980):
            pre+=h('4d')
        if mode=='m':
            hgt=1
            check(batch.width(en)<=16*(w-1),'Menu '+str(n))
            pages=((en,),)
            post=h('24') if ops[-1].code==36 else b''
        elif n in (73345,73350,73404,73407,73410,80446,18409,18412):
            pixels=96
            if n in (73345,73350,73404,73407,73410):
                pixels=224
                w=14
                if n in (73345,73350,73404):
                    check(pre.endswith(h('3c050123')),'Temple caption')
                    pre=pre[:-4]+h('3c000122')
                if n in (73345,73350):
                    pre+=h('24')
            pages=((' '*round((pixels-batch.width(en.strip('⏸')))/8)+en.strip('⏸'),),)
            if n in (73404,73407):
                post=h('24')
        else:
            pages=residents.pages(en,w,hgt)
        if n==73964:
            pages=(("You're very shrewd...","Okay... 3,000 aurums!","C'mon!"),)
        rows.append(dict(row,number=n,pre=pre,post=post,width=w,height=hgt,pages=pages,mode=mode))


def groups(cart):
    import sqlite3
    from contextlib import closing
    check(r.sha(cart)==base.SHA,'Short conversations parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):v for k,v in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        glyphs.update(GLYPHS)
        return {i:script_rows(i,cart,db,glyphs) for i in INDEX}


def storage(cart):
    groups_by_id=groups(cart)
    check(cart[0x3806c4:0x3806c8]==h('e84d844e') and cart[0x384e7a:0x384e7f]==h('00e300162c'),
          'Seahawk door')
    entries,forms=town.archive()
    check(entries[0xbf4].get('empty') and not any(
        0xbf4 in args for entry in entries for op,args,_ in entry.get('ops',[])
        if op in (-1,-2,0x30,0x32)),'Occupied BF4')
    rows,tail=groups_by_id[0x634]
    check(rows[9]['line']==79619 and not tail,'Seahawk handoff')
    groups_by_id[0x634]=rows[:9],h('0bf4')
    groups_by_id[0xbf4]=rows[9:],tail
    return groups_by_id


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g) for i,g in storage(cart).items()},bank='75')


def trial():
    before=base.read()
    return checkpoint.compose(before,base.SHA,changes(before))
