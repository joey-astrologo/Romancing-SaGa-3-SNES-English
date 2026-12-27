"""The reunion in the Abyss and Sarah's alternative scene."""
from contextlib import closing
import sqlite3
from . import bramble as base,field_blocks,town_choices as town,residents,fairies,batch,checkpoint
from . import captain,field_voices as voices
from .remaster import check

r=base.r
ROOT=r.WORK/'abyss'
h=bytes.fromhex
# A9 is a voice index. Physical party IDs follow a different order.
ACTORS=voices.ACTORS
ROLES={'julian':(0,'stock',6),'solo':(2,'Li',1),'monika':(7,'WWWWWWWW',3),'sarah':(4,'stock',4),'khalid':(3,'stock',5)}
CASES={k:(0xa20,'',f'8c=6 32=0 39={0 if role==4 else 10:x} a9={role}',size)
       for k,(role,_,size) in ROLES.items()}
STOPS={k:('0a26' if k=='sarah' else '2a41')for k in CASES}


def folder(cart,key):
    return ROOT/'pairs'/r.sha(cart)[:8]/key


def capture(cart,key):
    from . import teak_trade
    from .chicory_assist import encoded
    path=folder(cart,key)
    if (path/'sha256.txt').exists():
        return
    i,_,flags,count=CASES[key]
    _,_,lo,hi=list(town.sfc.event_ranges(r.rom_bytes()))[i]
    role,name,_=ROLES[key]
    actor=ACTORS[role]
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_FLAGS=flags,RS_TOWN_PARTY=str(count),RS_TOWN_ABYSS=key,
               RS_TOWN_TIMED='1',RS_TOWN_LIMIT='5400',RS_TOWN_LEADER=str(actor),
               RS_TOWN_NAME=encoded(actor,name).hex(),RS_TOWN_LAST=STOPS[key][:2],RS_TOWN_NEXT=STOPS[key][2:])
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)


INDEX={0xa20:('44134s 44143w:1:3900 44151w 44153w 44156w 44160w 44168w 44186w 44189w '
              '44195w:3 44242w 44244w 44248w 44256w:3 44299w:1:0bd4 44304s:3'),
       0xa22:'44431s 44437w 44444w 44454s 44465s 44479w'}
LINES={i:tuple(int(x.split(':')[0][:-1]) for x in specs.split()if not x.startswith('44299')) for i,specs in INDEX.items()}
LINES[0xa20]+=(37514,37551)
# Five independent localized blocks use unused script slots. B74 supplies
# a plural marker. Keep the exact original equality predicate on EF00.
HELPERS={44195:0xa0d,44256:0xa37,37514:0xa39,37551:0xa3b,44304:0xa3d}
PARTY=h('41f019f34500014e024e040a394e020a3b')
SPEAKERS=(0,1,2,3,5,6,7)


def last_word(db,cart,glyphs,n,ops):
    import re
    check(b''.join(x.encode()for x in ops)==h('0bd42c'),'Closing response')
    check(db.execute('select ja,en from messages where line=44299').fetchone()==('⏸','⏸'),'Closing pause')
    entries,forms=town.archive()
    a=entries[0xb74]['start']
    native=town.event_rebuild.encode(entries[0xb74],forms)
    check(native==cart[a:a+len(native)]==PARTY[:7]+h('2e2e20b7') and glyphs[0x20b7]=='達'
          and not any(cart[0x410000+5*0xb74:0x410005+5*0xb74]),'Party predicate')
    ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
    def tagged(text):
        pairs=re.findall(r'\[\*(\w+)\](.*?)\[\*end\1\]',text,re.S)
        check(''.join(f'[*{k}]{v}[*end{k}]' for k,v in pairs)==text and
              len(pairs)==7 and set(dict(pairs))=={voices.TAGS[r]for r in SPEAKERS},'Last battle voices')
        return dict(pairs)
    jp,english=map(tagged,(ja,en))
    for role in SPEAKERS:
        key=voices.TAGS[role]
        # B74 is the only non-speech operation nested inside BD4.
        native=voices.spoken(ops,role,cart,bindings={h('0b74'):'達'})
        text=''.join(glyphs[x.code] if x.glyph else ('達' if n==37551 else '') for x in native if x.code not in (36,44))
        expected=jp[key]
        if role==7:
            check(expected.endswith('倒します！！'),'Monika punctuation')
            expected=expected[:-1]
        check(residents.japanese(text)==residents.japanese(expected),f'Final response {role} {text} / {expected}')
        yield range(role,role+1),jp[key],english[key]


