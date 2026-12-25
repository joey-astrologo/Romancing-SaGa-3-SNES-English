"""Observed battle commands on Sarah's route through the snowy forest."""
from contextlib import closing
import sqlite3
import struct
from . import cumin_walk as walk, battle_brook as brook, name_entry
from .remaster import check

r=walk.r
ROOT=r.WORK/'caraway-commands'
SHA='a4b37f156a1d34cdead27706d8cbf8e4b4c362dbf093be6f6df4d8571164ca8b'
h=bytes.fromhex
# category, slot, Japanese, Steam, tile source, bytes per half-row
LABELS={
    0x04a0:('items',68,'長弓','Longbow',0x9200,112),
    0x2ce8:('skills',132,'イド・ブレイク','Id Break',0x9300,224),
    0x2cd4:('skills',130,'影ぬい','Shadow Weave',0x94c0,176),
    0x2860:('skills',16,'なぎ払い','Knee Split',0x9620,144),
}


def strips(name,n):
    cells=n//32
    data=brook.tiles(name,cells,False)
    half=len(data)//2
    return data[:n]+data[half:half+n]


# Record offset in the assembly lookup table, FD source, row, panel width,
# delay loop count. The two Shadow Weave slots are both at or above $9870.
ROWS=(
    (0x00,0x04a0,0,7,1759),
    (0x10,0x2ce8,1,7,1426),
    (0x20,0x2ce8,2,7,1428),
    (0x30,0x2860,2,4,1657),
    (0x40,0x2860,4,5,1643),
    (0x80,0x2cd4,1,7,1544),
    (0x60,0x2860,3,5,1632),
    (0x70,0x2cd4,2,7,1569),
)


def lookup():
    table=bytearray(144)
    for off,ptr,row,cells,delay in ROWS:
        _,_,_,_,dest,n=LABELS[ptr]
        check(not any(table[off:off+16]) and 0<n<=16+32*cells and delay>0,'Command table collision')
        struct.pack_into('<8H',table,off,8 if row==0 else 10,cells,0x404+row*512,row,n-1,
                         0x8a30+row*1024,dest,delay)
    return bytes(table)


def edits(base):
    check(r.sha(base)==walk.travel.SHA,'Unexpected travel trial')
    check(base[0x5bf4e5:0x5bf4e9]==h('5c550fea') and base[0x2a0f7c:0x2a0f80]==h('5c00f55b')
          and base[0x19e503:0x19e510]==bytes(13)
          and base[0x5e6963:0x5e6967]==h('22daaafe') and base[0x6a9000:0x6a9890]==base[0x2a9000:0x2a9890],'Changed command storage')
    code=name_entry.assemble('caraway_commands')
    check(len(code)==407,'Command code too large')
    # The two D9 branches distinguish Knee Split on the narrow path.
    # A miss uses the same 60 clocks as the two old NOPs and long jump.
    parts=[(0x5bf4e5,h('5c00906a')),(0x2a0f7c,h('5c03e5d9')),
           (0x19e503,h('c96028 d004 5c3b906a 5c46e1ff')),(0x6a9000,code[:0x16c]),
           (0x6a9180,code[0x180:])]

    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for ptr,(category,slot,ja,en,dest,n) in LABELS.items():
            row=db.execute('SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category=? AND slot=?',
                           (category,slot)).fetchone()
            p=0x3d0000+ptr
            check(row==(p,ja,ja,en,base[p:p+(8 if category=='items'else 10)]),'Wrong command '+en)
            parts.append((0x6a0000+dest,strips(en,n)))
    parts.append((0x6a9800,lookup()))
    for pc,data in parts[3:]:
        check(pc.to_bytes(3,'little')not in base and pc+len(data)<=0x6a9890,'Occupied command tiles')
    parts.append((0x5e6963,h('2240916a')))
    return parts


def build(base):
    return walk.travel.t.s.t.q.c.yew.join(base,base,edits(base))
