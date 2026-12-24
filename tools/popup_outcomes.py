"""Replay real evasion outcomes, status icons, and confusion levels."""
import argparse
import base64
from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
import tempfile

from . import battle, popup_status, popup_oam as oam, regression as r
from .remaster import check


@dataclass(frozen=True)
class Trial:
    first: int
    last: int
    action: int = None
    level: int = None


CASES = {
    "control": Trial(11038,11088),
    "equipped": Trial(11006,11066),
    "learn": Trial(11000,11114),
    "slash": Trial(12906,13000,0x11),
    "english": Trial(12906,13000,0x11),
    "sleep": Trial(11160,11345,0x7C),
    "paralysis": Trial(11068,11130,0x37),
    "heart": Trial(11206,11268,0x92),
    "stone": Trial(11186,11230,0x94),
    "death": Trial(11144,11189,0x8D),
    "poison": Trial(11203,11262,0xA2),
    "mist_en": Trial(11203,11262,0xA2),
    "mesmerize2": Trial(11245,11290,0x51,1),
    "mesmerize3": Trial(11245,11290,0x51,2),
    "mesmerize": Trial(11245,11290,0x51),
    "level2": Trial(13018,13070,0x84,1),
    "level3": Trial(13018,13070,0x84,2),
    "cap": Trial(13018,13070,0x84,3),
}


def capture(root,case,rom):
    folder = root/case
    folder.mkdir()
    spec = CASES[case]
    state = root/("10600.mss" if spec.first<12000 else "12400.mss")
    with tempfile.TemporaryDirectory(dir=folder) as private:
        target = Path(private)/"test.sfc"
        image = popup_status.build(rom) if case in ("english","mist_en") else rom
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(folder),RS_STATE=str(state),RS_CASE=case,
                   RS_FIRST=str(spec.first),RS_LAST=str(spec.last))
        if spec.action is not None:
            env["RS_ACTION"] = str(spec.action)
        if spec.level is not None:
            env["RS_LEVEL"] = str(spec.level)
        with (folder/"run.log").open("w") as output:
            run = subprocess.run([r.MESEN,"--testrunner","--timeout=90",target,r.TEST/"popup_outcomes.lua"],
                                 env=env,cwd=private,stdout=output,stderr=subprocess.STDOUT,timeout=105)
        check(run.returncode==0 and target.read_bytes()==image,f"Replay failed in {folder}")


# Result bytes for the party member, separately from flags that draw numbers
# and words. Higher confusion levels use the low bits of byte 2286.
STATUS = {
    "control": (2,0), "sleep": (0x11,0), "paralysis": (0x21,0), "heart": (0,4),
    "stone": (0x40,0), "death": (0x81,0), "poison": (0,0x40), "mist_en": (0,0x40),
    "mesmerize": (0,1), "mesmerize2": (0,2), "mesmerize3": (0,3),
}
# Icon family, OAM slot, attribute and observed upper-left tile IDs.
ICONS = {
    "learn": (17,0x34,{6,8}),
    "sleep": (2,0x20,{0,2,4}),
    "paralysis": (2,0x20,{0x20,0x22,0x24}),
    "heart": (2,0x28,{0x0A,0x0C,0x0E}),
    "mesmerize": (2,0x28,{0x20,0x22,0x24}),
}
# Windows for each 31-tick word or number. All listed objects are small.
POPUPS = {
    "control": [(11051,(0x66,0x68,0x6A))],
    "slash": [(12917,(0x64,0x66)),(12963,(0x42,0x4E,0x62))],
    "poison": [(11215,(0x64,0x66,0x64,0x66))],
    "level2": [(13030,(0x48,0x62))],
}
FAMILY = {"english":"slash","mist_en":"poison","mesmerize2":"mesmerize",
          "mesmerize3":"mesmerize","level3":"level2","cap":"level2"}


