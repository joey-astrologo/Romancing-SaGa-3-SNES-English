"""Recover moving battle tile positions from saved Japanese Mesen captures."""
import argparse
import base64
from itertools import permutations
import json
from pathlib import Path

from . import battle, regression as r
from .remaster import check

# Glyph IDs are indices into battle.locations. Order constraints are front to back.
MOVING = {
    ("stun",11056): (
        (((160,144),(160,136),(160,134)), ((12,13),)),
        (((158,142),(158,137),(158,136)), ((11,12),(11,13),(12,13))),
    ),
    ("stun",11064): (
        (((160,144),(168,142),(172,138)), ((12,13),)),
        (((160,144),(168,143),(174,141)), ()),
    ),
    ("miss",12736): (
        (((228,158),(232,155)), ((10,11),)),
        (((228,159),(230,153)), ((10,11),)),
        (((228,160),(228,152)), ()),
    ),
}
SETTLED = {"stun":(11064,11072,11080), "miss":(12744,12752,12760)}


def masks(tiles):
    return {index:{(i%8,i//8):battle.GRAY[v] for i,v in enumerate(battle.pixels(tiles[index])) if v}
            for index in set().union(*battle.WORDS.values())}


def candidates(screen,mask):
    """Try every full-frame origin with palette pixels at all opaque tile points."""
    check(mask,"Empty popup tile")
    dx,dy = next(iter(mask))
    for x,y in screen:
        left,top = x-dx,y-dy
        if 0<=left<=248 and 0<=top<=216 and all((left+i,top+j) in screen for i,j in mask):
            yield (left,top),{(left+i,top+j):v for (i,j),v in mask.items()}


def locate(screen,patterns,word):
    """Match every visible pixel, allowing another tile in this word to cover it."""
    possible = {k:list(candidates(screen,patterns[k])) for k in word}
    if not all(possible.values()):
        return None
    solutions = {}

    def search(order,placed,covered):
        if not order:
            origins = tuple(placed[k] for k in word)
            solutions.setdefault(origins,[]).append(tuple(placed))
            return
        k = order[0]
        for origin,tile in possible[k]:
            visible = tile.keys()-covered
            if visible and all(screen[p]==tile[p] for p in visible):
                search(order[1:],{**placed,k:origin},covered|visible)

    for order in permutations(word):
        search(order,{},set())
    if not solutions:
        return None
    check(len(solutions)==1,"Ambiguous popup positions")
    (origins,orders), = solutions.items()
    forced = tuple((a,b) for a,b in permutations(word,2)
                   if all(order.index(a)<order.index(b) for order in orders))
    return origins,forced


def check_frame(frame,screen,patterns):
    found = {}
    for name,word in battle.WORDS.items():
        actual = locate(screen,patterns,word)
        expected = MOVING.get((name,frame),())
        if frame in SETTLED[name]:
            x,y = battle.POSITIONS[name]
            expected += ((tuple((x+8*i,y) for i in range(len(word))),()),)
        check(actual in (expected or (None,)),f"Unexpected {name} at frame {frame}: {actual}")
        if actual:
            origins,forced = actual
            found[name] = dict(positions=dict(zip(word,origins)),front_back=forced)
    return found


def audit(folder,rom):
    from PIL import Image
    for frame in (11072,12752):
        tiles = battle.verify_sprites(rom,(folder/f"sprites_{frame}.bin").read_bytes())
    patterns = masks(tiles)
    result = {}
    for frame in battle.FRAMES:
        with Image.open(folder/f"battle_{frame}.png") as capture:
            check(capture.format=="PNG" and capture.size==(256,224),f"Bad capture {frame}")
            screen = {(i%256,i//256):red for i,(red,g,b) in enumerate(capture.convert("RGB").getdata())
                      if red==g==b and red in battle.GRAY}
        result[frame] = check_frame(frame,screen,patterns)
    return result


def captures():
    files = ["observed.json","sprites_11072.bin","sprites_12752.bin",*(f"battle_{n}.png" for n in battle.FRAMES)]
    return sorted(folder for folder in r.WORK.glob("regression-*/mesen-battle")
                  if all((folder/file).is_file() for file in files))


def gallery(report):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Battle popup motion</title><style>
body{background:#101819;color:#edf3ec;font:17px/1.5 system-ui;margin:3em auto;padding:0 1em;max-width:1050px}
h1,h2{color:#ffdc97}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr));gap:1em}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}figcaption{color:#b9d6ca;margin:.4em 0}
</style><body><h1>Battle popup motion</h1>
<p>Japanese Rev 1 · Mesen · One original frame per distinct arrangement.
Coordinates follow Japanese reading order and locate the top left of each 8 × 8 tile.
Different runs can show different arrangements at the same frame.</p>"""]
    for name,title in (("stun","Stun · スタン"),("miss","Miss · ミス")):
        parts.append(f"<h2>{title}</h2><section>")
        seen = set()
        for frame in battle.FRAMES:
            for folder,frames in report.items():
                if name not in frames[frame]:
                    continue
                coords = tuple(frames[frame][name]["positions"].values())
                if coords in seen:
                    continue
                seen.add(coords)
                png = base64.b64encode((Path(folder)/f"battle_{frame}.png").read_bytes()).decode()
                positions = " · ".join(f"({x}, {y})" for x,y in coords)
                parts.append(f'<figure><img alt="{name} at frame {frame}" src="data:image/png;base64,{png}">'
                             f'<figcaption>Frame {frame} · {positions}</figcaption></figure>')
        parts.append("</section>")
    (r.WORK/"popup-audit.html").write_text("\n".join(parts+["</body></html>"]),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",nargs="?",type=Path,help="A mesen-battle directory. Default checks completed regression sets.")
    args = parser.parse_args()
    folders = [args.folder] if args.folder else captures()
    check(folders,"No complete mesen-battle captures")
    rom = r.rom_bytes()
    report = {}
    for folder in folders:
        try:
            report[str(folder)] = audit(folder,rom)
        except ValueError as exc:
            raise ValueError(f"{folder}: {exc}") from exc
    gallery(report)
    (r.WORK/"popup-audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print(f"PASS {len(folders)} sets of {len(battle.FRAMES)} frames. See work/popup-audit.json")


if __name__=="__main__":
    main()
