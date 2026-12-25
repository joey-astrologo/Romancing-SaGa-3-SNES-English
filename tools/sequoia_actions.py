"""A private Scratch title on Caldawing over combined Sequoia."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys

from . import redwood_caldawing as bird, sequoia
from .remaster import check

a=bird.a
r=a.r
ROOT=r.WORK/"sequoia-actions"
BASE="7792790a1a48590ed75c54369d9031548d35d420c2d71e73d326dadc0797509e"
TURNS={("sarah","Luna"):[16550],("ellen","Luna"):[17561],("monika","Luna"):[24596,25736],
       ("ellen",a.k.c.WIDE):[25583],("monika",a.k.c.WIDE):[],("sarah",a.k.c.WIDE):[]}


def parent():
    source=(sequoia.FINAL/"test.sfc").read_bytes()
    check(r.sha(source)==sequoia.COMBINED,"Unexpected Sequoia")
    prior=bird.CART.read_bytes()
    result=a.k.h.yew.join(source,prior,bird.edits(prior))
    check(r.sha(result)==BASE,"Unexpected joined Caldawing trial")
    return result


def route(folder,image,key):
    path=folder.resolve()/"camp"/key[0]/key[1]
    path.mkdir(parents=True)
    (path/"test.sfc").write_bytes(image)
    with (path/"run.log").open("w") as log:
        subprocess.run([sys.executable,"-B","-m","tools.sequoia_actions",*key],
            env=dict(os.environ,HOME=str(path),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),RS3_CORES=str(r.CORES)),
            cwd=path,stdout=log,stderr=log,timeout=230,check=True)


if __name__=="__main__":
    key=tuple(sys.argv[1:])
    from unittest.mock import patch
    core=a.k.c.names.core
    original=core.run
    def record(*args,**kwargs):
        core.NATURAL["names"].update({t+22:f"scratch{n}" for n,t in enumerate(TURNS[key][:1],1)})
        return original(*args,**kwargs)
    with patch.object(core,"run",record):
        a.k.worker(*key)


def strip(shift=False):
    packed=a.pack("Scratch",48,(3,7))
    if not shift:
        return packed
    data=bytearray(packed)
    # A two-pixel horizontal shift keeps the checkerboard phase.
    for start in (16,128):
        for line in range(16):
            offsets=range(start+line,start+line+96,16)
            row=int.from_bytes(bytes(packed[j]for j in offsets),"big")
            rotated=(row>>2)|((row&3)<<46)
            for j,value in zip(offsets,rotated.to_bytes(6,"big")):
                data[j]=value
    return bytes(data)


def edits(image,*,shift=False):
    from contextlib import closing
    import sqlite3
    check(r.sha(image)==BASE,"Expected Sequoia with Caldawing")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        record=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                          "WHERE category='enemy_skills' AND slot=15").fetchone()
        check(record==(0x3d3256,image[0x3d3256:0x3d3260],"かぎ爪","かぎ爪","Scratch"),
              "Unexpected Scratch record")
    check(image[0x5ea800:0x5eaa00]==image[0x1ea800:0x1eaa00]==r.rom_bytes()[0x1ea800:0x1eaa00] and
          r.sha(image[0x5ea800:0x5eaa00])=="55e9930d49f569d7ff4919e97d475ada923a0c7b195d08d1645b038364da2b0c",
          "Unexpected Scratch mirror")
    for pc in (0x5ea800,0x5ea900):
        check(pc.to_bytes(3,"little")not in image,"Referenced Scratch storage")
    check(r.sha(image[0x3a5e16:0x3a5e80])=="86e82828b9342815da3b491c0cd45bef05beb457c3ba2a1471ec5269a5f60732"
          and r.sha(image[0x5e62c0:0x5e62e4])=="956d360561daaee288cf1fbfa3979714dc58ca48cc2c3a1a9f4a33a883ca60cb"
          and image[0x5e6210:0x5e6215]==bytes.fromhex("285cdaaafe"),"Changed earlier entry points")
    code=a.b.birch.name_entry.assemble("sequoia_actions")
    return [(0x3a5e6a,bytes.fromhex("5732")),(0x5e62df,bytes.fromhex("00a8")),
            (0x5ea800,code),(0x5ea900,strip(shift))]


SHA="2130ec48ec0ac0d888651b7d7624a2c596e9f5e8a7c5bd4915aa0e0616b87ce3"
CENTER="c9edcdcc4e338daf5e6b0d0ae651a7296846b676bee6a00cada67a053dcd5a03"


def apply(image,*,shift=False):
    trial=a.k.h.yew.join(image,image,edits(image,shift=shift))
    check(r.sha(trial)==(CENTER if shift else SHA),"Unexpected Scratch prototype")
    return trial


def scene(dirs,name,shift):
    from PIL import Image,ImageChops
    first,last=[Image.open(d/name).convert("RGB")for d in dirs]
    gap=2 if shift else 0
    check(first.size==last.size==(256,224) and
          ImageChops.difference(first,last).getbbox()==(31,7,74+gap,22),"Unexpected change near Scratch")
    _,ink=a.b.layout("Scratch",48)
    ink={(x+gap,y)for x,y in ink}
    outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for color,points in ((222,ink),(24,outline)):
        visible={(x-32,y-7)for x in range(30,80)for y in range(7,23)if last.getpixel((x,y))==(color,)*3}
        check(visible==points,"Unexpected visible Scratch mask")
    return dict(name="Scratch",margins=[3+gap,7-gap],ink=len(ink),outline=len(outline))


def comparison(root=ROOT):
    from base64 import b64encode
    source=parent()
    dirs=[root/v for v in ("control","default","center")]
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scratch · Placement review</title><style>
body{font:17px/1.5 system-ui,sans-serif;background:#132330;color:#eff5f7;max-width:1280px;margin:auto;padding:24px}
h1{line-height:1.2;color:#f9d49c;margin-top:1.4em}figcaption{color:#94ded9;font-weight:bold}p{max-width:86ch}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px}figure{margin:0}
figcaption{padding:.5em 0}img{display:block;image-rendering:pixelated;width:100%}
.zoom{overflow:hidden;aspect-ratio:80/32;margin-bottom:1em}.zoom img{width:320%;transform:translateX(-6.25%)}
</style><h1>Scratch · Two placements</h1>
<p>All three images come from Snes9x at frame 16,572 of Sarah’s opening, using the same controller inputs from power-on.
The top row enlarges the original battle window. A keeps the usual start position. B moves the lettering two pixels right.
Both English versions use the Steam name in Bold and leave the window and the fight unchanged on this route.</p><section>"""
    key=("sarah","Luna")
    pictures=[p/"camp"/key[0]/key[1]for p in dirs]
    result=[]
    for n,caption in enumerate(("Control · かぎ爪","A · 3 px left, 7 px right","B · 5 px on both sides")):
        if n:
            partner=apply(source,shift=n==2)
            a._camp_state((dirs[0],dirs[n]),(source,partner),key)
            result.append(scene((pictures[0],pictures[n]),"scratch1.png",n==2))
        data=b64encode((pictures[n]/"scratch1.png").read_bytes()).decode("ascii")
        image=f'<img alt="{caption}" src="data:image/png;base64,{data}">'
        html+=f'<figure><figcaption>{caption}</figcaption><div class="zoom">{image}</div>{image}</figure>'
    html+="</section><p>Margins count clear pixels between the inner border and the white strokes. These are private cartridge recordings.</p>"
    (root/"placement.html").write_text(html,encoding="utf-8")
    return result


