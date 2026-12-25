"""Kick in Monika's opening. The same inputs also expose Peck and Crossbolt."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import ctypes
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from unittest.mock import patch
import zlib

from . import dogwood_sylvan as s, hemlock_actions as h
from .remaster import check

r,b,c=s.r,s.b,s.camp_original
ROOT=r.WORK/"hemlock-kick"
BASE=h.SHA
SHOTS={16806:"peck1",20418:"kick1",24672:"crossbolt"}
FIRST={("sarah","Luna"):1130,("monika","Luna"):1190,("ellen","Luna"):1490,
       ("sarah",c.WIDE):1070,("monika",c.WIDE):1100,("ellen",c.WIDE):1430}
KICKS={("sarah","Luna"):[12713,15071,17591,18791,23021],("monika","Luna"):[17156,22136],
       ("ellen","Luna"):[13013,20693,23663,25103],("sarah",c.WIDE):[24611],
       ("monika",c.WIDE):[20396,25376],("ellen",c.WIDE):[14561,24053]}
SLICES=((0x153d,0x90),(0x2000,0x580),(0xd000,4096),(0xf000,0x500),(0x914,2))


def worker(hero,text):
    image=Path("test.sfc").read_bytes()
    core=c.names.core
    original=core.run
    def extra(*args,**kwargs):
        read=core.opening_state
        button=core.button
        if hero=="monika"and text==c.WIDE:
            core.NATURAL["names"].update(SHOTS)
        ram=None
        def sample(p):
            nonlocal ram
            ram=p
            return read(p)
        comp=zlib.compressobj(level=1)
        with open("battle.tsv","w")as log,open("fight.z","wb")as states:
            def watch(t,route):
                if ram and t>8000:
                    def hex_at(address,n=2):
                        return ctypes.string_at(ram+address,n)[::-1].hex()
                    print(t-1,hex_at(0x9aa,3),hex_at(0x99e),hex_at(0x97e),hex_at(0x980),
                          hex_at(0x914),hex_at(0x91b,1),hex_at(0x1f63),file=log)
                    states.write(comp.compress(b"".join(ctypes.string_at(ram+p,n)for p,n in SLICES)))
                return button(t,route)
            with patch.object(core,"opening_state",sample),patch.object(core,"button",watch):
                original(*args,**kwargs)
            states.write(comp.flush())
    with patch.object(core,"run",extra):
        c.worker(hero,text,r.CORES/"snes9x_libretro.dylib",r.sha(image))


def route(folder,image,hero="monika",text=c.WIDE):
    path=folder.resolve()/"camp"/hero/text
    path.mkdir(parents=True)
    (path/"test.sfc").write_bytes(image)
    with (path/"run.log").open("w")as log:
        subprocess.run([sys.executable,"-B","-m","tools.hemlock_kick",hero,text],
            env=dict(os.environ,HOME=str(path),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),RS3_CORES=str(r.CORES)),
            cwd=path,stdout=log,stderr=subprocess.STDOUT,timeout=230,check=True)


CART=r.WORK/"hemlock-hardware/RS3-Hemlock-ExHiROM.sfc"
SHA="d42a20992dd9eec4ae4b3de6d8a10689618d743b6db2fd2e0f108fddc35bea1c"
# Native record, both Steam strings, first observed origin, width and screenshot.
RECORDS={
    0x35b2:("enemy_skills",101,"キック","Kick",0x0105,3,"kick1"),
    0x3350:("enemy_skills",40,"クチバシ","Peck",0x0105,4,"peck1"),
    0x3c92:("formation_skills",21,"クロスボウボルト","Crossbolt",0x0105,8,"crossbolt"),
    0x1178:("enemies",223,"ガルダウイング","Caldawing",0x1504,8,"kick1"),
}
# First and last interior columns inclusive, vertical sample.
EDGES={0x35b2:(30,79,16),0x3350:(30,95,16),0x3c92:(118,239,16),0x1178:(22,135,177)}
# Framebuffer reads of the moving light can land a frame apart. These
# complete images recur in prior Dogwood and repeated Hemlock probes.
FOREST_LIGHT={
    "01.png":{
        "57bb861a2b7df658dcda64b7d1fd2cfa914406ca205efeb738616771a2c6117a",
        "ce494ede5104a09a8a6a3e357965d5669a472d79706ad6fa587d38b4c5870540",
        "e6522ee83fea1d535def3ededd8a71f7add9edcaf8a7d51534fac2ae868d85a4"},
    "end.png":{
        "39d598535e9f9d44a7da651a728bf16e29e975634f18dace60ddd85e7a43340a",
        "3c8590a83f6037d5e1d084476d6da9eaa306b2f6dae2094f9c756766ed0516bd",
        "102884ae11f0ea2877ec7515595e81157746f9fc8a287ff18d59356d343c03f1"}}


def records(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for source,(kind,slot,ja,en,*_)in RECORDS.items():
            row=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                           "WHERE category=? AND slot=?",(kind,slot)).fetchone()
            p=0x3d0000+source
            check(row==(p,image[p:p+(8 if kind=="enemies"else 10)],ja,ja,en),"Changed record for "+en)


def strip():
    margins,ink=b.layout("Kick",48)
    edge={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}
    check(margins==(14,14) and all(0<=x<48 and 0<=y<16 for x,y in edge),"Clipped Kick")
    data=bytearray(224)
    for row in (0,1):
        data[row*112:row*112+16]=bytes.fromhex("fc85fc86")*4
        for y in range(8):
            for x in range(48):
                point=x,y+row*8
                pixel=1 if point in ink else 3 if point in edge else 2*((x+y)&1)
                p=row*112+16+x//8*16+2*y
                for plane in (0,1):
                    data[p+plane]|=((pixel>>plane)&1)<<(7-x%8)
    return bytes(data)


def edits(image):
    check(r.sha(image)==BASE,"Expected the staged Hemlock control")
    records(image)
    check(image[0x2cc72:0x2cc7c]==bytes.fromhex("6885acfa86aa22205efa")
          and r.sha(image[0x3a5e16:0x3a5e80])=="f6ca21aa44cc61c5ac94f9006bb27053cb8325697c5eb4869fdf8a30e7083ded"
          and r.sha(image[0x5e6c80:0x5e6ea0])=="e67bb672f701e5b67ff09b0cc637b1675fc4aa0ca5a88f80533a98d631190e40",
          "Changed source bank load or earlier action reader")
    check(image[0x5e6ea0:0x5e7000]==image[0x1e6ea0:0x1e7000]and
          r.sha(image[0x5e6ea0:0x5e7000])=="d0b8cde50a007b3f6613ecdab808be31363206def788fadc579b9f9b7c16c168"
          and image[0x5e6d10:0x5e6d13]==image[0x1e6d10:0x1e6d13],"Occupied action mirror")
    code=b.birch.name_entry.assemble("hemlock_kick")
    check(len(code)==110,"Unexpected Kick code")
    # C2:CC72 just pulled the 8-bit bank into A and stored it at $AC.
    # CPX #358A selects carry, equality is tested again at 5E:6C90.
    # Comparing A directly lets the earlier case keep its cursor, clocks
    # and every later instruction address. The last LDA / BEQ tests the
    # stored bank for zero to balance the path before the origin check.
    return [(0x5e6c85,b"\xb0"),(0x5e6c90,bytes.fromhex("d07e c9fd d0f1 c230 48 a5ac f020")),
            (0x5e6d10,bytes.fromhex("4ca06e")),(0x5e6ea0,code),(0x5e6f20,strip())]


def apply(image):
    new=b.shortcuts.center.m.yew.join(image,image,edits(image))
    check(r.sha(new)==SHA,"Unexpected Kick candidate")
    return new


def pair_images(base,candidate):
    original=CART.read_bytes()
    if base is None and candidate is None:
        return original,apply(original)
    check(base is not None and candidate is not None,"Supply both images")
    records(base)
    for p,q in ((0x2cc72,0x2cc7c),(0x3a5e16,0x3a5e80),(0x5e6c80,0x5e7000)):
        check(base[p:q]==original[p:q],"Changed action hook on joined control")
    check(h.yew.join(base,original,edits(original))==candidate,"Unrelated change in joined pair")
    return base,candidate


def capture(root,base=None,candidate=None,*,workers=1):
    """One or two workers. Joined studies record both copies of the forest."""
    images=pair_images(base,candidate)
    check(workers in (1,2),"Use one or two workers")
    def run(item):
        side,image=item
        p=root.resolve()/side
        p.mkdir(parents=True)
        (p/"test.sfc").write_bytes(image)
        shutil.copy(b.shortcuts.center.CONTROL/"start.mss",p/"start.mss")
        b.shortcuts.spell_menu.capture(p/"defend",image,script="hemlock_kick.lua",last=13300,tavern_hold=5850)
        for hero,text in c.WALKS:
            route(p,image,hero,text)
        if side=="final"or base is not None:
            for k in range(8):
                s.forest.capture(root,side,image,k,follow=True)
    with ThreadPoolExecutor(max_workers=workers)as pool:
        list(pool.map(run,zip(("control","final"),images)))


def scene(pair,name,x):
    from PIL import Image,ImageChops
    before,after=[Image.open(d/name).convert("RGB")for d in pair]
    check(before.size==after.size==(256,224) and
          ImageChops.difference(before,after).getbbox()==(x,7,x+38,21),"Changed Kick placement or scene")
    margins,ink=b.layout("Kick",48)
    outline={(u+i,v+j)for u,v in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for color,points in ((24,outline),(222,ink)):
        shown={(i-x,j-7)for j in range(7,23)for i in range(x-2,x+48)if after.getpixel((i,j))==(color,)*3}
        check(shown==points,"Unexpected Kick mask")
    return dict(margins=list(margins),ink=len(ink),outline=len(outline))


def catalogue(folder):
    from PIL import Image
    rows=[line.split()for line in (folder/"battle.tsv").read_text().splitlines()]
    result=[]
    for ptr,(group,slot,ja,en,pos,cells,shot)in RECORDS.items():
        actor=0x1588 if ptr==0x3c92 else 0x1597
        trigger=[int(line[0])for line in rows if line[1:5]==[f"fd{ptr:04x}",f"{actor:04x}",
                 f"{pos:04x}",f"{cells:04x}"]and line[6]=="0a"]
        expected={0x35b2:KICKS["monika",c.WIDE],0x3350:[16784,24013],0x3c92:[24650],
                  0x1178:[16778,19160,20390,21625,23061,24007,25370]}
        check(trigger==expected[ptr],"Changed native selection of "+en)
        left,right,y=EDGES[ptr]
        with Image.open(folder/(shot+".png"))as im:
            rgb=im.convert("RGB")
            check([rgb.getpixel((i,y))for i in (left-2,left-1,right+1,right+2)]==
                  [(222,)*3,(24,)*3,(24,)*3,(222,)*3],"Unverified panel edges")
        margins,ink=b.layout(en,right-left-1)
        result.append(dict(name=en,ja=ja,record=group,slot=slot,source=f"FD:{ptr:04X}",
                           frames=trigger,actor=f"{actor:04X}",position=f"{pos:04X}",cells=cells,
                           interior=[left,right],ink=max(x for x,_ in ink)-min(x for x,_ in ink)+1,
                           margins=list(margins),shot=shot,trial=ptr==0x35b2))
    return result


def _mesen(pair,images):
    same=s.f._same
    check(same(pair,"start.mss")== (b.shortcuts.center.CONTROL/"start.mss").read_bytes(),"Changed starting state")
    dirs=[p/"defend"for p in pair]
    for path,image in zip(dirs,images):
        check((path/"sha256.txt").read_text().strip()==r.sha(image),"Mesen image mismatch")
    check(r.sha(same(dirs,"turn.tsv"))=="1565ee3939edd821db57a830006cd98792976d8b4abd62e17f31b8af7b3b9761",
          "Changed action, turn, scanline or master clock")
    check(r.sha(same(dirs,"state.bin",2800*2308))=="ab67eaa1bacce0d706a25a49476f0f5032bf7735b173f5c595fce9b69a5d304a",
          "Changed battle state")
    for key in ("01-C23C48.bin","01-C23C4C.bin","video.bin","draw.tsv","layer.tsv","light.tsv",
                "91.png","92.png"):
        same(dirs,key)
    for name,allowed in FOREST_LIGHT.items():
        photos={r.sha((d/name).read_bytes())for d in dirs}
        check(len(photos)==1 or photos<=allowed,"Unreviewed animation difference in "+name)
    for index in (1,2,3):
        for pc in ("C2CC78","C2CC7C","C2CCA4"):
            key=f"{index}-{pc}"
            same(dirs,key+".dp",256)
            if index<3 or pc=="C2CC78":
                same(dirs,key+".bin",12288)
    expected=bytearray((dirs[0]/"3-C2CC78.bin").read_bytes())
    for row in range(2):
        p=0x430+row*512
        expected[p:p+112]=strip()[row*112:row*112+112]
    for pc in ("C2CC7C","C2CCA4"):
        check((dirs[1]/f"3-{pc}.bin").read_bytes()==expected,"Unexpected Kick tile transfer")
    # The screenshot can catch moving canopy light one frame apart.
    # Compare the actual VRAM, sprites, palette and master clock at 13200.
    check(r.sha(same(dirs,"end.bin"))=="45dc0d55daa4689e05a60d61b52c6a3ecbfba0f7609b72eed6c7aca72098eb26",
          "Changed terminal display or clock")
    return dict(scene(dirs,"93.png",200),frames=2800,clock_delta=[0,0,0])


def _camp(pair,images,hero,text):
    dirs=[p/"camp"/hero/text for p in pair]
    for path,image in zip(dirs,images):
        check((path/"test.sfc").read_bytes()==image,"Unexpected camp image")
    meta=json.loads(s.f._same(dirs,"core.json"))
    check(meta["core"]=="Snes9x"and meta["frames"]==37000 and meta["route"]=="names","Wrong route")
    trace=[line.split()for line in s.f._same(dirs,"trace.tsv").decode().splitlines()]
    check([int(x[0])for x in trace]==list(range(FIRST[hero,text],37000)),"Incomplete map recording")
    c.map_path(trace,c.names.OUTCOME[hero])
    check(len(zlib.decompress(s.f._same(dirs,"states.z")))==len(trace)*1283,"Changed party or inputs")
    # The uncompressed combat stream is about 190 MiB per route.
    decoder=zlib.decompressobj()
    states=s.f._same(dirs,"fight.z")
    total=0
    while states:
        total+=len(decoder.decompress(states,1024*1024))
        states=decoder.unconsumed_tail
    check(decoder.eof and not decoder.unused_data and total==29000*sum(n for _,n in SLICES),
          "Incomplete command samples")
    rows=[row.split()for row in s.f._same(dirs,"battle.tsv").decode().splitlines()]
    check([int(x[0])for x in rows]==list(range(8000,37000))and all(len(x)==8 for x in rows),
          "Changed battle recording interval")
    active=[x for x in rows if x[6]=="0a"and "fd358a"<=x[1]<"fd3616"]
    check(all(x[1:5]==["fd35b2","1597","0105","0003"]for x in active),"Additional action in Kick range")
    check([int(x[0])for x in active]==KICKS[hero,text],"Changed Kick timing")
    shots=set(meta["captures"].values())
    if hero=="monika"and text==c.WIDE:
        check(all(meta["captures"][str(t)]==key for t,key in SHOTS.items()),"Missing forest pictures")
        shots.remove("kick1")
    for shot in shots:
        s.f._same(dirs,shot+".png")
    return dict(name=text,hero=hero,frames=len(trace),battle=len(rows),kicks=[int(x[0])for x in active])


def _forest(root,k,digests,joined):
    control=root/"control"/str(k)if joined else h.ROOT/"trial"/s._key(k)
    trial=root/"final"/str(k)
    recorded=(control/"image.sha256").read_text().strip()if joined else r.sha((control/"test.sfc").read_bytes())
    check((recorded,(trial/"image.sha256").read_text().strip())==digests,"Different item trial")
    total=s.forest.EVENTS[k][2]+2571-s.forest.FIRST
    dirs=control,trial
    check(len(zlib.decompress(s.f._same(dirs,"party.z")))==total*s.forest.STRIDE,"Missing forest samples")
    for t in (95,1180,1220,1280,1470):
        s.f._same(dirs,f"{t}.bin",131072)
    for shot in s.forest.frames(k,True,None).values():
        s.f._same(dirs,shot+".png")
    return total


def verify(root=ROOT,base=None,candidate=None):
    pair=root/"control",root/"final"
    images=[(p/"test.sfc").read_bytes()for p in pair]
    check(tuple(images)==pair_images(base,candidate),"Wrong trial or staged control")
    digests=tuple(map(r.sha,images))
    camp=[_camp(pair,images,hero,text)for hero,text in c.WALKS]
    folders=[p/"camp/monika"/c.WIDE for p in pair]
    return dict(parent=digests[0],candidate=digests[1],mesen=_mesen(pair,images),camp=camp,
                inventory=catalogue(folders[0]),kick=scene(folders,"kick1.png",32),
                forest=sum(_forest(root,k,digests,base is not None)for k in range(8)),snapshots=40)


def gallery(root=ROOT,base=None,candidate=None):
    result=verify(root,base,candidate)
    def image(side,shot,caption):
        file=f"{side}/camp/monika/{c.WIDE}/{shot}.png"
        return f'<figure><figcaption>{caption}</figcaption><a href="{file}"><img alt="{caption}" src="{file}"></a></figure>'
    body="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hemlock · Kick</title><style>
body{font:17px/1.5 system-ui,sans-serif;background:#121a23;color:#f2f5fb;max-width:1060px;margin:auto;padding:20px}
h1,h2,h3{color:#f1cb8c;line-height:1.25}h2{margin-top:2em}p{max-width:80ch}
section{display:grid;gap:1.4rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr))}
img{display:block;max-width:100%;width:512px;image-rendering:pixelated}figure{margin:0}
figcaption{padding:.6em 0;font-weight:bold;color:#91dfdb}table{border-collapse:collapse;font-size:93%}
td,th{text-align:left;padding:.45em;border-bottom:1px solid #496078}code{color:#91dfdb}
</style><h1>Kick in the forest</h1>
<p>Staged Hemlock still displays キック. The English title appears only in a private trial.
These are full Snes9x frames from the same controller inputs on Monika’s route, frame 20,418.
Select either image for the original size.</p><section>"""
    body+=image("control","kick1","A · Staged Hemlock · キック")
    body+=image("final","kick1","B · Private trial · Kick")
    body+="""</section><p>The top left action uses Steam’s <code>enemy_skills</code> record 101.
The 22 pixels of Bold lettering leave 14 clear pixels on each side of the original panel.
Every changed pixel is inside the title. The name at bottom left remains Japanese.</p>
<h2>Controller checks</h2><p>All six routes matched through frame 36,999, including party, inputs,
battle state and RNG. The table lists frames when the game selected Kick.</p>
<table><tr><th>Hero</th><th>Name entered</th><th>Frames checked</th><th>Kick selections</th></tr>"""
    for rec in result["camp"]:
        body+=f"<tr><td>{rec['hero'].title()}</td><td>{rec['name']}</td><td>{rec['frames']:,}</td><td>{', '.join(map(str,rec['kicks']))}</td></tr>"
    body+="""</table><h2>Three more Japanese labels</h2>
<p>These screenshots come from staged Hemlock. Neither image translates these three labels.
The gaps are estimates for centered Steam lettering inside the observed borders.</p>"""
    for rec,location in zip(result["inventory"][1:],("Top left","Top right","Bottom left")):
        name,shot=rec["name"],rec["shot"]
        frame=next(t for t,v in SHOTS.items()if v==shot)
        left,right=rec["margins"]
        body+=f"<section>{image('control',shot,f'{location} · Frame {frame:,}')}<div><h3>{rec['ja']} · {name}</h3>"
        body+=f"""<p>Steam <code>{rec['record']}</code> record {rec['slot']} matches SFC <code>{rec['source']}</code>.</p>
<p>The {rec['ink']}-pixel title would leave {left} pixels on the left and {right} on the right.</p>
<p>Actor <code>{rec['actor']}</code> · Origin <code>{rec['position']}</code> · {rec['cells']} cells</p></div></section>"""
    if base is not None:
        body=body.replace("Staged Hemlock","The paired control").replace("staged Hemlock","the paired control")
        body=body.replace("Hemlock · Kick","Joined trial · Kick")
        body=body.replace("The English title appears only in a private trial.",
                          "The second image adds just the Kick reader to the same control.")
    (root/"index.html").write_text(body,encoding="utf-8")
    (root/"results.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return root/"index.html"


if __name__=="__main__":
    worker(*sys.argv[1:])
