"""Temporary high-resolution inventory proof for Japanese Rev 1."""
import argparse
import base64
from contextlib import closing
from html import escape
import json
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile

from PIL import ImageChops

from . import batch, inventory_check as inv, item_fit, latin, regression as r
from .remaster import check

CALL = 0x5D768
CODE = 0x5FA00
TABLE = 0x5FB00
ATLAS = 0x4D000
EXTRA = 0x5FC00
INDEX = 0x2EE000
# Earlier builds start at D000. Reserve ten more strips below it only
# when needed, keeping both copies of the atlas inside C4 and C5.
EXTENDED_ATLAS = 0x4CF60
BASE = 0x40000
SLOTS = sorted({slot for _,_,_,slots,_ in inv.SCREENS.values() for slot in slots})
# Japanese RGB frames with names and the animated picker portrait blanked. Two observed
# phases of the cursor over the equipped weapon in the replacement screen.
SURROUNDINGS = {
    "equipped": {"8da770c89798da46"},
    "replacement": {"fed8cf19741bb944","e026968afe9b1263"},
    "inventory": {"f80ee6944e8c3806"},
}


def candidates(rom):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows = item_fit.scan(db,rom)["items"]
    check(all(rows[i]["source"]=="both" for i in SLOTS),"Unreviewed item candidate")
    agreed = {row["slot"]:row["name"] for row in rows if row["source"]=="both"}
    check(len(agreed)==241,"Review changes to the inventory source set")
    return agreed


def reviewed_names(rom):
    from . import item_review
    labels = candidates(rom)
    extra = item_review.additions(rom)
    check(not set(labels).intersection(extra) and set(labels)|set(extra)==set(range(255)),
          "Review must fill exactly the 14 unresolved item rows")
    return {**labels,**extra}


