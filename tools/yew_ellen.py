"""Frame-by-frame video of Ellen's forest exit and departure, including the two transitions."""
import ctypes as c
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zlib

from . import yew
from .remaster import check

camp=yew.ash.camp_spaces.camp
core=camp.names.core
r=yew.r
ROOT=yew.ROOT/"transitions"
CARTS={"ash":(yew.ash.ROOT/"base",yew.ash.SHA),"yew":(yew.ROOT/"trial",yew.SHA)}
RANGES={"WWWWWWWW":(26540,26940),"Luna":(29060,29360)}


def worker(side,text):
    library=r.CORES/"snes9x_libretro.dylib"
    lib=c.CDLL(str(library))
    run=core.run
    lo,hi=RANGES[text]
    def instrument(*args,**kwargs):
        button=core.button
        now=0
        fmt=None
        original_png=core.png
        refresh=None
        def png(path,raw,w,h,pitch,format):
            nonlocal fmt
            fmt=format
            original_png(path,raw,w,h,pitch,format)
        def drive(t,hero):
            nonlocal now
            now=t
            return button(t,hero)
        class Tap:
            def __getattr__(self,name):
                return getattr(lib,name)
            def retro_set_video_refresh(self,callback):
                nonlocal refresh
                @type(callback)
                def listen(ptr,w,h,pitch):
                    callback(ptr,w,h,pitch)
                    if lo<=now<=hi and ptr and fmt in (0,2):
                        raw=c.string_at(ptr,pitch*h)
                        active=b"".join(raw[y*pitch:y*pitch+2*w]for y in range(h))
                        ledger.write(f"{now} {w} {h} {r.sha(active)}\n")
                        if now in (26592,26625,26649,26664,26676,26678,26685,26730,29203,29204,29205,29215,29240):
                            original_png(Path(f"extra-{now}.png"),raw,w,h,pitch,fmt)
                refresh=listen
                lib.retro_set_video_refresh(refresh)
        with patch.object(core,"button",drive),patch.object(core,"png",png),patch.object(c,"CDLL",return_value=Tap()),open("screen.tsv","w") as ledger:
            run(*args,**kwargs)
    with patch.object(core,"run",instrument):
        camp.worker("ellen",text,library,CARTS[side][1])


def capture(root,key):
    side,text=key
    old,sha=CARTS[side]
    folder=root.resolve()/text/side
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        here=Path(tmp)
        image=(old/"test.sfc").read_bytes()
        check(r.sha(image)==sha,"Wrong transition cartridge")
        (here/"test.sfc").write_bytes(image)
        with (folder/"log").open("w")as log:
            subprocess.run([sys.executable,"-B","-m","tools.yew_ellen",side,text],cwd=tmp,check=True,
                           stdout=log,stderr=subprocess.STDOUT,timeout=220,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),RS3_CORES=str(r.CORES)))
        for file in ("states.z","trace.tsv"):
            check((here/file).read_bytes()==(old/"camp/ellen"/text/file).read_bytes(),"Changed replay "+file)
        for file in (*here.glob("extra-*.png"),here/"screen.tsv"):
            file.rename(folder/file.name)
        (folder/"sha256.txt").write_text(sha+"\n")


def record(root):
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda key:capture(root,key),[(side,t)for t in RANGES for side in CARTS]))


if __name__=="__main__" and len(sys.argv)==3 and sys.argv[1] in CARTS:
    worker(*sys.argv[1:])


def compare(candidate,text,left,right,old,new):
    check(candidate==yew.SHA and text in RANGES,"Unknown Ellen timing")
    a,b=left.splitlines(keepends=True),right.splitlines(keepends=True)
    check(len(a)==len(b) and len(old)==len(new)==len(a)*1283,"Incomplete Ellen samples")
    first=int(a[0].split()[0])
    expected=bytearray(old)
    if text=="Luna":
        check(left==right,"Luna event changed")
        pos=(29204-first)*1283+0x30e
        check(old[pos]==0x5b and old[pos+1283]==0x51,"Unrecognized destination")
        expected[pos]=0x51
    else:
        for t in range(26589,26621):
            pos=(t-first)*1283+0x30d
            check(old[pos]==(14 if t<26620 else 15),"Unexpected forest timer")
            expected[pos]=15 if t==26589 else 16
        pairs=[(u,v)for u,v in zip(a,b)if u!=v]
        check(len(pairs)==39 and r.sha(b"".join(u+v for u,v in pairs))==
              "3602b7dec2e1d41a2a5064854bde093af110f91415985755d15154bff502286b","Changed dialogue timing")
        for timeline,start in ((a,26675),(b,26677)):
            check([int(row.split()[0]) for row in timeline if row.split()[5]==b"FC24EA"]==
                  list(range(start+2,26701)),"Different advance in 850")
    check(expected==new,"Changed party, clock, location, input or RNG")


VIDEO={"WWWWWWWW":["c0d8f822ece015fb4f8191165e5fa9e109010b55917c5c882f60f208dc314a3c",
                    "b44eb6625bb2e909973a72fa10c84341b5cdb3cb2f67fcec3e65c76b9a232a14"],
       "Luna":["fe6d716b34166ab1cd8c5171a7a78199f1c2739f1e413c78c0c314b823bd940c"]*2}


def verify(root):
    from PIL import Image,ImageChops
    report={}
    for text,(lo,hi)in RANGES.items():
        captures=[]
        for (side,(_,digest)),expected in zip(CARTS.items(),VIDEO[text]):
            folder=root/text/side
            raw=(folder/"screen.tsv").read_bytes()
            check((folder/"sha256.txt").read_text().strip()==digest and r.sha(raw)==expected,
                  "Unrecognized transition video")
            data={int(t):value for t,w,h,value in map(str.split,raw.decode().splitlines())}
            check(list(data)==list(range(lo,hi+1)),"Missing video frames")
            captures.append(data)
        x,y=captures
        changed=[t for t in x if x[t]!=y[t]]
        if text=="Luna":
            check(not changed and not Image.open(root/text/"yew/extra-29204.png").convert("RGB").getbbox(),
                  "Expected a black transition")
        else:
            left,right=[Image.open(root/text/side/"extra-26685.png").convert("RGB")for side in CARTS]
            check(ImageChops.difference(left,right).getbbox()==(228,0,256,175) and
                  left.crop((90,47,225,95)).tobytes()==right.crop((90,47,225,95)).tobytes(),
                  "Different settled thought bubble")
            check(len(changed)==72 and changed[0]==26628 and changed[-1]==26778 and
                  x[26730]==y[26730],"Changed Ellen message")
        report[text]=dict(frames=len(x),different=len(changed),first=changed[:1],last=changed[-1:])
    return report
