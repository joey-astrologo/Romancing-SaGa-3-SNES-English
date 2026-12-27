"""Moses, the rival sorcerers and Deadman's Well."""
from . import begonia as base,captain,field_voices as voices,fairies,town_choices as town,residents,field_blocks,batch,checkpoint
from .remaster import check
r=base.r
ROOT=r.WORK/'moses'
h=bytes.fromhex
INDEX={
    0x63d:'56076s 56084s 56114s 56121s 56134w 56157m 56159m 56168w',
    0x63e:'56177w',0x63f:'56203s:2:0b7a',0x644:'56342w 56346m 56348m',
    0x648:'56407s 56417s:2',0x649:'56440w:3 56510w',0x64a:'56522w:3 56592w',
    0x64b:'56614w',0x64c:'56639w',
    0x64d:'56673s 56681s 56708s 56715s:2 56731w 56753m 56755m 56764w',
    0x64e:'56774w',0x64f:'56800s:1:0b7a',0x654:'56936w 56940m 56942m',
    0x657:'56981s 56991s:2',0x658:'57014w:3 57084w',0x659:'57103w:3 57173w',
    0x65a:'57199s:3',0x65b:'57270s:3',0x65d:'57347s:2',
    0x65f:'57383m 57385m 57418s:2 57427s:2 57434s:2 57444w:2 57458s 57489s 57494s 57498s:2',
    0x665:'57624w:3',0x672:'57838s:2 57848w:3 57908w',
}
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split()) for i,specs in INDEX.items()}
LINES[0x665]+=(57641,)
CASES={}
STOPS={}
for side,d in [('north',0),('south',16)]:
    for suffix,pick,bb in [('Yes','0',0),('No','1',0),('Attack','1',2 if not d else 1)]:
        k=side+suffix
        CASES[k]=(0x63d+d,pick,'98=0 99=0 bb='+str(bb),0 if not d else 7)
        if suffix=='No':
            STOPS[k]='10'
    CASES[side+'Pay']=(0x64b+bool(d),'','f3=0',0)
    CASES[side+'Fight']=(0x644+d,'0','97=0',1)
    STOPS[side+'Fight']='19'
    CASES[side+'Wait']=(0x644+d,'1','97=0',5 if d else 0)
    CASES[side+'Request']=(0x657 if d else 0x648,'','97=7',2 if d else 7)
    CASES[side+'Aid']=(0x659 if d else 0x64a,'','97=7 52=0',3 if d else 6)
    CASES[side+'Pass']=(0x65a+bool(d),'','98=0 99=0 af=4 bb=3',4 if d else 1)
CASES.update(look=(0x65d,'','f3=0 98=0 99=0',0),stay=(0x65f,'1','98=0 99=0 bc=8',0),
             past=(0x665,'','98=b af=0',0),present=(0x665,'','98=0 af=0',0),
             students=(0x672,'','99=d 97=7 52=0',4),alone=(0x672,'','99=0 97=0',0))
STOPS['look']='10'
for role in (0,7):
    key='shield'+str(role)
    CASES[key]=(0x65f,'0','98=0 99=0 bc=8',role)
    STOPS[key]='16'


def folder(cart,key):
    path='entry-'+key if CASES[key][0]==0x64d else key
    return ROOT/r.sha(cart)[:8]/path


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,role=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags+f' a9={role}',
               RS_TOWN_PARTY='1',RS_TOWN_PAY='1',RS_TOWN_LIMIT='4100',RS_TOWN_MOSES='1')
    if key in STOPS:
        extra['RS_TOWN_LAST']=STOPS[key]
        if key.endswith('No'):
            extra['RS_TOWN_NEXT']='02'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)

MOVES={56715:'480003084b001720',57418:'41014b001720',57427:'41014a001720',
       57434:'41014b001720',57444:'41014a001720'}
BINDINGS={h('3b1a'):'Vanguard',h('4a14'):'Undine',h('4a84'):'Volcano'}
QUESTIONS=(0x649,0x64a,0x658,0x659,0x672)
DIFFERENCES={(LINES[i][-2],7):('ません？','ませんか？') for i in QUESTIONS}
DIFFERENCES.update({(57199,k):('あっち','。あっち') for k in range(8)})


# The original Volcano challenge drops the final full stop.
for role,ending in enumerate(('んだ','んだ','のだ','んだ','たの','のよ','のよ','のです')):
    DIFFERENCES[56800,role]=(ending,ending+'。')


def versions(cart,db,glyphs,n,ops):
    label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
    if ja.startswith(('[*male]','[*julian]')):
        record=dict(line=n,ja=town.VAR.sub(lambda m:town.resolve(m[0]),ja),
                    en=town.VAR.sub(lambda m:town.resolve(m[0]),en))
        if n==56203:
            check(record['en'].count('intrusion,but')==1,'Monika punctuation')
            record['en']=record['en'].replace('intrusion,but','intrusion, but')
        return label,voices.variants(cart,record,ops,glyphs,DIFFERENCES,bindings=BINDINGS)
    if n in (56774,57624,57641):
        native=''.join(glyphs[x.code] if x.glyph else BINDINGS[x.encode()]
                       for x in ops if x.code not in (36,44))
        if n==56774:
            native=native.replace('のおわび','のわび')
        check(residents.japanese(native)==residents.japanese(town.resolve(ja)),f'{n} {native} {ja}')
        return label,[(None,ja,town.resolve(en))]
    row=town.source_row(db,glyphs,n,ops)
    return label,[(None,ja,row['en'])]


