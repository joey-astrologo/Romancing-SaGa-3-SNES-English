"""Five extended action panels using the stock alignment and native border tiles."""
from contextlib import closing
import sqlite3

from . import action_willow as old, battle_brook, batch, latin, name_entry, regression as r
from .remaster import check

# Original cells, aligned interior in pixels, actor pointer, tile strip locations.
ACTIONS={
    0x3846:("Lightning Pierce","電撃",167,2,88,0x1597,(0x1affa0,0x1fffa0,0x21ffa0,0x236727)),
    0x3828:("Deadly Fumes","猛毒ガス",164,4,80,0x15a6,(0x23ce96,0x23fc90,0x16bf82,0x17f58a)),
    0x3616:("Tail Swipe","尾撃",111,2,64,0x1597,(0x16a362,0x23fb65)),
    0x37a6:("Ultrasonic Wave","超音波",151,3,88,0x15a6,(0x19e689,0x22607a,0x22716c,0x2f528b)),
    0x28b0:("Mirage Blade","残像剣",24,3,80,0x153d,(0x02ff6e,0x26e369,0x2a000a,0x3fe5a0)),
}
# Each horizontal tile has four transparent and four visible scanlines.
TOP=bytes.fromhex("0000000000000000ffffff00ff00ffff")*7+bytes.fromhex("0000000000000000c0c0f030f808fc04")
BOTTOM=bytes.fromhex("ffffff00ff00ffff0000000000000000")*7+bytes.fromhex("fc04f808f030c0c00000000000000000")


def strips(label,pixels):
    check(latin.compose(label,batch.FONT)[1]<=pixels,"Action wider than its border")
    tiles=battle_brook.tiles(label,(pixels+15)//16,False)
    return [tiles[k+16:k+16+2*pixels]+bytes.fromhex("fc84")*8 for k in (0,len(tiles)//2)]


def edits(image):
    check(image[0x2cc74:0x2cc89]==bytes.fromhex("ac fa 86 aa 22 15 9f f9 a0 00 00 b1 9e 89 80 d0 13 a5 80 c2 20"),
          "Unexpected action or alignment hook")
    prior=name_entry.assemble("action_willow")
    check(image[old.CODE:old.CODE+len(prior)]==prior,"Changed Willow action handler")
    code=name_entry.assemble("action_birch")
    check(len(code)==0x338 and not any(code[0x2ab:0x300]) and not any(code[237:256]) and not any(code[465:512]),"Panel code overflow")
    chunks=[(0x3fe013,code[:237]),(0x3a592f,code[256:465]),(0x26ed55,code[512:0x2ab]),(0x3ff072,code[0x300:]),
            (0x2f2f40,TOP),(0x2f4800,BOTTOM)]
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for src,(label,ja,slot,_,pixels,owner,addresses) in ACTIONS.items():
            kind="skills" if owner==0x153d else "enemy_skills"
            pos=0x3d0000+src
            row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots WHERE category=? AND slot=?",
                           (kind,slot)).fetchone()
            check(row==(pos,ja,ja,label,image[pos:pos+10]),"Changed action "+label)
            parts=strips(label,pixels)
            if len(addresses)==4:
                parts=[block for data in parts for block in (data[:96],data[96:])]
            chunks.extend(zip(addresses,parts))
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied action space at {pos:X}")
    return [(0x2cc78,bytes.fromhex("22 72 f0 ff")),(0x2cc85,bytes.fromhex("22 cb e0 ff")),*chunks]
