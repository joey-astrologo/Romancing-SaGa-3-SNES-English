"""Opening forest panels, guarded by the source, actor, position and width."""
from contextlib import closing
import sqlite3
from . import action_birch, action_willow, batch, name_entry, regression as r
from .remaster import check

# Source, name, SFC and Steam text, record, original cells, new cells, owner, graphics.
ACTIONS={
    0x34cc:("Feint","フェイント",78,5,5,0x15a6,(0x2e6580,0x2e6780)),
    0x3260:("Bite","牙",16,1,2,0x1597,(0x196cb0,0x23fab0)),
    0x2cd4:("Shadow Weave","影ぬい",130,3,5,0x156a,
            (0x26e540,0x2a4fc0,0x10ffd0,0x2a7b40,0x188c40,0x2271d0)),
    0x2860:("Knee Split","なぎ払い",16,4,4,0x153d,(0x1dffc0,0x18edd0,0x20ffc0,0x2f4750)),
}
SEGMENTS=((0x3a5e20,90),(0x3a57e0,73),(0x3902a0,78),(0x0effb0,63),
          (0x19bfb0,69),(0x19e150,45),(0x23d4f0,31),(0x237784,73))


def edits(image):
    check(image[0x2cc74:0x2cc89]==bytes.fromhex("ac fa 86 aa 22 72 f0 ff a0 00 00 b1 9e 89 80 d0 13 22 cb e0 ff"),
          "Changed Birch dispatch")
    prior=name_entry.assemble("action_birch")
    check(image[0x3ff072:0x3ff0aa]==prior[768:] and image[0x3fe0cb:0x3fe100]==prior[184:237]
          and image[0x2f2f40:0x2f2fc0]==action_birch.TOP and image[0x2f4800:0x2f4880]==action_birch.BOTTOM,
          "Changed shared dispatch or borders")
    code=name_entry.assemble("action_linden")
    chunks=[]
    for i,(pos,size) in enumerate(SEGMENTS):
        part=code[256*i:256*(i+1)]
        check(len(part)>=size and not any(part[size:]),"Action bank overflow")
        chunks.append((pos,part[:size]))
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for source,(label,ja,slot,old,new,owner,parts) in ACTIONS.items():
            pos=0x3d0000+source
            kind="enemy_skills" if owner>=0x1597 else "skills"
            record=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                              "WHERE category=? AND slot=?",(kind,slot)).fetchone()
            check(record==(pos,ja,ja,label,image[pos:pos+10]) and batch.width(label)<=16*new,"Changed "+label)
            strips=(action_willow.strips(label,new) if old==new else action_birch.strips(label,new*16))
            tiles=[s[i:i+64] for s in strips for i in range(0,len(s),64)] if len(parts)>2 else strips
            check(len(tiles)==len(parts),"Wrong forest strips")
            chunks.extend(zip(parts,tiles))
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied action span at {pos:06X}")
    return [(0x2cc78,bytes.fromhex("22 20 5e fa")),(0x2cc85,bytes.fromhex("22 e0 57 fa")),*chunks]
