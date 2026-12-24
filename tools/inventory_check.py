"""Check the high-resolution item fields on Japanese Rev 1."""
import base64
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from PIL import Image

from . import batch, font, item_fit, latin, regression as r, sfc
from .remaster import check

BAG = (13,86,17,106,0,21,14,123)
# Reviewed black pixel masks of the spacer and quantity cells, by decimal count.
QUANTITIES = {99:"7a44ea53ae0a6489",2:"5b3644cfd23fe48b",3:"ccce0b5e0db5095f",4:"c6623397db77eeba",
              5:"4d280dc2860228e8",6:"be8dee3ab3435aa3",7:"e925876c887d592c",8:"50e1c3f02899af7a"}
# Frame, first pixel, row IDs, first cell destination within the staging buffer.
SCREENS = {
    "equipped": (8160,112,94,(52,20,0,5,169),(1,2,3,4,0)),
    "replacement": (8250,320,46,(13,86,17,0,21,14),(0,1,2,3,0,1)),
    "inventory": (8820,320,46,BAG,(0,1,2,3,0,1,2,3)),
}
# FF is the empty slot. Repeat item 0 to complete the final stack of eight.
SWEEP = {f"page{page:02d}":(9030+210*page,320,46,tuple((page*8+i)%255 for i in range(8)),
                           SCREENS["inventory"][4]) for page in range(32)}


