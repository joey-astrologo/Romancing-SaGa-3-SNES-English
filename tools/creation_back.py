"""Restore the English roster labels on return from the name keyboard."""
import os
from pathlib import Path
import struct
import subprocess
import tempfile
from . import creation_brook as brook, name_entry, regression as r
from .remaster import check

CALL=0x587FE
REPLACEMENTS={}


def edits(image):
    check(len(image) in (0x400000,0x800000),"Expected a standard or expanded cartridge")
    check(image[CALL-0x1A:CALL+17]==r.rom_bytes()[CALL-0x1A:CALL+17],"Changed roster return")
    code=name_entry.assemble("creation_brook")
    check(image[brook.CODE:brook.CODE+len(code)]==code and
          image[brook.DATA:brook.DATA+864]==brook.graphics(),"Missing Brook labels")
    call=image[0x58831:0x58836]
    check(call==bytes.fromhex("2280f3ffea") and image[0x589a3:0x589a8]==bytes.fromhex("22a0f3ffea"),
          "Missing Brook title or second upload")
    return [(CALL,call)]


def apply(image):
    cart=bytearray(image)
    for pos,data in edits(image):
        cart[pos:pos+len(data)]=data
    total=sum(cart)&65535
    for pos in range(0xffdc,len(cart),0x400000):
        struct.pack_into("<HH",cart,pos,total^65535,total)
    check(sum(cart)&65535==total,"Bad redraw checksum")
    return bytes(cart)


def capture(folder,image,route):
    folder=folder.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power fixture")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"roster.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_CREATION=str(route),
                   RS_BUSINESS=str(r.TEST/"creation_back.lua"))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=60",target,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=80,check=True)
        check(target.read_bytes()==image,"Changed cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    for i in (0,4,1,5,2,6,3,7):
        for side,cart in (("control",base),("trial",image)):
            capture(root/side/brook.prompt.ROUTES[i],cart,i)


def labels(picture,female,scale):
    from . import batch,latin
    for left,top,width,index,inset in ((64,23,128,int(female),48),(288,39,48,2,0),(384,39,48,int(female),0)):
        text,_,offset=brook.LABELS[index]
        actual={(x,y) for x in range(width) for y in range(16*scale)
                if picture.getpixel((left+x,top*scale+y))==(8,8,8)}
        wanted={(x-1+offset+inset,scale*y+dy)
                for x,y in latin.compose(text,batch.FONT)[0] for dy in range(scale)}
        check(actual==wanted,f"Incorrect {text} label at {left},{top}")


def verify_one(root,base,image,i):
    from PIL import ImageChops
    key=brook.prompt.ROUTES[i]
    a,b=[root/side/key for side in ("control","trial")]
    expected=brook.graphics()
    transfer=bytearray(1088)
    transfer[::2]=expected[:224]+expected[544:]
    for folder,cart in ((a,base),(b,image)):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart) and
              (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Mixed replay source")
        trace=r.read_trace(folder)
        check(trace[0]==(0,"sram","8192") and trace[-1]==(825,"done","825") and
              [(f,x[:6]) for f,t,x in trace if t=="call"]==[
                 (261,"C58831"),(330,"C589A3"),(600,"C58F24"),(606,"C587D8"),
                 (611,"C587FE"),(611,"C58803"),(612,"C589A3"),(751,"C58831")],
              "Unexpected return path")
        check((611,"call",f"C587FE {i//4:02X} 2D30 01C0") in trace,"Wrong redraw address or length")
        head=(folder/"redraw.bin").read_bytes()
        check(len(head)==448 and (folder/"before.vram").read_bytes()==transfer and
              (folder/"back.vram").read_bytes()==head+transfer[448:],"Changed roster tiles")
        check((head==transfer[:448])==(folder==b),"Incorrect control or redraw")
        state=(folder/"back.bin").read_bytes()
        actor=brook.prompt.ACTORS[i]
        check(len(state)==36 and state[0]==i//4 and state[26]==actor and
              state[-8:]==cart[0x3d1480+8*actor:0x3d1488+8*actor],"Changed selected hero")
    check(r.read_trace(a)==r.read_trace(b),"Changed roster event timing")
    for shot in ("choice","before","keyboard","back","again"):
        check((a/(shot+".bin")).read_bytes()==(b/(shot+".bin")).read_bytes(),"Changed selection state")
        left,right=[brook.status_panel.screenshot(path,shot) for path in (a,b)]
        diff=ImageChops.difference(left,right)
        if shot in ("before","back"):
            labels(right,i>=4,2)
        if shot=="back":
            for box in ((64,46,192,78),(288,78,336,110),(384,78,432,110)):
                check(diff.crop(box).getbbox() is not None,"Missing original damage")
                diff.paste((0,0,0),box)
        # The walking sprites advance independently of menu input.
        diff.paste((0,0,0),(40,22,92,90) if shot=="keyboard" else (44,106,94,366))
        check(diff.getbbox() is None,f"Unexpected pixel changes on {key} {shot} {diff.getbbox()}")


def verify(root,base,image):
    check(apply(base)==image,"Expected paired redraw controls")
    for i in range(8):
        verify_one(root,base,image,i)
    return 8


def snes_worker(route,library):
    import ctypes
    from unittest.mock import patch
    from . import core_boot as core
    shots={510:"before",586:"keyboard",690:"back",806:"again"}
    def press(frame,_):
        if frame<300:
            return core.START if frame>=120 and frame%30<4 else None
        if route>=4 and 300<=frame<304:
            return core.DOWN
        if 375<=frame<375+30*(route%4) and (frame-375)%30<4:
            return core.DOWN
        if frame%30<4:
            return {330:core.A,540:core.A,600:0,750:0}.get(frame-frame%30)
    def sample(ptr):
        return {"state":ctypes.string_at(ptr+0x3D83,26).hex(),
                "actor":ctypes.string_at(ptr+0xF000,2).hex(),
                "name":ctypes.string_at(ptr+0xF300,8).hex()}
    with patch.dict(core.NATURAL,{"roster":shots}),patch.object(core,"button",press), \
            patch.object(core,"opening_state",sample):
        core.run(Path(library),Path.cwd()/"trial.sfc",r.fills()["FF"],"roster")


def snes(root,base,image):
    import sys
    for i in (0,4):
        for side,cart in (("control",base),("trial",image)):
            d=root.resolve()/"snes9x"/side/brook.prompt.ROUTES[i]
            d.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=d) as tmp:
                path=Path(tmp)/"trial.sfc"
                path.write_bytes(cart)
                with (d/"log").open("w") as log:
                    subprocess.run([sys.executable,"-B","-m","tools.creation_back",str(i),
                                    r.CORES/"snes9x_libretro.dylib"],cwd=tmp,
                          env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])),
                          stdout=log,stderr=subprocess.STDOUT,timeout=45,check=True)
                check(path.read_bytes()==cart,"Changed Snes9x cartridge")
                for f in [*path.parent.glob("*.png"),path.parent/"core.json"]:
                    f.replace(d/f.name)
            (d/"image.sha256").write_text(r.sha(cart))


