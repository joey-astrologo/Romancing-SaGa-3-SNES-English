"""Tomahawk speech, technique list and help in the Commands trial."""
import base64
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops

from . import ability, batch, latin, regression as r, shop_prompts
from .remaster import check

COMMANDS = "473f60784d08cef117f89546904ed2d9de904650d4ff83d295c2e4fd0bd41b5f"
LABEL = "Tomahawk"
HELP = ("Throw your axe at one foe","like a boomerang.")
MENU = 0x52E80
SPEECH = 0x3FEE40
CELLS = 0x16AE00
TILES = 0x3FEEC0


def assemble():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/"link").write_text("[objects]\naxe.o\n")
        subprocess.run(["wla-65816","-o","axe.o",r.ROOT/"asm/tomahawk.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","axe.bin"],cwd=tmp,check=True)
        code = (folder/"axe.bin").read_bytes()
    check(code[:2]==code[64:66]==b"\x08\xda" and code[0xbfc0:0xbfc4]==bytes.fromhex("08 c2 20 48")
          and not any(code[128:0xbfc0]) and len(code)<=0xc040,"Tomahawk hooks moved")
    return code[:128],code[0xbfc0:]


def cells():
    table = bytearray(56)
    index = 0
    for name,count in zip((*HELP,LABEL),(11,7,10)):
        raw = shop_prompts.cell_data(name,count,1)
        for i in range(count):
            struct.pack_into("<H",table,index,0xAE00+len(table))
            index += 2
            table.extend(raw[32*i:32*i+32])
    return bytes(table)


def speech():
    points,width = latin.compose(LABEL,batch.FONT)
    check(width<=80,"Spoken name too wide")
    data = bytearray(b"\x00\xff"*160)
    for x,y in points:
        x += 15
        check(0<=x<80 and 0<=y<16,"Clipped spoken name")
        pos = y//8*160+x//8*16+y%8*2
        bit = 128>>(x%8)
        data[pos] |= bit
        data[pos+1] &= ~bit
    return bytes(data)


def edits(image):
    reader = shop_prompts.assemble()
    check(image[shop_prompts.CODE:shop_prompts.CODE+len(reader)]==reader,"Missing shop cell reader")
    check(image[0x3D29F0:0x3D29FA]==bytes.fromhex("95 a0 9f e5 89 50 50 50 50 50"),
          "Changed Tomahawk glyph boundaries")
    check(image[0x3E94FB]==39 and image[0x3D604E:0x3D6052]==bytes.fromhex("e8 02 fe 02")
          and image[0x3D64F4]==0x50,"Changed Tomahawk help layout")
    menu,battle = assemble()
    chunks = [(MENU,menu),(CELLS,cells()),(SPEECH,battle),(TILES,speech())]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Tomahawk storage occupied")
    for pos,before,after in ((0x2CC1A,"22 da aa fe","22 40 ee ff"),(0x5D7A3,"20 2d de","20 c0 2e"),
                             (0x5DDA0,"20 03 de","20 80 2e")):
        check(image[pos:pos+len(bytes.fromhex(before))]==bytes.fromhex(before),"Changed Tomahawk call")
        chunks.append((pos,bytes.fromhex(after)))
    return sorted(chunks)


def apply(image):
    result = bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)] = data
    digest = sum(result)&65535
    struct.pack_into("<HH",result,0xFFDC,digest^65535,digest)
    return bytes(result)


def capture(root,image,*,script="tomahawk.lua"):
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed Mesen reset fixture")
    root.mkdir()
    (root/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=root) as private:
        target = Path(private)/"trial.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(root),RS_POWER=str(r.POWER),
                   RS_BATTLE="1",RS_SYNC_OPENING="1",RS_ABILITY="1",RS_LAST="13760",
                   RS_OPENING=str(r.TEST/"opening.lua"),RS_TOMAHAWK=str(r.TEST/"tomahawk.lua"))
        with (root/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=210",target,r.TEST/script],
                                    cwd=private,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=230)
        check(result.returncode==0 and target.read_bytes()==image,f"Tomahawk replay failed in {root}")
    (root/"sha256.txt").write_text(r.sha(image)+"\n")


TRACE = [
    "11473 C2CC1A 0F15 7","11473 C2CC1E 0F15 7",
    "13533 C5D7A3 29F0 10 0000","13533 C5D7A6 name",
    "13651 C5DDA0 64E8 11 0000","13651 C5DDA3 first",
    "13651 C5DDA0 64F5 7 02C0","13651 C5DDA3 second",
]


def verify_buffers(folder):
    def pair(key,length):
        a,b = [(folder/f"{key}-{side}.bin").read_bytes() for side in ("before","after")]
        check(len(a)==len(b)==length,"Incomplete Tomahawk staging buffer")
        return bytearray(a),b

    before,after = pair("bubble",2048)
    data = speech()
    before[0x110:0x1B0] = data[:160]
    before[0x310:0x3B0] = data[160:]
    check(before==after,"Changed speech tiles or adjacent bytes")
    for key,start,n,text in (("name",0,10,LABEL),("first",0,11,HELP[0]),("second",0x2C0,7,HELP[1])):
        before,after = pair(key,1152)
        before[start:start+64*n:2] = shop_prompts.cell_data(text,n,1)
        check(before==after,f"Changed {key} cell data, second plane or adjacent bytes")


