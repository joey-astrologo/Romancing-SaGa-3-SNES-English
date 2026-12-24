"""Render the eight field commands and the party summary in local menu tiles."""
from contextlib import closing
import sqlite3
import struct
from . import batch, latin, menu_cells, name_entry, regression as r, shop_prompts
from .remaster import check

COMMANDS = ("Equipment","Skills","Spells","Inventory","Events","Formation","Settings","Save")
HEADINGS = ("Formation","Location","Funds")
CODE = 0x52ABA
LAYOUT = 0x17F510


def fields():
    for i,text in enumerate(COMMANDS):
        yield 18,3+2*i,text,2
    for i,text in enumerate(HEADINGS):
        yield 17,20+2*i,text,64-latin.compose(text,batch.FONT)[1]


TILES = 0x17D540


def formations(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows = db.execute("""SELECT slot,raw,decoded,archive_ja,archive_en FROM slots
                             WHERE category='formations' ORDER BY slot""").fetchall()
    check(len(rows)==32 and b"".join(row[1] for row in rows)==image[0x3D0000:0x3D0140],
          "Changed formation records")
    names = {raw:en for _,raw,decoded,ja,en in rows if en and ja==decoded}
    check(len(names)==17 and names[rows[31][1]]=="Free For All","Formation archive mismatch")
    return [names.get(raw) for _,raw,*_ in rows]


def pack(names):
    # The multi-row form of C5:D84E reads x, y, count, then tile numbers.
    layout = bytearray()
    tiles = bytearray()
    for x,y,text,offset in fields():
        layout.extend((x,y,4))
        for i in range(4):
            layout.extend(struct.pack("<H",0x250+len(tiles)//8+i*4))
        tiles.extend(shop_prompts.cell_data(text,4,offset))
    layout.append(255)
    check(len(tiles)==44*32 and len(names)==32,"Unexpected field list")
    for name in names:
        tiles.extend(shop_prompts.cell_data(name,10,1) if name else bytes(320))
    table = bytearray(2*(44+32*10))
    patterns = bytearray()
    used = {}
    for i in range(len(table)//2):
        if i>=44 and not names[(i-44)//10]:
            continue
        tile = bytes(tiles[i*32:i*32+32])
        if tile not in used:
            used[tile] = (TILES&65535)+len(patterns)
            patterns.extend(tile)
        struct.pack_into("<H",table,i*2,used[tile])
    # Store the tail next to the table in the same bank.
    limit = 0x17E000-TILES
    for i in range(0,len(table),2):
        ptr = struct.unpack_from("<H",table,i)[0]
        if ptr>=0xE000:
            struct.pack_into("<H",table,i,ptr-0xE000+(menu_cells.TABLE&65535)+len(table))
    table.extend(patterns[limit:])
    check(menu_cells.TABLE+len(table)<=LAYOUT and LAYOUT+len(layout)<=0x17F600,"Field menu table overflow")
    return bytes(table),bytes(layout),bytes(patterns[:limit])


def edits(image):
    table,layout,patterns = pack(formations(image))
    code = name_entry.assemble("field_menu")
    check(code[8:12]==bytes.fromhex("08 da c2 20") and len(code)<=70,"Field menu code overflow")
    chunks = [(menu_cells.TABLE,table),(LAYOUT,layout),(CODE,code),(TILES,patterns)]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied field menu storage")
    def patch(pos,old,new):
        before,after = bytes.fromhex(old),bytes.fromhex(new)
        check(len(before)==len(after) and image[pos:pos+len(before)]==before,f"Changed menu call {pos:X}")
        chunks.append((pos,after))
    patch(0x5D7E4,"20 2d de","20 c2 2a")
    patch(0x53B13,"a9 00 01","a9 00 0b")
    patch(0x53B1B,"a9 04 00","a9 2c 00")
    patch(0x53B22,"20 03 de","20 ba 2a")
    patch(0x53B25,"a9128506a90b8508a00044840aa904850ca05002840ea000008410204ed8",
          "a0 10 f5 84 75 a9 d7 85 77 a0 00 44 84 0a a0 ff ff 84 0e a0 00 00 84 10 ea ea ea 20 4e d8")
    return sorted(chunks)
