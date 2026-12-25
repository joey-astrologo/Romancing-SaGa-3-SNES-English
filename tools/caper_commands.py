"""Extend Caraway to the other bow and sword orders captured in the forest."""
from contextlib import closing
import sqlite3
import struct
from . import caraway_replay as parent
from .remaster import check

q=parent.q
r=q.r
SHA='8fb3abf3354fb7fd71ab8ccebb16f229233ed0a57e8881bde2ab05151c803e5d'
h=bytes.fromhex
ROOT=r.WORK/'caper'
# The underlay skips a two-byte glyph for records above $9870 and
# one byte below it. The Caraway copy loop reads its table in bank $6A.
LABELS={
    0x2874:(18,'失礼剣','Brusque Slice',0x9c00,176),
    0x286a:(17,'かすみ二段','Artful Slash',0x9d60,176),
    0x28ec:(30,'デミルーン','Demilune',0x9ec0,160),
    0x2cde:(131,'でたらめ矢','Rapid Volley',0xa000,176),
    0x2cd4:(130,'影ぬい','Shadow Weave',0x94c0,176),
    0x2ce8:(132,'イド・ブレイク','Id Break',0x9300,224),
}
ROWS={
    'smallslice':(0x98c0,0x2874,2,5,1350),
    'smallweave':(0x98d0,0x2cd4,1,5,1797),
    'slice':(0x9890,0x2874,2,5,1560),
    'art':(0x97a0,0x286a,3,5,1565),
    'moon':(0x97b0,0x28ec,4,5,1610),
    'weave':(0x98a0,0x2cd4,1,5,1557),
    'lower':(0x98b0,0x2cd4,2,5,1560),
    'volley':(0x97d0,0x2cde,2,5,1550),
    'uppervolley':(0x97c0,0x2cde,1,5,1544),
    'widevolley':(0x97e0,0x2cde,2,7,1565),
    'lastid':(0x97f0,0x2ce8,3,7,1425),
}


def image():
    cart=(parent.ROOT/'test.sfc').read_bytes()
    check(r.sha(cart)==q.SHA,'Wrong Caraway parent')
    return cart


def edits(base):
    check(r.sha(base)==q.SHA,'Unexpected command base')
    code=q.name_entry.assemble('caper_commands')
    check(0x780<len(code)<0x880,'Command overflow')
    parts=[(0x6a9a00,code[:0x200]),(0x6aa180,code[0x780:])]
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for ptr,(slot,ja,en,dest,n)in LABELS.items():
            p=0x3d0000+ptr
            result=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category='skills' AND slot=?",(slot,)).fetchone()
            check(result==(p,ja,ja,en,base[p:p+10]),'Wrong Steam match '+en)
            data=q.strips(en,n)
            if ptr in q.LABELS:
                check(base[0x6a0000+dest:0x6a0000+dest+2*n]==data,'Changed inherited tiles')
            else:
                parts.append((0x6a0000+dest,data))
    for address,ptr,row,cells,delay in ROWS.values():
        _,_,title,dest,n=LABELS[ptr]
        check(n<=16+32*cells and row<=4 and
              (base[0x3d0000+ptr]<0x50)==(address>=0x9870),'Invalid command '+title)
        parts.append((0x6a0000+address,struct.pack('<8H',10,cells,0x404+row*512,row,n-1,
                                                 0x8a30+row*1024,dest,delay)))
    for pc,data in parts:
        ref=pc-0x400000
        check(base[pc:pc+len(data)]==base[ref:ref+len(data)] and pc.to_bytes(3,'little')not in base,
              f'Occupied mirror {pc:06x}')
    for pc,old,new in (
        # The fifth command occupies $9A30 and $9C30 in the same panel.
        (0x5e69a6,'c90400b00c','c90500b00c'),
        (0x5d4000,'2200085d','5c009a6a'),
        # Keep the seven-cell branch to 5B:DE00 separate at EA:0F7B.
        # Lower pointers, Knee Split and Tomahawk each have their own
        # timed exit in D9. The final JML there enters More at 6A:9A65.
        (0x2a0f60,'d011','d019'),
        (0x2a0f6e,'c9b82fd0045c00de5bc9402ff0f75c03e5d9',
         'c96028b0045c30e5d95c03e5d95c00de5bea'),
        (0x19e503,'c96028d0045c3b906a5c46e1ff'+'00'*48,
         'f00d c9f029 d010 eaea 5c46e1ff eaea 8000 eaea 5c3b906a '
         'c9b82f f005 c9402f d004 5c00de5b 5c659a6a '+'00'*4+'8000800080008000 5c46e1ff'+'00'*4),
        # Preserve the wide Hunting Bow path. Shadow Weave reaches the
        # same table through a taken branch and NOP costing one loop.
        (0x6a900f,'f012','b012'),
        (0x6a9023,'daa27098801b000000000000000000',
         'f0034c009bea daa270988015 4ce09a'),
        (0x6a987e,'2106','2006'),
        (0x6a988e,'0806','0706'),
        (0x6a9094,'d0e0','d099'),
        (0x6a9150,'c9d42c','4c209b'),
    ):
        check(base[pc:pc+len(h(old))]==h(old),'Changed dispatch')
        check(len(h(old))==len(h(new)),'Dispatch size')
        parts.append((pc,h(new)))
    ordered=sorted(parts)
    check(all(a+len(raw)<=b for (a,raw),(b,_) in zip(ordered,ordered[1:])),
          'Overlapping command edits')
    return parts


def build(base):
    return q.walk.travel.t.s.t.q.c.yew.join(base,base,edits(base))
