"""Temporary English battle feedback for the opening encounter."""
import argparse
import base64
import itertools
from pathlib import Path
import struct
import tempfile

from . import battle, popup_oam as oam, regression as r, sfc
from .remaster import check

LETTERS = {
    "M": (17,27,21,17,17,17),
    "I": (7,2,2,2,2,7),
    "S": (7,8,6,1,1,14),
    "T": (7,2,2,2,2,2),
    "U": (5,5,5,5,5,2),
    "N": (17,25,21,19,17,17),
}


def artwork():
    # Two 16x16 objects for Miss and three for Stun. Share the final/initial S.
    points = set()
    for char,x in zip("MISSTUN",(2,8,12,18,24,28,33)):
        rows = LETTERS[char]
        width = max(rows).bit_length()
        points.update((x+i,y) for y,row in enumerate(rows,1) for i in range(width)
                      if row & (1<<(width-i-1)))
    def pixel(x,y):
        if (x,y) in points:
            # Shade the lower strokes. Keep early rows in a single plane.
            return 3 if y>=5 or (x<24 and y==4) else 1
        # The shadow trailing MIS must end before the S shared with STUN.
        if x!=16 and y>=5 and any((x+i,y-1) in points for i in (-1,0,1)):
            return 7
        return 0
    return [bytes(sum((pixel(x+i,y)>>p&1)<<(7-i) for i in range(8))
                  for p in range(3) for y in range(8)) for x in range(0,40,8)]


START, END = 0x22F9BE, 0x22FA26
CHANGED = (0x64,0x65,0x67,0x69,0x6B)


def compress(tile):
    """In this stream a zero byte introduces a count, scoped to one tile."""
    check(len(tile)==24,"Expected a three-plane tile")
    data = bytearray()
    for value,run in itertools.groupby(tile):
        size = len(list(run))
        data.extend([value]*size if value else [0,size])
    return bytes(data)


def replacements():
    tiles = artwork()
    check(len(tiles)==len(CHANGED),"Unexpected tile count")
    return dict(zip(CHANGED,tiles))


def build(rom):
    check(r.sha(rom)==sfc.SHA256,"Expected Rev 1")
    result = bytearray(rom)
    tiles = replacements()
    data = b"".join(compress(tiles.get(i,bytes(24))) for i in range(0x64,0x6C))
    check(len(data)==END-START,"Changed graphics stream length")
    result[START:END] = data
    checksum = sum(result)&0xFFFF
    struct.pack_into("<HH",result,0xFFDC,checksum^0xFFFF,checksum)
    return bytes(result)


def assignments():
    """Each object reads one layout ID, reads the tile, writes it, then reads FF."""
    for name,first in oam.FIRST.items():
        for i in range(oam.LENGTH):
            for slot,_,_,tile,_,_ in oam.expected(name,i):
                index = 0x1A+(tile-0x64)//2
                source = 0xE8CA2A+4*(index-0x1A)
                offset = 4*slot
                tick = first+i-1
                yield f"{tick} C1C27B {source:06X} {index:02X} {source&65535:04X} {offset:04X}"
                yield f"{tick} C1C292 {0xC1C2EB+index:06X} {tile:02X} {index:04X} {offset:04X}"
                yield f"{tick} C1C295 {0x7ECC02+offset:06X} {tile:02X} {index:04X} {offset:04X}"
                yield f"{tick} C1C27B {source+1:06X} FF {(source+1)&65535:04X} {offset+4:04X}"


def candidate_tiles(rom):
    """Reserve the two adjacent records and a similar glyph elsewhere in the bank."""
    for start,end,offset in [(0x22FA26,0x22FA40,0xDA0),(0x22FA40,0x22FA53,0xDE0),
                             (0x22F773,0x22F78D,-1)]:
        record = rom[start:end]
        check(record[:2]==bytes((0,24)),"Changed candidate prefix")
        stream = iter(record[2:])
        raw = bytearray()
        for b in stream:
            raw.extend([b] if b else bytes(next(stream)))
        yield battle.expand(record[:2]+raw),offset


def loaded(frame):
    return 11048<=frame<=11082 or 12726<=frame<=12760


