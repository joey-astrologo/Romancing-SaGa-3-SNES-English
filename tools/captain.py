"""Vanguard, the captain's offers and Harman's dolphin clue."""
from . import field_voices as voices, vervain as base, fairies, town_choices as town, residents, field_blocks, batch, checkpoint
from .remaster import check
r=base.r
ROOT=r.WORK/'vanguard-talk'
h=bytes.fromhex
HEROES=voices.NAMES
DIFFERENCES={(76880,3):('だぜ。','だな。'),(38014,3):('じいさん、','御老人、')}
CASES={
    'volunteer':(0x5d8,'0','97=3 b8=0',1),
    'accept':(0x5d8,'1 0','97=3 b8=0',1),
    'stairs':(0x5df,'','97=4 9d=0',1),
    'genbu':(0x5e3,'','44=0',1),
    'room':(0x5df,'0','97=7 9d=0 f4=0 44=0',1),
    'missing':(0x5df,'1','97=7 9d=0 f4=0',1),
    'found0':(0x5df,'1','97=7 9d=5 f4=0',1),
    'found':(0x5df,'1','97=7 9d=5 f4=0',1),
    'hiring':(0x678,'0','89=0 9d=3',1),
    'full':(0x678,'','89=0 9d=3',6),
    **{f'bid{i}':(0x5d8,'1 1','97=3 b8=0',1) for i in range(8)},
    **{f'again{i}':(0x5d8,'','97=3 b8=f',1) for i in range(8)},
    **{f'dolphin{i}':(0x678,'1','89=0 9d=3',1) for i in range(8)},
}
ROLES={'accept':5,'stairs':2,'room':3,'missing':7,'found':4,'hiring':6,'full':0}


def role(key):
    return int(key[-1]) if key[-1].isdigit() else ROLES.get(key,0)


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,party=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags+f' a9={role(key)}',
               RS_TOWN_PARTY=str(party),RS_TOWN_PAY='1',RS_TOWN_LIMIT='4200')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


# Rows give the Steam ID, small or wide dialogue or menu, and the number of
# Japanese runs consumed. Suffix bytes here are part of the spoken sentence.
INDEX={
    0x5db:'76654w 37158w:1:0bbd 37185w:3 76686w 76702m 76704m 76717s 76721m 76723m',
    0x5dc:'38078s:2:0b80',
    0x5dd:'76749s 76758s:3',
    0x5de:'76864s 76872s 76876s 76880s:2',
    0x5e0:'76945s 76952s:2 76998s 77004s 77011s:2 77045s',
    0x5e1:'77067w 77078m 77080m 77091w:2 77134w',
    0x5e2:'77143s:2',
    0x679:'38014w:2:0b7d 38312w 38323w:4 38419w 38430s:2:0b80 38464s 38474m 38476m 38484s',
}
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split()) for i,specs in INDEX.items()}


def passages(i,cart,index=INDEX):
    entries,forms=town.archive()
    entry=entries[i]
    encoded=town.event_rebuild.encode(entry,forms)
    check(cart[entry['start']:entry['start']+len(encoded)]==encoded,'Changed Vanguard event')
    code,runs=town.split(entry,forms)
    ops=voices.decode(entry['ops'],forms)
    cursor=0
    for text in index[i].split():
        spec,count,head=(text+'::').split(':')[:3]
        n,mode=int(spec[:-1]),spec[-1]
        count=int(count or 1)
        pre=code.pop(0)
        check(pre.endswith(h(head)),'Expected Japanese helper')
        prefix=pre[:len(pre)-len(h(head))]
        cursor+=len(prefix)
        body=h(head)
        for j in range(count):
            if j:
                body+=code.pop(0)
            body+=b''.join(x.encode() for x in runs.pop(0))
        seq=[x for x in ops if cursor<=x.pc<cursor+len(body)]
        check(b''.join(x.encode() for x in seq)==body,'Vanguard span')
        cursor+=len(body)
        yield n,mode,prefix,seq
    check(not runs and len(code)==1 and encoded[cursor:]==code[0],'Vanguard tail')
    yield None,None,code[0],[]


def layout(n,mode,en):
    if mode=='m':
        check(batch.width(en.strip())<=128,'Menu width')
        return ((en.strip(),),)
    if n==38323:
        # The Japanese exchange waits once between the two complete thoughts.
        check('. ' in en and en.count('⏸')==1,'Dolphin pause')
        en=en.replace('. ','.⏸',1)
    return residents.pages(en,14 if mode=='w' else 9,4 if mode=='w' else 3)


