"""Sylvan Dart on the two observed Faye actors, tested independently of Dogwood."""
from contextlib import closing
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from unittest.mock import patch
import zlib

from . import camp_original, dogwood_faye as f
from .remaster import check

b,r,forest=f.b,f.r,f.items.forest
ROOT=r.WORK/"dogwood-sylvan"
BASE=f.SHA
SHA="914124ebf82d39c02b5eba7b6812ef2530a708de559fc1a227f548fff2ddb44f"
EARLY="d50b33efa6d554a6c8655a6e7fe9ada381bcb9ca835998cecaffe3664d12bf6d"
NEGATIVE="5d70cecb3239b913cb86ca9ff7bf672391540feb1dbf6fd5b33ad45385b8002b"
ITEMS=("Balm","Quality Balm","Supreme Balm","Panacea","Depetrifier","Faerie Stone","Celestial Dust",
       "Everfrost Crystal")
PROBES={False:"ee5f6a486b4b8f24a3130b0764c26d8b6a566a4c0fff07d74d5f02c430fd8fd9",
        True:"1b1d5573939d1f881444737cdf93d5811ced6f83f95fa468c2bd271c23b9c833"}
NAME="Sylvan Dart"
# First probe, actor, visible frame and file name.
CASES={
    0:((10869,"15b5",10890,"wind"),(11052,"15a6",11074,"second")),
    7:((10869,"15b5",10890,"wind"),(11052,"15a6",11074,"second")),
    5:((10991,"15a6",11014,"second"),),
    6:((10869,"15b5",10890,"wind"),(11052,"15a6",11074,"second"),(12839,"15a6",12862,"third")),
}


for item in (1,2,3,4):
    CASES[item]=((10869,"15a6",10890,"wind"),(11052,"15b5",11074,"second"))
    if item in (1,2):
        CASES[item]+=((12999,"15a6",13022,"third"),)


def strip():
    """Repack the measured, centered mask in the two native 96-pixel rows."""
    margins,ink=b.layout(NAME,88)
    check(margins==(14,15),"Unexpected title spacing")
    edge={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}
    check(all(0<=x<88 and 0<=y<16 for x,y in edge),"Clipped title")
    data=bytearray(384)
    for row in (0,1):
        data[row*192:row*192+16]=bytes.fromhex("fc85fc86")*4
        for y in range(8):
            for x in range(88):
                p=x,8*row+y
                color=1 if p in ink else 3 if p in edge else 2*((x+y)&1)
                pos=row*192+16+(x//8)*16+2*y
                for plane in (0,1):
                    data[pos+plane]|=((color>>plane)&1)<<(7-(x%8))
    return bytes(data)


def edits(image,*,early=False):
    check(r.sha(image)==BASE,"Wrong Sylvan Dart parent")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        row=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                       "WHERE category='enemy_skills' AND slot=97").fetchone()
    check(row==(0x3d358a,image[0x3d358a:0x3d3594],"エルフダート","エルフダート",NAME)
          and row[1]==bytes.fromhex("85aa9dd5e59550505050"),"Changed action record")
    check(image[0x5e6c80:0x5e7000]==image[0x1e6c80:0x1e7000]and
          r.sha(image[0x5e6c80:0x5e7000])=="c544df9570f6ade84f0aa56d11b5ca8ef762b6dd8088ecb7f88a276ee52d2df0",
          "Occupied action mirror")
    check(r.sha(image[0x3a5e16:0x3a5e80])=="c5b3fd418794f6c677bdf52851f89807950b9a51cf2394dab62e21003f9fbe91"
          and image[0x3a5e7a:0x3a5e80]==r.rom_bytes()[0x3a5e7a:0x3a5e80]==b"\xff"*6
          and all(i.to_bytes(3,"little")not in image for i in range(0xfa5e7a,0xfa5e80)),
          "Changed fast path or used jump slot")
    old=image[0x2d5e7d:0x2d5ec6]
    check(r.sha(old)=="24343b3ffc2db68fc0d5c326f6964febf8f16f34e5e3c3a51ba25e8f97af752a"
          and old[30:36]==bytes.fromhex("d0045c50e1d9")and old[58:64]==bytes(6)
          and r.sha(image[0x19e150:0x19e17d])=="5a5d81dff2731fdcbab2fb5e75dba08ce85a66e7e2dd5ff7cc8c3635a77e736e",
          "Changed Feint reader, padding or delay")
    # The new branch and bank transfer cost Feint 54 clocks. Add three
    # NOPs (36 clocks) and subtract three iterations (90). All other paths
    # pass over this delay. Keep the beginning and old failure target fixed.
    slow=bytes.fromhex("07eaeaea")+old[32:58]
    code=b.birch.name_entry.assemble("dogwood_sylvan",defines=("EARLY",)if early else ())
    check(len(code)==131,"Unexpected Sylvan Dart code")
    return [(0x19e177,b"\xb3"),(0x2d5e7d+31,slow),(0x3a5e5d,bytes.fromhex("b01b")),
            (0x3a5e7a,bytes.fromhex("5c806c5e")),(0x5e6c80,code),(0x5e6d20,strip())]


