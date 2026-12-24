"""Probe the native battle feedback for Eye Gouge, confusion and both Miss paths."""
import argparse
import base64
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from . import battle, popup_english as en, popup_oam as oam, regression as r
from .remaster import check

# Keep the exact length and position of each independent record.
RECORDS = ((0x22FA26,26,0x6D),(0x22FA40,19,0x6F),(0x22F773,26,0x8F))


def artwork():
    # BL / IN / D, with the line breaks between separately bouncing objects.
    strokes = set()
    for x,rows in [(1,(6,5,6,5,5,6)),(5,(4,4,4,4,4,7)),(9,(1,)*6),
                   (11,(9,13,13,11,11,9)),(16,(14,9,9,9,9,14))]:
        width = max(rows).bit_length()
        strokes.update((x+i,y) for y,row in enumerate(rows,1)
                       for i in range(width) if row&(1<<(width-i-1)))

    def color(x,y):
        if (x,y) in strokes:
            return 3 if y>=(6 if 8<=x<16 else 2) else 1
        if y>=(6 if 8<=x<16 else 3) and any((x+i,y-1) in strokes for i in (-1,0,1)):
            return 7
        return 0

    return [bytes(sum((color(start+i,y)>>p&1)<<(7-i) for i in range(8))
                  for p in range(3) for y in range(8)) for start in (0,8,16)]


def build(rom):
    """Overlay only the three blind glyphs on the isolated English popup trial."""
    trial = bytearray(en.build(rom))
    for (start,size,_),raw in zip(RECORDS,artwork()):
        entry = bytes((0,24))+en.compress(raw)
        check(len(entry)==size,"Changed record size")
        trial[start:start+size] = entry
    checksum = sum(trial)&65535
    struct.pack_into("<HH",trial,0xFFDC,checksum^65535,checksum)
    return bytes(trial)


CASES = ("blind","english","confuse","alternate")


def capture(root,case,image,*,checkpoint=None):
    folder = root/case
    folder.mkdir()
    with tempfile.TemporaryDirectory(dir=folder) as private:
        target = Path(private)/"test.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(folder),RS_STATE=str(checkpoint or root/"12400.mss"),RS_CASE=case)
        with (folder/"run.log").open("w") as output:
            run = subprocess.run([r.MESEN,"--testrunner","--timeout=90",target,r.TEST/"popup_status.lua"],
                                 env=env,cwd=private,stdout=output,stderr=subprocess.STDOUT,timeout=105)
        check(run.returncode==0 and target.read_bytes()==image,f"Replay failed in {folder}")


def frames(case):
    result = list(range(12722,12765))
    if case!="alternate":
        result.extend(range(12907,12945))
        result.extend(range(12954,12995))
    if case=="confuse":
        result.extend(range(13020,13073))
    return result


def runs(case):
    # First OAM tick and upper-left object IDs. The preceding layout read uses
    # the upper-left ID plus one 8x8 tile to reach the visible kana or number.
    yield 12728 if case=="alternate" else 12729,(0x64,0x66)
    if case in ("blind","english"):
        yield 12912,(0x44,0x62)
        yield 12959,(0x6C,0x6E,0x8E)
    elif case=="confuse":
        yield 13030,(0x48,0x62)


