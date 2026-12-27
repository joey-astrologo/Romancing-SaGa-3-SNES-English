"""The cave at Kyrdlund, the mayor's betrayal and Nina's rescue."""
from contextlib import closing
import sqlite3
from .story_images import LOCUST as base
from . import checkpoint, field_blocks, town_choices as town, batch, residents, captain, field_voices as voices, fairies
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'kyrdlund'
h=bytes.fromhex
# Event, protagonist voice, initial rat flag, knowledge of Nina and Paul, party size.
ROUTES={
    'mayor':(0x1e,0,2,0,1),'group':(0x1e,7,2,0,5),'lord':(0x1e,2,2,0,3),
    'sarah':(0x1e,4,2,0,1),'ellen':(0x1e,5,2,0,4),'lady':(0x1e,6,2,0,2),
    'door':(0x1f,1,3,0,2),'rescue':(0x1f,0,4,0,2),'paul':(0x1f,7,4,2,4),
    'friends':(0x1f,2,4,3,6),'known':(0x1f,5,4,1,1),'khalid':(0x1f,3,4,0,3),
    'quiet':(0x1b,0,3,0,2),'rats':(0x1b,7,6,0,1),'chewing':(0x1b,1,6,0,4),
    'again':(0x1c,2,4,0,1),'escape':(0x1c,0,3,0,1),'danger':(0x1c,7,3,0,2),
}
CASES={k:(i,'',f'86={rat} ae={met} a9={role}',count)for k,(i,role,rat,met,count)in ROUTES.items()}


def folder(cart,key):
    return ROOT/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    from .chicory_assist import encoded
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,_,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    actor=voices.ACTORS[ROUTES[key][1]]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',RS_TOWN_PICK='0',
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_KYRDLUND='1',
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3800',RS_TOWN_LEADER=str(actor),
               RS_TOWN_NAME=encoded(actor,'stock').hex())
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x01b:'43173w:3 43194w 43196w:2 43247w',
    0x01c:'43263w:3',0x01d:'43305w:3',
    0x01e:'43439w:1:0b91 43458w 43467w:3 43540w 43556w:1:0b95',
    0x01f:'43570s:1:0b9b',
    0x020:('43412s 43598s 43606s:2:0b77 43639s 43664s:1:0b9f0ba1 44002s '
           '43710s:2 43758w 36910w:1:0ba5 43782w 43791w:2 43859s'),
    0x021:'43864w 43870w 43883w:4:0b77 43958w',
    0x022:'43976s:2 44002s',
}
CALLS=(36754,36754,36760,36754,36765,36769,36772,36775)
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split()
               if not x.startswith(('43412','43556')))for i,specs in INDEX.items()}
LINES[0x1e]+=tuple(dict.fromkeys(CALLS))
LINES[0x20]+=(36947,)
SHARED=(43173,43439,43976)
VOICED=(*SHARED,43196,43263,43305,43467,43556,43570,43606,43664,43710,36910,43791,43883)


def raw(ops):
    return b''.join(op.encode()for op in ops)


def retreat(parts):
    # 01C shares the first clause with 01D. The port gives each
    # outcome its own English sentence. Move just the flag test.
    n,mode,pre,ops=parts[0x1c][0]
    j=next(i for i,x in enumerate(ops)if x.code==0x33)
    check(raw(ops[j:j+2])==h('338633001d') and pre.endswith(h('4d28')),'Retreat condition')
    a,b=ops[:j],ops[j+2:]
    def joined(tail):
        return voices.decode([(x.code,x.args,x.options) for x in a+tail],town.archive()[1])
    parts[0x1c][0]=(n,mode,pre[:-2]+h('4f1d28338633001d'),joined(b))
    n,mode,pre,ops=parts[0x1d][0]
    check(not pre,'Escape prefix')
    parts[0x1d][0]=(n,mode,pre,joined(ops))


