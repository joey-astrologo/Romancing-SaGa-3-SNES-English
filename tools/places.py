"""Proportional place labels for the current party and the file selector."""
from contextlib import closing
import sqlite3
import struct
from . import name_entry, regression as r, save_labels, shop_prompts
from .remaster import check

TABLE = 0x226100
TILES = 0x0CEA00
CALLS = (0x5CEDB,0x5D813)
PALACE = 57


def names(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows = db.execute("""SELECT slot,raw,decoded,unity_ja,unity_en FROM slots
                             WHERE category='places' ORDER BY slot""").fetchall()
    check([s[0] for s in rows]==list(range(256)) and
          b"".join(row[1] for row in rows)==image[0x3D1DC0:0x3D27C0],"Changed place table")
    labels = rows[:94]
    check([(i,d,j) for i,_,d,j,_ in labels if d!=j]==[
        (67,"神王塔内部","神王の塔内部"),(81,"ポドールイヘの道","ポドールイへの道")],
        "Unexpected place alignment")
    result = [row[-1] for row in labels]
    check(all(result) and result[PALACE]==save_labels.PALACE,"Missing English place")
    return result


def pack(labels):
    check(len(labels)==94,"Wrong place count")
    table = bytearray(188)
    tiles = bytearray(8)
    seen = {}
    for i,text in enumerate(labels):
        if i==PALACE:
            continue  # Field already has these tiles.
        struct.pack_into("<H",table,2*i,(TABLE&65535)+len(table))
        row = bytes(shop_prompts.cell_data(text,10,1)).rstrip(b"\0")
        for j in range(0,len(row),8):
            block = row[j:j+8].ljust(8,b"\0")
            # Interior spaces also need a nonzero index.
            if block not in seen:
                seen[block] = len(tiles)
                tiles.extend(block)
            table.extend(struct.pack("<H",seen[block]))
        table.extend(b"\0\0")
    check(len(tiles)<=0x1600 and TABLE+len(table)<=0x227200,"Place data overflow")
    return bytes(table),bytes(tiles)


def edits(image):
    table,tiles = pack(names(image))
    code = name_entry.assemble("places")
    split = 0x6000-0x29ED
    check(not any(code[13:split]) and split<len(code)<=split+256,"Place code overflow")
    chunks = [(0x529ED,code[:13]),(0x226000,code[split:]),(TABLE,table),(TILES,tiles)]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied place storage")
    for pos in CALLS:
        check(image[pos-32:pos+3]==bytes.fromhex(
            "29 ff 00 0a 85 38 0a 0a 18 65 38 69 c0 1d 85 75 a9")+
            (b"\x04\x0c" if pos==CALLS[0] else b"\x80\x02")+
            bytes.fromhex("85 0a a9 0a 00 85 06 e2 20 a9 fd 85 77 20 d0 fa"),"Changed place caller")
        chunks.append((pos,bytes.fromhex("20 ed 29")))
    return sorted(chunks)
