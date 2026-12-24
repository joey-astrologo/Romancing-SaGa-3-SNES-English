"""Native spell and held-button checks, including the shared field-menu reader."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import core_boot as core, regression as r
from .remaster import check

OUT=r.WORK/"help-use"/"final"
CORES=("snes9x","bsnes")


def worker(emulator):
    """A fresh process isolates each core and its callbacks."""
    offset=-3900 if emulator=="snes9x" else 0
    buttons={13320:core.SELECT,13440:core.DOWN,13470:core.A,13500:core.DOWN,13530:core.DOWN,
             13560:core.DOWN,13590:core.DOWN,13620:core.A,13710:core.LEFT,13860:core.DOWN,14040:core.DOWN}
    standard=core.button
    def driver(t,route):
        if t<13300+offset:
            if 1200<=t<1650:
                return core.A if t%4==0 else None
            return standard(t,"field-julian")
        if t%30<4:
            return buttons.get(t-t%30-offset)
    shots={t+offset:s for t,s in zip((13400,13690,13735,13884,14022,14080),
                                     ("field","skills","parry","artful1","artful2","sweep"))}
    with patch.dict(core.NATURAL,{"menu":shots}),patch.object(core,"button",driver):
        core.run(r.CORES/f"{emulator}_libretro.dylib",Path.cwd()/"test.sfc",r.fills()["FF"],"menu")


def libretro(folder,image,emulator):
    check(emulator in CORES,"Unexpected emulator")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        d=Path(tmp)
        (d/"test.sfc").write_bytes(image)
        env=dict(os.environ,PYTHONPATH=str(r.ROOT),HOME=tmp,RS3_CORES=str(r.CORES))
        with (folder/"run.log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.help_use","--worker",emulator],
                           cwd=d,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300,check=True)
        check((d/"test.sfc").read_bytes()==image,"Changed core cartridge")
        for path in (*d.glob("*.png"),d/"core.json"):
            (folder/path.name).write_bytes(path.read_bytes())
    (folder/"sha256.txt").write_text(r.sha(image)+"\n")


if __name__=="__main__" and sys.argv[1:2]==["--worker"]:
    worker(sys.argv[2])


def record(root,base,image):
    from . import help_modes,spell_menu
    check(help_modes.FINAL.get(r.sha(base))==r.sha(image),"Wrong merged pair")
    for name,script,hold,last in (("battle","help_use.lua",None,15101),
                                  ("squall","help_squall.lua",5850,15101),
                                  ("return","help_return.lua",5850,15501)):
        for side,rom in (("control",base),("trial",image)):
            spell_menu.capture(root/name/side,rom,script=script,last=last,tavern_hold=hold)
    record_modes(root,base,image)
    for em in CORES:
        for side,rom in (("control",base),("trial",image)):
            libretro(root/em/side,rom,em)


def pair(root,mode):
    from . import help_modes
    paths=root/mode/"control",root/mode/"trial"
    a,b=[(d/"sha256.txt").read_text().strip() for d in paths]
    check(help_modes.FINAL.get(a)==b,"Wrong cartridge pair in "+str(root/mode))
    return paths


def core_ink(study,emulator,lines):
    from . import help_atlas as atlas
    ink={(271+x,175+16*i+y) for i,s in enumerate(lines)
         for x,y in atlas.demo.helptext.latin.compose(s,atlas.demo.helptext.FONT)[0]}
    for y in range(175,207):
        for x in range(272,481):
            color=study.getpixel((x,y))
            if emulator=="snes9x":
                matches=((x,y) in ink)==(color in ((8,8,8),(8,8,131)))
            else:
                # bsnes 115 averages consecutive columns in high resolution.
                pixels=int((x-1,y) in ink)+int((x,y) in ink)
                matches=(color[0]>=132,47<=color[0]<=87,color==(2,2,2))[pixels]
            check(matches,f"Wrong {emulator} ink at {x},{y}")


def verify_core(root,emulator,records):
    from PIL import Image,ImageChops
    a,b=pair(root,emulator)
    first,second=[json.loads((d/"core.json").read_text()) for d in (a,b)]
    check(first==second and first["route"]=="menu" and first["frames"]==
          (10180 if emulator=="snes9x" else 14080),"Core state drift")
    check(len(first["state"])==(6 if emulator=="snes9x" else 0),"Lost core samples")
    samples={"parry":(15,0),"artful1":(17,0),"artful2":(17,2),"sweep":(110,0)}
    for name in ("field","skills",*samples):
        with Image.open(a/(name+".png")) as aa,Image.open(b/(name+".png")) as bb:
            before,after=aa.convert("RGB"),bb.convert("RGB")
        check(before.size==after.size==(512,224),"Unexpected core dimensions")
        delta=ImageChops.difference(before,after)
        if name in samples:
            k,j=samples[name]
            core_ink(after,emulator,records[k][0]["lines"][j:j+2])
            delta.paste(0,(264,175,483,207))
        check(delta.getbbox() is None,"Unexpected core pixels in "+name)
    return dict(version=first["version"],shots=first["captures"],states=len(first["state"]))


BATTLE=2601*(1024+1280+2)
FIELD=BATTLE+299*1024
STEP=1024+4+544


def menu_state(path):
    data=(path/"state.bin").read_bytes()
    check(len(data)==FIELD+1801*STEP,"Truncated per-frame sample")
    return data


def verify_mesen(root,mode):
    a,b=pair(root,mode)
    before,after=[(d/"use.tsv").read_text().splitlines() for d in (a,b)]
    check(before==[s for s in after if not s.endswith((" turn"," cancel"))] and
          (a/"trace.tsv").read_bytes()==(b/"trace.tsv").read_bytes(),"Timeline drift")
    x,y=menu_state(a),menu_state(b)
    check(x[:FIELD]==y[:FIELD],"Battle, party or RNG divergence")
    drift=[]
    for t in range(13300,15101):
        i=FIELD+(t-13300)*STEP
        check(x[i:i+1028]==y[i:i+1028],"Actor, cursor or mode drift")
        if x[i+1028:i+STEP]!=y[i+1028:i+STEP]:
            drift.extend((t,j,p,q) for j,(p,q) in enumerate(zip(x[i+1028:i+STEP],y[i+1028:i+STEP])) if p!=q)
    for start,stop,key in ((13770,13905,"down"),(13920,13980,"up")):
        check(all(f"{t} input {key}" in before for t in range(start,stop)),"Missing held direction")
    selections=[s for s in after if " help " in s]
    check(len(selections)==(48 if mode=="battle" else 49) and
          "13770 help 3 4 17 1" in selections and "13782 help 3 4 110 2" in selections,
          "Changed key repeat")
    turns=[s for s in after if s.endswith((" turn"," cancel"))]
    check(turns==([] if mode=="battle" else ["14251 turn"]),"Unexpected page while navigating")
    if mode=="squall":
        check("10870 battle C2384F FD2F36 6 6 74 88" in before and
              "11873 battle C2CC1A FD2F36 5 6 0 8" in before and
              "12725 battle C2E09C FD9A5E 5 6 0 0" in before and
              "14740 help 4 3 191 0" in before and x[-STEP+0x19c:-STEP+0x19e]==bytes((5,6)),
              "Missing Squall cast or cost")
    check(not drift,"Unexpected sprite drift")
    if mode=="return":
        verify_return(a,b)
    return dict(selections=len(selections),turns=turns,mp=x[-STEP+0x19c],bytes=len(x))


def verify_return(a,b):
    x,y=[(d/"field.bin").read_bytes() for d in (a,b)]
    check(len(x)==411*(544+1024) and x==y,"Changed encounter or actor after returning")
    for t in (13300,14495,14975,15050,15090,*range(15094,15111),15140,15200,15500):
        x,y=[(d/f"{t}.ram").read_bytes() for d in (a,b)]
        check(len(x)==len(y)==131072,"Incomplete WRAM")
        allowed=set()
        if t>13300:
            allowed.update((0x61b,0x61c,0x61d,0x64a,0x64b,0x64c))
        if 13300<t<15090:
            allowed.update((0x3729,0x372a,0x372b,0x3d97,0x3d98,0x3d99,0x3d9a))
        check(all(i in allowed or l==r for i,(l,r) in enumerate(zip(x,y))),f"WRAM drift at {t}")
        if t==15050:
            check(y[0x57b7]==8,"Stale HDMA window after Squall")
        if t==15090:
            check(y[10:12]==bytes.fromhex("f603"),"Changed field seed")


MODES=("forget","reorder-skills","reorder-spells")


def record_modes(root,base,image):
    from . import spell_menu
    pair(root,"return")
    for mode in MODES:
        for side,rom in (("control",base),("trial",image)):
            spell_menu.capture(root/mode/side,rom,script="help_modes.lua")


# Raw VRAM persists while the window is hidden. Only compare these ranges
# while a mapped description is visible, including the native page switch.
VISIBLE={
    "forget":((14043,14132,15,1),(14132,14252,17,1),(14252,14310,17,2),
              (14530,14589,17,2),(14589,14709,17,1),(14709,14730,17,2)),
    "reorder-skills":((13713,13772,15,1),(13772,13892,17,1),(13892,13950,17,2)),
    "reorder-spells":((13692,13772,191,1),(13772,13892,208,1),(13892,13950,208,2),
                      (13960,14019,208,2),(14019,14130,208,1)),
}
MODAL={
    "forget":({"c53ec9":265,"c53ffc":200},[14251,14588,14708],["14410 assist 17"]),
    "reorder-skills":({"c541c0":178},[13891],[]),
    "reorder-spells":({"c55746":178},[13891,14018],["13670 assist 208"]),
}
SHOTS={
    "forget":((14170,17,1),(14290,17,2),(14650,17,1)),
    "reorder-skills":((13810,17,1),(13930,17,2)),
    "reorder-spells":((13750,191,1),(13870,208,1),(13990,208,2),(14050,208,1)),
    "return":((13730,15,1),(13990,17,1),(14180,17,1),(14300,17,2),(14775,191,1)),
    "squall":((13730,15,1),(13990,17,1),(14180,17,1),(14300,17,2),(14775,191,1),(14870,191,1)),
    "battle":((13730,15,1),(13990,16,1),(14180,16,1),(14300,16,1))
}


def verify_modes(root,mode,records):
    from collections import Counter
    a,b=pair(root,mode)
    first,second=[(d/"actions.tsv").read_text().splitlines() for d in (a,b)]
    calls,turns,assists=MODAL[mode]
    check(first==[s for s in second if not s.endswith(" turn")],"Modal timeline drift")
    check(Counter(s.split()[-1] for s in first if " modal " in s)==calls,"Wrong modal hooks")
    check([s for s in first if " assist " in s]==assists,"Wrong assistance")
    check([s for s in second if s.endswith(" turn")]==[f"{t} turn" for t in turns],"Wrong turn")
    frames=1281 if mode=="forget" else 581
    x,y=[(d/"frames.bin").read_bytes() for d in (a,b)]
    stride=1024+544+4+1664
    check(len(x)==len(y)==frames*stride,"Missing frames")
    for i in range(0,len(y),stride):
        check(x[i:i+1572]==y[i:i+1572],"Modal actor, cursor, mode or sprite drift")
    if mode=="reorder-spells":
        check(y[-stride+0x1bf:-stride+0x1c1]==bytes((208,191)),"Lunar Light failed to swap")
    else:
        check(y[0x237:0x23a]==bytes((15,17,110)),"Changed initial skills")
        last=bytes((15,110,17) if mode=="forget" else (17,15,110))
        check(y[-stride+0x237:-stride+0x23a]==last,"Skills failed to change")
        if mode=="forget":
            j=(14400-13620)*stride
            check(y[j+0x237:j+0x23a]==bytes((15,110,255)),"Artful Slash still equipped")
    visible=0
    for start,end,k,page in VISIBLE[mode]:
        expected=records[k][1][page-1]
        for t in range(start,end):
            i=(t-13620)*stride+1572
            check(y[i:i+1664:2]==expected and x[i+1:i+1664:2]==y[i+1:i+1664:2],
                  f"Description drift in {mode} at {t}")
            visible+=1
    return dict(frames=frames,visible=visible,turns=turns,assists=assists)


# Mesen's screenshot can pick up either phase of the blinking hand, even
# on a repeat of the same cartridge. Pin its silhouette and both sets of
# RGB values. The frame-by-frame sprite comparison above is independent.
BLINK={
    "forget":(252,330,"0548224b742220cf47a66931f8d3a0022c8294831d6d7c5d66eaec91cdad022d",
              "473a8ed7d333f13b0dad66ee1e44154f6536163f81a6ce829dd5c7c49005a4c2",
              "7a568a90faedbc61f4c0b4beca74fcce0a64815ea9d5103fb5ffdeaffc00a294"),
    "reorder-spells":(0,108,"b9fefe2ed8204c10cfa1badc975990529556cb92a7b79707b73fcf5404ae2fae",
                      "0128b50a28ce0dee57c70c73301d32bc11f63821bf2b22e52d0aec3c0af952e3",
                      "bf6d321494ac9981680f184a30401d58cb1a644efaa9acc169d3546ac05f0de9")}


def blink(mode,diff,first,second):
    x,y,shape,a,b=BLINK[mode]
    points=[(u,v) for v in range(28) for u in range(32)
            if any(diff.getpixel((x+u,y+v)))]
    check(r.sha(bytes(i for p in points for i in p))==shape,"Changed pointer shape")
    colors={r.sha(bytes(i for u,v in points for i in img.getpixel((x+u,y+v)))) for img in (first,second)}
    check(colors=={a,b},"Changed pointer pixels")
    diff.paste(0,(x,y,x+32,y+28))


def verify(root,rowan):
    from functools import partial
    from . import help_atlas as atlas,help_modes,help_merge
    check(r.sha(rowan)==atlas.rx.PARENT,"Expected Rowan")
    records=atlas.entries(rowan)
    result={}
    named=(root/"return/trial/sha256.txt").read_text().strip()==help_modes.FINAL[help_merge.ELM]
    for em in CORES:
        check(all((d/"sha256.txt").read_bytes()==(ref/"sha256.txt").read_bytes()
                  for d,ref in zip(pair(root,em),pair(root,"return"))),"Mixed core evidence")
        result[em]=verify_core(root,em,records)
    for mode in SHOTS:
        a,b=pair(root,mode)
        check(all((d/"sha256.txt").read_bytes()==(ref/"sha256.txt").read_bytes()
                  for d,ref in zip((a,b),pair(root,"return"))),"Mixed cartridge evidence")
        result[mode]=verify_modes(root,mode,records) if mode in MODES else verify_mesen(root,mode)
        for t,k,p in SHOTS[mode]:
            pointer=None
            if named and (mode,t) in (("forget",14170),("forget",14290),("reorder-spells",13870)):
                pointer=partial(blink,mode)
            for tick in ([t,t+4] if pointer else [t]):
                atlas.shot(a/f"{tick}.png",b/f"{tick}.png",records[k][0]["lines"][2*p-2:2*p],pointer=pointer)
    from PIL import Image,ImageChops
    for mode,t in (("squall",11900),("return",15120)):
        x,y=pair(root,mode)
        with Image.open(x/f"{t}.png") as first,Image.open(y/f"{t}.png") as second:
            check(ImageChops.difference(first.convert("RGB"),second.convert("RGB")).getbbox() is None,
                  "Battle or return pixels changed")
    result["sha256"]=(root/"return/trial/sha256.txt").read_text().strip()
    return result


def gallery(root,rowan):
    from html import escape
    report=verify(root,rowan)
    html=['''<!doctype html><meta charset="utf-8"><title>Help in use</title>
<style>body{max-width:1080px;margin:auto;padding:24px;background:#121422;color:#eee;
font:17px/1.5 system-ui}div{display:grid;grid-template-columns:1fr 1fr;gap:14px}
img{width:100%;image-rendering:pixelated}h2{margin-top:44px;color:#f5ce85}
a{color:#b5d6ff}figure{margin:0}figcaption{margin-bottom:6px}</style>
<h1>Help in use</h1><p>Private 8 MiB trial • <a href="report.json">Measurements</a></p>
<p>Every pair shows the earlier short text on the left and the full Steam wording on the right.
Select a picture to view its original pixels. Actual controller input drives both cartridges.
The two assisted sections identify their setup.</p>''']
    def show(mode,tag,title):
        html.append(f"<h3>{escape(title)}</h3><div>")
        for side,caption in (("control","Earlier help"),("trial","Full help")):
            src=f"{mode}/{side}/{tag}.png"
            html.append(f'<figure><figcaption>{caption} · {tag}</figcaption><a href="{src}">'
                        f'<img loading="lazy" alt="{caption} {escape(title)}" src="{src}"></a></figure>')
        html.append("</div>")
    html.append("<h2>Squall in the forest</h2><p>Thomas spent 1 MP in combat. His balance remained "
                "5 of 6 through the menus. The spoken Japanese battle label is unchanged.</p>")
    show("squall",11900,"Thomas casts Squall")
    show("squall",14775,"Squall in the field menu")
    html.append("<h2>Held controls</h2><p>After 135 frames holding Down and 60 holding Up, "
                "Khalid selects a swap and cancels it. Artful Slash returns to page one.</p>")
    show("squall",14180,"Artful Slash after canceling")
    show("squall",14300,"The second page")
    html.append("<h2>Inside the selection menus</h2>")
    show("reorder-skills",13930,"Swapping Parry and Artful Slash")
    show("forget",14290,"Forgetting Artful Slash")
    show("forget",14650,"Relearning Artful Slash with an assisted mastery flag")
    show("reorder-spells",13870,"Assisted Lunar Light in the second movable slot")
    show("reorder-spells",13990,"Lunar Light after exchanging places with Squall")
    html.append("<h2>Returning to the field</h2><p>Restoring the original hidden window height "
                "preserved the field random seed and subsequent movement.</p>")
    show("return",15120,"Same forest positions after leaving the menus")
    for em in CORES:
        html.append(f'<h2>{em.title()} {escape(report[em]["version"])}</h2>')
        show(em,"artful1","Artful Slash, page one")
        show(em,"artful2","Artful Slash, page two")
    (root/"index.html").write_text("\n".join(html)+"\n")
    (root/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    return report