def assemble():
    source = Path(__file__).resolve().parents[1]/"asm"/"inventory.asm"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/"link").write_text("[objects]\ninventory.o\n")
        subprocess.run(["wla-65816","-o","inventory.o",source],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","inventory.bin"],cwd=tmp,check=True)
        return (path/"inventory.bin").read_bytes()


def page(text):
    pixels,width = latin.compose(text,batch.FONT)
    check(width-2<=128,"Item exceeds the name field")
    data = bytearray(256)
    for x,y in pixels:
        x -= 1
        check(0<=x<128 and 0<=y<16,"Item outside the name field")
        data[128*(y//8)+8*(x//8)+y%8] |= 0x80>>(x%8)
    return data


def atlas_layout(size):
    start = ATLAS if size<=0x50000-ATLAS+0x220 else EXTENDED_ATLAS
    capacity = 0x50000-start
    check(0<size<=capacity+0x60000-EXTRA and size%16==0,"Inventory atlas overflow")
    return start,capacity


def pack(labels):
    """Share identical names and 8 x 16 strips, including blank padding."""
    lines = sorted(set(labels.values()))
    check(0<len(lines)<=255,"Invalid label count")
    ids = {text:i for i,text in enumerate(lines,1)}
    table = bytes(ids[labels[i]] if i in labels else 0 for i in range(256))
    strips = []
    for text in lines:
        data = page(text)
        strips.extend(bytes(data[x:x+8]+data[x+128:x+136]) for x in range(0,128,8))
    unique = sorted(set(strips))
    atlas = b"".join(unique)
    start,capacity = atlas_layout(len(atlas))
    pointers = {}
    for i,strip in enumerate(unique):
        offset = 16*i
        address = start+offset if offset<capacity else EXTRA+offset-capacity
        pointers[strip] = (address-BASE)//2
    index = b"".join(struct.pack("<H",pointers[strip]) for strip in strips)
    check(len(index)<=0x2F0000-INDEX,"Inventory index overflow")
    return table,index,atlas


def storage(labels):
    table,index,atlas = pack(labels)
    return dict(slots=len(labels),distinct=len(index)//32,strips=len(atlas)//16,
                raw_bytes=256*len(labels),indexed_bytes=len(table)+len(index)+len(atlas))


def edits(rom,labels=None,*,reviewed=False):
    """Return physical edits for pristine Japanese Rev 1, excluding checksum."""
    check(r.sha(rom)==r.HASHES["japanese"],"Expected Japanese Rev 1")
    check(rom[CALL:CALL+3]==bytes.fromhex("20 2d de"),"Changed item dispatcher")
    agreed = reviewed_names(rom) if reviewed else candidates(rom)
    if labels is None:
        labels = agreed
    check(all(i in agreed and text==agreed[i] for i,text in labels.items()),"Unexpected inventory slot or spelling")
    code = assemble()
    check(0<len(code)<=TABLE-CODE,"Inventory code overflow")
    table,index,atlas = pack(labels)
    start,capacity = atlas_layout(len(atlas))
    chunks = [(CODE,code),(TABLE,table),(INDEX,index),(start,atlas[:capacity])]
    if len(atlas)>capacity:
        chunks.append((EXTRA,atlas[capacity:]))
    for pos,data in chunks:
        check(rom[pos:pos+len(data)]==bytes([255])*len(data),"Occupied inventory storage")
    return sorted([(CALL,bytes.fromhex("20 00 fa")),*chunks])


def cartridge(rom,labels=None):
    image = bytearray(rom)
    for pos,data in edits(rom,labels):
        image[pos:pos+len(data)] = data
    total = sum(image)&65535
    image[0xffdc:0xffe0] = struct.pack("<HH",total^65535,total)
    return bytes(image)


def verify_surroundings(image,key):
    masked = image.copy()
    if key=="replacement":
        masked.paste((0,0,0),(40,20,92,94))
    for pane in (key,"equipped") if key=="replacement" else (key,):
        _,left,top,items,_ = inv.SCREENS[pane]
        masked.paste((0,0,0),(left,top,left+128,top+32*len(items)))
    check(r.sha(masked.tobytes())[:16] in SURROUNDINGS[key],f"Changed {key} pixels outside item names")


def verify(root,rom,labels,*,sweep=False):
    table,index,_ = pack(labels)
    strips = {slot:[0xC40000+2*p for p in struct.unpack_from("<16H",index,32*(line-1))]
              for slot,line in enumerate(table) if line}
    inv.verify_trace(r.read_trace(root),rom,strips,sweep=sweep)
    for key in inv.SCREENS:
        image = inv.verify_screen(root/(key+".png"),rom,key,labels)
        verify_surroundings(image,key)


def verify_sweep(root,control,rom,labels,*,reviewed=False):
    """Compare the two replays including original icons, quantities and fallback."""
    check(labels==(reviewed_names(rom) if reviewed else candidates(rom)),"Incomplete inventory sweep")
    verify(root,rom,labels,sweep=True)
    inv.verify_trace(r.read_trace(control),rom,sweep=True)
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Inventory comparison</title>
<style>body{background:#11191f;color:#edf3ec;font:16px/1.5 system-ui;max-width:1100px;margin:2em auto;padding:0 1em}
h1,h2,strong{color:#ffdc97}img{width:100%;image-rendering:pixelated;display:block}small,a{color:#b9d6ca}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}@media(max-width:750px){section{display:block}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · 32 INVENTORY PAGES</small><h1>All inventory names</h1>
<p>Japanese Rev 1 and the English test cartridge display the same seeded stacks.
""" + ("All 255 rows use Bold, including nine SFC placeholders with hexadecimal IDs. "
       "Items 64, 147, 167, 172 and 194 have reviewed English names." if reviewed else
       "241 names use Bold. 14 retain their original Japanese lettering.") + """
The last page repeats item 0
because item 255 means an empty slot. All item numbers below are decimal.</p>"""]
    if not reviewed and (r.WORK/"inventory-reviewed.html").is_file():
        html.append('<p>This gallery shows the earlier Plus build. '
                    '<a href="inventory-reviewed.html#items-160">See Mystery Suit and the other reviewed names '
                    'in the expanded preview.</a></p>')
    for key,(_,left,top,items,_) in inv.SWEEP.items():
        original = inv.verify_screen(control/(key+".png"),rom,key)
        translated = inv.verify_screen(root/(key+".png"),rom,key,labels)
        diff = ImageChops.difference(original,translated)
        for i,slot in enumerate(items):
            if slot in labels:
                y = top+32*i
                diff.paste((0,0,0),(left,y,left+128,y+32))
        check(diff.getbbox() is None,f"Changed pixels outside translated names on {key}")
        caption = " · ".join(f"{slot} {escape(labels.get(slot,'Japanese'))}" for slot in items)
        html.append(f'<h2 id="items-{items[0]}">Items {items[0]}–{max(items)}</h2><p>{caption}</p><section>')
        for path,title in ((control,"Japanese Rev 1"),(root,"English test cartridge")):
            data = base64.b64encode((path/(key+".png")).read_bytes()).decode()
            html.append(f'<div><small>{title}</small><img alt="{title} {key}" src="data:image/png;base64,{data}"></div>')
        html.append("</section>")
    html.append("</body></html>")
    gallery = "inventory-reviewed.html" if reviewed else "inventory-sweep.html"
    (r.WORK/gallery).write_text("\n".join(html),encoding="utf-8")
    result = dict(passed=True,pages=len(inv.SWEEP),english=len(labels),japanese=255-len(labels),
                  storage=storage(labels))
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def finish(root,rom,labels):
    check(labels==candidates(rom),"Incomplete inventory demo")
    verify(root,rom,labels)
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>English item names</title>
<style>body{background:#11191f;color:#edf3ec;font:17px/1.5 system-ui;max-width:1024px;margin:2em auto;padding:0 1em}
h1,h2,strong{color:#ffdc97}img{width:100%;image-rendering:pixelated;display:block}small,a{color:#b9d6ca}</style>
<body><small>ROMANCING SaGa 3 · MESEN · TEMPORARY ROM</small><h1>English item names</h1>
<p>These three menus use the approved Bold font. <strong>Dragon Scale Shield</strong> takes 103 of the 128
available pixels. The icons, gap and quantities match the Japanese reference. The cartridge covers 241 agreed names.
This route displays 12 unique items. The bag contains eight test stacks.</p>
<a href="inventory-review.html">View the Japanese screens</a>"""]
    for key,title in zip(inv.SCREENS,("Equipped items","Replacement picker","Inventory")):
        data = base64.b64encode((root/(key+".png")).read_bytes()).decode()
        tick,left,_,items,_ = inv.SCREENS[key]
        html.append(f'<h2>{title}</h2><small>Frame {tick} · {len(items)} names · x = {left}–{left+127}</small>'
                    f'<img alt="{title} with English item names" src="data:image/png;base64,{data}">')
    html.append("</body></html>")
    (r.WORK/"inventory-english.html").write_text("\n".join(html),encoding="utf-8")
    result = dict(passed=True,storage=storage(labels),rows=sum(len(s[3]) for s in inv.SCREENS.values()),
                  shown={i:labels[i] for i in SLOTS})
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--fallback",action="store_true",help="Leave Greatsword in Japanese to exercise fallback")
    modes.add_argument("--sweep",action="store_true",help="Compare all 255 item IDs against a Japanese replay")
    args = parser.parse_args()
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="inventory-fallback-" if args.fallback else "inventory-english-"))
    print(root,flush=True)
    rom = r.rom_bytes()
    agreed = candidates(rom)
    print("Storage for all agreed names",storage(agreed))
    labels = agreed.copy()
    if args.fallback:
        del labels[20]
    image = cartridge(rom,labels)
    inv.capture(root,image,sweep=args.sweep)
    if args.sweep:
        control = root/"control"
        control.mkdir()
        inv.capture(control,rom,sweep=True)
        print(verify_sweep(root,control,rom,labels))
        return
    if args.fallback:
        verify(root,rom,labels)
        print("Verified Japanese fallback for Greatsword")
        return
    print(finish(root,rom,labels))


if __name__=="__main__":
    main()
