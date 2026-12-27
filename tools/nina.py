"""Nina in Kyrdlund and the rat battle's two victory continuations."""
from contextlib import closing
import sqlite3
from .story_images import HICKORY as base
from . import checkpoint, field_blocks, town_choices as town, batch, residents, captain, field_voices as voices, fairies
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'nina'
h=bytes.fromhex
ROUTES={name.lower():(0x19,i,1+i%6,'86=6 87=3 72=0')for i,name in enumerate(voices.NAMES)}
ROUTES.update(hold=ROUTES['katarina'],edited=ROUTES['julian'],wide=ROUTES['monika'],saved=(0x19,0,2,'86=5 72=0'),
              flee=(0x19,0,3,'86=3 72=3'),mayor=(0x0e,0,1,'86=1'))
for i in (0,1,2,3,7):
    ROUTES['paul'+str(i)]=(0x0f,i,2,'ae=2 3c=1')
for i in (0,4,5,6,7):
    ROUTES['bye'+str(i)]=(0x12,i,2,'')
CASES={k:(i,'',f'{flags} a9={role}',count)for k,(i,role,count,flags)in ROUTES.items()}
CUSTOM={'wide':'WWWWWWWW','edited':'Luna'}
NAMES={k:CUSTOM.get(k,voices.NAMES[v[1]]) for k,v in ROUTES.items()}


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
               RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_KYRDLUND='nina',
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='3800',RS_TOWN_LEADER=str(actor),
               RS_TOWN_NAME=encoded(actor,CUSTOM.get(key,'stock')).hex())
    if i==0x19 and key not in ('saved','flee'):
        extra.update(RS_TOWN_LAST='11',RS_TOWN_NEXT='aa')
    if key=='hold':
        extra.update(RS_NINA_HOLD='1')
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={
    0x0e:'42461s 42471s',
    0x11:'42521w 37897w:2:0b77 42533w',
    0x12:'42547s 42552s:4',
    0x19:('42765w:3 42800w:3:33a9774e01 42946s 42953s:3 42992s 43001w:2 '
        '43047w 43059w:3 43081w 43087w:1:3900 43110w:4'),
}
LINES={i:tuple(int(x.split(':')[0][:-1])for x in s.split())for i,s in INDEX.items()}
LINES[0x19]+=(42875,)
VOICED=(37897,42552,42765,42800,42953,43001,43059,43110)
SHARED=(42552,43001,43059)
ACTION=h('48000381c6011720')
OLD=h('ac7f44f37f')


def versions(db,cart,glyphs,n,ops):
    def fetch(line):
        return db.execute('select ja,en from messages where line=?',(line,)).fetchone()
    if n==43087:
        ja,en=fetch(n)
        def common(s):
            part,tail=s.split('[*endfemale]')
            m,f=part.removeprefix('[*male]').split('[*endmale][*female]')
            check(m==f and m.startswith('[*member $00]'),'Nina name')
            return m.replace('[*member $00]','@')+tail
        jp,text=map(common,(ja,en))
        check(ops[0].encode()==h('3900') and residents.japanese(jp)=='@'+
              residents.japanese(''.join(glyphs[x.code]for x in ops[1:] if x.glyph)),'Thanks')
        return [(None,jp,text)]
    if n not in VOICED:
        row=town.source_row(db,glyphs,n,ops)
        return [(None,row['ja'],row['en'])]
    def match(line,plural=''):
        ja,en=fetch(line)
        return voices.variants(cart,dict(line=line,ja=ja,en=en),ops,glyphs,{},
                               bindings={h('0b74'):plural})
    if n==42800:
        raw=b''.join(op.encode()for op in ops)
        motion=[x for x in ops if x.code in (0x48,0x17)]
        check(b''.join(x.encode()for x in motion)==ACTION and raw.count(ACTION)==1
              and raw.count(h('0b74'))==1,'Nina movement and party')
        # Keep the object command between the two clauses. Both forms
        # use identical English in Steam, including the first person.
        ops=voices.decode([(x.code,x.args,x.options)for x in ops if x.code not in (0x48,0x17)],town.archive()[1])
        solo=match(n)
        party=match(42875,'達')
        check(all(a[2].strip('⏸')==b[2].strip('⏸')for a,b in zip(solo,party)),'Party wording')
        return solo
    answers=match(n)
    if n in SHARED:
        check(len(set((residents.japanese(jp),en)for _,jp,en in answers[:4]))==1,'Shared voice')
        answers=[(range(4),*answers[0][1:])]+answers[4:]
    return answers


def render(n,mode,answers):
    width,height=(14,4)if mode=='w'else(9,3)
    block=[]
    for roles,ja,en in answers:
        pages=residents.pages(en.replace('@','WWWWWWWW'),width,height)
        if n==43087:
            pages=tuple(tuple(s.replace('WWWWWWWW','@')for s in page)for page in pages)
        key=(n,roles[0])if roles else n
        block.append(dict(line=key,number=n,roles=roles,ja=ja,en=en,mode=mode,width=width,
                          height=height,pages=pages,pre=b'',post=b''))
    if len(block)>1:
        voices.dispatch(block)
    return block


def content(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,**fairies.GLYPHS,0x23a0:'犠',0x23a1:'牲'}.items():
            check(glyphs.setdefault(k,c)==c,'Nina glyph')
        for i in INDEX:
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    yield i,n,pre,[],b''
                    continue
                block=render(n,mode,versions(db,cart,glyphs,n,ops))
                post=h('2c')if ops[-1].code==44 else b''
                if n==42521:
                    check(pre==h('28'),'Paul panel')
                    pre=h('4f1d28')
                if n==37897:
                    pre+=h('24')
                if n==42765:
                    pre+=h('4f40')
                if n==42800:
                    pre+=ACTION+h('24')
                if n==43001:
                    check(pre.endswith(h('4f1d4d28')),'Nina panel')
                    pre=pre[:-2]+h('28')
                if n in (43059,43087,43110):
                    pre+=h('4f40')
                if n==43081:
                    pre+=h('24')
                yield i,n,pre,block,post


HELPERS={42765:0xa47,43059:0xa49}
BANKS={'4D':(0x11,),'75':(0x12,),'67':(0x0e,),'6D':(0x19,*HELPERS.values())}


def groups(cart):
    check(r.sha(cart)==base.SHA,'Nina parent')
    entries,_=town.archive()
    free=set(HELPERS.values())
    check(all(entries[i].get('empty')for i in free)and not any(
        free.intersection(args)for entry in entries for op,args,_ in entry.get('ops',())
        if op in (-1,-2,0x30,0x32)),'Occupied Nina helper')
    result={}
    pending=b''
    # Split 019 at two dialogue boundaries. Keep the original movement
    # commands and the return to the map in the caller.
    for i,n,pre,block,post in content(cart):
        if n is None:
            result[i]=(result[i][0],pending+pre)
            pending=b''
            continue
        if n==LINES[i][0] or n==42946:
            target=i
        if n in HELPERS:
            target=HELPERS[n]
            pending=pre+target.to_bytes(2,'big')
            pre=b''
        if target==i:
            pre=pending+pre
            pending=b''
        block[0]['pre']=pre+block[0]['pre']
        block[-1]['post']=post
        result.setdefault(target,([],b''))[0].extend(block)
    return result


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    remaining=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(remaining.pop(i))for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey,replaces={0x0e:OLD}if 0x0e in ids else {}))
    check(not remaining,'Unplaced Nina event')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