def source(db,cart,glyphs,n,ops):
    if n in (37514,37551):
        return list(last_word(db,cart,glyphs,n,ops))
    if n in HELPERS:
        ja,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
        changes={(44304,i):('ましょう','ましょう。')for i in range(4,8)}
        return voices.variants(cart,dict(line=n,ja=ja.strip(),en=en.strip()),ops,glyphs,changes)
    bindings={44134:{'*NPCname $02':(h('4a02'),'Sarah')},44143:{'*member $00':(h('3900'),'@')}}
    row=town.source_row(db,glyphs,n,ops,bindings=bindings.get(n))
    return [(None,row['ja'],row['en'])]


def text_rows(n,mode,versions):
    rows=[]
    width,height=(14,4) if mode=='w' else (9,3)
    for roles,jp,en in versions:
        if n==44134:
            pages=((' '*round((144-batch.width('Sarah!'))/8)+'Sarah!',),)
        elif n==44143:
            pages=(('@!',),("...You're here to save me?",))
        else:
            pages=residents.pages(en,width,height)
        rows.append(dict(line=(n,roles[0]) if roles else n,number=n,roles=roles,ja=jp,en=en,
                         mode=mode,pages=pages,pre=b'',post=b'',width=width,height=height))
    if len(rows)>1:
        voices.dispatch(rows)
    return rows


def groups(cart):
    check(r.sha(cart)==base.SHA,'Abyss parent')
    entries,_=town.archive()
    free=set(HELPERS.values())
    check(all(entries[i].get('empty') for i in free) and not any(
        free.intersection(args) for entry in entries for op,args,_ in entry.get('ops',[])
        if op in (-1,-2,0x30,0x32)),'Occupied speech helper')
    groups={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs={int(k,16):s for k,s in db.execute('select code,glyph from glyphs')}
        for k,c in {**residents.GLYPHS,**fairies.GLYPHS,0x22f1:'静'}.items():
            check(glyphs.setdefault(k,c)==c,'Abyss glyph')
        check(db.execute("select unity_en from slots where category='characters' and slot=2").fetchone()==('Sarah',),'NPC 02')
        for i in INDEX:
            rows=[]
            pending=b''
            for n,mode,pre,ops in captain.passages(i,cart,INDEX):
                if n is None:
                    groups[i]=rows,pending+pre
                    break
                if n==44299:
                    for number in (37514,37551):
                        groups[HELPERS[number]]=text_rows(number,mode,source(db,cart,glyphs,number,ops)),b''
                    pending+=pre+PARTY+h('2c')
                    continue
                group=text_rows(n,mode,source(db,cart,glyphs,n,ops))
                post=h('2c') if any(x.code==44 for x in ops[-2:]) else b''
                if n in HELPERS:
                    groups[HELPERS[n]]=group,b''
                    pending+=pre+HELPERS[n].to_bytes(2,'big')+post
                    if n==44256:
                        pending+=h('4f40')
                    continue
                if n in (44151,44153,44156,44189,44244,44248):
                    pre+=h('24')
                if n==44134:
                    pre+=h('24')
                if n==44244:
                    pre+=h('2c')
                group[0].update(pre=pending+pre,post=post)
                rows.extend(group)
                pending=b''
    return groups


BANKS={'7D':(0xa20,0xa0d,0xa37,0xa22,0xa3d),'4D':(0xa39,0xa3b)}


def changes(cart):
    survey=field_blocks.cartridge_audit.survey(cart)
    groups_by_id=groups(cart)
    edits=[]
    for bank,ids in BANKS.items():
        scripts={i:town.compile_group(groups_by_id.pop(i)) for i in ids}
        edits.extend(field_blocks.edits(cart,scripts,bank=bank,survey=survey,
                    replaces={0xa22:h('1772431474')} if 0xa22 in ids else {}))
    check(not groups_by_id,'Missing Abyss selector')
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