def versions(db,cart,glyphs,i,n,ops):
    def fetch(number):
        return db.execute('select ja,en from messages where line=?',(number,)).fetchone()
    if n==43556:
        check(raw(ops)==h('0b95ea') and fetch(n)==('！⏸','⏸'),'Mayor closing')
        result=[]
        for role,number in enumerate(CALLS):
            ja,en=fetch(number)
            native=voices.spoken(ops,role,cart)
            text=''.join(glyphs[x.code]for x in native if x.glyph)
            check(residents.japanese(text)==residents.japanese(ja)+'！','Call after mayor')
            result.append((range(role,role+1),ja+'！',en,number))
        return result
    if n==44002:
        # 022 introduces Nina only on first meeting. She finishes
        # speaking in 020 regardless of whether they know her.
        j=0 if i==0x22 else 1
        ja,en=(s.split('⏸\n')[j].rstrip('⏸')for s in fetch(n))
        check(''.join(glyphs[x.code]for x in ops if x.glyph)==ja,'Nina greeting')
        return [(None,ja,en,n)]
    if n not in VOICED:
        row=town.source_row(db,glyphs,n,ops)
        return [(None,row['ja'],row['en'],n)]
    ja,en=fetch(n)
    if n==36910:
        male,answer=fetch(36947)
        ja=male.strip().removesuffix('⏸')+ja.strip()
        en=answer.strip().removesuffix('⏸')+en.strip()
    bindings={}
    if n==43467:
        # Steam comments out the optional plural 達 in the accusation.
        check(raw(ops).count(h('0b74'))==1 and
              db.execute('select raw from events where line=43527').fetchone()==('|;<pctatic>;達||',),'Party suffix')
        bindings[h('0b74')]=''
    changes={(36910,1):('その人の','その男の')}
    variants=voices.variants(cart,dict(line=n,ja=ja.strip(),en=en.strip()),ops,glyphs,changes,bindings=bindings)
    if n in SHARED:
        check(len(set(v[1:]for v in variants[:4]))==1,'Shared response')
        variants=[(range(4),*variants[0][1:])]+variants[4:]
    return [(roles,jp,text,36947 if n==36910 and roles[0]<4 else n)for roles,jp,text in variants]


def render(i,n,mode,versions):
    width,height=(14,4) if mode=='w' else (9,3)
    block=[]
    for roles,ja,en,source in versions:
        pages=residents.pages(en,width,height)
        if n==43864:
            pages=((' '*round((224-batch.width('Paul!'))/8)+'Paul!',),)
        key=(n,roles[0])if roles else (n,i)if n==44002 else n
        block.append(dict(line=key,number=n,source=source,roles=roles,ja=ja,en=en,
                          mode=mode,width=width,height=height,pages=pages,pre=b'',post=b''))
    if len(block)>1:
        voices.dispatch(block)
    return block


def content(cart):
    check(r.sha(cart)==base.SHA,'Cave parent')
    parts={i:list(captain.passages(i,cart,INDEX))for i in INDEX}
    retreat(parts)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,**fairies.GLYPHS,0x23a0:'犠',0x23a1:'牲'}.items():
            check(glyphs.setdefault(k,c)==c,'Cave glyph')
        for i,items in parts.items():
            for n,mode,pre,ops in items:
                if n is None:
                    yield i,n,pre,[],b''
                    continue
                if n==43412:
                    check(raw(ops)==h('2c') and not pre,'Door pause')
                    yield i,n,h('2c'),[],b''
                    continue
                block=render(i,n,mode,versions(db,cart,glyphs,i,n,ops))
                post=h('2c') if any(x.code==44 for x in ops[-2:]) else b''
                if n==43439:
                    check(pre.endswith(h('4d28')),'Mayor panel')
                    pre=pre[:-2]+h('4f1d28')
                if n in (43194,43196,43247):
                    pre+=h('24')
                if n in (43976,36910,43782,43864,43870):
                    pre+=h('4f40')
                if n==44002 and i==0x20:
                    pre+=h('4f40')
                yield i,n,pre,block,post


HELPERS={43664:0xa41,36910:0xa43,43791:0xa45}
BANKS={'67':(0x1e,0x1c,0x1f,0x22),'71':(0x1d,0x1b,0xa41),
       '7D':(0x20,0x21,0xa45,0xa43)}


def groups(cart):
    entries,_=town.archive()
    free=set(HELPERS.values())
    check(all(entries[i].get('empty') for i in free) and not any(
        free.intersection(args) for entry in entries for op,args,_ in entry.get('ops',())
        if op in (-1,-2,0x30,0x32)),'Occupied cave helper')
    result={}
    rows=[]
    pending=b''
    for i,n,pre,block,post in content(cart):
        pending+=pre
        if n is None:
            result[i]=rows,pending
            rows=[]
            pending=b''
        elif n in HELPERS:
            result[HELPERS[n]]=block,b''
            pending+=HELPERS[n].to_bytes(2,'big')+post
        elif block:
            if n==43173:
                check(pending.endswith(h('4b0028')),'Rat panel')
                pending=pending[:-1]+h('4f1d28')
            block[0]['pre']=pending+block[0]['pre']
            block[-1]['post']=post
            rows.extend(block)
            pending=b''
    return result


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i)) for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey))
    check(not remaining,'Missing scripts')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