def verify_trace(case,rows):
    spec = CASES[case]
    kind = FAMILY.get(case,case)
    # Seed the action or equipped skill before combat. No result substitutions.
    enemy = spec.first<12000
    seeds = ["10601 seed 22BE FF E8"] if case=="equipped" else []
    if spec.action is not None:
        seeds.append(("10955 seed 15AE 4E " if enemy else "12773 seed 1545 01 ")+f"{spec.action:02X}")
    if spec.level:
        seeds.append(("10955 seed 2286 00 " if enemy else "12773 seed 2086 00 ")+f"{spec.level:02X}")
    check([row for row in rows if " seed " in row]==seeds,"Unexpected combat inputs")
    expected = {
        "control":["11002 evade E8","11002 roll 24 24","11003 write 9FAF 0F28 10"],
        "equipped":["11002 evade E8","11002 slot 22BE","11002 result 0400"],
        "learn":["11002 evade E8","11002 roll 24 00","11050 slot 22BA","11050 result 0400"],
        "slash":["12821 write C831 0F28 40","12821 write 9AFB 0F28 41"],
        "level2":["12822 threshold 1D 00"],
    }
    check(all(row in rows for row in expected.get(kind,[])),"Missing outcome transition")
    check(sum(" threshold " in row for row in rows)==int(kind=="level2"),"Unexpected threshold")
    check(sum(" result " in row for row in rows)==int(kind in ("learn","equipped")),"Unexpected evasion")
    flags = [row.split()[2:] for row in rows if " flags " in row]
    # The extended sleep window includes damage on the next character.
    passes = {"control":[16],"slash":[128,65],"sleep":[0,1],"level2":[128,1]}.get(kind,[0])
    check(flags==[[pc,f"{v:02X}"] for v in passes
                  for pc in ("B6FF","B732","B73C","B76F","B7A2","B7D5")],"Changed display flags")
    glyphs = [int(row.split()[2],16) for row in rows if " glyph " in row]
    check(glyphs=={"control":[11,12,13],"slash":[10,11,10,11,0,1,7,9],"sleep":[0,0,5,0],
                   "level2":[10,11,0,0,4,9],"poison":[10,11,10,11]}.get(kind,[]),"Unexpected glyphs")
    if kind=="level2":
        writes = [row for row in rows if " write A11A 2086 " in row]
        check(writes==([] if case=="cap" else [f"12822 write A11A 2086 {spec.level+1:02X}"]),
              "Unexpected confusion increment")
    slots = (0xE8 if case=="learn" else 255,0xE8 if case=="equipped" else 255)
    enemy_level = min(3,spec.level+1) if kind=="level2" else 0
    final = (*slots,*STATUS.get(case,(0,0)),enemy_level)
    check(rows[-1:]==[f"{spec.last} final "+" ".join(f"{v:02X}" for v in final)],"Changed final state")


def rgb(word):
    return tuple((v<<3)|(v>>2) for v in [(word>>s)&31 for s in (0,5,10)])


