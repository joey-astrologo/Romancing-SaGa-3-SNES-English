"""Tiberius, the switches and the relics in Maximus's tower."""
from contextlib import closing
import sqlite3
from .story_images import GUAVA as base
from . import checkpoint,field_blocks,town_choices as town,batch,residents,captain,field_voices as voices,betrothal,fairies
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'maximus'
h=bytes.fromhex
RELICS=(44,52,65,19,37)
CASES={
    'hold':(0x5c,'0','ce=6 a9=0',3),
    'decline':(0x5c,'1','ce=6 a9=1',3),
    'alone':(0x5c,'','ce=6 a9=2',1),
    'second':(0x5d,'','ce=7 a9=7',2),
    'leave':(0x68,'','ce=8 a9=3',1),
    'stay':(0x68,'','ce=9 a9=6',1),
    'relics':(0x6a,'','ce=b a9=0',1),
    'bag':(0x6a,'','ce=b a9=0',1),
    **{f'hero{j}':(0x57,'',f'ce=4 a9={j}',2)for j in range(8)},
}
STOPS={'relics':'4800','bag':'4800'}
ROSTER={'lady':(0,6),'lord':(0,5),'sis':(4,1),'brother':(7,5),'friend':(0,3),'alias':(5,33)}
ROSTER.update(julian=(1,0),royal=(2,6),muse=(3,15),wide=(6,24),last=(5,41),plain=(4,5),dessert=(1,34))
for key,(role,member) in ROSTER.items():
    CASES[key]=(0x5f,'',f'ce=9 a9={role} 30=0 {0x30+voices.ACTORS[role]:x}=c',2)
    STOPS[key]='4000'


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
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='5500',
               RS_TOWN_TOWER=key)
    if key in STOPS:
        extra.update(RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    if i in (0x5c,0x5d):
        extra['RS_TOWN_ROSTER']='000002050303'[:count*4]
    if i==0x5f:
        role,member=ROSTER[key]
        actor=voices.ACTORS[role]
        extra['RS_TOWN_ROSTER']=f'{actor:02x}{actor:02x}{member:02x}{18 if 33<=member<=40 else 16 if member==41 else member:02x}'
    if i==0x6a:
        extra.update(RS_TOWN_WALLET='175',RS_TOWN_SAVINGS='0')
        if key=='bag':
            extra['RS_TOWN_FULL']='1'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x57:('74865w 74875w:2 74902w 38181w:2:0b83 74923w 74940w:5:0b83 74999w '
          '75040w 75050w 75061w 75077s 75081s:2:0b83 75135w:3'),
    0x5c:'75344w:2 75380w 75388m 75390m',
    0x5d:'75436w:2',0x68:'75804s:2',0x6a:'75843w 75883w 75888w:6',
}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in s.split()if not x.startswith('75380'))for i,s in INDEX.items()}
LINES.update({0x5f:(75617,),0x60:(75645,75651),0x61:(75683,),0x62:(75688,)})
CHOICES=(75388,75390)
SHARED=(74875,38181,75135)
DIFF={(75135,2):('ではないな','じゃないな'),(75135,7):('ではありません','じゃありません')}


def source(db,cart,n,ops,glyphs):
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    if n==75888:
        raw=b''.join(op.encode()for op in ops)
        check([op.args for op in ops if op.code==0x3a]==[(j,)for j in range(5)],'Relic slots')
        text=''.join(f'[*item ${op.args[0]:02X}]' if op.code==0x3a else betrothal.native([op],glyphs) for op in ops)
        check(residents.japanese(ja)==residents.japanese(text) and raw.count(44)==5,'Relic list')
        for j,item in enumerate(RELICS):
            name,=db.execute("select unity_en from slots where category='items' and slot=?",(item,)).fetchone()
            en=en.replace(f'[*item ${j:02X}]',name)
    elif '[*' in ja:
        result=voices.variants(cart,dict(line=n,ja=ja,en=en),ops,glyphs,DIFF)
        if n in SHARED:
            check(len(set((j,e)for _,j,e in result[:4]))==1,'Shared speaker')
            result=[(range(4),*result[0][1:])]+result[4:]
        return result
    else:
        text=betrothal.native(ops,glyphs)
        if n in (74865,75040):
            text=text.replace('ベ','べ')
        check(residents.japanese(ja)==residents.japanese(text)!='','Japanese '+str(n))
    return [(None,ja,en)]


def groups(cart):
    check(r.sha(cart)==base.SHA,'Tower parent')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        for i in INDEX:
            rows=[]
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    result[i]=rows,pre
                    continue
                if n==75380:
                    check(pre==h('411019f34510012e2e') and [o.code for o in ops]==[44,36],'Solo gate')
                    rows[-1]['post']+=pre+h('2c24')
                    continue
                block=betrothal.render(n,mode,source(db,cart,n,ops,glyphs))
                post=h('2c') if ops[-1].code==44 else b''
                if n in (74865,75843):
                    pre+=h('4f1d')
                if n in (74875,75344,75436):
                    check(pre.endswith(h('4d28')),'Speaker')
                    pre=pre[:-2]+h('4f1d28')
                if n==38181:
                    pre+=h('4f40')
                if n in (75040,75061,75883):
                    check(pre[-4:]==h({75040:'3c060223',75061:'3c010122',75883:'3c060123'}[n]),'Tower panel')
                    pre=pre[:-4]+h('4f1d3c000122')
                if n in (75040,75061,75883,75888):
                    row=block[0]
                    row['pages']=tuple(tuple(' '*round((224-batch.width(s))/8)+s for s in page) for page in row['pages'])
                if n==75888:
                    check(pre==h('4800052c34411325'),'Relic operands')
                    pre+=h('24')
                    block[0]['joins']=[h('2c24')]*4
                if n==75388:
                    post=h('24')
                block[0]['pre']=pre+block[0]['pre']
                block[-1]['post']=post
                rows.extend(block)
        result.update(callouts(db,cart))
    return result


