"""Bold technique rows for the first two rounds of Julian's opening battle."""
import base64
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image

from . import ability, batch, battle_weapons as weapons, latin, regression as r
from .remaster import check

HOOK = 0x23813
CODE = 0x3FE600
TECHNIQUES = (
    (0xFD2856,0x3FE700,4,"Parry"),
    (0xFD286A,0x3FE820,5,"Artful Slash"),
    (0xFD28EC,0x3FE980,5,"Demilune"),
    (0xFD29F0,0x3FEAE0,5,"Tomahawk"),
)


def assemble():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/"link").write_text("[objects]\ntech.o\n")
        subprocess.run(["wla-65816","-o","tech.o",r.ROOT/"asm/battle_techniques.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","tech.bin"],cwd=tmp,check=True)
        code = (folder/"tech.bin").read_bytes()
    check(code[0x640:0x644]==bytes.fromhex("08 c2 20 48") and not any(code[256:0x640])
          and len(code)<=0x700,"Technique code overflow")
    return code


def bow():
    pixels = bow_points()
    data = bytearray(weapons.pattern("Hunting",4))
    for x,y in pixels:
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(0,0)):
            i,j = x+dx,y+dy
            check(0<=i<64 and 0<=j<16,"Clipped Bow")
            pos = 144*(j//8)+16*(1+i//8)+2*(j%8)
            bit = 128>>(i%8)
            data[pos] |= bit
            if (i,j) in pixels:
                data[pos+1] &= ~bit
            else:
                data[pos+1] |= bit
    return bytes(data)


def bow_points():
    # The stock panel provides 64 aligned pixels. Leave two clear columns
    # between the words instead of the normal five, keeping every ink pixel.
    return {(x+41,y) for x,y in latin.compose("Bow",batch.FONT)[0]}


def edits(image):
    check(image[HOOK-8:HOOK+4]==bytes.fromhex("a5 7a 85 7e 22 40 e1 ff a5 1e 29 ef"),
          "Changed battle command draw")
    check(image[0x3D28EC:0x3D28F6]==bytes.fromhex("d8 a1 aa e5 ae 50 50 50 50 50"),
          "Changed Demilune glyph boundaries")
    code = assemble()
    chunks = [(CODE,code[:256]),(0x3FEC40,code[0x640:]),(0x3FED00,bow())]
    for _,dest,cells,name in TECHNIQUES:
        chunks.append((dest,weapons.pattern(name,cells)))
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Technique storage occupied")
    return [(0x2380b,bytes.fromhex("22 40 ec ff")),(HOOK,bytes.fromhex("22 00 e6 ff")),*chunks]


def apply(image):
    result = bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)] = data
    digest = sum(result)&65535
    struct.pack_into("<HH",result,0xFFDC,digest^65535,digest)
    return bytes(result)


def capture(root,image):
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power-on fixture")
    root.mkdir()
    (root/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=root) as private:
        target = Path(private)/"battle.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(root),RS_POWER=str(r.POWER),
                   RS_BATTLE="1",RS_SYNC_OPENING="1",RS_ABILITY="1",RS_LAST="12365",
                   RS_WINDOWS=str(r.TEST/"battle_techniques.lua"))
        with (root/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=200",target,r.TEST/"opening.lua"],
                                    cwd=private,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=220)
        check(result.returncode==0 and target.read_bytes()==image,f"Technique replay failed in {root}")
    (root/"sha256.txt").write_text(r.sha(image)+"\n")


MENUS = "36aea6edaaac177906630da023e1cbecc9a5b6eb53f21579c7dd816c83c2b3b5"
# Original right edge and the ordered rows in the English trial.
SCREENS = {
    "khamsin": (112,("Khamsin","Parry","Artful Slash","Demilune")),
    "longsword": (96,("Longsword","Parry")),
    "hand_axe": (112,("Hand Axe","Tomahawk")),
    "tomahawk": (112,("Hand Axe","Tomahawk")),
    "sarah": (96,("Hunting Bow",)),
    "thomas": (96,("Hunting Bow",)),
    "remaining": (112,("Hand Axe","Tomahawk")),
}


def expected_trace():
    # Both turns repeat the first three panels. The first also has two archers.
    first = [line.replace("C2380F","C2380B").replace("C23813","C23817")
             for line in weapons.expected_trace(True)]
    lines = list(first)
    for frame in (10786,10876):
        for i,pc in enumerate(("C2384F","C2380B","C23817")):
            lines.append(f"{frame+i} {pc} FD0498 0 4")
    for line in first:
        t,rest = line.split(" ",1)
        t = int(t)
        lines.append(f"{t+(1687 if t<10500 else 1695)} {rest}")
    return lines


def verify_rows(folder):
    lines = (folder/"staging.tsv").read_text().splitlines()
    patterns = {ptr:weapons.pattern(name,cells) for ptr,_,cells,name in TECHNIQUES}
    patterns[0xFD0498] = bow()
    for (_,_,cells,name),(_,_,rows) in zip(weapons.NAMES,weapons.ROWS):
        patterns[rows[0][0]] = weapons.pattern(name,cells)
    calls = [int(line.split()[2],16) for line in lines if " C23817 " in line]
    for i,ptr in enumerate(calls,1):
        before,after = [(folder/f"{i:02d}-{pc}.bin").read_bytes() for pc in ("c2380b","c23817")]
        weapons.verify_staging(before,after,patterns[ptr])
    return len(calls)


