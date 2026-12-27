"""Zhi Ling, Bai Meiniang and the eastern path to Huang."""
import sqlite3
from contextlib import closing
from . import jacaranda as base,field_blocks,town_choices as town,residents,fairies,batch,checkpoint
from . import captain,field_voices as voices
from .remaster import check

r=base.r
ROOT=r.WORK/'east'
h=bytes.fromhex
INDEX={
    0xf0:'30038w 30042w 30044w:2 30050w 30056w 30073w 30080w',
    0xf1:'30114w 30118w 30120w:2 30126w 30132w 30148w 30155w',
    0xcc:'28830s:2 28840b',
    0xcf:'28927w 28944s:2 29021w:2',
    0xd0:'29059w 29075s 29080s:2 29087s',
    0xd1:'29108s:2 29157w 29163w 29199w',
    0xd2:'29205s 29291s:2 29340w 29342w 29344w 29351w 29363w 29366w',
    0xda:'29492w',0xdb:'29514w',
    0xdc:'29536s 29591w',0xde:'29628w:2',
    0xe4:'29778b',0xe6:'29842s 29851w 29861w',0xe7:'29874s 29879s 29888s 29895s 29904s',
}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in specs.split())for i,specs in INDEX.items()}
CASES={
    'arrival':(0xcc,'','',1),
    'west':(0xcf,'','cc=0 a3=0 8c=0 a9=0',1),
    'gates':(0xcf,'','cc=0 a3=0 8c=5 a9=4',1),
    'research':(0xcf,'','cc=0 a3=0 8c=0 a9=7',3),
    'zelnam':(0xcf,'','cc=2 a3=0',1),
    'replace':(0xcf,'','cc=2 a3=1',1),
    'return':(0xcf,'','a3=4 8c=0 45=f',1),
    'xuan':(0xcf,'','a3=4 8c=5 45=f',1),
    'nefte':(0xe4,'','',1),
    'sarah':(0xf0,'','39=0 32=c',1),'boy':(0xf0,'','39=a 32=0',2),
    'friend':(0xf0,'','39=0 32=a',2),'capital':(0xe6,'','8c=5',1),'victory':(0xe6,'','8c=0',1),
}
STOPS={'capital':'115f','replace':'4343','xuan':'1700','return':'1700'}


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
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='5200')
    if i==0xe6:
        code=town.split(town.archive()[0][i],town.archive()[1])[0][0]
        extra['RS_TOWN_EAST']=str(code.index(h('338c5f00e7')))
    elif key in ('research','xuan','replace'):
        extra['RS_TOWN_EAST']={'research':'party','xuan':'restore','replace':'bag'}[key]
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


def source(cart,db,glyphs,n,ops):
    label,jp,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
    row=dict(line=n,label=label,ja=jp,en=en)
    if n in (28944,29108,29291):
        return row,voices.variants(cart,row,ops,glyphs,{})
    if n in (28830,29021,29628):
        # B74 supplies 達 for a group. The localized sentence covers both cases.
        j,=[j for j,x in enumerate(ops) if x.encode()==h('0b74')]
        other={28830:28833,29021:29035,29628:29642}[n]
        label2,j2,e2=db.execute('select label,ja,en from messages where line=?',(other,)).fetchone()
        check(label2==label and not e2.strip(),'Eastern continuation')
        for part,text in [(ops[:j],jp),(ops[j+1:],j2)]:
            native=''.join(glyphs[x.code] if x.glyph else '[*place $2B]' if x.encode()==h('3b2b') else
                           '' if x.code in (36,44) else '?' for x in part)
            check(residents.japanese(native)==residents.japanese(text),'Continuation '+str(n))
        row.update(ja=jp+'(達)'+j2,en=en.replace('[*place $2B]','Xuan'))
    else:
        if n in (30044,30120):
            check(b''.join(x.encode()for x in ops[-2:])==h('2b4024'),'Awakening pause')
            check(db.execute('select ja,en from messages where line=?',(n+3,)).fetchone()==('\n','\n'),'Awakening newline')
            ops=ops[:-2]
        if n==29080:
            check(b''.join(x.encode()for x in ops[-3:])==h('480003014a0017202c'),'Linny gesture')
            check(db.execute('select ja,en from messages where line=29083').fetchone()==('⏸','⏸'),'Linny pause')
            ops=ops[:-3]
        binding={'*place $2B':(h('3b2b'),'Xuan')} if n==29591 else None
        row=town.source_row(db,glyphs,n,ops,bindings=binding)
    return row,[(None,row['ja'],row['en'])]


def layout(n,mode,en):
    if mode=='b':
        return town.format_row(dict(line=n,en=en),mode,[])[1]
    if n==29087:
        en=en.replace('!\n','!⏸')
    return residents.pages(en,14 if mode=='w' else 9,4 if mode=='w' else 3)


def controls(n,pre,ops):
    post=h('2c') if ops[-1].code==44 else b''
    if n in (30044,30120):
        post=h('2b40')
    if n==29080:
        post=h('480003014a0017202c')
    if n in (30038,30114):
        check(pre.endswith(h('4d29')),'Awakening panel')
        pre=pre[:-2]+h('4f1d29')
    if n in (30042,30044,30050,30118,30120,30126):
        pre+=h('24')
    if n==30155:
        post=h('2c')
    if n in (29163,29199,29059):
        pre+=residents.NEXT
    if n in (29080,29342,29344,29366):
        pre+=h('24')
    return pre,post


def script_rows(i,cart,db,glyphs):
    rows=[]
    for n,mode,pre,ops in captain.passages(i,cart,INDEX):
        if n is None:
            return rows,pre
        row,versions=source(cart,db,glyphs,n,ops)
        block=[]
        for roles,jp,en in versions:
            pages=layout(n,mode,en)
            block.append(dict(row,line=(n,roles[0]) if roles else n,number=n,roles=roles,
                mode=mode,ja=jp,en=en,pages=pages,pre=b'',post=b'',
                width={'s':9,'w':14,'b':7}[mode],height={'s':3,'w':4,'b':1}[mode]))
        if len(block)>1:
            voices.dispatch(block)
        prefix,suffix=controls(n,pre,ops)
        block[0]['pre']=prefix+block[0]['pre']
        block[-1]['post']=suffix
        rows.extend(block)


def groups(cart):
    check(r.sha(cart)==base.SHA,'Eastern parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):c for k,c in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,**fairies.GLYPHS,0x22e0:'掛'}.items():
            check(glyphs.setdefault(k,c)==c,'East glyph')
        check(db.execute("select unity_en from slots where category='places' and slot=43").fetchone()==('Xuan',),
              'Eastern place')
        return {i:script_rows(i,cart,db,glyphs)for i in INDEX}


BANKS={'71':(0xcf,0xd2),'61':(0xd1,0xe7),'6D':(0xda,0xdb,0xdc,0xde),
       '67':(0xd0,0xe6),'7D':(0xf0,0xf1),'75':(0xcc,0xe4)}


def changes(cart):
    groups_by_id=groups(cart)
    check(sorted(groups_by_id)==sorted(i for ids in BANKS.values()for i in ids),'Eastern allocation')
    survey=field_blocks.cartridge_audit.survey(cart)
    edits=[]
    for bank,ids in BANKS.items():
        edits.extend(field_blocks.edits(cart,{i:town.compile_group(groups_by_id[i])for i in ids},
                                        bank=bank,survey=survey,replaces={0xe7:h('d07d439c7e')}if 0xe7 in ids else {}))
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