def callouts(db,cart):
    """Read the same second member used by the removal routine. The SFC tests
    the leader independently for Sarah, Monika, Mikhail and Khalid."""
    entries,forms=town.archive()
    for i,old in ((0x60,'3332cc006133b0550062390133b0664e022e2e3335cc2e2e3334cc2e2eed2e'),
                  (0x61,'33b0114e0339012e552152617e7d'),(0x62,'3336cc4e043901ed2e552129ed')):
        check(town.event_rebuild.encode(entries[i],forms)==h(old),'Title test')
    raw=town.event_rebuild.encode(entries[0x5f],forms)
    prefix,suffix=raw.split(h('0060ea'))
    check(prefix.endswith(h('410080f04f3b00124f2c12b04b004d28')) and suffix.startswith(h('4000010b36')),'Falling member')
    src={n:(ja,en)for n,ja,en in db.execute('select line,ja,en from messages where line between 75617 and 75688')}
    names={}
    for i,a,old,name in db.execute("select slot,offset,raw,unity_en from slots where category='characters' and slot between 0 and 41"):
        check(a==0x3d1480+i*8 and cart[a:a+8]==old,'Party name')
        names[i]=name
    tag='[*member $01]'
    check(src[75645]==(tag,tag) and src[75617]==('！⏸','!⏸') and src[75683]==('お姉ちゃん','Sis'),'Callout source')
    def line(n,key,member,role=''):
        ja,en=src[n]
        if role:
            def pick(text):
                return text.split('[*'+role+']')[1].split('[*end'+role+']')[0]
            ja,en=pick(ja),pick(en)
        text=en.replace(tag,names[member])+src[75617][1].strip('⏸')
        row,=betrothal.render(n,'s',[(None,ja,text)])
        check(row['pages']==((text,),),'Callout width')
        # Do the lookup before opening the bubble, even for the last slot.
        row['pre']=h('28')
        row['line']=(n,key)
        return row
    # Slot zero never takes a title. Render the exclamation with each name
    # so punctuation follows its actual width, including the dessert aliases.
    julian=line(75645,0,0)
    julian.update(pre=prefix[:-1]+h('4500004e024e')+bytes([betrothal.size([julian])+2])+julian['pre'],post=h('4e020060'))
    lady=line(75651,6,6,'julian')
    lady['pre']=h('3332cc0061 33b0550062 33b0664e020969 3335cc0969 3334cc0969 28')
    sis=line(75683,1,1)
    sis['pre']=h('33b0114e020969 28')
    lord=line(75688,5,5,'julian')
    brother=line(75688,'brother',5,'monica')
    lord.update(pre=h('3336cc4e')+bytes([betrothal.size([lord])+1])+lord['pre'],post=h('2e'))
    result={0x5f:([julian],suffix),0x60:([lady],b''),0x61:([sis],b''),0x62:([lord,brother],b'')}
    # B0 saturates at 15. Test the full byte at F080 via EF00 for later names.
    for i,slots in LOOKUP.items():
        rows=[]
        for slot in slots:
            row=line(75645,slot,slot)
            row.update(pre=bytes((0x45,0x00,slot,0x4e,2,0x4e,betrothal.size([row])+1))+row['pre'],post=h('2e'))
            rows.append(row)
        if i==0x969:
            rows[0]['pre']=h('33b0ff096a')+rows[0]['pre']
        result[i]=rows,h('32096b') if i==0x96a else b''
    return result


LOOKUP={0x969:range(1,15),0x96a:range(15,28),0x96b:range(28,42)}
PARTS={0x57:((0x966,74875),(0x963,38181),(0x964,74923),(0x965,74940),(0x967,75050)),
       0x6a:((0x968,75883),)}
BANKS={'67':(0x57,0x966),'61':(0x963,0x965),'75':(0x964,0x68,0x6a),
       '6D':(0x967,),'71':(0x5d,),'73':(0x968,),'4D':(0x969,0x96a,0x96b,0x5f),'4F':(0x60,0x61),'7D':(0x5c,0x62)}


def packed(cart):
    result=groups(cart)
    entries,_=town.archive()
    used={x for e in entries for op,args,_ in e.get('ops',()) if op in (-1,-2,0x30,0x32)for x in args}
    check(all(entries[x].get("empty") and x not in used for x in LOOKUP),"Member helpers")
    for i,parts in PARTS.items():
        rows,tail=result[i]
        # Only move speech. The map transfer, battle, party restoration
        # and item grants must still run at the original event depth.
        main=[]
        pending=b''
        start={n:helper for helper,n in parts}
        helper=None
        for raw in rows:
            n=raw['number']
            row=dict(raw)
            if n in (74902,74999):
                helper=None
            if n in start and helper!=start[n]:
                helper=start[n]
                check(entries[helper].get('empty') and helper not in used,'Tower helper')
                if n==75883:
                    battle=h('2a1e461738006b3570813571814f1f3a4119770b420b4536ce0f1d2f1705')
                    check(row['pre'].startswith(battle),'Victory handoff')
                    pending+=battle
                    row['pre']=row['pre'][len(battle):]
                pending+=helper.to_bytes(2,'big')
                result[helper]=[],b''
            if helper:
                result[helper][0].append(row)
            else:
                row['pre']=pending+row['pre']
                pending=b''
                main.append(row)
        result[i]=main,pending+tail
    return result


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=packed(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i))for i in ids}
        replaces={0x57:h('b26a43766d')}if 0x57 in ids else {}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey,replaces=replaces))
    check(not remaining,'Unplaced tower script')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