def check_trace(case,rows):
    check(case in CASES,"Unknown status diagnostic")
    stop = {"confuse":13072,"alternate":12768}.get(case,12996)
    check(rows[-1:]==[f"{stop} done"],"Incomplete replay")
    selectors = [line for line in rows if " layout " in line]
    expected = []
    for first,objects in runs(case):
        if objects[0]<0x64:
            continue  # Damage digits are outside the layout observer.
        for t in range(first-1,first+30):
            for tile in objects:
                index = {0x64:0x1A,0x66:0x1B,0x6C:0x1E,0x6E:0x1F,0x8E:0x27}[tile]
                expected.append(f"{t} layout {0xE8C9C2+index*4:06X} {index:02X}")
    check(selectors==expected,"Unexpected layout assignments")
    if case=="alternate":
        checks = ["12718 flags B6FF 80 40","12718 call C1B8FC 40 02"]
    elif case=="confuse":
        checks = ["12773 skill 1545 01 84 81","12822 chance 1D 00","12822 call C2C6B5 0A 0A",
                  "12822 call C2A061 03 03","12822 status A11A 01","13067 flags B7D5 01 01"]
    else:
        checks = ["12773 skill 1545 01 97 81","12821 call C2C6AD 08 05","12821 call C2A061 80 80",
                  "12821 status A0B9 80","12949 flags B7D5 21 21","12949 call C1B96D 21 05"]
    check(all(line in rows for line in checks),"Missing skill, status or display path")
    check(sum(" chance " in line for line in rows)==int(case=="confuse"),"Unexpected roll override")
    check(sum(" skill " in line for line in rows)==int(case!="alternate"),"Unexpected skill override")
    if case!="alternate":
        check("12719 call C1B8FC 80 02" in rows,"Native Miss handler changed")
    calls = [line.split()[3] for line in rows if " call C1B9EE " in line]
    digits = {"alternate":[],"confuse":["00","00","04","09"]}.get(case,
              ["00","00","02","09","0E","0F","17"])
    check(calls==["0A","0B"]+digits,"Unexpected popup sequence")


def changed_tiles():
    raw = en.replacements()
    raw.update({tile:art for (_,_,tile),art in zip(RECORDS,artwork())})
    return {i:battle.expand(bytes((0,24))+t) for i,t in raw.items()}


def compare(t,jp,trial,tiles):
    expected = bytearray(jp)
    for first in (12726,12909,12956):
        if first<=t<first+35:
            for index,tile in tiles.items():
                # The third kana loads in the following transfer.
                if index==0x8F and t==first:
                    continue
                pos = 1056+index*32
                expected[pos:pos+32] = tile
    check(trial==expected,f"Unexpected memory change at tick {t}")


