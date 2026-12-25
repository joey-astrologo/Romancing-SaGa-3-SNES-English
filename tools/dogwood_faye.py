"""Private trial of the third enemy's name on the Dogwood gate candidate."""
from contextlib import closing
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from unittest.mock import patch
import zlib

from . import battle_response as b, battle_response_items as items, spruce_cases as spruce
from .remaster import check

r=b.r
ROOT=r.WORK/"dogwood-faye"
BASE=b.GATE
SHA="465789b2d0666f0cf8d5ab4439e9d7c35237a391297781add7305939d2a2a95f"
# Item number, output folder, first observed actor call, screenshot.
SETS=((5,"wind",11171,11194),(0,"0",10866,10890),(6,"6",10866,10890))
SIDES=("control","f1065")


def edits(image):
    """Reuse the Spruce actor renderer from ED:5EE5, with a guarded new entry."""
    check(r.sha(image)==BASE,"Wrong Faye parent")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        row=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                       "WHERE category='enemies' AND slot=240").fetchone()
    check(row==(0x3d1200,image[0x3d1200:0x3d1208],"フェイ","フェイ","Faye"),
          "Changed Faye source")
    check(r.sha(image[0x3fecb6:0x3fed00])=="19cba91153b724d6383ca7bc3144f788b1d585fb1f760343fb28c87b509b0398"
          and r.rom_bytes()[0x3fecb6:0x3fed00]==b"\xff"*74 and image[0x3fecf6:0x3fed00]==b"\xff"*10
          and bytes.fromhex("f6ecff")not in image,"Unexpected actor dispatch or branch target")
    check(image[0x5e6c20:0x5e7000]==image[0x1e6c20:0x1e7000]and
          r.sha(image[0x5e6c20:0x5e7000])=="699d61bdb79a619e6dbfefc15e26f5b4fd4aeb293cf06972c494a4425ea3bb92",
          "Changed actor mirror")
    old=image[0x2d5ee5:0x2d5ee5+73]
    check(r.sha(old)=="4ff7038ec1a3e7f9b6478cce14a937ec7395a6d81d37de0988a76fd40700df35"
          and r.sha(image[0x16b1e6:0x16b1ef])=="7d10981c1f89ca05c15342ce8c62656448278222f85a992f2837023625ab134e",
          "Changed actor renderer or timing loop")
    gate=b.birch.name_entry.assemble("dogwood_faye")
    check(gate==bytes.fromhex("c00b0ad00ea480c00400d007a49ec0b515f0045cc0ecff"),"Changed third actor gate")
    for before,after in (("a090b4","a09096"),("a090b6","a09098"),("a24a04","a22904")):
        check(old.count(bytes.fromhex(before))==1,"Missing row or delay")
        old=old.replace(bytes.fromhex(before),bytes.fromhex(after))
    return [(0x3fecdf,b"\x16"),(0x3fecf6,bytes.fromhex("5c206c5e")),(0x5e6c20,gate+old)]


def apply(image):
    trial=b.shortcuts.center.m.yew.join(image,image,edits(image))
    check(r.sha(trial)==SHA,"Wrong Faye trial")
    return trial


def capture(root):
    """Serialize the three Snes9x setups and one assisted Mesen draw per side."""
    base=(r.WORK/"dogwood/gate/test.sfc").read_bytes()
    for side,image in zip(SIDES,(base,apply(base))):
        path=root.resolve()/side
        path.mkdir(parents=True)
        (path/"test.sfc").write_bytes(image)
        shutil.copy(b.shortcuts.center.CONTROL/"start.mss",path/"start.mss")
        b.shortcuts.spell_menu.capture(path/"defend",image,script="dogwood_faye.lua",
                                      last=13300,tavern_hold=5850)
        for k,name,_,_ in SETS:
            d=path/name
            d.mkdir()
            (d/"test.sfc").write_bytes(image)
            with (d/"run.log").open("w")as log:
                subprocess.run([sys.executable,"-B","-m","tools.dogwood_faye",str(k)],
                    env=dict(os.environ,HOME=str(d),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),
                             RS3_CORES=str(r.CORES)),cwd=d,stdout=log,stderr=subprocess.STDOUT,
                    timeout=180,check=True)


def _same(dirs,name,size=None):
    a,b=[(d/name).read_bytes()for d in dirs]
    check(a==b and (size is None or len(a)==size),"Changed "+name)
    return a


def _mesen(pair,images,*,end_pair=None):
    dirs=[p/"defend"for p in pair]
    check(_same(pair,"start.mss")== (b.shortcuts.center.CONTROL/"start.mss").read_bytes(),
          "Unexpected opening checkpoint")
    for path,image in zip(dirs,images):
        check((path/"sha256.txt").read_text().strip()==r.sha(image),"Unexpected Mesen image")
    trace=_same(dirs,"actor.tsv").decode().splitlines()
    check(trace==["C2C9E2 1200 0A0B 0004 15B5 B4FD 1200 0010 1F64 24 3877129172",
                  "C2C9E6 1200 0A0B 0004 15B5 96FD 1200 000F 1F64 24 3877331498"],
          "Changed name registers or master clocks")
    check(r.sha(_same(dirs,"state.bin",2800*2308))==b.STATE,"Unexpected Defend samples")
    _same(dirs,"C2C9E2.bin",0x3800)
    for key in ("C2C9E2.dp","C2C9E6.dp"):
        _same(dirs,key,256)
    for key in ("01-C23C48.bin","01-C23C4C.bin","video.bin","draw.tsv","layer.tsv","light.tsv",
                "01.png","91.png","93.png"):
        _same(dirs,key)
    if end_pair is None:
        _same(dirs,"end.png")
    else:
        check(tuple(r.sha((d/"end.png").read_bytes())for d in dirs)==end_pair,"Changed background phases")
    left,right=[(d/"C2C9E6.bin").read_bytes()for d in dirs]
    check(len(left)==0x3800 and spruce.translated(left,0x8200,0x9690,"Faye")==right,
          "Unexpected row destination or Bold graphics")
    spruce.screen(dirs[0]/"92.png",dirs[1]/"92.png","Faye",80,79)
    return dict(samples=2800,clocks=3877331498-3877129172,delta=0)


