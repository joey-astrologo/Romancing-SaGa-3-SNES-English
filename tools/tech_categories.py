"""English names for the high-resolution technique categories and Forget."""
import base64
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops
from . import regression as r
from . import latin, batch, shop_prompts
from .remaster import check

LABELS = ("Sword","Greatsword","Axe","Club","Shortsword","Spear","Bow","Martial","Ward","Forget")
CODE = 0x5F9C7
DATA = 0x17F600
MAP = 0x17FE00
VRAM = 0x6800


def pack():
    data,rows = bytearray(),bytearray()
    for i,text in enumerate(LABELS):
        count = (latin.compose(text,batch.FONT)[1]+15)//16
        check(count<=4,"Category overflow")
        if i==9:
            rows.append(255)
            forget = MAP+len(rows)
        rows.extend((18,2+2*i,count))
        tiles = shop_prompts.cell_data(text,count,1)
        for j in range(count):
            rows.extend(struct.pack("<H",(VRAM-0x4000+len(data))//16))
            block = bytearray(64)
            block[::2] = tiles[j*32:j*32+32]
            data.extend(block)
    rows.append(255)
    check(len(data)<=MAP-DATA and len(rows)<=256,"Category storage overflow")
    return bytes(data),bytes(rows),forget


def edits(image,*,shared=False):
    data,rows,forget = pack()
    # Run the original DMA then load a supplementary 2bpp sheet into BG2.
    # The next native transfer replaces the source, size and destination.
    dma = bytes.fromhex("a9 01 8f 0b 42 00")
    code = (dma + bytes.fromhex("a5 00 f0 03 a9 01 60 c2 20 a9") + struct.pack("<H",VRAM//2)
            + bytes.fromhex("8f 16 21 00 a9 00 f6 8f 02 43 00 a9")
            + struct.pack("<H",len(data)) + bytes.fromhex("8f 05 43 00 e2 20 a9 d7 8f 04 43 00")
            + dma + b"\x60")
    spans = [(CODE,code),(DATA,data),(MAP,rows)]
    for pos,chunk in spans:
        check(image[pos:pos+len(chunk)]==b"\xff"*len(chunk),"Occupied category storage")
    for pos,before,after in ((0x53440,dma,bytes.fromhex("20 c7 f9 ea ea ea")),
                             (0x5440C,b"\x60\x43",struct.pack("<H",MAP&65535)),
                             (0x54411,b"\xc5",b"\xd7"),
                             (0x5441D,b"\xa8\x43",struct.pack("<H",forget&65535)),
                             (0x54422,b"\xc5",b"\xd7")):
        check(image[pos:pos+len(before)]==before,"Changed technique menu call")
        spans.append((pos,after))
    if shared:
        # Field already branches to the party-only load before C5:341E.
        # Its dispatcher calls the transfer at C5:F9D4 directly.
        spans = [item for item in spans if item[0]!=0x53440]
    return sorted(spans)


def apply(image):
    out = bytearray(image)
    shared = image[0x529E0:0x529E3]==bytes.fromhex("EA EA EA")
    if shared:
        check(image[0x529E3:0x529E7]==bytes.fromhex("A9 26 85 06"),"Missing party preload")
        out[0x529E0:0x529E3] = bytes.fromhex("20 D4 F9")
    for pos,data in edits(image,shared=shared):
        out[pos:pos+len(data)] = data
    digest = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,digest^65535,digest)
    return bytes(out)


def capture(folder,image):
    folder = folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"categories.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed reset fixture")
        (folder/"initial.srm").write_bytes(r.fills()["FF"])
        env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_POWER=str(r.POWER),
                   RS_OPENING=str(r.TEST/"opening.lua"),RS_BATTLE="1",RS_SYNC_OPENING="1",
                   RS_ABILITY="1",RS_LAST="14560")
        with (folder/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=230",target,r.TEST/"tech_categories.lua"],
                                    cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=255)
        check(result.returncode==0 and target.read_bytes()==image,f"Category replay failed in {folder}")
    (folder/"sha256.txt").write_text(r.sha(image)+"\n")


def replay(root,base,img):
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(capture,root/name,image) for name,image in (("control",base),("trial",img))]
        for job in jobs:
            job.result()


CURSOR = (13706,)+tuple(range(13766,14007,30))
FRAMES = (13430,13610)+CURSOR+(14096,14186,14396,14456,14546)
HAND = "304c73bfe4c7601f"


def trace():
    rows = [(241,0xC53440),(13349,0xC53440),(13621,0xC54414),(13621,0xC54425),
            (14041,0xC542A1),(14221,0xC542A1),(14310,0xC542A1)]
    rows.extend((frame,0) for frame in FRAMES)
    result = []
    for frame,pc in sorted(rows):
        slots = "00000000" if frame==241 else "0F116EFF" if frame<14400 else "0F6EFFFF"
        result.append(f"{frame} {pc:06X} {5 if frame==241 else 0:02d} {slots}")
    return result


