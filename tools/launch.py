"""Vanguard at night, the stolen dolphin and the first launch attempt."""
from . import captain, field_voices as voices, samphire as base, fairies, town_choices as town, residents, field_blocks, batch, checkpoint
from .remaster import check
r=base.r
ROOT=r.WORK/'launch'
h=bytes.fromhex
HEROES=voices.NAMES
CASES={
    'night':(0x5d5,'','97=0',1),
    'blood':(0x5d6,'','97=0',1),
    'power':(0x5f4,'','97=8 9d=0 9a=0',1),
    'empty':(0x5f2,'','97=7 9d=5',1),
    'ready':(0x5f2,'','97=8 9d=5',1),
    **{f'bar{i}':(0x5f1,'','97=7 9d=1 b0=2',1) for i in range(5)},
    **{f'item{i}':(0x5f2,'','97=7 9d=5',1) for i in range(8)},
}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,picks,flags,party=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    role=int(key[-1]) if key[-1].isdigit() else 0
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_FLAGS=flags+f' a9={role}',
               RS_TOWN_PARTY=str(party),RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3300')
    if i==0x5f2 and key!='empty':
        extra['RS_TOWN_ITEM']='D7'
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x5d5:'76544s',
    0x5d6:'76582s 76584s 76587s 76597s',
    0x5f1:'77457s 77473w 77489w:2 77521w',
    0x5f2:'77618s:3',
    0x5f4:'77726s 77735s',
    0x5ff:'78087s 78094s 78103s',
}
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split()) for i,specs in INDEX.items()}
# Remaster changed the wife's exclamation but retained both beats in English.
DIFFERENCES={76584:('ん、何、これ、','ねえ、ちょっと？'),76587:('血！！','！！')}


def script_rows(i,cart,db,glyphs):
    rows=[]
    for n,mode,pre,ops in captain.passages(i,cart,INDEX):
        if n is None:
            return rows,pre
        label,ja,en=db.execute('select label,ja,en from messages where line=?',(n,)).fetchone()
        if '[*' in ja:
            versions=voices.variants(cart,dict(line=n,ja=ja,en=en),ops,glyphs,{})
        else:
            check(all(x.glyph or x.code in (36,44) for x in ops),'Unexpected control')
            if n in DIFFERENCES:
                native=''.join(glyphs[x.code] for x in ops if x.glyph)
                check((native,ja.strip())==DIFFERENCES[n],'Wife reaction')
            else:
                town.source_row(db,glyphs,n,ops)
            versions=[(None,ja,en)]
        block=[]
        width,height=(14,4) if mode=='w' else (9,3)
        for roles,jp,english in versions:
            pages=residents.pages(english,width,height)
            if n in (76597,77726,78087,78094,78103):
                page,=pages
                # The scream has six cells. Launch readouts have nine.
                pixels=96 if n==76597 else 144
                pages=(tuple(' '*round((pixels-batch.width(s))/8)+s for s in page),)
                if len(page)==1 and n!=76597:
                    pre+=b'\x24'
            if n in (76584,76587):
                pre+=b'\x24'
            block.append(dict(line=(n,roles[0]) if roles else n,number=n,mode=mode,roles=roles,
                label=label,ja=jp,en=english,pages=pages,pre=b'',post=b'',width=width,height=height))
        if len(block)>1:
            voices.dispatch(block)
        block[0]['pre']=pre+block[0]['pre']
        if ops[-1].code==44:
            block[-1]['post']=b'\x2c'
        rows.extend(block)


def groups(cart):
    import sqlite3
    from contextlib import closing
    check(r.sha(cart)==base.SHA,'Vanguard parent')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):v for k,v in db.execute('select code,glyph from glyphs')}
        glyphs.update(residents.GLYPHS)
        glyphs.update(fairies.GLYPHS)
        return {i:script_rows(i,cart,db,glyphs) for i in INDEX}


def storage(cart):
    # Keep the animation and its item gates together. The final four voices
    # use a subroutine to fit the existing bank's non-contiguous space.
    data=groups(cart)
    entries,_=town.archive()
    check(entries[0xbf5].get('empty') and not any(
        0xbf5 in args for entry in entries for op,args,_ in entry.get('ops',[])
        if op in (-1,-2,0x30,0x32)),'Occupied BF5')
    rows,tail=data[0x5f2]
    check([x['line'] for x in rows]==[(77618,k) for k in range(8)] and not tail,'Figurine gate')
    data[0x5f2]=(rows[:4],h('0bf5'))
    data[0xbf5]=(rows[4:],tail)
    return data


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g) for i,g in storage(cart).items()},
                              bank='4F',replaces={0x5f4:h('2c89ef9e89')})


def trial():
    before=base.read()
    return checkpoint.compose(before,base.SHA,changes(before))