def _item(pair,images,k,name,first,shot,*,extra=None):
    from PIL import Image
    dirs=[p/name for p in pair]
    for d,image in zip(dirs,images):
        check((d/"test.sfc").read_bytes()==image,"Unexpected Snes9x image")
    end=items.forest.EVENTS[k][2]
    frames=end+2571-items.forest.FIRST
    a,c=[zlib.decompress((p/"party.z").read_bytes())for p in dirs]
    check(a==c and len(a)==frames*items.forest.STRIDE,"Changed battle, bag, RNG or return")
    for offset in (95,1180,1220,1280,1470):
        _same(dirs,f"{offset}.bin",131072)
    log=[row.split()for row in _same(dirs,"probe.tsv").decode().splitlines()]
    check([int(x[0])for x in log]==list(range(10000,end+51))and all(len(x)==11 for x in log),
          "Incomplete forest trace")
    check([int(x[0])for x in log if x[1:5]==["fd1200","15b5","0a0b","0004"]]==list(range(first,first+3)),
          "Wrong Faye source, location or slot")
    source="fd3864"if k==5 else "fd358a"
    check(log[first+3-10000][1:4]==[source,"15b5","0105"],"Wrong action title")
    screens=items.forest.frames(k,True,None)
    if extra is not None:
        check(not set(extra)&(set(screens)|{shot}),"Duplicate actor frame")
        screens.update(extra)
    for label in screens.values():
        _same(dirs,label+".png")
    screens[shot]="wind"
    meta=json.loads(_same(dirs,"core.json"))
    check(meta["core"]=="Snes9x"and meta["captures"]=={str(t):name for t,name in screens.items()},
          "Changed item recording schedule")
    spruce.screen(dirs[0]/"wind.png",dirs[1]/"wind.png","Faye",80,79)
    with Image.open(dirs[1]/"wind.png")as im:
        px=im.convert("RGB")
        white=(222,)*3
        xs=[x for x in range(64,122)for y in range(79,95)if px.getpixel((x,y))==white]
        check([px.getpixel((x,89))for x in (62,63,122,123)]==[white,(24,)*3,(24,)*3,white],
              "Unexpected panel edges")
        margins=[min(xs)-64,121-max(xs)]
        check(margins==[17,17],"Unexpected Faye spacing")
    return dict(item=k,folder=name,source=source,frames=frames,frame=shot,through=end+2570,margins=margins)


def verify(root=ROOT):
    pair=[root/side for side in SIDES]
    images=[(p/"test.sfc").read_bytes()for p in pair]
    check(images[1]==apply(images[0]),"Wrong pair")
    rows=[_item(pair,images,*params)for params in SETS]
    return dict(parent=BASE,candidate=SHA,rows=rows,mesen=_mesen(pair,images))


def gallery(root=ROOT):
    report=verify(root)
    out=['''<!doctype html><meta charset="utf-8"><title>Third enemy · Faye</title>
<style>body{margin:3rem auto;max-width:1090px;background:#16212e;color:#eef6ff;font:17px/1.5 system-ui}
section{display:flex;gap:2%;margin:1em 0 3em}figure{margin:0;width:49%}img{width:100%;image-rendering:pixelated}
figcaption{color:#b2dff3;margin:0 0 .65rem}h1,h2{margin-bottom:0}p{max-width:75ch}</style>
<h1>Faye in the third enemy slot</h1>
<p>Only the lower name changes. The 24-pixel name has 17 clear columns on either side, measured to the white strokes. Each pair is an actual Snes9x capture. Test equipment was supplied before battle. The same controller sequence played both fights.</p>''']
    for row in report["rows"]:
        title="Wind Dart"if row["item"]==5 else "Sylvan Dart · action still Japanese"
        out.append(f'<h2>{title}</h2><p>Item {row["item"]} · Frame {row["frame"]} · {row["frames"]:,} matching samples through frame {row["through"]}</p><section>')
        for side,label in zip(SIDES,("Earlier · フェイ","Trial · Faye")):
            path=f'{side}/{row["folder"]}/wind.png'
            out.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img src="{path}" alt="{label}"></a></figure>')
        out.append("</section>")
    out.append('''<p>All 20,276 state samples and 15 full memory snapshots match. A separate Mesen test supplied the observed slot and coordinates during the name draw. Both versions returned in 202,326 master clocks with identical registers and direct page.</p>''')
    (root/"index.html").write_text("\n".join(out))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    k=int(sys.argv[1])
    frames=items.forest.frames(k,True,None)
    frames[next(shot for i,_,_,shot in SETS if i==k)]="wind"
    with patch.object(items.forest,"frames",return_value=frames):
        items.run(k)
