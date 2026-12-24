"""Private battle weapon-name prototype for the expanded preview."""
import base64
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image

from . import ability, batch, item_fields, latin, plus, regression as r
from .remaster import check

WIDTH,DRAW = 0x2384B,0x2380F
CODE = 0x3FE100
NAMES = (("khamsin",255,5,"Khamsin"),("longsword",8,4,"Longsword"),("hand_axe",30,4,"Hand Axe"))


def assemble():
    src = r.ROOT/"asm"/"battle_weapons.asm"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/"link").write_text("[objects]\nweapon.o\n")
        subprocess.run(["wla-65816","-o","weapon.o",src],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","weapon.bin"],cwd=tmp,check=True)
        code = (folder/"weapon.bin").read_bytes()
    check(code[:4]==bytes.fromhex("22 85 b5 fe") and code[64:68]==bytes.fromhex("08 c2 20 48")
          and len(code)<=256,"Incorrect weapon code layout")
    return code


def pattern(text,cells):
    """Two tile rows in the native command panel's 2bpp order."""
    pixels,width = latin.compose(text,batch.FONT)
    span = {4:64,5:80}[cells]
    check(width<=span,"Weapon name does not fit the selected field")
    outline = {(x+i,y+j) for x,y in pixels for i,j in ((1,0),(-1,0),(0,1),(0,-1))}
    check(all(0<=x<span and 0<=y<16 for x,y in outline),"Clipped weapon outline")
    data = bytearray(span*4)
    for y in range(16):
        for x in range(span):
            value = 1 if (x,y) in pixels else 3 if (x,y) in outline else 2*((x+y)&1)
            pos = y//8*span*2+x//8*16+y%8*2
            for i in (0,1):
                data[pos+i] |= ((value>>i)&1)<<(7-x%8)
    edge = bytes.fromhex("fc 85 fc 86")*4
    return edge+data[:2*span]+edge+data[2*span:]


def edits(image):
    check(len(image)==0x400000 and image[0x17E5E9:0x17E5EF]==bytes.fromhex("50 00 70 00 90 00"),
          "Changed battle panel layout")
    check(all(image[ptr:ptr+8]==bytes.fromhex(raw) for ptr,raw in
              ((0x3D0A78,"87a28de5ae505050"),(0x3D02C0,"211f21a650505050"),(0x3D0370,"20b3223450505050"))),
          "Changed battle weapon record")
    check(image[WIDTH:WIDTH+4]==bytes.fromhex("22 85 b5 fe"),"Changed battle width call")
    check(image[DRAW:DRAW+4]==bytes.fromhex("22 da aa fe"),"Changed battle draw call")
    chunks = [(CODE,assemble())]
    for dest,(_,_,cells,name) in zip((0x3fe200,0x3fe360,0x3fe480),NAMES):
        chunks.append((dest,pattern(name,cells)))
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==bytes([255])*len(data),"Battle trial storage occupied")
    return [(WIDTH,bytes.fromhex("22 00 e1 ff")),(DRAW,bytes.fromhex("22 40 e1 ff")),*chunks]


def apply(image):
    result = bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)] = data
    result[0xFFDC:0xFFE0] = bytes.fromhex("ff ff 00 00")
    digest = sum(result)&65535
    struct.pack_into("<HH",result,0xFFDC,digest^65535,digest)
    return bytes(result)


def capture(root,image):
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed initial state")
    root.mkdir()
    (root/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=root) as private:
        target = Path(private)/"battle.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(root),RS_POWER=str(r.POWER),
                   RS_BATTLE="1",RS_SYNC_OPENING="1",RS_ABILITY="1",RS_LAST="12365",
                   RS_WINDOWS=str(r.TEST/"battle_weapons.lua"))
        with (root/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=200",target,r.TEST/"opening.lua"],
                                    cwd=private,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=220)
        check(result.returncode==0 and target.read_bytes()==image,f"Battle replay failed in {root}")
    (root/"sha256.txt").write_text(r.sha(image)+"\n")


# Measurement tick, stock widths and completion tick for each row, in order.
ROWS = (
    (10487,10489,((0xFD0A78,5,10490),(0xFD2856,3,10491),(0xFD286A,5,10492),(0xFD28EC,5,10493))),
    (10561,10562,((0xFD02C0,2,10562),(0xFD2856,3,10563))),
    (10651,10652,((0xFD0370,2,10653),(0xFD29F0,5,10654))),
)