def apply(image):
    trial=b.shortcuts.center.m.yew.join(image,image,edits(image))
    check(r.sha(trial)==SHA,"Changed Sylvan Dart trial")
    return trial


def balanced(image):
    """Move only the wait to preserve the earlier interrupted stack depth."""
    trial=b.shortcuts.center.m.yew.join(image,image,edits(image,early=True))
    check(r.sha(trial)==EARLY,"Changed early-wait trial")
    return trial


def _key(k):
    return {0:"0",5:"wind",6:"6"}.get(k,"episodes/"+str(k))


def frames(k):
    result=forest.frames(k,True,None)
    if k==5:
        result[11194]="wind"
    for _,_,frame,label in CASES.get(k,()):
        result[frame]=label
    return result


def capture(root,*,early=True):
    """Collect the local two-cartridge trial, serially, in a fresh folder."""
    base=f.apply((r.WORK/"dogwood/gate/test.sfc").read_bytes())
    for side,image in zip(("control","pre"if early else "p4"),(base,balanced(base)if early else apply(base))):
        path=root.resolve()/side
        path.mkdir(parents=True)
        (path/"test.sfc").write_bytes(image)
        shutil.copy(b.shortcuts.center.CONTROL/"start.mss",path/"start.mss")
        b.shortcuts.spell_menu.capture(path/"defend",image,script="dogwood_sylvan.lua",last=13300,tavern_hold=5850)
        camp_original.trial(path/"camp",image,"monika",camp_original.WIDE,candidate=r.sha(image))
        for k in range(8):
            d=path/_key(k)
            d.mkdir(parents=True)
            (d/"test.sfc").write_bytes(image)
            with (d/"run.log").open("w")as log:
                subprocess.run([sys.executable,"-B","-m","tools.dogwood_sylvan",str(k)],
                    env=dict(os.environ,HOME=str(d),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),
                             RS3_CORES=str(r.CORES)),cwd=d,stdout=log,stderr=subprocess.STDOUT,
                    timeout=180,check=True)


