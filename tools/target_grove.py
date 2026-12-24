"""Draw the two observed enemy target names in the opening Tomahawk battle."""
from contextlib import closing
import sqlite3
import struct

from . import ability, battle_brook, batch, latin, name_entry, regression as r, tomahawk
from .remaster import check

HOOK,CODE,DATA = 0x244DB,0x2A4B50,0x2A4C00
TARGETS = ((32,"地狼","Lobo",2,"wolf"),(240,"フェイ","Faye",3,"fairy"))
REPLACEMENTS = {}


def edits(image):
    check(image[HOOK:HOOK+4]==bytes.fromhex("22 da aa fe"),"Changed target draw")
    code = name_entry.assemble("target_grove")
    check(0<len(code)<=DATA-CODE,"Bad target routine length")
    data = bytearray()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for slot,ja,en,n,_ in TARGETS:
            pos,raw,original,source,name = db.execute(
                "SELECT offset,raw,decoded,archive_ja,archive_en FROM slots WHERE category='enemies' AND slot=?",
                (slot,)).fetchone()
            check((pos,original,source,name)==(0x3D0A80+8*slot,ja,ja,en)
                  and image[pos:pos+8]==raw,"Changed enemy reference "+en)
            data.extend(battle_brook.tiles(en,n,False))
    check(len(data)==384,"Wrong target data length")
    chunks = [(CODE,code),(DATA,bytes(data))]
    for a,blob in chunks:
        check(image[a:a+len(blob)]==b"\xff"*len(blob),"Occupied target space")
    return [(HOOK,bytes.fromhex("22 50 4b ea")),*chunks]


def apply(image):
    out = bytearray(image)
    for p,blob in edits(image):
        out[p:p+len(blob)] = blob
    total = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,total^65535,total)
    return bytes(out)


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(tomahawk.capture,root/side,cart,script="target_grove.lua")
                for side,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


def trace():
    rows = []
    for i,t in enumerate((10507,10595,10715,10730,10820,10910,12200,12290,12380,12470,12560)):
        slot,_,_,cells,_ = TARGETS[int(i==3 or i>=6)]
        for pc in (0xC244C5,0xC244DB,0xC244DF):
            prev = 0x021c if pc==0xC244C5 and i==2 else 0x0105
            rows.append(f"{t+int(pc==0xC244DF)} {pc:06X} FD{0xa80+slot*8:04X} {cells} 0104 {prev:04X}")
    return rows


def verify_screen(folder,name,cells,key,*,border=0):
    from PIL import Image
    with Image.open(folder/(key+".png")) as source:
        screen = source.convert("RGB")
    check(screen.size==(256,224),"Wrong target resolution")
    ink,width = latin.compose(name,batch.FONT)
    outline = {(x+dx,y+dy) for x,y in ink for dx,dy in ((0,-1),(0,1),(-1,0),(1,0))}-ink
    for color,points in (((222,222,222),ink),((24,24,24),outline)):
        shown = {(x,y) for x in range(16*cells-border) for y in range(16) if screen.getpixel((32+x,7+y))==color}
        check(shown==points,"Changed target ink or outline "+name)
    return dict(width=width,ink=len(ink))


def verify(root,base,image,*,restore=apply):
    check(restore(base)==image,"Expected isolated target changes")
    old,new = root/"control",root/"trial"
    expected = trace()
    for folder,cart in ((old,base),(new,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong target cartridge")
        check((folder/"targets.tsv").read_text().splitlines()==expected,"Changed target timing")
        check((folder/"tomahawk.tsv").read_text().splitlines()==tomahawk.TRACE,"Changed Tomahawk timing")
        tomahawk.verify_buffers(folder)
    rows = r.read_trace(new)
    check(rows==r.read_trace(old) and rows[-1]==(13760,"done","0"),"Changed target route")
    ability.verify_combat(rows)
    for i,row in enumerate(expected[2::3],1):
        _,_,name,cells,_ = TARGETS[int("FD1200" in row)]
        before,after = f"{i}-input.bin",f"{i}-output.bin"
        check((old/before).read_bytes()==(new/before).read_bytes(),"Different initial target tiles")
        actual = bytearray((old/after).read_bytes())
        tiles = battle_brook.tiles(name,cells,False)
        half = len(tiles)//2
        actual[48:48+half],actual[560:560+half] = tiles[:half],tiles[half:]
        check(len(actual)==1024 and actual==(new/after).read_bytes(),"Changed target buffer "+name)
    labels = {en:verify_screen(new,en,n,key) for _,_,en,n,key in TARGETS}
    return dict(draws=len(expected)//3,samples=len(ability.COMBAT),labels=labels)