def compare(data,reference,frame,*,blind=False):
    """Only the first two Blind tiles are within this 4 KiB capture."""
    expected = bytearray(reference)
    if loaded(frame):
        for index,raw in replacements().items():
            start = 1056+32*index
            expected[start:start+32] = battle.expand(bytes((0,24))+raw)
        if blind:
            from . import popup_status
            tiles = popup_status.changed_tiles()
            for index in (0x6D,0x6F):
                start = 1056+32*index
                expected[start:start+32] = tiles[index]
    check(data==expected,f"Unexpected English sprite state at {frame}")


def compose(entries):
    tiles = replacements()
    ink = {}
    for _,x,y,base,_,_ in entries:
        for col in range(2):
            tile = tiles.get(base+col)
            if tile is None:
                continue
            for j in range(8):
                for i in range(8):
                    value = sum(((tile[8*p+j]>>(7-i))&1)<<p for p in range(3))
                    if value:
                        ink.setdefault((x+8*col+i,y+j),(battle.GRAY[value],)*3)
    return ink


def verify_assignments(rows):
    # An unrelated object reuses the same WRAM slot after the second effect.
    check(rows==[*assignments(),"12800 C1C295 7ECC4A 0C 0006 0048"],"Changed object assignment")


def verify(root,rom,*,relocated=(),blind=False,baseline=None):
    for run in (root/"jp",root/"en"):
        verify_assignments((run/"assignment.tsv").read_text().splitlines())
    oam.verify(root/"jp",rom)

    def decode(data,frame,source):
        original = (root/"jp"/"popup"/f"{frame}.bin").read_bytes()
        compare(data,baseline(frame,original) if baseline else original,frame,blind=blind)
        video = original[1056:]
        for tile,offset in candidate_tiles(source):
            check(video.find(tile)==(offset if loaded(frame) else -1),
                  f"Unexpected neighboring glyph location at {frame}")
        entries,_ = oam.frame_data(original,frame,source)
        return entries,compose(entries) if entries else {}

    return oam.verify(root/"en",rom,decode,relocated=relocated)


def gallery(root,result):
    html = ["""<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Battle feedback · English prototype</title>
<style>
body{margin:3em auto;padding:0 1em;max-width:1080px;background:#101819;color:#edf3ec;font:17px/1.5 system-ui}
h1,h2{line-height:1.2;color:#ffdc97}p{max-width:72ch}article{display:grid;grid-template-columns:1fr 1fr;gap:1em}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}figcaption,small{color:#b9d6ca}
@media(max-width:680px){article{grid-template-columns:1fr}}
</style><body><small>ROMANCING SaGa 3 · MESEN · OPENING ENCOUNTER</small>
<h1>Miss and Stun</h1>
<p>The temporary cartridge shares one S between the two words. Each pair shows the
same replay tick. Mesen can repeat a screenshot while sprites move, so a moving
image can differ by a frame or two between runs. The hardware coordinates match on all 202 samples.</p>"""]
    for name,info in result.items():
        first = oam.FIRST[name]
        for tick,label in [(first+23,"settled"),(first+7,"moving")]:
            check(tick in info["visible"],f"Missing {name} example")
            html.append(f"<h2>{name.upper()} · {label} · {tick}</h2><article>")
            for folder,title in [("jp","Japanese Rev 1"),("en","Temporary English artwork")]:
                src = (root/folder/"popup"/f"{tick}.png").read_bytes()
                image = base64.b64encode(src).decode("ascii")
                html.append(f'<figure><img alt="{title} {name}" src="data:image/png;base64,{image}">'
                            f'<figcaption>{title}</figcaption></figure>')
            html.append("</article>")
    (r.WORK/"popup-english.html").write_text("\n".join(html)+"</body></html>",encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path,help="Compare an existing pair of captures offline")
    args = parser.parse_args()
    rom = r.rom_bytes()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="popup-english-",dir=r.WORK))
    print(root,flush=True)
    if not args.recheck:
        for name,image in (("jp",rom),("en",build(rom))):
            (root/name).mkdir()
            oam.capture(root/name,image,"popup_assignment.lua")
    result = verify(root,rom)
    gallery(root,result)
    print("PASS 155 assignments per replay, 202 matched hardware snapshots. Open work/popup-english.html")


if __name__=="__main__":
    main()
