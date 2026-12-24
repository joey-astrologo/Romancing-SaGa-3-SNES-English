"""Two boss target labels on the assisted Katarina routes."""
from contextlib import closing
import sqlite3
import struct

from . import battle_brook, batch, latin, name_entry, regression as r, target_grove
from .remaster import check

HOOK = target_grove.HOOK
CODE = 0x2A4D80
TARGETS = {
    "6E6": (143,"グゥエイン","Gwayne",5,0x2A4E60,(8344,9094,9844,10594)),
    "A16": (262,"アビスナーガ","Abyssal Naga",6,0x21FE20,(9193,10123,10903,11773)),
}
REPLACEMENTS = {}


def tiles(text,cells):
    data = battle_brook.tiles(text,cells,False)
    half = len(data)//2
    # Six-cell labels end half a cell early at the native right border.
    count = half-16*(cells==6)
    check(latin.compose(text,batch.FONT)[1]<(count-16)//2,"Clipped boss name")
    return data[:count]+data[half:half+count]


def edits(image):
    old = name_entry.assemble("target_grove")
    check(image[HOOK:HOOK+4]==bytes.fromhex("22 50 4b ea")
          and image[target_grove.CODE:target_grove.CODE+len(old)]==old,"Changed Grove targets")
    code = name_entry.assemble("target_cedar")
    check(0<len(code)<=0xE0,"Bad target code length")
    spans = [(CODE,code)]
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for slot,ja,en,n,pos,_ in TARGETS.values():
            start,raw,text,key,name = db.execute(
                "SELECT offset,raw,decoded,archive_ja,archive_en FROM slots WHERE category='enemies' AND slot=?",
                (slot,)).fetchone()
            check((start,text,key,name)==(0x3D0A80+8*slot,ja,ja,en)
                  and image[start:start+8]==raw,"Changed boss record "+en)
            spans.append((pos,tiles(en,n)))
    for a,data in spans:
        check(image[a:a+len(data)]==b"\xff"*len(data),"Occupied target storage")
    return [(HOOK,bytes.fromhex("22 80 4d ea")),*spans]


def apply(image):
    out = bytearray(image)
    for a,data in edits(image):
        out[a:a+len(data)] = data
    total = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,total^65535,total)
    return bytes(out)


def verify(control,trial,key):
    from PIL import Image, ImageChops

    slot,_,text,cells,_,times = TARGETS[key]
    before,after = (root/("menus"+key) for root in (control,trial))
    expected = [f"{tick+i} {pc} {0xA80+8*slot:04X} 0105 {cells:04X}"
                for tick in times for i,pc in enumerate(("C244DB","C244DF"))]
    for folder in (before,after):
        check((folder/"targets.tsv").read_text().splitlines()==expected,"Changed target timing "+key)
    data = tiles(text,cells)
    n = len(data)//2
    for i in range(1,len(times)+1):
        inputs,outputs = f"{i}-input.bin",f"{i}-output.bin"
        initial = (before/inputs).read_bytes()
        check(len(initial)==1024 and initial==(after/inputs).read_bytes(),"Changed initial target tiles")
        buf = bytearray((before/outputs).read_bytes())
        for start,offset in ((48,0),(560,n)):
            check(buf[start+n:start+n+16]==bytes.fromhex("fc84"*8),"Changed right frame")
            buf[start:start+n] = data[offset:offset+n]
        check(len(buf)==1024 and buf==(after/outputs).read_bytes(),"Unexpected target tiles "+key)
    pixels = target_grove.verify_screen(after,text,cells,"target",border=8 if cells==6 else 0)
    with Image.open(before/"target.png") as old, Image.open(after/"target.png") as new:
        check(old.size==new.size,"Changed boss screen resolution")
        difference = ImageChops.difference(old.convert("RGB"),new.convert("RGB"))
    difference.paste(0,(31,7,32+(n-16)//2,23))
    check(difference.getbbox() is None,"Changed scene outside boss target "+key)
    return dict(name=text,draws=len(times),**pixels)