def verify_vram(before,after,visible):
    data,_,_ = pack()
    check(len(before)==len(after)==0xC000-VRAM,"Incomplete category VRAM")
    expected = bytearray(before)
    expected[:len(data)] = data
    tile = (VRAM-0x4000)//16
    if visible:
        for i,count in enumerate((3,4,2,2,4,2,2,3,2,3)):
            addr = 0x98A8+0x80*i-VRAM
            attr = 0x2400 if i==9 else 0x2000
            for j in range(4):
                for offset in (0,2):
                    val = attr+tile+j*4+offset if j<count else 0
                    struct.pack_into("<H",expected,addr+j*2+offset*32,val)
            tile += 4*count
    check(expected==after,"Unexpected category graphics or tilemap")


def verify_screen(a,b,frame):
    check(a.size==b.size==(512,448),"Wrong menu resolution")
    diff = ImageChops.difference(a,b)
    # A DMA can shift the phase of the animated portraits or blinking hand.
    # Only permit the captured frames of each sprite when they differ.
    def phase(box,known):
        if diff.crop(box).getbbox():
            check(all(r.sha(im.crop(box).tobytes())[:16] in known for im in (a,b)),
                  f"Unknown animation phase at {frame}")
            diff.paste(0,box)

    if 13706<=frame<=14456:
        phase((40,22,88,88),{"587bea833be7ac9d","7f7f15286d56478b","2987246f8683f57b"})
        if frame in (14096,14396):
            phase((252,330,284,358),{"14c7abc6aab67379","ec40553866e68e05","4f52d913ed5c3bbc","87c02bac33344534"})
        for i,label in enumerate(LABELS):
            top = 30+32*i
            color = (0,0,255) if i==9 else (8,8,8)
            expected = {(320+x,top+2*y+j) for x,y in latin.compose(label,batch.FONT)[0] for j in (0,1)}
            actual = {(x,y) for x in range(320,384) for y in range(top,top+32) if b.getpixel((x,y))==color}
            check(expected==actual,f"Wrong category pixels for {label} at {frame}")
            diff.paste(0,(320,top,384,top+32))
        if frame in CURSOR or frame in (14186,14456):
            row = CURSOR.index(frame) if frame in CURSOR else 9
            hand = b.crop((262,46+row*32,274,58+row*32))
            check(r.sha(hand.tobytes())[:16]==HAND,f"Wrong cursor for {LABELS[row]}")
    elif frame in (13430,13610,14546):
        phase((40,20,106,420),{"dcb864aa1ae56b05","08ad7dbdb69e1728","59431dc145a4b868",
                              "82054d6a4edc3e73","75f966b4a3005ae9","3ad0516a20d40f02",
                              "3cb14bcb21de0b44","fb21179d1dd7f67c","ce70ffbc49e84e3c",
                              "a275771382b94bfa","9f26db9e49d06cf7","7e7e55ab0e3a8cc2"})
    check(diff.getbbox() is None,f"Unrelated screen changes at {frame}")


def verify(root,base,img):
    check(apply(base)==img,"Expected a pair differing only in technique categories")
    dirs = root/"control",root/"trial"
    for path,image in zip(dirs,(base,img)):
        check((path/"sha256.txt").read_text().strip()==r.sha(image),"Wrong category image")
        check((path/"categories.tsv").read_text().splitlines()==trace(),"Changed menu calls or skills")
    for frame in FRAMES:
        a,b = [(path/f"{frame}.bin").read_bytes() for path in dirs]
        verify_vram(a,b,13706<=frame)
        a,b = [Image.open(path/f"{frame}.png").convert("RGB") for path in dirs]
        verify_screen(a,b,frame)
    return {"screens":len(FRAMES),"cursor_rows":len(CURSOR),"labels":list(LABELS),
            "cancel":"0F116EFF","forget":"0F6EFFFF"}


def gallery(root,target):
    html = ['<!doctype html><meta charset=utf-8><title>Technique categories</title>',
            '<style>body{background:#201f24;color:#f3ead7;font:16px system-ui;max-width:1050px;margin:auto}'
            'img{width:49%;image-rendering:pixelated}</style><h1>Technique categories</h1>',
            '<p>Control on the left, Bold labels on the right. Both use the same controller input.</p>']
    for frame,label in zip((13706,13856,14006,14096,14186,14396,14456),
                           ("Sword","Shortsword","Forget","Choose a technique","Cancel",
                            "Select Artful Slash","After forgetting Artful Slash")):
        html.append(f"<h2>{label} · frame {frame}</h2>")
        for name in ("control","trial"):
            data = base64.b64encode((root/name/f"{frame}.png").read_bytes()).decode()
            html.append(f'<img alt="{name} {label}" src="data:image/png;base64,{data}">')
    target.write_text("".join(html))