def verify_snes(root,base,image):
    import json
    from PIL import Image,ImageChops
    check(apply(base)==image,"Expected paired redraw controls")
    for i in (0,4):
        a,b=[root/"snes9x"/side/brook.prompt.ROUTES[i] for side in ("control","trial")]
        for folder,cart in ((a,base),(b,image)):
            check((folder/"image.sha256").read_text()==r.sha(cart),"Wrong Snes9x cartridge")
        report=json.loads((b/"core.json").read_text())
        check(report["core"]=="Snes9x" and report["frames"]==806 and
              json.loads((a/"core.json").read_text())==report,"Changed Snes9x route or state")
        state=report["state"]["690"]
        check(bytes.fromhex(state["actor"])[0]==brook.prompt.ACTORS[i] and
              state["name"]==report["state"]["586"]["name"],"Wrong actor or altered name")
        for shot in ("before","keyboard","back","again"):
            left,right=[Image.open(path/(shot+".png")).convert("RGB") for path in (a,b)]
            check(left.size==right.size==(512,224),"Wrong Snes9x screen dimensions")
            diff=ImageChops.difference(left,right)
            if shot in ("before","back"):
                labels(right,i==4,1)
            if shot=="back":
                for box in ((64,23,192,39),(288,39,336,55),(384,39,432,55)):
                    check(diff.crop(box).getbbox() is not None,"Missing Snes9x repro")
                    diff.paste((0,0,0),box)
            check(diff.getbbox() is None,"Changed Snes9x pixels beyond the three labels")
    return 2


def gallery(root):
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Returning from name entry</title>
<style>body{max-width:1070px;margin:3em auto;padding:0 1em;font:17px/1.5 system-ui;
background:#101820;color:#edf2e9}p{color:#c2d1d8}h2{color:#e3c587;margin-bottom:.25em}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,425px),1fr));gap:1em}
img{width:100%;image-rendering:pixelated}figure{margin:0}figcaption{margin:0 0 .4em}</style>
<small>ROMANCING SaGa 3 · CHARACTER CREATION</small><h1>Returning from name entry</h1>
<p>Press B on the keyboard heading to return to the roster. Both pages now use the same
English labels as before opening the keyboard. These are full Mesen frames at 690.</p>"""
    for key,caption in (("rowan8","Rowan · 8 MiB"),("juniper4","Juniper · 4 MiB")):
        for name in ("Julian","Sarah"):
            html+=f"<h2>{caption} · {name}</h2><section>"
            for side,title in (("control","Before"),("trial","Restored labels")):
                path=f"{key}/{side}/{name}/back.png"
                check((root/path).is_file(),"Missing roster capture")
                html+=f'<figure><figcaption>{title}</figcaption><a href="{path}"><img src="{path}" alt="{caption}, {name}, {title}"></a></figure>'
            html+="</section>"
    (root/"index.html").write_text(html+"</html>")


if __name__=="__main__":
    import sys
    snes_worker(int(sys.argv[1]),sys.argv[2])
