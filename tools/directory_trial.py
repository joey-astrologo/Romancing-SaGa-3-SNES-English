"""Disposable ExHiROM experiment. Exercise the real selector in a second ROM region."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from . import multibank as mb, regression as r, selector, selector_probe, slot_check
from .remaster import check

TABLE = 0x410000
SIZE = 0x400000


def expand(trial):
    image,rows = trial[1],trial[4]
    data = selector.encode(rows)
    check(len(image)==SIZE and image[mb.TABLE:mb.TABLE+len(data)]==data,"Unexpected original directory")
    code = mb.assemble("indexed",len(rows))
    check(image[selector.CODE:selector.CODE+len(code)]==code,"Unexpected indexed lookup")
    # Preserve the old upper halves for reset, interrupt vectors and mirrored
    # game code. Only test the lower half of 41, never declare the rest free.
    cart = bytearray(image*2)
    for delta in (0,2,4,5):
        operand = (mb.BUS+mb.TABLE+delta).to_bytes(3,"little")
        check(code.count(operand)==1,"Ambiguous directory operand")
        code = code.replace(operand,(TABLE+delta).to_bytes(3,"little"))
    cart[selector.CODE:selector.CODE+len(code)] = code
    cart[TABLE:TABLE+len(data)] = data
    cart[mb.TABLE:mb.TABLE+len(data)] = b"\xff"*len(data)
    for h in (0xffc0,0x40ffc0):
        cart[h+21] = 0x35
        cart[h+23] = 13
    checksum = sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Wrong ExHiROM checksum")
    return bytes(cart)


def sweep(root,cart,rows,*,direct=False):
    folder = root/"selector"
    folder.mkdir()
    fixture = bytearray(selector_probe.fixture(cart))
    fixture[0x40ff00:0x40ff04] = fixture[0xff00:0xff04]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(fixture)
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=60",path,r.TEST/"selector.lua"],
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder),RS_TABLE=str(TABLE),
                                    RS_DIRECT=str(int(direct)),RS_COUNT=str(selector.COUNT if direct else len(rows))),cwd=tmp,stdout=log,
                           stderr=subprocess.STDOUT,check=True,timeout=80)
        check(path.read_bytes()==fixture,"Expanded selector cartridge changed")
    (folder/"sha256.txt").write_text(r.sha(cart))


def save(root,cart,core):
    folder = root/(core+"-save")
    slot_check.launch(folder,cart,core)
    slot_check.launch(root/(core+"-load"),cart,core,(folder/"final.srm").read_bytes())


def replay(root,trial):
    cart = expand(trial)
    root.mkdir()
    sweep(root,cart,trial[4])
    def run(core):
        folder = root/core
        folder.mkdir()
        r.launch_core(folder,cart,core,r.fills()["FF"],"julian")
        (folder/"sha256.txt").write_text(r.sha(cart))
        save(root,cart,core)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,r.LIBRETRO))


def verify(root,trial):
    digest = r.sha(expand(trial))
    folder = root/"selector"
    check((folder/"sha256.txt").read_text()==digest,"Wrong expanded selector")
    sweep = selector_probe.verify(trial[0],trial[4],(folder/"lookups.tsv").read_text())
    screens = 0
    for core in r.LIBRETRO:
        for route,key in (("julian",core),("save",core+"-save"),("load",core+"-load")):
            folder = root/key
            if route=="julian":
                ref = root.parent/"matrix"/(core+"-multibank-julian")
                signature = "sha256.txt"
            else:
                ref = root.parent/"saves"/(core+"-save-harbor" if route=="save"
                                           else f"{core}-load-{core}-harbor-harbor")
                signature = "image.sha256"
                for slot in ("initial.srm","final.srm"):
                    check((folder/slot).read_bytes()==(ref/slot).read_bytes(),"Changed expanded save "+key)
            check((folder/signature).read_text()==digest,"Wrong expanded ROM "+key)
            game = json.loads((folder/"core.json").read_text())
            check(game==json.loads((ref/"core.json").read_text()) and game["route"]==route,
                  "Changed expanded game state "+key)
            for shot in game["captures"].values():
                file = shot+".png"
                check((folder/file).read_bytes()==(ref/file).read_bytes(),"Changed expanded screen "+key+" "+file)
                screens += 1
    return dict(sha256=digest,screens=screens,selector=sweep,cores=len(r.LIBRETRO))