def expected_trace(english):
    lines = []
    for (_,_,cells,_),(measure,start,rows) in zip(NAMES,ROWS):
        widths = [w for _,w,_ in rows]
        if english:
            widths[0] = cells
        for i,(ptr,_,_) in enumerate(rows):
            lines.append(f"{measure} C2384F {ptr:06X} {i} {widths[i]}")
        for i,(ptr,_,end) in enumerate(rows):
            lines.append(f"{start} C2380F {ptr:06X} {i} {max(widths)}")
            lines.append(f"{end} C23813 {ptr:06X} {i} {max(widths)}")
            start = end
    return lines


def verify_staging(before,after,data):
    check(len(before)==len(after)==1024,"Incomplete battle tile dump")
    expected = bytearray(before)
    half = len(data)//2
    for i,pos in enumerate((0x30,0x230)):
        expected[pos:pos+half] = data[half*i:half*(i+1)]
    check(after==expected,"Unexpected battle tile or neighboring WRAM write")


def verify_pixels(control,trial,name,right,old_right,rows):
    check(trial.size==(256,224),"Wrong command resolution")
    black,white = (24,24,24),(222,222,222)
    for x in (24,right):
        for y in range(33,45):
            check([trial.getpixel((x+i,y)) for i in range(6)]==[black]+[white]*4+[black],
                  f"Wrong {name} border")
    def ink(im,start,end,y,height):
        return {(x,j) for x in range(start,end) for j in range(y,y+height)
                if im.getpixel((x,j))==white}
    points,width = latin.compose(name,batch.FONT)
    expected = {(32+x,31+y) for x,y in points}
    check(ink(trial,30,right,31,16)==expected,f"Changed {name} lettering")
    for x,y in expected:
        for pt in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            check(pt in expected or trial.getpixel(pt)==black,f"Missing {name} outline")
    check(ink(control,30,old_right,47,16*(rows-1))==ink(trial,30,right,47,16*(rows-1)),
          f"Changed technique under {name}")
    return dict(original=old_right-30,interior=right-30,outlined=width,pixels=len(expected))


def verify(root,image):
    root = Path(root)
    control,trial = root/"control",root/"trial"
    check((trial/"sha256.txt").read_text().strip()==r.sha(image),"Weapon trial image changed")
    for folder in (control,trial):
        ability.verify_combat(r.read_trace(folder))
        check((folder/"panels.tsv").read_text().splitlines()==expected_trace(folder==trial),
              f"Changed weapon measurement, staging or timing in {folder}")
    result = {}
    for (key,slot,cells,name),(_,_,old_right,_),(_,_,rows) in zip(NAMES,item_fields.BATTLE,ROWS):
        ptr = rows[0][0]
        data = pattern(name,cells)
        verify_staging(*[(trial/f"{ptr:06x}-{pc}.bin").read_bytes() for pc in ("c2380f","c23813")],data)
        right = 32+16*max([cells]+[w for _,w,_ in rows[1:]])
        with Image.open(control/f"{key}.png") as a,Image.open(trial/f"{key}.png") as b:
            original = a.convert("RGB")
            item_fields.battle_row(original,image,slot,old_right)
            result[name] = verify_pixels(original,b.convert("RGB"),name,right,old_right,len(rows))
    return result


def gallery(root):
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Battle weapon names</title>
<style>body{background:#101925;color:#ebf3f9;font:16px/1.5 system-ui;max-width:1080px;margin:auto;padding:1rem}
h1,h2{color:#ffda92}img{width:100%;image-rendering:pixelated;display:block}small{color:#b9d6cd}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}@media(max-width:700px){section{display:block}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · FIRST BATTLE</small><h1>Weapon names in Bold</h1>
<p>Longsword gains 16 pixels. The techniques beneath Khamsin and Hand Axe already give their panels sufficient room.</p>"""]
    for key,title in (("khamsin","Khamsin · 82 px"),("longsword","Longsword · 50 → 66 px"),
                      ("hand_axe","Hand Axe · 82 px"),("tomahawk","Selecting Tomahawk")):
        html.append(f"<h2>{title}</h2><section>")
        for folder,label in (("control","Original weapon name"),("trial","Bold")):
            data = base64.b64encode((root/folder/f"{key}.png").read_bytes()).decode()
            html.append(f'<div>{label}<img alt="{title} {label}" src="data:image/png;base64,{data}"></div>')
        html.append("</section>")
    html.append("</body></html>")
    (r.WORK/"battle-weapons.html").write_text("\n".join(html),encoding="utf-8")


def run(root,baseline,image):
    root = Path(root)
    root.mkdir(exist_ok=True)
    capture(root/"control",baseline)
    capture(root/"trial",image)
    result = verify(root,image)
    gallery(root)
    return result


if __name__=="__main__":
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="battle-weapons-"))
    print(root,flush=True)
    baseline = plus.build(expanded=True)[1]
    print(json.dumps(run(root,baseline,apply(baseline)),indent=2))