def screen(left,right):
    from PIL import Image,ImageChops
    with Image.open(left)as a,Image.open(right)as c:
        old,new=a.convert("RGB"),c.convert("RGB")
    check(old.size==new.size==(256,224) and
          ImageChops.difference(old,new).getbbox()==(31,7,111,23),"Changed battlefield or panel")
    margins,ink=b.layout(NAME,88)
    edge={(x+dx,y+dy)for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for tone,expected in ((222,ink),(24,edge)):
        found={(x-32,y-7)for x in range(30,120)for y in range(7,23)if new.getpixel((x,y))==(tone,)*3}
        check(found==expected,"Incorrect Sylvan Dart lettering or outline")
    return dict(margins=list(margins),ink=len(ink),outline=len(edge))


def _item(dirs,k,images,early,changes):
    for path,image in zip(dirs,images):
        check((path/"test.sfc").read_bytes()==image,"Different forest item image")
    end=forest.EVENTS[k][2]
    total=end+2571-forest.FIRST
    left,right=[zlib.decompress((d/"party.z").read_bytes())for d in dirs]
    check(left==right and len(left)==total*forest.STRIDE,"Changed gear, party, fight or roaming")
    snapshots=0
    for t in (95,1180,1220,1280,1470):
        name=f"{t}.bin"
        if k==2 and not early:
            a,c=[(d/name).read_bytes()for d in dirs]
            check(len(a)==len(c)==131072 and a[0x1f31:0x1f33]==bytes.fromhex("49bd")
                  and c==a[:0x1f31]+bytes.fromhex("00cf")+a[0x1f33:],"Unexpected Supreme Balm stack")
        else:
            f._same(dirs,name,131072)
            snapshots+=1
    schedule=frames(k)
    meta=json.loads(f._same(dirs,"core.json"))
    check(meta["core"]=="Snes9x"and meta["captures"]=={str(t):v for t,v in schedule.items()},
          "Different forest inputs or captures")
    for name in set(schedule.values())-{q[-1]for q in CASES[k]}:
        f._same(dirs,name+".png")
    a,c=[[row.split()for row in (d/"probe.tsv").read_text().splitlines()]for d in dirs]
    check(len(a)==len(c)==end-9949,"Missing RAM observations")
    observed=[(int(x[0]),x[2])for x in a if x[1]=="fd358a"and x[6]=="0a"and x[3:5]==["0105","0006"]]
    check(observed==[(first,actor)for first,actor,_,_ in CASES[k]],"Unexpected Sylvan Dart route")
    active={first+t:t for first,actor in observed for t in range(1,38)}
    for i,(x,y)in enumerate(zip(a,c),10000):
        check(len(x)==len(y)==11 and int(x[0])==i,"Missing probe columns")
        if i not in active:
            check(x==y,"Difference outside action transfer")
            continue
        diff=[(j,u,v)for j,(u,v)in enumerate(zip(x,y))if u!=v]
        allowed=(3,7,8)if early else (1,3,7,8)
        check(diff and all(j in (allowed if active[i]<=2 else (8,))for j,_,_ in diff),
              "Changed time, gameplay or active period")
        changes.append((k,i,diff))
    scenes=[]
    for first,actor,shot,name in CASES[k]:
        scene=screen(*(d/(name+".png")for d in dirs))
        scenes.append(dict(scene,actor=actor.upper(),first=first,frame=shot,file=name+".png"))
    return dict(item=ITEMS[k],index=k,frames=total,through=end+2570,snapshots=snapshots,scenes=scenes)


def _timing(pair,images,early):
    dirs=[path/"defend"for path in pair]
    check(f._same(pair,"start.mss")== (b.shortcuts.center.CONTROL/"start.mss").read_bytes(),
          "Unexpected Defend checkpoint")
    for path,image in zip(dirs,images):
        check((path/"sha256.txt").read_text().strip()==r.sha(image),"Unexpected Mesen image")
    check(r.sha(f._same(dirs,"state.bin",2800*2308))==
          "ab67eaa1bacce0d706a25a49476f0f5032bf7735b173f5c595fce9b69a5d304a","Different Mesen route")
    for key in ("01-C23C48.bin","01-C23C4C.bin","video.bin","draw.tsv","layer.tsv","light.tsv",
                "01.png","92.png","93.png","end.png"):
        f._same(dirs,key)
    before,after=[(d/"turn.tsv").read_bytes()for d in dirs]
    check(r.sha(before)=="f413b749fee48b6a42325b2c120b3cf17c59b9afa2002d7c43e054090be8c072",
          "Changed Mesen timing fixture")
    a,c=[[row.split()for row in data.decode().splitlines()]for data in (before,after)]
    clock=-2 if early else 4
    check(len(a)==len(c)==9 and all(x[:-2]+x[-1:]==y[:-2]+y[-1:]for x,y in zip(a,c))
          and [int(y[-2])-int(x[-2])for x,y in zip(a,c)]==[0,clock,clock]+[0]*6,
          "Unexpected master clock, register or scanline")
    screen(dirs[0]/"91.png",dirs[1]/"91.png")
    expected=bytearray(f._same(dirs,"1-C2CC78.bin",12288))
    f._same(dirs,"1-C2CC78.dp",256)
    for row in (0,1):
        p=0x430+512*row
        expected[p:p+192]=strip()[192*row:192*(row+1)]
    for pc in ("C2CC7C","C2CCA4"):
        check(expected==(dirs[1]/("1-"+pc+".bin")).read_bytes(),"Unexpected Sylvan tile movement")
        src,dst=[(d/("1-"+pc+".dp")).read_bytes()for d in dirs]
        check(len(src)==256 and src[250:253]==bytes.fromhex("bbaefe")and
              dst==src[:250]+bytes([0x64 if early else 7])+src[251:],"Unexpected direct-page change")
    for i in (2,3):
        for pc in ("C2CC78","C2CC7C","C2CCA4"):
            for suffix,n in (("bin",12288),("dp",256)):
                f._same(dirs,f"{i}-{pc}.{suffix}",n)
    return dict(samples=2800,sylvan=clock,feint=0,native=0)


def _monika(pair,images):
    dirs=[p/"camp/monika"/camp_original.WIDE for p in pair]
    for d,image in zip(dirs,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(image),"Unexpected wide-name cartridge")
    trace=f._same(dirs,"trace.tsv").splitlines()
    check(len(trace)==35900 and trace[-1].startswith(b"36999 B3E "),"Incomplete camp trace")
    f._same(dirs,"states.z")
    f._same(dirs,"core.json")
    pictures={p.name for p in dirs[0].glob("*.png")}
    check(len(pictures)==37 and {p.name for p in dirs[1].glob("*.png")}==pictures,"Different camp shots")
    for name in pictures:
        f._same(dirs,name)
    return dict(frames=len(trace),shots=len(pictures))


def verify(root=ROOT,*,early=True):
    pair=[root/"control",root/("pre"if early else "p4")]
    base,trial=images=[(p/"test.sfc").read_bytes()for p in pair]
    check(trial==(balanced if early else apply)(base),"Wrong Sylvan Dart pair")
    changes=[]
    rows=[_item([p/_key(k)for p in pair],k,images,early,changes)for k in range(8)]
    check(len(changes)==666 and r.sha(repr(changes).encode())==PROBES[early],
          "Changed temporary draw, source, stack or staging buffer")
    return dict(parent=BASE,candidate=r.sha(trial),rows=rows,frames=sum(q["frames"]for q in rows),
                snapshots=sum(q["snapshots"]for q in rows),actions=sum(len(q["scenes"])for q in rows),
                mesen=_timing(pair,images,early),monika=_monika(pair,images))


def gallery(root=ROOT):
    data=verify(root)
    prior=verify(root,early=False)
    check(prior["frames"]==data["frames"]and prior["snapshots"]==35,"Wrong earlier trial")
    out=['''<!doctype html><meta charset="utf-8"><title>Sylvan Dart · Faye</title>
<style>body{margin:2em auto;max-width:1080px;background:#142133;color:#f8f4ec;font:17px/1.55 system-ui}
h1,h2{margin-bottom:.35em}p{max-width:78ch}a,small,figcaption{color:#bfdef8}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em;margin:1em 0 2em}
figure{margin:0}img{width:100%;image-rendering:pixelated}details{border-top:1px solid #59768a;padding:1em 0}
summary{cursor:pointer}</style><h1>Sylvan Dart</h1>
<p>The two fairies share Steam enemy skill 97. The original window leaves 14 pixels on the left and 15 on the right after centering. Only the upper action panel changes. Both images already include the <a href="../dogwood-faye/index.html">Faye name trial</a>.</p>
<p>All 18 occurrences below come from actual Snes9x battles with eight test item setups. The emulator supplies starting equipment. The game chooses the attacks and their order. Select an image to open its original capture.</p>
<p>Across 54,517 samples and 40 full memory snapshots the battles, inventory, field returns and roaming enemies match. A separate assisted Mesen draw returned two master clocks earlier on the same scanline.</p>''']
    for row in data["rows"]:
        label=f'{row["item"]} · {row["frames"]:,} matched samples · {len(row["scenes"])} uses'
        out.append(f'<details{" open"if row["index"]==0 else ""}><summary>{label}</summary>')
        for scene in row["scenes"]:
            who="Second"if scene["actor"]=="15A6"else "Third"
            out.append(f'<h2>{who} enemy · {scene["actor"]}</h2><small>Frame {scene["frame"]} · 14 / 15 pixels</small><section>')
            for side,caption in (("control","Original · エルフダート"),("pre","Trial · Sylvan Dart")):
                src=f'{side}/{_key(row["index"])}/{scene["file"]}'
                out.append(f'<figure><figcaption>{caption}</figcaption><a href="{src}"><img loading="lazy" src="{src}" alt="{caption}"></a></figure>')
            out.append('</section>')
        out.append('</details>')
    out.append('''<p>The initial test left two different stack bytes after Supreme Balm. Moving the wait before the drawing call preserved both bytes. These captures show the corrected version.</p>''')
    (root/"index.html").write_text("\n".join(out))
    (root/"results.json").write_text(json.dumps(data,indent=2)+"\n")
    (root/"prior.json").write_text(json.dumps(prior,indent=2)+"\n")
    return data


if __name__=="__main__":
    with patch.object(forest,"frames",return_value=frames(int(sys.argv[1]))):
        f.items.run(int(sys.argv[1]))