def pair_images(base=None,candidate=None,*,shift=False):
    reference=parent()
    if base is None and candidate is None:
        return reference,apply(reference,shift=shift)
    check(base is not None and candidate is not None,"Expected a pair of cartridges")
    for p,z in ((0x2cc72,0x2cc7c),(0x3a5e16,0x3a5e80),(0x5e6210,0x5e62e4),
                (0x5ea800,0x5eaa00),(0x3d3256,0x3d3260)):
        check(base[p:z]==reference[p:z],"Changed action integration")
    check(a.k.h.yew.join(base,reference,edits(reference,shift=shift))==candidate,"Unexpected Scratch overlay")
    return base,candidate


def capture(root,base=None,candidate=None,*,workers=1,shift=False):
    from concurrent.futures import ThreadPoolExecutor
    images=pair_images(base,candidate,shift=shift)
    check(workers in (1,2),"Unexpected worker count")
    labels="control","center"if shift else "default"
    def record(item):
        label,image=item
        d=root.resolve()/label
        d.mkdir(parents=True)
        (d/"test.sfc").write_bytes(image)
        shutil.copy(a.b.shortcuts.center.CONTROL/"start.mss",d/"start.mss")
        a.b.shortcuts.spell_menu.capture(d/"defend",image,script="sequoia_actions.lua",
                                        last=13300,tavern_hold=5850)
        for key in TURNS:
            route(d,image,key)
    jobs=list(zip(labels,images))
    if (root/"control").exists():
        check((root/"control/test.sfc").read_bytes()==images[0],"Different existing control")
        jobs=jobs[1:]
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(record,jobs))