def lettering(name):
    if name=="Hunting Bow":
        return set(latin.compose("Hunting",batch.FONT)[0])|bow_points()
    return set(latin.compose(name,batch.FONT)[0])


def verify_screen(key,control,trial):
    check(control.size==trial.size==(256,224),"Wrong battle screen dimensions")
    white,black = (222,222,222),(24,24,24)
    right,names = SCREENS[key]
    bottom = 31+len(names)*16
    counts = {}
    for i,name in enumerate(names):
        top = 31+16*i
        points = lettering(name)
        outline = {(x+a,y+b) for x,y in points for a,b in ((0,-1),(0,1),(-1,0),(1,0))}-points
        for color,want in ((white,points),(black,outline)):
            seen = {(x-32,y-top) for x in range(30,right) for y in range(top,top+16)
                    if trial.getpixel((x,y))==color}
            check(seen==want,f"Wrong {name} lettering or outline in {key}")
        counts[name] = len(points)
    # Compare opaque lettering, outlines and borders. Scenery moves behind
    # the translucent panel interiors. The cursor can blink off independently.
    first = 31 if names==("Hunting Bow",) else 47
    palette = {white:1,black:2}
    for y in range(bottom+4):
        for x in range(256):
            if 30<=x<right and first<=y<bottom:
                continue
            a,b = control.getpixel((x,y)),trial.getpixel((x,y))
            check(palette.get(a)==palette.get(b),f"Changed frame, speaker, cost or WP on {key}")
    row = 52 if key in ("tomahawk","remaining") else 36
    check(all(row<=y<row+8 for x in range(6,21) for y in range(30,bottom+4)
              if trial.getpixel((x,y))==(247,247,214)),f"Wrong cursor row on {key}")
    return counts


def verify(root,image):
    root = Path(root)
    control,trial = root/"control",root/"trial"
    refs = json.loads((r.TEST/"tomahawk.json").read_text())
    for folder,digest in ((control,MENUS),(trial,r.sha(image))):
        check((folder/"sha256.txt").read_text().strip()==digest,"Technique replay image changed")
        rows = r.read_trace(folder)
        check(rows[-1]==(12365,"done","0"),"Incomplete battle replay")
        ability.verify_combat(rows)
        check((folder/"staging.tsv").read_text().splitlines()==expected_trace(),
              "Changed panel timing, width, row or command pointer")
        for key in ("wolf","fairy","call","throw","damage"):
            check(r.screenshot(folder/f"{key}.png")==refs[key],f"Changed Tomahawk {key}")
    count = verify_rows(trial)
    pixels = {}
    for key in SCREENS:
        with Image.open(control/f"{key}.png") as a,Image.open(trial/f"{key}.png") as b:
            pixels.update(verify_screen(key,a.convert("RGB"),b.convert("RGB")))
    return dict(rows=count,combat=len(ability.COMBAT),pixels=pixels)


def gallery(root):
    root = Path(root)
    markup = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>First battle commands</title>
<style>body{background:#101925;color:#ebf3f9;font:16px/1.5 system-ui;max-width:1080px;margin:auto;padding:1rem}
h1,h2{color:#ffda92}img{width:100%;image-rendering:pixelated;display:block}small{color:#b9d6cd}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}@media(max-width:700px){section{display:block}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · JULIAN’S OPENING</small><h1>First battle commands</h1>
<p>The four technique names and the hunting bow use the same Bold font as the weapon names. All panels retain their existing sizes.</p>"""]
    examples = (("khamsin","Khamsin · Parry, Artful Slash and Demilune"),
                ("longsword","Longsword · Parry in the narrower panel"),
                ("hand_axe","Ellen’s normal attack · 0/10 WP"),
                ("tomahawk","Tomahawk selected · 1/10 WP"),
                ("sarah","Sarah · Hunting Bow"),
                ("thomas","Thomas · Hunting Bow"),
                ("call","The separate spoken attack name remains in Japanese"),
                ("damage","The fairy takes 81 damage"),
                ("remaining","Next turn · 1/9 WP"))
    for key,title in examples:
        markup.append(f"<h2>{title}</h2><section>")
        for side,label in (("control","Menus preview"),("trial","Command trial")):
            data = base64.b64encode((root/side/f"{key}.png").read_bytes()).decode()
            markup.append(f'<div>{label}<img alt="{label} · {title}" src="data:image/png;base64,{data}"></div>')
        markup.append("</section>")
    markup.append("</body></html>")
    (r.WORK/"battle-techniques.html").write_text("\n".join(markup),encoding="utf-8")


def run(root,baseline,image):
    root = Path(root)
    root.mkdir(exist_ok=True)
    check(r.sha(baseline)==MENUS,"Expected frozen Menus baseline")
    capture(root/"control",baseline)
    capture(root/"trial",image)
    report = verify(root,image)
    gallery(root)
    return report


if __name__=="__main__":
    from . import shop_prompts
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="battle-techniques-"))
    print(root,flush=True)
    baseline = shop_prompts.build(weapons=True)[1]
    print(json.dumps(run(root,baseline,apply(baseline)),indent=2))