def capture(root,rom,*,sweep=False):
    (root/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed initial state")
    with tempfile.TemporaryDirectory(dir=root) as private:
        path = Path(private)/"inventory.sfc"
        path.write_bytes(rom)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        # RS_BUSINESS is the custom driver hook immediately after SRAM setup.
        env.update(HOME=private,RS_OUT=str(root),RS_POWER=str(r.POWER),RS_BUSINESS=str(r.TEST/"inventory.lua"))
        if sweep:
            env["RS_INVENTORY_SWEEP"] = "1"
        with (root/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=150",path,r.TEST/"opening.lua"],
                                    cwd=private,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=180)
        check(result.returncode==0 and path.read_bytes()==rom,"Inventory replay failed")


def address(slot):
    return 0x3D0280+slot*8


def expected(rom,slot,buffer,strips=None):
    pos = address(slot)
    src = pos+0xC00000
    yield "name",f"{src:06X} 08 {buffer:04X}"
    offset = 0
    for cell in range(8):
        if strips is not None:
            for tile in range(4):
                address_8x8 = strips[2*cell+tile%2]+8*(tile//2)
                yield "bold",f"{src:06X} {address_8x8:06X} {buffer+64*cell+16*tile:04X}"
            continue
        # The reader fetches a word until the eight-byte source is exhausted.
        # Double-byte glyphs leave extra cells which the routine fills with 50.
        value = int.from_bytes(rom[pos+offset:pos+offset+2],"little") if offset<8 else 0x50
        yield "cell",f"{src:06X} {offset:04X} {value:04X} {buffer+64*cell:04X}"
        offset += 2 if 0x20<=value%256<=0x23 else 1


def verify_trace(rows,rom,strips=None,*,sweep=False):
    screens = {**SCREENS,**SWEEP} if sweep else SCREENS
    finish = max(s[0] for s in screens.values())+10
    check(rows[0]==(0,"sram","8192") and rows[-1]==(finish,"done",str(finish)),"Incomplete inventory replay")
    check([v for _,k,v in rows if k=="scene"]==["800","840","841","401","842","B48","B3A"],"Wrong route")
    bags = [(7800,BAG)]
    if sweep:
        bags.extend((s[0]-120,s[3]) for s in SWEEP.values())
    check([(f,v) for f,k,v in rows if k=="stack"]==
          [(tick,f"{n:02X} {99 if i==1 else i}") for tick,bag in bags for i,n in enumerate(bag,1)],
          "Wrong inventory stacks")
    check([(f,v) for f,k,v in rows if k=="screen"]==[(s[0],key) for key,s in screens.items()],"Wrong screens")
    calls = [(k,v) for _,k,v in rows if k in ("name","cell","bold")]
    want = [row for _,_,_,items,starts in screens.values()
            for slot,start in zip(items,starts) for row in expected(rom,slot,start*512,(strips or {}).get(slot))]
    check(calls==want,"Changed item source, length, glyph or cell destination")


def ink(rom,codes):
    return {(x-1+16*i,2*(y-1)+dy) for i,code in enumerate(codes)
            for x,y in font.glyph(rom,code) for dy in range(2)}


def verify_screen(path,rom,key,labels=None):
    with Image.open(path) as image:
        check(image.format=="PNG" and image.size==(512,448),"Wrong menu resolution")
        pixels = image.convert("RGB")
    verify_pane(pixels,rom,key,labels or {})
    if key=="replacement":
        verify_pane(pixels,rom,"equipped",labels or {})
    return pixels


def verify_pane(pixels,rom,key,labels):
    _,left,top,items,_ = SWEEP[key] if key in SWEEP else SCREENS[key]
    for i,slot in enumerate(items):
        def shown(x0,width,color=(8,8,8)):
            return {(x,y) for y in range(32) for x in range(width)
                    if pixels.getpixel((x0+x,top+32*i+y))==color}
        if slot in labels:
            points,_ = latin.compose(labels[slot],batch.FONT)
            want = {(x-1,2*y+dy) for x,y in points for dy in range(2)}
        else:
            raw = rom[address(slot):address(slot)+8]
            want = ink(rom,[int.from_bytes(t,"big") for t in sfc.tokenize(raw)])
        color = (0,0,255) if key in SWEEP and 224<=slot<=239 and slot!=238 else (8,8,8)
        check(shown(left,128,color)==want,f"Changed {key} lettering in row {i}")
        if key!="equipped":
            position = i if key in SWEEP else BAG.index(slot)
            count = position+1 if position else 99
            points = shown(448,48)
            mask = bytes((x,y) in points for y in range(32) for x in range(48))
            check(r.sha(mask)[:16]==QUANTITIES[count],f"Changed {key} quantity in row {i}")


def finish(root,rom):
    verify_trace(r.read_trace(root),rom)
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        audit = item_fit.scan(db,rom)
    names = [item for item in audit["items"] if "ink_px" in item]
    check(len(names)==246 and max(item["ink_px"] for item in names)==103,"Review Bold widths")
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Inventory and equipment</title>
<style>body{background:#101819;color:#edf3ec;font:17px/1.5 system-ui;max-width:900px;margin:2em auto;padding:0 1em}
h1,h2,strong{color:#ffdc97}img{width:100%;image-rendering:pixelated;display:block}small{color:#b9d6ca}</style>
<body><small>ROMANCING SaGa 3 · JAPANESE REV 1 · MESEN</small><h1>Inventory and equipment</h1>
<p>All three lists draw <strong>eight 16-pixel cells</strong> per item in the 512 × 448 image.
All 246 measurable English candidates fit the 128-pixel field in Bold. The widest uses 103 pixels.
These captures show the Japanese renderer with eight test stacks in the bag.</p>"""]
    for key,title in zip(SCREENS,("Equipped items","Replacement picker","Inventory")):
        path = root/(key+".png")
        verify_screen(path,rom,key)
        tick,left,_,items,_ = SCREENS[key]
        data = base64.b64encode(path.read_bytes()).decode()
        html.append(f'<h2>{title}</h2><small>Frame {tick} · {len(items)} names · x = {left}–{left+127}</small>'
                    f'<img alt="{title} in Japanese" src="data:image/png;base64,{data}">')
    html.append("</body></html>")
    (r.WORK/"inventory-review.html").write_text("\n".join(html),encoding="utf-8")
    result = dict(passed=True,width_px=128,rows=19,summary=audit["summary"])
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def main():
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="inventory-"))
    print(root,flush=True)
    rom = r.rom_bytes()
    capture(root,rom)
    print(finish(root,rom))


if __name__=="__main__":
    main()
