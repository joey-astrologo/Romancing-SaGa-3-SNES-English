"""Review the active battle readers without counting aliases as new translations."""
import struct
from . import (army_text,battle_targets,battle_moves,battle_lists,battle_calls,battle_loot,
               battle_mastery,battle_lines,battle_growth,commander,combat_art,tactics)
from .remaster import check

GROUPS=(
    ('Flee and Defend',(0,37)),
    ('Initiative, blocked escape and fusion',(1,28,35,36,39,44,45)),
    ('Punch and Pincer',(2,38)),
    ('Growth labels and suffix',range(3,18)),
    ('Ward and mastery',(18,29)),
    ('Loot and breakage',(19,20)),
    ('Defeat and scripted dialogue',battle_lines.CASES),
    ('Broken formation',(22,)),
    ('Wallet and overflow',(23,24,25)),
    ('Zweig streak and sweep',(26,27)),
    ('Party size in formation name',(30,)),
    ('Commander Mode headings',range(31,35)),
    ('Punctuation and particles folded into English lines',range(40,44)),
    ('Empty',range(46,50)),
    ('Evil Ogre',(50,)),
)


def directory(cart):
    ptr=struct.unpack_from('<71H',cart,0x3d9800)
    labels={i:title for title,slots in GROUPS for i in slots}
    check(sum(len(slots)for _,slots in GROUPS)==len(labels)==70 and set(labels)==set(range(70)),
          'Battle coverage gap or duplicate')
    check(ptr[0]==0 and ptr[-1]==0x2ad and sorted(ptr)==list(ptr),'Battle directory bounds')
    rows=[]
    for i,(a,b) in enumerate(zip(ptr,ptr[1:])):
        check((a==b)==(labels[i]=='Empty'),'Empty message')
        rows.append((i,f'FD:{0x9a00+a:04X}',b-a,labels[i]))
    return rows


def readers(cart):
    # These hooks have callers outside the main combat catalogues.
    for pc,code in ((0x23c79,'22008370'),(0x23c48,'2200685e'),(0x20c23,'5c80d661'),
                    (0x2cf4b,'2220deef'),(0x2cfaa,'22667fe1'),(0x2cfbd,'22caafe6'),
                    (0x2d074,'2220a860'),(0x2d0af,'2229a860'),(0x2e71b,'2200705a'),
                    (0x2ca85,'2200bc60'),(0x2d1dc,'2260b960')):
        check(cart[pc:pc+4]==bytes.fromhex(code),f'Battle hook {pc:06x}')
    for ptr,label,addr,data,*_ in battle_lines.opening.entries(cart).values():
        check(cart[0x600000+addr:0x600000+addr+len(data)]==data,'Battle notice '+label)
    for addr,data in battle_growth.layout(battle_growth.base.read()).items():
        check(cart[addr:addr+len(data)]==data,'Growth masks and timing')
    combat_art.source(cart)


def audit(cart):
    slots=directory(cart)
    readers(cart)
    catalogs={m.__name__.split('.')[-1]:m.audit(cart)for m in
              (battle_targets,battle_moves,battle_lists,battle_calls,battle_loot,
               battle_mastery,battle_lines,commander)}
    army=army_text.roster(cart)
    active=[i for i,row in army.items()if row['group'] not in ('Control only','Numbered placeholder')]
    check(len(army)==255 and len(active)==153 and army[36]['group']=='Control only','Army directory')
    names=tactics.calls.names(cart)
    check(len(names[6])==27 and len(names[67])==49 and len(tactics.source(cart)[0])==64,'Battle Prep')
    return dict(directory=slots,catalogs=catalogs,army_messages=active)