def script_rows(i,cart,db,glyphs):
    rows=[]
    parts=list(captain.passages(i,cart,INDEX))
    _,_,tail,_=parts.pop()
    if i==0x64f:
        check(tail.startswith(h('0b8b2a')),'Volcano speech')
        entries,forms=town.archive()
        parts[0][-1].append(next(x for x in voices.decode(entries[i]['ops'],forms) if x.args==(0xb8b,)))
        tail=tail[2:]
    if i==0x665:
        n,mode,pre,ops=parts.pop()
        k=next(j for j,x in enumerate(ops) if x.code==0x33)
        check(b''.join(x.encode() for x in ops[k:k+2])==h('33980a4e03') and ops[k+3].encode()==h('4e01'),'Tense')
        parts=[(n,mode,pre,ops[:k]+[ops[k+2]]+ops[k+5:]),(57641,mode,b'',ops[:k]+ops[k+4:])]
    for n,mode,pre,ops in parts:
        post=h('2c') if ops[-1].code==44 or n==56800 else b''
        if n in MOVES or n in (57347,57838):
            j=next(j for j,x in enumerate(ops) if x.code in (0x48,0x41,0x33))
            post=b''.join(x.encode() for x in ops[j:])
            check(post==h({**MOVES,57347:'3398bb2e2e3399bb2e2e',57838:'33990c2e2e3397774e022e2e'}[n]+'2c'),'Motion')
            ops=ops[:j]
        if mode=='m':
            post=h('24') if ops[-1].code==36 else b''
        if n in (56342,56936):
            check(pre==h('4d4f2428'),'Decision window')
            pre=h('4f1d4f2428')
            post=h('24')
        if n in (56134,56731):
            check(pre.endswith(h('4f1d4b0929' if n==56134 else '4f1d4b0829')),'Mage position')
            pre=pre[:-1]+h('3c000122')
        if n in (56168,56177,56764,56774):
            pre+=h('4f1d3c000122')
        if n in (56614,56639):
            pre+=h('4f1d')
        if n==57624:
            check(pre==h('3c0001a34f3009043398cc08b9'),'Pub gate')
            pre=h('4f1d3c0001224f3009043398cc08b9')
        label,variants=versions(cart,db,glyphs,n,ops)
        block=[]
        for roles,jp,en in variants:
            pages=captain.layout(n,mode,en)
            if n==56134:
                # Two lines remain above the choices. Split at the condition.
                check(' '.join(pages[-1])=='This town and I would be forever indebted to you if you could...snuff out this firebrand.', 'Undine offer')
                pages=pages[:-1]+(('This town and I would be','forever indebted to you'),
                                  ('if you could...snuff out','this firebrand.'))
            block.append(dict(line=(n,roles[0]) if roles else n,number=n,mode=mode,roles=roles,
                         label=label,ja=jp,en=en,pages=pages,pre=b'',post=b'',
                         width=14 if mode=='w' else 9,height={'m':1,'s':3,'w':4}[mode]))
        if len(block)>1:
            voices.dispatch(block)
        block[0]['pre']=pre+block[0]['pre']
        block[-1]['post']=post
        rows.extend(block)
    if i==0x665:
        a,b=rows
        sizes=[len(town.compile_group(([dict(row,pre=b'')],b'')).data) for row in rows]
        a['pre']+=h('3398bf4e02')+bytes([78,sizes[0]+2])
        a['post']+=bytes([78,sizes[1]])
    return rows,tail


def groups(cart):
    import sqlite3
    from contextlib import closing
    check(r.sha(cart)==base.SHA,'Moses parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):v for k,v in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        glyphs[0x2327]='渡'
        return {i:script_rows(i,cart,db,glyphs) for i in INDEX}


def storage(cart):
    data=groups(cart)
    entries,_=town.archive()
    for helper in range(0x7a0,0x7a6):
        check(entries[helper].get('empty') and not any(
            helper in args for entry in entries for op,args,_ in entry.get('ops',[])
            if op in (-1,-2,0x30,0x32)),'Occupied Moses helper')
    # Five callers ask the same question. Compare the encoded pages, A9 gates,
    # pauses and window setup before sharing the two halves.
    question=None
    for i in QUESTIONS:
        rows,_=data[i]
        j=int(i==0x672)
        block=rows[j:j+8]
        script=town.compile_group((block,b''))
        if question is None:
            question=script
            data[0x7a0]=(block[:4],h('07a1'))
            data[0x7a1]=(block[4:],b'')
        check(script.data==question.data and script.marks==question.marks,'Different Vanguard question')
        del rows[j:j+8]
        rows[j]['pre']=h('07a0')+rows[j]['pre']
    for event,helper in ((0x63d,0x7a2),(0x64d,0x7a3)):
        rows,_=data[event]
        data[helper]=(rows[3:5],b'')
        del rows[3:5]
        rows[3]['pre']=helper.to_bytes(2,'big')+rows[3]['pre']
    rows,tail=data[0x64f]
    data[0x64f]=(rows[:4],h('07a4')+tail)
    data[0x7a4]=(rows[4:],b'')
    rows,tail=data[0x65f]
    # Return before the battle and the map exit. Stay must exit the
    # caller without entering the discussion about the shield.
    pre=rows[2]['pre']
    rows[2]['pre']=b''
    data[0x7a5]=(rows[2:7],b'')
    del rows[2:7]
    rows[2]['pre']=pre+h('07a5')+rows[2]['pre']
    return data


def banks(data):
    return {bank:{i:v for i,v in data.items() if (i==0x7a2)==(bank=='4F')} for bank in ('4F','75')}


def changes(cart):
    return [change for bank,groups_by_id in banks(storage(cart)).items()
            for change in field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups_by_id.items()},bank=bank)]


def trial():
    before=base.read()
    return checkpoint.compose(before,base.SHA,changes(before))
