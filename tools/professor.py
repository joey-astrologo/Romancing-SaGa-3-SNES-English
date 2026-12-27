"""The Professor's experiments, her introduction and the two Moses gates."""
from . import mullein as base, captain, field_voices as voices, shorts, fairies, town_choices as town, residents, field_blocks, batch, checkpoint
from .remaster import check

r=base.r
ROOT=r.WORK/'passages'
h=bytes.fromhex
CASES={f'gate{k}':(0x661+k%2,'','bb=3',k) for k in range(8)}
CASES.update(room=(0x5ad,'','',0),secret=(0x5af,'','',0),reward=(0x5b2,'','85=5',0),
             space=(0x5b0,'1','85=3',0),cheer=(0x5b0,'0','85=3',1),kind=(0x5b0,'0','85=3',7),
             intro=(0x5b7,'','84=0',0),dance=(0x5b8,'','ba=0',0),star=(0x5b8,'','ba=0',4),
             pet=(0x5ba,'','84=2 82=1 83=0',0),four=(0x5ba,'','84=5 82=f 83=7',0),
             rat=(0x5c5,'','84=6 86=5',0),rat5=(0x5c5,'','84=6 86=6',5),
             rat7=(0x5c5,'','84=6 86=6',7),hello=(0x5c5,'','84=2 86=0',0))
CASES.update(greeting=(0x5ae,'','84=1 85=6',0),job=(0x5ae,'','84=2 85=2',0),
             machine=(0x5ae,'0','84=3 85=3',2),meeting=(0x5ae,'','84=0 85=0',0))
STOPS={'meeting':'43','intro':'43','dance':'43','star':'43'}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/('lines-'+key if key=='dance' else 'scroll-'+key if key=='star' else key)


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,role=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags+f' a9={role}',
               RS_TOWN_PARTY='1',RS_TOWN_TIMED='1',RS_TOWN_LIMIT='7100')
    if i==0x5b8:
        extra['RS_TOWN_SCROLL']='1'
    if key in STOPS:
        extra['RS_TOWN_LAST']=STOPS[key]
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)

GLYPHS={0x23e8:'密',0x2246:'熱',0x23b0:'未',0x23b1:'驚',0x235a:'画',0x23e9:'兼'}
DANCE=(81661,81663,81665,81667,81669,81671,81673,81675,81677,
       81686,81689,81691,81693,81696,81698,81700,81702,81704,81708,
       81713,81716,81718,81720,81722,81724,81731,81733,81736,81738,81740,81742,81745,
       81749,81752,81755,81758,81761,81764,81766,81769,81772,81775,81778,81781,
       81783,81786,81788,81791,81796,81801,81806,81811,81816,81821,81826,81831,
       81837,81842,81844,81846,81848,81850,81852)
BREAKS=(0,9,19,25,32,39,44,50,56,63)
INDEX={
    0x663:'38119s:3:0b81',
    0x5ad:'81272s 81278s 81280s',
    0x5ae:'81307s',
    0x5af:'81312s 81323s 81325s',
    0x5b0:'81331w 81333w 81368w 81376m 81378m 81387s:2 81424s 81441w 81443w 81448w 81455s 81462s',
    0x5b2:'81490w',
    0x5b7:'81595w 81607w 81609w 81611w 81613w 81615w 81620s 81623s',
    0x5b8:' '.join(str(x)+'w' for x in DANCE)+' 81885s 81891s 81906w 81916w 81921w 81926w 81936s 81947w 81954w 81963w 81971w',
    0x5b9:'81980w 81992w',
    0x5ba:'82012w 82044w',
    0x5c5:'82225w 82232w 82242s:2 82273s 82278s:2 82325w',
}
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split()) for i,specs in INDEX.items()}
REPLACE={0x5b8:h('8b6d444670'),0x5c5:h('c57b42ac7c')}


