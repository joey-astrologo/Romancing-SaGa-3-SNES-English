"""Vanguard departure, both courses for World's End and the Abyss Gates."""
from . import gate_calls, captain, field_voices as voices, seafoam as base, fairies, town_choices as town, residents, field_blocks, batch, checkpoint
from .remaster import check
r=base.r
ROOT=r.WORK/'anchors'/'routes'
h=bytes.fromhex
HEROES=voices.NAMES
GATES=gate_calls.GATES
CASES={
    'west0':(0x5f4,'','97=8 9d=f 9a=0 46=0',1),
    'sail7':(0x5f4,'','97=8 9d=f 9a=0 46=a',1),
    **{f'{name}{i}':(event,'0',f'{flag:x}=0 8c={i//4} 4f=0',1)
        for j,(name,(event,flag,*_)) in enumerate(GATES.items()) for i in (j,j+4)},
    **{f'return{i}':(0x61a,'0','89=0 8c=2',1) for i in range(4)},
    'inferno5':(0x69b,'0','8a=0 8c=1 4f=a',1),
    'light4':(0x61a,'0','89=0 8c=0',1),
    **{name+'wait':(event,'1',f'{flag:x}=0 8c=0',1) for name,(event,flag,*_) in GATES.items()},
    **{f'closed{i}':(0x61a,'','89=d 8c=2',1) for i in range(5)},
    'again':(0x5fd,'','97=9 9d=f 9a=0',1),
}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/('gate-'+key if CASES[key][1]=='0' else key)


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,party=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    role=int(key[-1]) if key[-1].isdigit() else 0
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags+f' a9={role}',
               RS_TOWN_PARTY=str(party),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='8600')
    if picks=='0':
        extra.update(RS_TOWN_LAST='19',RS_TOWN_GATE='1')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    **gate_calls.INDEX,
    0x5fd:'77895s 77921s:3 77960w 77987s:2 77989s:2 78008s 78014s',
    0x5fe:'78055s 78062s 78071s',
}
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split()) for i,specs in INDEX.items()}
LINES[0x744]=gate_calls.SHOUTS


def center(line):
    return ' '*round((144-batch.width(line))/8)+line


def source(cart,db,glyphs,n,ops):
    if n==77921:
        label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
        versions=voices.variants(cart,dict(line=n,ja=ja,en=en),ops,glyphs,{})
        check(len(versions)==2 and versions[0][2]==versions[1][2],'Shared launch line')
        return dict(line=n,label=label,ja=ja,en=versions[0][2])
    if n==77987:
        check([x.code for x in ops[:2]]==[36,43] and ops[1].args==(64,),'Opening delay')
        ops=ops[2:]
    if n==77989:
        check(ops[1].encode()==h('2b10'),'Launch cadence')
        end=town.source_row(db,glyphs,77991,ops[2:])
        check(not end['en'].strip(),'Additional launch words')
        ops=ops[:1]
    return town.source_row(db,glyphs,n,ops)


def script_rows(i,cart,db,glyphs):
    if i in gate_calls.INDEX:
        return gate_calls.script_rows(i,cart,db,glyphs)
    rows=[]
    for n,mode,pre,ops in captain.passages(i,cart,INDEX):
        if n is None:
            return rows,pre
        row=source(cart,db,glyphs,n,ops)
        en=row['en'].strip()
        width,height=(14,4) if mode=='w' else (9,3)
        pages=residents.pages(en,width,height)
        if n in (77895,78071):
            pre+=h('24')
            pages=((center(en),),)
        if n==77960:
            check(pre.endswith(h('4b0329')),'Output window')
            pre=pre[:-1]+h('4f1d29')
            lines=[line.strip() for line in en.split('⏸')]
            pages=(tuple(' '*round((224-batch.width(s))/8)+s for s in lines),)
        if n==77987:
            check(pre.endswith(h('100028')),'Return to the control room')
            pre=pre[:-1]+h('4d28242b40')
            pages=((center(en),),)
        if n==77989:
            pre+=h('24')
            first,last=en.split()
            pages=(('        '+first,),(last,))
            row['joins']=(h('2b10'),)
        if n==78014:
            check(en.startswith('Okay! '),'Departure reply')
            pages=residents.pages(en.replace('! ','!⏸',1),width,height)
            check(len(pages)==2,'Departure pages')
        rows.append(dict(row,number=n,roles=None,mode=mode,pre=pre,post=b'\x2c' if ops[-1].code==44 else b'',
                         pages=pages,width=width,height=height))
def groups(cart):
    import sqlite3
    from contextlib import closing
    check(r.sha(cart)==base.SHA,'Vanguard parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):v for k,v in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        return {i:script_rows(i,cart,db,glyphs) for i in INDEX}


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups(cart).items()},bank='4F')


def trial():
    before=base.read()
    return checkpoint.compose(before,base.SHA,changes(before))