TEMPORARY={("sarah","Luna"):"debd9fabd4cd60567dedbbc1c1b104b729a1fc4c1cdb83a29237befeb3eea588",
           ("ellen","Luna"):"4ac6159690c342626d2496061d8771de701705aef59efef39b607b409ba82a2e",
           ("monika","Luna"):"fa129144d2f157dbe03a5d7707f066c713fbae127154d87e8b48ca7e70114e9c",
           ("ellen",a.k.c.WIDE):"4db863e63c680b68ee6a36a423bdffc132da8c0c7b8f3d1119b0371820681a4f"}


def _camp(pair,images,key,shift):
    paths,meta,trace=a._camp_state(pair,images,key)
    logs=[(d/"battle.tsv").read_text().splitlines()for d in paths]
    check(list(map(len,logs))==[29000,29000],"Incomplete title record")
    actions=[]
    diffs=[]
    for t,(old,new)in enumerate(zip(*logs),8000):
        x,y=old.split(),new.split()
        check(int(x[0])==t and x[0]==y[0]and x[2:7]==y[2:7],"Changed battle state")
        if x[6]=="0a" and "fd2cdf"<=x[1]<="fd3256":
            check(x[1:5]==["fd3256","1597","0105","0003"],"Unreviewed action source")
            actions.append(t)
        if old!=new:
            check(x[1]==y[1] or (key==("sarah","Luna")and t==16823 and
                  (x[1],y[1])==("fe9da6","fe9daa")),"Unrelated text read")
            diffs.append((x[0],x[1:],y[1:]))
    check(r.sha(repr(diffs).encode())==TEMPORARY.get(key,r.sha(b"[]")),"Changed renderer progress")
    check(actions==TURNS[key],"Unexpected Scratch selection")
    if actions:
        check(meta["captures"][str(actions[0]+22)]=="scratch1","Missing natural Scratch panel")
        scene(paths,"scratch1.png",shift)
    for name in meta["captures"].values():
        if name!="scratch1":
            a.SAME(paths,name+".png")
    return dict(hero=key[0],name=key[1],actions=actions,temporary=len(diffs),
                observations=len(trace),commands=len(logs[0]))