def script_rows(i,cart,db,glyphs):
    rows=[]
    for n,mode,pre,ops in passages(i,cart):
        if n is None:
            return rows,pre
        label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
        record=dict(line=n,label=label,ja=ja,en=en)
        if '[*' in ja:
            versions=voices.variants(cart,record,ops,glyphs,DIFFERENCES)
        else:
            if n==77011:
                check([x.code for x in ops[-2:]]==[43,44],'Short delay')
                ops=ops[:-2]
            check(all(x.glyph or x.code in (36,44) for x in ops),'Unexpected control')
            town.source_row(db,glyphs,n,ops)
            versions=[(None,ja,en)]
        block=[]
        for roles,jp,english in versions:
            pages=layout(n,mode,english)
            block.append(dict(line=(n,roles[0]) if roles else n,number=n,mode=mode,roles=roles,
                label=label,ja=jp,en=english,pages=pages,pre=b'',post=b'',
                width=14 if mode=='w' else 9,height={'m':1,'s':3,'w':4}[mode]))
        if len(block)>1:
            voices.dispatch(block)
        head,tail=breaks(n,mode,ops)
        if n==38474:
            # Keep Harman's request visible over the menu. Only clear his
            # three-row box for the full-party response that replaces it.
            check(pre==h('410019f3450006067a282526'),'Harman gate')
            pre=h('410019f3450006 4e02 4e05 4f40 32067a 282526')
        block[0]['pre']=pre+head+block[0]['pre']
        block[-1]['post']+=tail
        rows.extend(block)


def breaks(n,mode,ops):
    if mode=='m':
        return b'',b'\x24' if ops[-1].code==36 else b''
    if n==76758:
        return h("4f40"),b""
    if n in (37158,76952,77011,77045,77143):
        return b'',h('2b082c') if n==77011 else b''
    pre=post=b''
    if n==37185:
        pre=residents.NEXT
    if n in (76686,76864,76872,76876,76880,76998,77004,77134,38312):
        pre=h('4f40')
    if n!=76880:
        post=residents.NEXT if n==77004 else b'\x2c'
    return pre,post


def groups(cart):
    import sqlite3
    from contextlib import closing
    check(r.sha(cart)==base.SHA,'Vanguard parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):v for k,v in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        return {i:script_rows(i,cart,db,glyphs) for i in INDEX}


# Move a complete tagged passage at a time. Use the original call and return
# stack rather than modifying the field reader or storing inter-bank jumps.
HELPERS={0xbf8:(0x5db,37185),0xbf7:(0x679,38014),0xbf6:(0x679,38323)}


def storage(cart):
    source=groups(cart)
    entries,_=town.archive()
    for helper,(i,n) in HELPERS.items():
        check(entries[helper].get('empty') and not any(
            helper in args for entry in entries for op,args,_ in entry.get('ops',[])
            if op in (-1,-2,0x30,0x32)),'Occupied voice helper')
        rows,_=source[i]
        start=next(j for j,row in enumerate(rows) if row['number']==n)
        block=rows[start:start+8]
        check([row['line'] for row in block]==[(n,j) for j in range(8)],'Voice group')
        del rows[start:start+8]
        rows[start]['pre']=helper.to_bytes(2,'big')+rows[start]['pre']
        source[helper]=(block,b'')
    return source


def changes(cart):
    groups_by_id=storage(cart)
    bank73=town.compile_group(groups_by_id.pop(0xbf6))
    return (sorcerers(cart)+field_blocks.edits(cart,{0xbf6:bank73})+
            field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups_by_id.items()},bank='4F'))


def trial():
    before=base.read()
    return checkpoint.compose(before,base.SHA,changes(before))

def sorcerer_group():
    from . import voyages
    rows,tail=voyages.groups(voyages.base.read())[0x5e3]
    last=rows[-1]
    check(last['line']==77177,'Genbu answer')
    # 5E1 selects a 9x3 speaker box here. The direct route is wider.
    pages=residents.pages(last['en'],8,3)
    return (rows[:-1]+[dict(last,width=9,height=3,pages=pages)],tail)


def sorcerers(cart):
    from . import residents_check, voyages
    a,b=residents_check.bounds(cart,0x5e3)
    check((a,b)==(0x731098,0x7311fd),'Genbu storage')
    old=town.compile_group(voyages.groups(voyages.base.read())[0x5e3])
    new=town.compile_group(sorcerer_group())
    check(len(new.data)==len(old.data)==b-a and cart[a:b]==old.data,'Genbu size')
    pool=field_blocks.cartridge_audit.pool
    def bits(script):
        raw=bytearray((b-a+7)//8)
        for k in script.marks:
            raw[k//8]|=1<<(k%8)
        return bytes(raw)
    at=pool.TABLES[0]+(a-pool.FIRST)//8
    check(cart[at:at+len(bits(old))]==bits(old),'Genbu markers')
    return [(a,bytes(old.data),bytes(new.data)),(at,bits(old),bits(new))]
