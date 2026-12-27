"""The Arctic Lake job, Vanguard controls, treasure hints and mountain encounters."""
from . import catmint as base, town_choices as town, field_blocks, checkpoint, residents, batch
from .remaster import check

r=base.r
ROOT=r.WORK/'voyages'
INDEX="""
58D s80581 s80595 m80605 m80607 w80616 m80632 m80634 m80636 w80648 m80657 m80659
58E s80671 s80674
58F s80688
592 s80803
593 s80809 s80822
596 s80862 m80869 m80871
597 s80906
5A5 s81124
5D8 s76633
5DF s76934
5E3 w77162 s77173 w77177
5E4 s77206
5E5 s77224
5E7 w77245
5E8 w77256
5EA w77284 w77302 w77311
5F3 s77704
5F5 s77746 m77754 m77758
5F6 s77770 m77778 m77782
5F7 s77793 m77801 m77803 m77805
5F8 m77815 m77817
5FA m77847 m77849
5FC s77882
600 s78116 s78136 m78142 m78144 s78154 m78160 m78162 s78174 m78180 m78182 s78193 s78197
612 s78410 m78415 m78419
678 w38269 m38281 m38283
67A s38497
67B w38506 s38515
67C m38522
67E m38545 m38549 m38551
67F w38578 m38589 m38591
680 w38608 m38619 m38621
681 w38638 m38649 m38651
682 w38668 m38679 m38681
687 w38921 s38929
688 s38959
689 s38989
68A s39015 s39020
68B s39045
68D s39086
68F w39125
692 s39178
6E3 s39306 m39316 m39318 m39320
6E4 s39334 m39346 m39348 m39350
6E5 s39372
6E8 s39527
6EB s39652
6EC s39739
6EF s39787 s39792 s39797
6F0 s39804
762 m14758 m14762 m14764
763 m14778
765 w14806 s14812
766 w14817
"""
SPECS={int(key,16):tuple((v[0],int(v[1:])) for v in parts)
       for key,*parts in map(str.split,INDEX.strip().splitlines())}
LINES={i:tuple(n for _,n in specs) for i,specs in SPECS.items()}
GLYPHS={**town.GLYPHS,0x22e8:'古',0x2224:'調',0x232b:'浮',0x23b2:'幅',0x21fe:'信',
        0x2379:'右',0x23ad:'左',0x2351:'忘'}


LINES[0x767]=(14833,)


def question(cart):
    # The SFC calls BB6 for a gender-dependent particle. Reuse its branch
    # condition for the two English openings and share the rest of the question.
    import sqlite3
    from contextlib import closing
    entries,forms=town.archive()
    raw=bytes.fromhex
    for i,expected in [(0x767,'2c2a4d2822ba6a20d556780bb6eb29'),(0xbb6,'33a9472e2e562e')]:
        start=entries[i]['start']
        data=town.event_rebuild.encode(entries[i],forms)
        check(cart[start:start+len(data)]==data==raw(expected),'Recognition question')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        label,ja,en=db.execute('select label,ja,en from messages where line=14833').fetchone()
    check(ja=='[*male]顔は分かるか？[*endmale][*female]顔は分かる？[*endfemale]' and
          en=='[*male]Would you ⏸recognize him?⏸[*endmale][*female]Think you could⏸ recognize him?⏸[*endfemale]',
          'Changed Steam question')
    variants=('Would you','Think you could')
    rows=[]
    for line in variants:
        b=field_blocks.Script()
        b.row(line,9)
        rows.append(bytes(b.data))
    male,female=rows
    prefix=raw('2c2a4d2833a9474e')+bytes([len(male)+2])
    joins=(bytes([0x4e,len(female)]),b'\x24')
    return [dict(line=14833,mode='variant',label=label,ja=ja,en=en,
                 pages=tuple((line,) for line in (*variants,'recognize him?')),
                 pre=prefix,joins=joins,post=b'',width=9,height=3)],b'\x29'


def layout(row,mode,ops):
    n=row['line']
    if n==80822:
        check(row['en'].count('room?Too')==1,'Pelt message')
        row['en']=row['en'].replace('room?Too','room? Too')
    pre,pages,post=town.format_row(row,mode,ops[:-1] if n in (39015,14817) else ops)
    if n in (77746,77770,77793):
        pages=(tuple(row['en'].strip('⏸').splitlines()),)
    if n==80595:
        pre=b'\x24'
    if n in (77284,38506,14806,80674):
        pre=b'\x4f\x40'
    if n in (39792,39804):
        pre=residents.NEXT
    if n in (39015,14817):
        check([o.code for o in ops[-2:]]==[44,36],'Trailing break')
        post=residents.NEXT
    return pre,pages,post


def groups(cart):
    result=town.read_groups(cart,base.SHA,SPECS,GLYPHS,layout)
    result[0x767]=question(cart)
    return result


def changes(cart):
    return field_blocks.edits(cart,{i:town.compile_group(g) for i,g in groups(cart).items()})


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


# Script, choices in order, initial flags, initial party size if relevant.
CASES={
    'job':(0x58d,'0 1 1','b8=0 d3=0',1),
    'payment':(0x58d,'','b8=f d3=0',1),
    'ship':(0x596,'1','d9=0 fd=0',None),
    'busy':(0x596,'','d9=0 fd=1',None),
    'genbu':(0x5e3,'','44=0',None),
    'theft':(0x5e7,'','9d=0',None),
    'evacuated':(0x5e5,'','97=7 9d=f',None),
    'island':(0x5f5,'1','89=0',None),
    'mainland':(0x5f6,'1','89=0',None),
    'palace':(0x5f5,'2','89=3',None),
    'return':(0x5f6,'2','89=3',None),
    'surfaced':(0x5fc,'','9a=8',None),
    'port':(0x612,'1','',None),
    'herman':(0x678,'1','89=0 9d=0',None),
    'first':(0x67f,'1','9d=0',None),
    'second':(0x680,'1','9d=0',None),
    'third':(0x681,'1','9d=0',None),
    'fourth':(0x682,'1','9d=3',None),
    'recruit':(0x67e,'0','b5=0',1),
    'jackal':(0x67e,'1','b5=2 a9=6',1),
    'short':(0x762,'1','b5=0',1),
    'depths':(0x5f7,'2 0 0 1','9a=5',None),
    'lake':(0x58d,'0 0','b8=0 d3=0',1),
    'coral':(0x762,'1','b5=2',1),
    'crew':(0x67e,'0','b5=0',6),
    'gwain':(0x6e3,'2','96=0',None),
    'bune':(0x6e3,'2','96=d',None),
    'gift':(0x6ef,'','96=a',None),
    'guest':(0x6e3,'','96=b',None),
    'gold':(0x6e3,'','96=a',None),
    'warning':(0x6e8,'','',None),
    'passage':(0x68b,'','46=a',None),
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
    extra=dict(RS_EVENT=f'{i:X}',RS_NATIVE=f'{lo+0xc00000:X}',RS_END=f'{hi:X}',
               RS_TOWN_PICK='0',RS_TOWN_PATH=picks,RS_TOWN_FLAGS=flags,RS_TOWN_LIMIT='5300')
    if party:
        extra['RS_TOWN_PARTY']=str(party)
    teak_trade.capture(path,cart,script='residents.lua',extra=extra)