def sprite(data,obj,pattern):
    """Compose one unflipped 16×16 OBJ, using the first opaque pixel in OAM order."""
    _,left,top,index,attr,large = obj
    check(not large and not attr&0xC1,"Unexpected sprite properties")
    palette = 544+32*(8+((attr>>1)&7))
    for tile in (index,index+1,index+16,index+17):
        start = 1056+tile*32
        x0 = left+8*((tile-index)&1)
        y0 = top+8*((tile-index)//16)
        for j,color in enumerate(battle.pixels(data[start:start+32])):
            if color:
                pos = palette+2*color
                point = x0+j%8,y0+j//8
                check(0<=point[0]<256 and 0<=point[1]<224,"Clipped icon or label")
                pattern.setdefault(point,rgb(data[pos]|data[pos+1]<<8))


def frame(kind,t,data,rom):
    check(len(data)==5152,"Invalid OBJ snapshot")
    entries = list(oam.objects(data[:544]))
    pattern,icon = {},None
    if kind in ICONS:
        slot,attr,ids = ICONS[kind]
        obj = entries[slot]
        if obj[2]<224 and obj[3]<64:
            icon = obj[3]
            check(obj[4]==attr and icon in ids,"Changed icon palette or tile")
            check(data[1056:3104]==rom[0x26F200:0x26FA00],"Changed status graphics block")
            sprite(data,obj,pattern)
    if kind!="sleep":  # This case includes the next attack animation.
        pieces = [entry for entry in entries if entry[2]<224 and entry[4]==0x3A and not entry[5]]
        expected = next((tiles for first,tiles in POPUPS.get(kind,[]) if first<=t<first+31),())
        check(tuple(row[3] for row in pieces)==expected,f"Changed {kind} lettering at {t}")
        for piece in pieces:
            sprite(data,piece,pattern)
    return pattern,icon


def compare(case,t,reference,trial,tiles):
    expected = bytearray(reference)
    ticks = (12914,12960) if case=="english" else (11212,)
    if any(first<=t<first+35 for first in ticks):
        for tile,graphic in tiles.items():
            if tile<128:  # 4 KiB VRAM snapshot
                start = 1056+32*tile
                expected[start:start+32] = graphic
    check(trial==expected,f"Unexpected English memory change at {t}")


def sidestep(root):
    # The learning animation delays the same character movement by 48 ticks.
    positions = []
    for t in range(11006,11067):
        pair = []
        for case,delay in (("equipped",0),("learn",48)):
            raw = (root/case/f"{t+delay}.bin").read_bytes()
            pair.append(list(oam.objects(raw[:544]))[17])
        check(pair[0]==pair[1],f"Different sidesteps at {t}")
        positions.append(pair[0][1])
    check((positions[0],max(positions),positions[-1])==(160,192,160),"Missing sidestep")


def verify(root,rom):
    from PIL import Image
    sidestep(root)
    # These effects change the character sprite itself, outside the icon block.
    for case,t,key in (("stone",11204,"133b0cdac0c6a41af0b071ed779f7e161bb4466efa2c95c27b5abbf65581f3c7"),
                       ("death",11172,"6ff64210844072cf44a4b515cf21170ef4cb85940ccf0bb5768aa9112c01ab33")):
        with Image.open(root/case/f"{t}.png") as screen:
            region = screen.convert("RGB").crop((152,112,216,156))
            check(r.sha(region.tobytes())==key,f"Changed {case} pose")
    tiles = popup_status.changed_tiles()
    for case,spec in CASES.items():
        folder = root/case
        kind = FAMILY.get(case,case)
        trace = (folder/"outcome.tsv").read_text().splitlines()
        verify_trace(case,trace)
        english = case in ("english","mist_en")
        if english:
            check(trace==(root/kind/"outcome.tsv").read_text().splitlines(),"Combat trace changed")
        poses,icons = {},{}
        for t in range(spec.first,spec.last+1):
            data = (folder/f"{t}.bin").read_bytes()
            if english:
                compare(case,t,(root/kind/f"{t}.bin").read_bytes(),data,tiles)
            poses[t],icons[t] = frame(kind,t,data,rom)
        seen = set()
        for t in range(spec.first+1,spec.last+1):
            samples = [k for k in range(t-3,t) if poses.get(k)]
            if not samples:
                continue
            with Image.open(folder/f"{t}.png") as png:
                check(png.size==(256,224) and png.format=="PNG","Invalid battle screenshot")
                screen = png.convert("RGB")
            matches = [k for k in samples if all(screen.getpixel(p)==v for p,v in poses[k].items())]
            if len(samples)==3:
                check(matches,f"Unexpected rendered pixels in {case} at {t}")
            seen.update(icons[k] for k in matches if icons[k] is not None)
        if kind in ICONS:
            check(seen==ICONS[kind][2],f"Incomplete {case} icon frames")


PANELS = (
    ("Feint and evasion",
     "The same enemy uses Feint in all four images. The first test uses the original party. "
     "The next test equips its evasion. For the learning test, only the chance roll changes.",
     (("control",11072,"Original party · Stun"),("equipped",11032,"Evasion equipped · sidestep"),
      ("learn",11041,"Evasion learned · lightbulb"),("learn",11080,"After learning · sidestep"))),
    ("The first swing of Artful Slash",
     "This controlled skill substitution produces Miss before 179 damage on the enemy. "
     "Both the Japanese cartridge and the temporary English trial keep the two results separate.",
     (("slash",12936,"Japanese · first swing"),("english",12936,"English · first swing"),
      ("slash",12984,"Japanese · second swing"),("english",12984,"English · second swing"))),
    ("Two simultaneous misses",
     "Poisonous Mist applied poison to the center character. Two teammates on the right avoided it. "
     "The lettering stays clear of both screen edges.",
     (("poison",11236,"Japanese · two misses"),("mist_en",11236,"English · two misses"))),
    ("Icons above the party",
     "Stars share the same tiles. Blunt Strike uses yellow for paralysis. Mesmerize uses red for confusion at all three levels.",
     (("paralysis",11084,"Paralysis · yellow stars"),("mesmerize3",11255,"Confusion level 3 · red stars"),
      ("sleep",11184,"Sleep · Zs"),("heart",11228,"Gaze · heart"))),
    ("Changes to the character sprite",
     "A different Gaze attack turns the character to stone. Reaper’s Scythe leaves the character down. "
     "The Japanese windows in these frames belong to the next attack.",
     (("stone",11204,"Petrification"),("death",11172,"Incapacitation"))),
    ("Confusion without a separate word",
     "The Id Break tests seed the target’s starting level and control the secondary effect roll. "
     "The game draws the same 49 damage on both transitions.",
     (("level2",13048,"Confusion 1 to 2"),("level3",13048,"Confusion 2 to 3"))),
)


def gallery(root):
    html = ["""<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Combat outcomes · Romancing SaGa 3</title><style>
body{margin:3em auto;padding:0 1em;max-width:1040px;background:#101819;color:#edf3ec;font:17px/1.5 system-ui}
h1,h2{line-height:1.2;color:#ffdc97}h2{margin-top:2em}p{max-width:74ch}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:0}
img{display:block;width:100%;image-rendering:pixelated}figcaption,small{color:#b9d6ca}
@media(max-width:650px){section{grid-template-columns:1fr}}
</style><body><small>ROMANCING SaGa 3 · MESEN · CONTROLLED BATTLE TESTS</small>
<h1>Evasion and status icons</h1><p>These are captured screens from the opening fight. Each trial resumes a
private checkpoint. The skill tests change queued attacks. English lettering appears only in the labeled test cartridges.</p>"""]
    for title,explanation,images in PANELS:
        html.append(f"<h2>{title}</h2><p>{explanation}</p><section>")
        for case,t,caption in images:
            data = base64.b64encode((root/case/f"{t}.png").read_bytes()).decode("ascii")
            html.append(f'<figure><img alt="{caption}" src="data:image/png;base64,{data}">'
                        f'<figcaption>{caption} · tick {t}</figcaption></figure>')
        html.append("</section>")
    (r.WORK/"popup-outcomes.html").write_text("\n".join(html)+"</body></html>",encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path,help="Check a saved diagnostic folder offline")
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="popup-outcome-",dir=r.WORK))
    print(root,flush=True)
    rom = r.rom_bytes()
    if not args.recheck:
        oam.capture(root,rom,"popup_outcome_checkpoint.lua")
        for case in CASES:
            capture(root,case,rom)
    verify(root,rom)
    gallery(root)
    print(f"PASS {len(CASES)} combat diagnostics. Open work/popup-outcomes.html")


if __name__=="__main__":
    main()
