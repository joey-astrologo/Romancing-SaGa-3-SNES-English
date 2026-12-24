"""Exercise the Rowan allocation gaps on the unmodified Hazel control."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import brook_storage, forest_watch, menu_watch, regression as r, spell_menu, storage
from .remaster import check


EXTRA = ((0x2D5B8B,0x2D5FBF),(0x2F8B8F,0x2F8C40),(0x217F65,0x218000))
BATTLE = ((0x2365DA,0x23660A),(0x2366AD,0x2366DE),(0x3E39AD,0x3E39AE))
REGIONS = sorted((*EXTRA,*storage.STARTUP,storage.ROOM_4C0,*BATTLE))


def control(parent):
    rom,image,report = parent[:3]
    check(r.sha(image)==report["sha256"]==brook_storage.HAZEL,"Expected Hazel watch control")
    for a,b in REGIONS:
        check(rom[a:b]==image[a:b]==b"\xff"*(b-a),f"Occupied watch region {a:06X}")
    return image


def capture(root,parent):
    root = Path(root).resolve()
    root.mkdir(exist_ok=True,parents=True)
    image = control(parent)
    with ThreadPoolExecutor(2) as pool:
        forest = pool.submit(spell_menu.capture,root/"forest",image,script="forest_watch.lua",
                             last=13200,watch_ranges=REGIONS)
        room = pool.submit(menu_watch.replay,root,image,image,regions=REGIONS)
        forest.result()
        room.result()


# From Hazel's original passages4C0 matrix and full forest watch. Pin the
# routes independently so a capture that never reached the room cannot pass.
ROOM_FILES = ("trace.tsv","calls.tsv","windows.tsv","slots.tsv","stock.tsv","page9.bin")
ROOM_SHA = "a0415777408be51a94b9d9f763429fee16a20c6f929fa23021718fba329b6e72"
FOREST_SHA = "b7ba6d7e033316b587191cb23944418da0ce2292fefdd6a401b5d1a24f877cad"


def expected():
    # The full forest probe also covers an unused high byte of a boot read
    # at E3:FFC0. It lies outside this watch. Every other control stays active.
    forest = [(t,p) for t,p in forest_watch.expected() if (t,p)!=(726,0xE3FFC0)]
    startup = [(t,p) for t,p in forest if t<=771]
    room = startup+[(9385,0xFCF279)]
    check(len(startup)==591 and len(forest)==1361,"Changed watch controls")
    return room,forest


def check_log(folder,hits):
    check((folder/"ranges.tsv").read_text()=="".join(f"{a:06X} {b:06X}\n" for a,b in REGIONS)
          and (folder/"sha256.txt").read_text().strip()==brook_storage.HAZEL
          and (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Changed watch inputs")
    actual = [(int(t),int(p,16)) for t,p in
              (line.split() for line in (folder/"access.tsv").read_text().splitlines())]
    check(actual==hits,f"Missing control or unexpected access in {folder.name}")


def verify(root,parent):
    control(parent)
    room,forest = expected()
    a,b = Path(root)/"watch4C0",Path(root)/"forest"
    check_log(a,room)
    check_log(b,forest)
    check(r.sha(b"".join((a/name).read_bytes() for name in ROOM_FILES))==ROOM_SHA and
          r.sha((b/"trace.tsv").read_bytes())==FOREST_SHA,"Changed watch route")
    check(r.read_trace(a)[-1]==(10074,"done","7") and
          (13108,"event","B45 FC C890 C8A2") in r.read_trace(b) and
          r.read_trace(b)[-1]==(13200,"done","0"),"Incomplete watch replay")
    return dict(regions=len(EXTRA),bytes=sum(hi-lo for lo,hi in EXTRA),accesses=0,
                room_controls=len(room),forest_controls=len(forest))