def compare(control,trial,name):
    check(control.size==trial.size==((256,224) if name=="call" else (512,448)),
          "Wrong technique resolution")
    diff = ImageChops.difference(control,trial)
    counts = []
    if name=="call":
        box = (136,119,216,135)
        points = {(151+x,119+y) for x,y in latin.compose(LABEL,batch.FONT)[0]}
        seen = {(x,y) for x in range(136,216) for y in range(119,135)
                if trial.getpixel((x,y))==(24,24,24)}
        check(points==seen,"Wrong spoken Tomahawk")
        counts.append(len(seen))
        diff.paste((0,0,0),box)
    else:
        rows = [(LABEL,48,110,160,{(255,0,0)})]
        if name=="technique":
            colors = {(8,8,8),(8,8,132)}
            rows.extend([(HELP[0],272,350,176,colors),(HELP[1],272,382,112,colors)])
        for text,left,top,width,colors in rows:
            expected = {(left+x,top+2*y+i) for x,y in latin.compose(text,batch.FONT)[0] for i in (0,1)}
            seen = {(x,y) for x in range(left,left+width) for y in range(top,top+32)
                    if trial.getpixel((x,y)) in colors}
            check(expected==seen,f"Wrong Bold pixels for {text}")
            counts.append(len(seen))
            diff.paste((0,0,0),(left,top,left+width,top+32))
    check(diff.getbbox() is None,f"Changed pixels outside the {name} text")
    return counts


def verify(root,image):
    root = Path(root)
    control,trial = root/"control",root/"trial"
    refs = json.loads((r.TEST/"tomahawk.json").read_text())
    for folder,expected in ((control,COMMANDS),(trial,r.sha(image))):
        check((folder/"sha256.txt").read_text().strip()==expected,"Tomahawk image changed")
        rows = r.read_trace(folder)
        check(rows[-1]==(13760,"done","0") and [(f,v) for f,k,v in rows if k=="skill"]==[(13651,"38")],
              "Wrong skill ID or timing")
        ability.verify_combat(rows)
        check((folder/"tomahawk.tsv").read_text().splitlines()==TRACE,"Changed Tomahawk draw timing")
        for name in ("wolf","fairy","throw","damage"):
            check(r.screenshot(folder/f"{name}.png")==refs[name],f"Wrong Tomahawk {name}")
    check(r.screenshot(control/"call.png")==refs["call"],"Changed original bubble")
    check(r.read_trace(control)==r.read_trace(trial),"Changed opening, combat or menu timeline")
    verify_buffers(trial)
    for key in ("hand_axe","tomahawk","remaining"):
        with Image.open(control/f"{key}.png") as a,Image.open(trial/f"{key}.png") as b:
            # In a combined build, the upper-left actor panel can be English.
            # Keep the WP panel and command text, ignoring the blinking cursor.
            for box in ((176,0,256,29),(24,27,120,67)):
                def mask(im):
                    return bytes({(222,222,222):1,(24,24,24):2}.get(c,0)
                                 for c in im.convert("RGB").crop(box).getdata())
                check(mask(a)==mask(b),f"Changed cost, WP or command on {key}")
    pixels = {}
    for key in ("call","list","technique"):
        with Image.open(control/f"{key}.png") as a,Image.open(trial/f"{key}.png") as b:
            pixels[key] = compare(a.convert("RGB"),b.convert("RGB"),key)
    return dict(combat=len(ability.COMBAT),skill=56,pixels=pixels)


def gallery(root):
    root = Path(root)
    markup = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tomahawk in battle and in the technique menu</title>
<style>body{background:#101925;color:#ebf3f9;font:16px/1.5 system-ui;max-width:1152px;margin:auto;padding:1rem}
h1,h2{color:#ffda92}img{width:100%;image-rendering:pixelated;display:block}small{color:#b9d6cd}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}@media(max-width:860px){section{display:block}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · JULIAN’S OPENING</small><h1>Ellen’s Tomahawk</h1>
<p>Follow Ellen’s attack from the first command list to the technique menu after the battle.</p>"""]
    for key,title in (("tomahawk","Selecting Tomahawk · 1/10 WP"),
                      ("call","Calling the attack · 256 × 224"),
                      ("damage","The fairy takes 81 damage"),
                      ("remaining","Next turn · 1/9 WP"),
                      ("list","Technique list · 512 × 448"),
                      ("technique","Tomahawk and its two-line description")):
        markup.append(f"<h2>{title}</h2><section>")
        for side,label in (("control","Commands preview"),("trial","English trial")):
            data = base64.b64encode((root/side/f"{key}.png").read_bytes()).decode()
            markup.append(f'<div>{label}<img alt="{label} · {title}" src="data:image/png;base64,{data}"></div>')
        markup.append("</section>")
    markup.append("</body></html>")
    (r.WORK/"tomahawk.html").write_text("\n".join(markup),encoding="utf-8")


def run(root,baseline,image):
    root = Path(root)
    check(r.sha(baseline)==COMMANDS,"Expected the Commands control")
    root.mkdir(exist_ok=True,parents=True)
    capture(root/"control",baseline)
    capture(root/"trial",image)
    report = verify(root,image)
    gallery(root)
    return report


if __name__=="__main__":
    from . import command_preview
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="tomahawk-"))
    print(root,flush=True)
    image = command_preview.builds()[1][1]
    print(json.dumps(run(root,image,apply(image)),indent=2))