def row(record,mode,pre,post,pages,roles=None):
    n=record['line']
    return dict(record,line=(n,roles[0]) if roles else n,number=n,mode=mode,roles=roles,
                pages=pages,pre=pre,post=post,width=14 if mode=='w' else 9,
                height={'m':1,'s':3,'w':4}[mode])


def timed(parts,mode,pre,post):
    # A Bold block draws 16 pixels. Quantize cue positions to this grid while
    # retaining every movement and delay in the same order, even on ties.
    first=parts[0][0]
    record=dict(first,ja=''.join(x['ja'] for x,_ in parts),en=''.join(x['en'] for x,_ in parts))
    text=record['en'].strip('⏸').strip()
    check('\n' not in text and '⏸' not in text,'Timed line break')
    result=row(record,mode,pre+parts[0][1],post,((text,),))
    result['cues']={}
    blocks=(batch.width(text)+15)//16
    prefix=''
    for j,(fragment,code) in enumerate(parts):
        if j:
            offset=round((batch.width(prefix.lstrip())-1)/16)
            offset=max(1,min(blocks-1,offset))
            result['cues'][offset]=result['cues'].get(offset,b'')+code
        prefix+=fragment['en']
    result['ids']=tuple(x['line'] for x,_ in parts)
    return result


def script_rows(i,cart,db,glyphs):
    parts=list(captain.passages(i,cart,INDEX))
    _,_,tail,_=parts.pop()
    out=[]
    if i==0x5b8:
        verse=[(town.source_row(db,glyphs,n,ops),pre) for n,_,pre,ops in parts[:63]]
        check(tuple(x['line'] for x,_ in verse)==DANCE,'Professor dance order')
        for a,z in zip(BREAKS,BREAKS[1:]):
            out.append(timed(verse[a:z],'w',h('24') if a else b'',h('2c') if z==63 else b''))
        parts=parts[63:]
    while parts:
        n,mode,pre,ops=parts.pop(0)
        if n in (38119,81387,82242,82278):
            label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
            record=dict(line=n,ja=ja,en=en,label=label)
            versions=voices.variants(cart,record,ops,glyphs,{})
            if n in (82242,82278):
                check(len(set((jp,en) for _,jp,en in versions[:4]))==1,'Male question')
                versions=[(range(4),*versions[0][1:]),*versions[4:]]
            block=[row(dict(record,ja=jp,en=en),mode,b'',b'',captain.layout(n,mode,en),roles)
                   for roles,jp,en in versions]
            voices.dispatch(block)
            block[0]['pre']=pre+block[0]['pre']
            block[-1]['post']=h('2c')
            out.extend(block)
            continue
        if n==82044:
            label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
            native=''.join(glyphs[x.code] for x in ops if x.glyph)
            check(residents.japanese(native)==residents.japanese(ja).replace('ねずみよ。','ねずみよ'),'Algernon')
            record=dict(line=n,ja=ja,en=en,label=label)
        else:
            record=town.source_row(db,glyphs,n,ops)
        if n in (81272,81312,81595):
            # Match each fragment before joining the deliberately spelled words.
            chain=[(record,b'')]
            for _ in range(5 if n==81595 else 2):
                m,_,code,more=parts.pop(0)
                check(code==h('2b08'),'Spelling cue')
                chain.append((town.source_row(db,glyphs,m,more),code))
            head,ending={81272:('See?','OFF LIMITS.'),81312:('super','top secret!'),
                         81595:('⏸','The Pro-fess-or!')}[n]
            a,sep,b=record['en'].rpartition(head)
            check(sep,'Spelled introduction')
            lead=a+sep
            chain[0]=(dict(record,en=b),b'')
            merged=''.join(t['en'] for t,_ in chain)
            title,_,later=merged.partition('⏸')
            check(title.strip()==ending,repr(title))
            out.append(row(dict(record,en=lead),mode,pre,b'',captain.layout(n,mode,lead)))
            chain[-1]=(dict(chain[-1][0],en=chain[-1][0]['en'].split('⏸')[0]),chain[-1][1])
            item=timed(chain,mode,residents.NEXT,h('2c') if n==81595 else b'')
            item['line']=item['ids'][1]
            out.append(item)
            if later.strip('⏸').strip():
                out.append(row(dict(chain[-1][0],en=later),mode,residents.NEXT,h('2c'),captain.layout(n,mode,later)))
            continue
        en=record['en']
        post=h('2c') if ops[-1].code==44 else b''
        if n in (81462,82232):
            check(ops[0].code==44,'Wait before reply')
            pre+=residents.NEXT
        if n in (81333,81368,81443,81448,81916,81921,81926):
            pre+=h('24')
        if n==81441:
            check(pre.endswith(h('4d29')),'Professor recovery')
            pre=pre[:-3]+h('4f1d29')
        if n in (81947,81954):
            check(ops[-2].code==44 and ops[-1].code==36,'Trailing newline')
            post=h('2c')
        if n in (81954,81963,81980):
            pre+=h('4f40')
        if n==81623:
            pre+=h('4f40')
        if n==81906:
            check(en.endswith('The one and only. '),'Professor boast')
        if mode=='m':
            post=h('24') if ops[-1].code==36 else b''
        pages=captain.layout(n,mode,en)
        out.append(row(record,mode,pre,post,pages))
    return out,tail