def state(case,t,data):
    check(len(data)==9248,"Expected full OAM, CGRAM and 8 KiB video capture")
    sprites = [entry for entry in oam.objects(data[:544]) if entry[4]==0x3A and entry[2]<224]
    predicted = next((ids for first,ids in runs(case) if first<=t<first+31),())
    check(tuple(s[3] for s in sprites)==predicted,f"Unexpected {case} objects at {t}")
    check(all(slot==17+i and size==0 for i,(slot,_,_,_,_,size) in enumerate(sprites)),
          "Changed popup priority or size")
    if not sprites:
        return {}
    check(struct.unpack_from("<7H",data,962)==tuple(v*0x421 for v in (31,29,27,25,23,21,0)),
          "Popup palette changed")
    pattern = {}
    for _,x,y,base,_,_ in sprites:
        for col in range(2):
            start = 1056+(base+col)*32
            for index,value in enumerate(battle.pixels(data[start:start+32])):
                if value:
                    point = (x+8*col+index%8,y+index//8)
                    check(0<=point[0]<256 and 0<=point[1]<224,"Clipped battle popup")
                    pattern.setdefault(point,(battle.GRAY[value],)*3)
    check(pattern,"Empty label")
    return pattern


SETTLED = {
    "blind": (12984,"439720f8a464a5a154e0d8533fb0724c2c17e11e58d9687ce2a511f433c969e6"),
    "english": (12984,"6e927a6ba4b58a32f970779b0a0187f45381a2fad1b12ad3aa928e2cd232d76c"),
    "confuse": (13048,"731f226d3ebf83e6048a577d1429199a9582d4f2e37bef7566408c14af57de9e"),
    "alternate": (12751,"cc3366a819159744f74e1dee2efa93b377af69bcb413a053279fa5e26a205f42"),
}


def verify(root,rom):
    from PIL import Image
    replacements = changed_tiles()
    for case in CASES:
        folder = root/case
        rows = (folder/"status.tsv").read_text().splitlines()
        check_trace(case,rows)
        if case=="english":
            check((root/"blind"/"status.tsv").read_text().splitlines()==rows,"Combat timing changed")
        poses = {}
        for t in frames(case):
            data = (folder/f"{t}.bin").read_bytes()
            poses[t] = state(case,t,data)
            if case=="english":
                compare(t,(root/"blind"/f"{t}.bin").read_bytes(),data,replacements)
            if case=="blind" and 12959<=t<=12989:
                for (tile,_),(_,_,index) in zip(en.candidate_tiles(rom),RECORDS):
                    start = 1056+32*index
                    check(data[start:start+32]==tile,"Blind tile does not match source")
        tick,key = SETTLED[case]
        check(battle.visual_key(poses[tick])==key,f"Changed {case} artwork")
        for first,_ in runs(case):
            # A rendered screen can repeat for one or two ticks. Require a
            # compatible hardware pose for every interior screenshot.
            for t in range(first+3,first+32):
                with Image.open(folder/f"{t}.png") as png:
                    check(png.size==(256,224) and png.format=="PNG","Invalid capture")
                    screen = png.convert("RGB")
                check(any(all(screen.getpixel(k)==v for k,v in poses[t-delay].items())
                          for delay in (1,2,3) if poses[t-delay]),f"Missing {case} pixels at {t}")


def gallery(root):
    html = ["""<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Battle effects · Eye Gouge and Id Break</title><style>
body{margin:3em auto;padding:0 1em;max-width:1080px;background:#101819;color:#edf3ec;font:17px/1.5 system-ui}
h1,h2{line-height:1.2;color:#ffdc97}p{max-width:75ch}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}figcaption,small{color:#b9d6ca}
@media(max-width:680px){section{grid-template-columns:1fr}}
</style><body><small>ROMANCING SaGa 3 · MESEN · CONTROLLED BATTLE TESTS</small>
<h1>Battle effects</h1><p>Each test starts at the same point in the opening fight. These captures
come from temporary test cartridges. The skill tests replace a queued basic action.</p>"""]
    cards = [
        ("Blind","Eye Gouge dealt 29 damage and triggered the label below the fairy. The combat code chose the effect.",
         [("blind",12984,"Japanese · ダーク"),("english",12984,"English trial · BLIND")]),
        ("Damage and confusion","The Id Break test controlled the chance roll. The game applied confusion level 1 and drew 49 damage. No separate confusion word appeared in this action.",
         [("blind",12936,"Eye Gouge · 29 damage"),("confuse",13048,"Id Break · 49 damage")]),
        ("Two paths to Miss","Changing only the display flags reached the same Japanese artwork one tick earlier. The second image does not establish a successful evasion.",
         [("blind",12752,"Original flags 80"),("alternate",12751,"Display test 40")])]
    for title,caption,images in cards:
        html.append(f"<h2>{title}</h2><p>{caption}</p><section>")
        for case,t,label in images:
            image = base64.b64encode((root/case/f"{t}.png").read_bytes()).decode("ascii")
            html.append(f'<figure><img alt="{label}" src="data:image/png;base64,{image}">'
                        f'<figcaption>{label} · tick {t}</figcaption></figure>')
        html.append("</section>")
    (r.WORK/"popup-status.html").write_text("\n".join(html)+"</body></html>",encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path,help="Check a saved set of four replays offline")
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="popup-status-",dir=r.WORK))
    print(root,flush=True)
    rom = r.rom_bytes()
    if not args.recheck:
        oam.capture(root,rom,"popup_checkpoint.lua")
        for case in CASES:
            capture(root,case,build(rom) if case=="english" else rom)
    verify(root,rom)
    gallery(root)
    print("PASS four battle diagnostics. Open work/popup-status.html")


if __name__=="__main__":
    main()
