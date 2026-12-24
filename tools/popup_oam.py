"""Record every OAM frame around the Japanese Miss and Stun popups in Mesen."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from . import battle, popup_audit, regression as r
from .remaster import check

FRAMES = (*range(11016,11121), *range(12704,12801))


def capture(root,rom,observer="popup_oam.lua",*,sync_opening=False,checkpoint=False):
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power-on fixture")
    (root/"initial.srm").write_bytes(r.fills()["FF"])
    (root/"popup").mkdir()
    with tempfile.TemporaryDirectory(dir=root) as private:
        target = Path(private)/"test.sfc"
        target.write_bytes(rom)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(root),RS_ROUTE="0",RS_LAST="13600",RS_BATTLE="1",
                   RS_WINDOWS=str(r.TEST/observer),RS_POWER=str(r.POWER),
                   RS_OAM=str(r.TEST/"popup_oam.lua"))
        if checkpoint:
            env["RS_CHECKPOINT"] = str(r.TEST/"popup_checkpoint.lua")
        if sync_opening:
            env["RS_SYNC_OPENING"] = "1"
        with (root/"run.log").open("w") as output:
            run = subprocess.run([r.MESEN,"--testrunner","--timeout=180",target,r.TEST/"opening.lua"],
                                 env=env,cwd=private,stdout=output,stderr=subprocess.STDOUT,timeout=210)
        check(run.returncode==0 and target.read_bytes()==rom,f"Replay failed in {root}")


# Counts are relative to opening.lua's replay clock, not a wall-clock timer.
FIRST = {"stun":11051, "miss":12729}
LENGTH = 31
RISE = (
    (2,3,2,0,1,2,1),
    (3,5,7,8,7,5,3,0,1,2,1),
    (3,6,8,10,12,13,12,10,8,6,3,0,1,2,1),
)


def objects(oam):
    """Decode the 128 low records plus each entry's two packed high bits."""
    check(len(oam)==544,"Expected a complete OAM dump")
    for slot in range(128):
        x,y,tile,attr = oam[4*slot:4*slot+4]
        pair = oam[512+slot//4]>>(2*(slot%4))
        yield slot,x-256*(pair&1),y,tile+256*(attr&1),attr,pair>>1&1


def expected(name,index):
    """Expected OAM entry origins, eight pixels left of the opaque glyph tile."""
    x,y = battle.POSITIONS[name]
    rows = []
    for col,key in enumerate(battle.WORDS[name]):
        dx = min(8*col,2*index-6)
        rise = RISE[col][index] if index<len(RISE[col]) else 0
        tile = (battle.locations(key)[1]-0x8000)//32-1
        rows.append((17+col,x+dx-8,y-rise,tile,0x3A,0))
    return rows


def frame_data(data,frame,rom):
    """Decode frame records and compose all nontransparent pixels in OAM order."""
    import struct
    check(len(data)==5152,"Incomplete popup frame")
    entries = [obj for obj in objects(data[:544]) if obj[2]<224 and obj[3] in (100,102,104,106)]
    name = next((k for k,tick in FIRST.items() if tick<=frame<tick+LENGTH),None)
    if name is None:
        check(not entries,f"Unexpected popup entry at {frame}")
        return [],{}
    check(entries==expected(name,frame-FIRST[name]),f"Changed {name} OAM at {frame}")
    # Attribute 3A selects palette 5 of the eight sprite palettes.
    colors = struct.unpack_from("<8H",data,544+32*(8+5))
    check(colors[1:]==tuple(level*0x421 for level in (31,29,27,25,23,21,0)),"Changed popup palette")
    vram = data[1056:]
    # Other combat sprites reuse this space outside the active interval.
    patterns = popup_audit.masks(battle.verify_sprites(rom,vram))
    ink = {}
    for (_,x,y,tile,_,_),glyph in zip(entries,battle.WORDS[name]):
        for blank in (tile,tile+16,tile+17):
            check(not any(vram[32*blank:32*blank+32]),"Nonempty neighboring sprite tile")
        for (u,v),gray in patterns[glyph].items():
            ink.setdefault((x+8+u,y+v),(gray,)*3)
    return entries,ink


def verify(root,rom,decode=frame_data,*,relocated=()):
    from PIL import Image
    trace = [row for row in r.read_trace(root) if row[1]!="step"]
    r.verify_trace(trace,0,13600,rom,[f"battle_{n}" for n in battle.FRAMES],relocated=relocated)
    config = (root/"ppu.tsv").read_text().splitlines()
    check(config==[f"{t} 16384 4096 3 false false" for t in FRAMES],"Unexpected OBJ setup")
    folder = root/"popup"
    records,patterns = {},{}
    for frame in FRAMES:
        records[frame],patterns[frame] = decode((folder/f"{frame}.bin").read_bytes(),frame,rom)
    result = {}
    for name,first in FIRST.items():
        # Some screenshot callbacks report a repeated rendered pose. Determine
        # visible frames separately from the hardware record timeline.
        visible = {}
        for t in FRAMES:
            if (t<12000)!=(first<12000):
                continue
            path = folder/f"{t}.png"
            with Image.open(path) as capture:
                check(capture.format=="PNG" and capture.size==(256,224),"Invalid popup screenshot")
                screen = capture.convert("RGB")
            if t in battle.FRAMES:
                check(path.read_bytes()==(root/f"battle_{t}.png").read_bytes(),"Screenshot clock mismatch")
            matches = [k for k in range(first,first+LENGTH)
                       if all(screen.getpixel(p)==color for p,color in patterns[k].items())]
            if matches:
                visible[t] = [k for k in matches if 1<=t-k<=3]
                check(visible[t],f"Unexpected screenshot phase at {t}, poses {matches}")
        check(visible and list(visible)==list(range(min(visible),max(visible)+1)),
              "Missing intermediate screenshot")
        check(first+1<=min(visible)<=first+3 and first+LENGTH<=max(visible)<=first+LENGTH+2,
              f"Changed {name} visibility")
        result[name] = {"oam":{t:records[t] for t in range(first,first+LENGTH)},"visible":visible}
    return result


def gallery(root,result):
    import base64
    parts = ["""<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Battle sprite frames · Romancing SaGa 3</title>
<style>
body{max-width:990px;margin:3em auto;padding:0 1em;background:#101819;color:#edf3ec;font:17px/1.55 system-ui}
h1,h2,strong{color:#ffdc97;line-height:1.2}p{max-width:76ch}article{display:grid;grid-template-columns:1.4fr 1fr;gap:1.2em}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}small,figcaption{color:#b9d6ca}
input{display:block;width:100%;accent-color:#ffdc97}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{text-align:right;border-bottom:1px solid #40524f;padding:.35em}button{padding:.4em .7em;font:inherit;color:inherit;background:#203634;border:1px solid #56766a;cursor:pointer}
@media(max-width:650px){article{grid-template-columns:1fr}}
</style><body><small>ROMANCING SaGa 3 · JAPANESE REV 1 · MESEN</small>
<h1>Battle popup frames</h1><p>Step through the captured screens. Mesen can return the same picture on successive frames.
The table shows the latest matching hardware pose for the selected picture. Each 16 × 16 sprite
holds the visible glyph eight pixels to the right of its origin.</p>"""]
    for name,info in result.items():
        frames = []
        for t,matches in info["visible"].items():
            image = base64.b64encode((root/"popup"/f"{t}.png").read_bytes()).decode()
            tick = max(matches)
            rows = "".join(f"<tr><td>{slot}</td><td>{tile:02X}</td><td>{x}, {y}</td><td>{x+8}, {y}</td></tr>"
                           for slot,x,y,tile,_,_ in info["oam"][tick])
            frames.append([t,tick,image,rows])
        first = FIRST[name]
        parts.append(f"""<h2>{name.title()} · 31 hardware frames</h2>
<article><figure><img alt="{name.title()} popup in the opening battle"><figcaption></figcaption></figure>
<div><p>Active OAM frames {first}–{first+LENGTH-1}</p>
<input type="range" aria-label="{name} capture" min="0" max="{len(frames)-1}" value="0">
<p><button>Previous</button> <button>Next</button></p>
<strong></strong><table><thead><tr><th>Slot</th><th>Tile (hex)</th><th>Sprite</th><th>Glyph</th></tr></thead><tbody></tbody></table>
<script type="application/json">{json.dumps(frames)}</script></div></article>""")
    parts.append("""<script>
for(const card of document.querySelectorAll('article')){
 const frames=JSON.parse(card.querySelector('script').textContent),slider=card.querySelector('input');
 const [prev,next]=card.querySelectorAll('button');
 function update(){
  const [t,pose,img,rows]=frames[slider.valueAsNumber];
  card.querySelector('img').src='data:image/png;base64,'+img;
  card.querySelector('figcaption').textContent='Screenshot '+t;
  card.querySelector('strong').textContent='Matching OAM frame '+pose;
  card.querySelector('tbody').innerHTML=rows;
  prev.disabled=slider.valueAsNumber===0;
  next.disabled=slider.valueAsNumber===frames.length-1;
 }
 slider.oninput=update;
 prev.onclick=()=>{slider.stepDown();update()};
 next.onclick=()=>{slider.stepUp();update()};
 update();
}
</script></body></html>""")
    (r.WORK/"popup-oam.html").write_text("\n".join(parts),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path,help="Read a previously captured popup-oam directory offline")
    args = parser.parse_args()
    rom = r.rom_bytes()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="popup-oam-",dir=r.WORK))
    print(root,flush=True)
    if not args.recheck:
        capture(root,rom)
    result = verify(root,rom)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    gallery(root,result)
    print(f"PASS {len(FRAMES)} snapshots, 31 OAM frames each for Miss and Stun. Open work/popup-oam.html")


if __name__=="__main__":
    main()