def _probe(pair,images,shift):
    check(a.SAME(pair,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes(),"Changed checkpoint")
    dirs=[d/"defend"for d in pair]
    for d,image in zip(dirs,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(image),"Wrong Mesen cartridge")
        check(r.sha((d/"01.png").read_bytes())in {a.LIGHT[t]for t in range(10591,10595)}
              and r.sha((d/"end.png").read_bytes())in a.k.FOREST_LIGHT["end.png"],"Unverified light phase")
    check(r.sha(a.SAME(dirs,"state.bin",2800*2308))=="4be93e7d552c0e6869f361339726365c4d2074e822625ec75cc0ed14412835ff"
          and r.sha(a.SAME(dirs,"end.bin"))=="45dc0d55daa4689e05a60d61b52c6a3ecbfba0f7609b72eed6c7aca72098eb26",
          "Changed Defend outcome")
    for item in ("draw.tsv","light.tsv","video.bin","layer.tsv","01-C23C48.bin","01-C23C4C.bin","92.png","93.png"):
        a.SAME(dirs,item)
    rows=[(d/"turn.tsv").read_bytes()for d in dirs]
    check(r.sha(rows[0])=="5e2e47111cb0f8d3eada3213641cee6ecdc7d247f367d090205dc8255b940e4d",
          "Unexpected original clock")
    logs=[[x.split()for x in v.decode().splitlines()]for v in rows]
    check(list(map(len,logs))==[9,9],"Incomplete clock sample")
    deltas=[0,-48,-8,0,388,388,0,0,0]
    for (x,y),delta in zip(zip(*logs),deltas):
        check(x[:12]==y[:12]and x[13:]==y[13:]and int(y[12])-int(x[12])==delta,"Changed actor timings")
    scene(dirs,"91.png",shift)
    for n in (1,2,3):
        initial=a.SAME(dirs,f"{n}-C2CC78.bin",12288)
        a.SAME(dirs,f"{n}-C2CC78.dp",256)
        for point in ("7C","A4"):
            suffix=f"{n}-C2CC{point}"
            old,new=[(d/(suffix+".dp")).read_bytes()for d in dirs]
            expected=bytearray(old)
            if n!=3:
                expected[250:253]=bytes.fromhex("35a85e"if n==1 else "93adfe")
            check(len(new)==256 and new==expected,"Changed command scratch")
            if n==1:
                art=strip(shift)
                buf=bytearray(initial)
                for row in range(2):
                    offset=0x430+row*512
                    buf[offset:offset+112]=art[row*112:row*112+112]
                check(buf==(dirs[1]/(suffix+".bin")).read_bytes(),"Changed Scratch transfer")
            else:
                a.SAME(dirs,suffix+".bin",12288)
    return dict(frames=2800,return_delta=deltas[1::3],next_delta=deltas[2::3])


def verify(root=ROOT,base=None,candidate=None,*,shift=False):
    images=pair_images(base,candidate,shift=shift)
    pair=root/"control",root/("center"if shift else "default")
    for d,image in zip(pair,images):
        check((d/"test.sfc").read_bytes()==image,"Wrong cartridge")
    return dict(parent=r.sha(images[0]),candidate=r.sha(images[1]),
                panel=scene([p/"camp/sarah/Luna"for p in pair],"scratch1.png",shift),
                assisted=_probe(pair,images,shift),routes=[_camp(pair,images,key,shift)for key in TURNS])


def gallery(root=ROOT):
    from base64 import b64encode
    both=[verify(root,shift=v)for v in (False,True)]
    comparison(root)
    check(both[0]["routes"]==both[1]["routes"]and both[0]["assisted"]==both[1]["assisted"],
          "Changed route or timing between placements")
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scratch · All comparisons</title><style>
body{font:17px/1.5 system-ui,sans-serif;background:#132330;color:#eff5f7;max-width:1280px;margin:auto;padding:24px}
h1,h2{line-height:1.2;color:#f9d49c;margin-top:1.4em}figcaption,a{color:#94ded9}p{max-width:86ch}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px}figure{margin:0}
figcaption{padding:.5em 0}img{display:block;image-rendering:pixelated;width:100%}
</style><h1>Scratch · Opening encounters</h1>
<p><a href="placement.html">Compare the enlarged titles</a> · <a href="results.json">Review the frame counts</a></p>
<p>All three cartridges show Caldawing in English at the bottom. A uses the standard position
for shorter titles. B shifts the same letters two pixels to the right. These comparisons show the first
Scratch in each opening that used it. Snes9x recorded all three versions from power-on with the same inputs.</p>"""
    for key,times in TURNS.items():
        if not times:
            continue
        hero,name=key
        html+=f"<h2>{hero.title()} · {name} · Frame {times[0]+22:,}</h2><section>"
        for label,caption in (("control","Control · かぎ爪"),("default","A · 3 px left, 7 px right"),
                              ("center","B · 5 px on both sides")):
            file=root/label/"camp"/hero/name/"scratch1.png"
            data=b64encode(file.read_bytes()).decode("ascii")
            html+=f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" src="data:image/png;base64,{data}"></figure>'
        html+="</section>"
    html+="""<h2>Checks</h2><p>Five Scratch selections occur across six openings. Monika uses the title twice
on the Luna route. All recorded gameplay samples and the other screenshots match across both placements.
The assisted timing check also confirmed that a different attacker keeps the Japanese title.</p>"""
    (root/"index.html").write_text(html,encoding="utf-8")
    (root/"results.json").write_text(json.dumps(both,indent=2)+"\n")
    return both