def groups(cart):
    import sqlite3
    from contextlib import closing
    check(r.sha(cart)==base.SHA,'Professor parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):v for k,v in db.execute('select code,glyph from glyphs')}
        for g in (residents.GLYPHS,fairies.GLYPHS,shorts.GLYPHS,GLYPHS):
            glyphs.update(g)
        return {i:script_rows(i,cart,db,glyphs) for i in INDEX}


def storage(cart):
    data=groups(cart)
    entries,_=town.archive()
    for i in range(0x7a6,0x7ac):
        check(entries[i].get('empty') and not any(
            i in args for entry in entries for op,args,_ in entry.get('ops',[])
            if op in (-1,-2,0x30,0x32)),'Occupied Professor helper')
    rows,tail=data[0x5b8]
    check(rows[18]['number']==81963 and rows[18]['pre'].startswith(h('33a94705b9')),'Dance fork')
    for j,(a,b) in enumerate(((0,9),(9,12),(12,18))):
        data[0x7a6+j]=(rows[a:b],b'')
    rows[18]['pre']=h('07a607a707a8')+rows[18]['pre']
    data[0x5b8]=rows[18:],tail
    rows,tail=data[0x5b0]
    data[0x7a9]=rows[:3],b''
    rows[3]['pre']=h('07a9')+rows[3]['pre']
    choice=h('272a2a4f252f4e022e2e28')
    check(rows[5]['pre'].startswith(choice) and rows[10]['line']==81424,'Encouragement')
    rows[5]['pre']=rows[5]['pre'][len(choice):]
    data[0x7aa]=rows[5:10],b''
    rows[10]['pre']=choice+h('07aa')+rows[10]['pre']
    data[0x5b0]=rows[3:5]+rows[10:],tail
    rows,tail=data[0x5c5]
    check(rows[8]['number']==82278 and rows[-1]['line']==82325,'Rat poison')
    data[0x7ab]=rows[8:-1],b''
    rows[-1]['pre']=h('07ab')+rows[-1]['pre']
    data[0x5c5]=rows[:8]+rows[-1:],tail
    return data


def changes(cart):
    scripts={i:town.compile_group(g) for i,g in storage(cart).items()}
    return (field_blocks.edits(cart,{0x7a9:scripts.pop(0x7a9)},bank='4F')+
            field_blocks.edits(cart,scripts,bank='4D',replaces=REPLACE))


def trial():
    before=base.read()
    return checkpoint.compose(before,base.SHA,changes(before))
