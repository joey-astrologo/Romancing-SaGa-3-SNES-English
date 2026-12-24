"""Compact fixed-width ages on the two high-resolution character rosters."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import json
import struct
import subprocess
import tempfile

from . import creation_labels as prompt, creation_profile as profile
from . import creation_vale as vale, name_entry, regression as r
from .remaster import check

REPLACEMENTS={
    vale.CODE:"f906a63fb8045fc2d5dda146d64351c3010c3280f4bf266ec76d2deaf52b9219",
    vale.TIMING:"20b1d7f6e9dad53de25038aef401548bfe9a12f92d76207a7a3a027b695e15cf",
}
DIGITS=0x2DBA40
AGES=(20,22,27,33,16,20,19,24)
MASKS={20:0x3DDFA1,22:0x3DDFBF,27:0x3DDFDD,33:0x225FB2,16:0x225FD0,19:0x3D97B2,24:0x3D97D0}
PITCH=10
INSET=10
DELAYS=(85,80)
# Original and compact C01-AGE SVG masks in the Birch spacing study,
# rasterized on their 120 by 36 coordinate grid.
BIRCH=(
    "442dd52049df516198e8f3232217962454c5aa8d1bc41a3a5cf96563a8fda237",
    "4a944fabe39620de3ea7ffcbfe504750a5ccdb2ce291d93082a1ce0c8295d9ad",
)
# The full 56 x 64 second portrait including its background. Both poses
# were recorded on the non-digit control for each respective roster.
SECOND_POSES={
    0:{"169f60261606d84ce4c3cc6a0f7350780ee5248680681a0e42d09182527ff224",
       "a3dd28796cbdd5e410df9e35912708f06effe1550d2a0a957b76b9b8bff8f3c5"},
    4:{"9a3afc5e6c94b96d3c719865fe3689e1a28d9364f254e0b49217ed5ffa65ed64",
       "4437b0fb268e760ed282015ebad6d5db7a2c0f7baac802488a014017c9e7c149"},
}


def specimen(points):
    xs,ys=zip(*points)
    dx=(120-max(xs)-min(xs)-1)//2
    dy=(36-max(ys)-min(ys)-1)//2
    return r.sha(bytes((x-dx,y-dy) in points for y in range(36)for x in range(120)))


def glyph(image,n):
    start=DIGITS+64*n
    data=image[start:start+64]
    check(len(data)==64 and not any(data[1::2]),"Unknown digit planes")
    points={(x,y) for y in range(16) for x in range(16)
            if data[32*(y//8)+16*(x//8)+2*(y%8)] & (128>>(x%8))}
    check({y for x,y in points}==set(range(3,13)),"Unexpected numeral height")
    left=min(x for x,y in points)
    return {(x-left,y) for x,y in points}


def layout(image,age,inset=INSET):
    check(10<=age<=99,"Expected a two-digit age")
    pair=set()
    for col,n in enumerate(divmod(age,10)):
        ink=glyph(image,n)
        width=max(x for x,y in ink)+1
        x0=inset+col*PITCH+(PITCH-width)//2
        check(8<=x0 and x0+width<=32 and width<=8,"Compact cell overflow")
        pair.update((x0+x,y)for x,y in ink)
    return pair


def mask(image,age,inset=INSET):
    ink=layout(image,age,inset)
    return bytes(sum(128>>x for x in range(8) if (col+x,y+step) in ink)
                 for step in range(5) for col in (8,16,24) for y in (3,8))


def edits(image):
    check(r.sha(image[DIGITS:DIGITS+640])=="d7ad8394ed50de78b738209650944fcd71b7891edf6665cb22a08b77cfcd4644",
          "Changed age digit source")
    check(r.sha(image[0x59BFE:0x59D86])=="0459af6f91da84b973f9cc9d3166e90e04ccbc1143b0d7e528ab524846f428d4",
          "Changed roster sequence")
    original=image[vale.CODE:vale.CODE+140]
    check(r.sha(original)==REPLACEMENTS[vale.CODE],"Changed name renderer")
    check(r.sha(image[vale.TIMING:vale.TIMING+4])==REPLACEMENTS[vale.TIMING],"Changed roster delay")
    age_by_actor=[0]*8
    for j,age in enumerate(AGES):
        pos=vale.ROSTER+4*j
        actor=image[pos+1]
        check(actor==prompt.ACTORS[j] and image[pos+2]==age,"Changed stock age or actor")
        age_by_actor[actor]=age
    pointers=b"".join((0xc00000+MASKS[v]).to_bytes(3,"little") for v in age_by_actor)
    updated=bytearray(original)
    updated[31:58]=bytes.fromhex("4C AA F0")+pointers
    code=name_entry.assemble("digits_spruce")
    check(len(code)==170 and code[82:86]==bytes.fromhex("5C AC 99 C6"),"Wrong compact age code")
    extra=[(0x3FF0AA,code[:86]),(0x0699AC,code[86:])]
    extra.extend((a,mask(image,k))for k,a in MASKS.items())
    for pos,data in extra:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied age storage at {pos:06X}")
    return sorted([*extra,(vale.CODE,bytes(updated)),(vale.TIMING,struct.pack("<2H",*DELAYS))])


def apply(image):
    cart=bytearray(image)
    for pos,data in edits(image):
        cart[pos:pos+len(data)]=data
    total=sum(cart)&65535
    struct.pack_into("<HH",cart,0xffdc,total^65535,total)
    return bytes(cart)


def control(parent,trial):
    """Restore only the roster edits in the combined preview."""
    from . import relocation
    changes=[(p,parent[1][p:p+len(data)]) for p,data in edits(parent[1])]
    limit=int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    original=relocation.apply(trial[1],changes,limit)[0]
    check(apply(original)==trial[1],"Combined cartridge is missing the compact ages")
    return original


def capture(folder,image,index):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed boot fixture")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"digits.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        script="creation_labels.lua"
        if index==9:
            script="name_entry.lua"
            env.update(RS_NAME_CASE="wide",RS_NAME_DISPATCH="early")
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_CREATION=str(index),
                   RS_BUSINESS=str(r.TEST/"digits_spruce.lua"),RS_BROOK=str(r.TEST/"creation_brook.lua"),
                   RS_ROSTER=str(r.TEST/"creation_vale.lua"),RS_DRIVER=str(r.TEST/script))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=140",target,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=150,check=True)
        check(target.read_bytes()==image,"Changed digits cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/side/key,cart,i)
              for i,key in enumerate((*prompt.ROUTES,"wide"))
              for side,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()
    profile.seeds(root,base,image)


def tiles(image,age):
    """Independent two-plane, 2 x 2 tile packing for each 16-pixel cell."""
    data=bytearray(128)
    for x,y in layout(image,age):
        at=(x//16)*64+(y//8)*32+((x//8)%2)*16+2*(y%8)
        data[at]|=128>>(x%8)
    return bytes(data)


def queue(slot,compact):
    row=slot%4
    start=0x44EC+128*row
    lo,hi=(0x2002+4*n for n in divmod(AGES[slot],10))
    if compact:
        lo=0x226C+64*row
        hi=lo+4
    return struct.pack("<HB5HB2H",start,2,lo,lo+2,hi,hi+2,start+2,1,0x21CA,0x21CC)


def check_rows(old,new,base,count,titles):
    vale.rows(old,count,titles)
    check(len(list(new.glob("row*.bin")))==count,"Unexpected compact row count")
    delta=0
    for folder in (old,new):
        trace=[line.split() for line in (folder/"ages.tsv").read_text().splitlines()]
        check(len(trace)==count*2,"Missing age queue snapshots")
        if folder==old:
            before=trace
        for i,(pc,stamp,actor,row,data) in enumerate(trace):
            slot=(i//2)%8
            packet=queue(slot,folder==new and i%2)
            check(pc==("C59C8E","C59CD9")[i%2] and int(actor)==prompt.ACTORS[slot] and
                  int(row)==slot%4 and bytes.fromhex(data)==packet,"Wrong roster queue")
            delta=max(delta,abs(int(stamp)-int(before[i][1])))
    check(delta<=100,"Roster upload delay changed")
    for j in range(count):
        name=f"row{j+1:02}.bin"
        raw=(old/name).read_bytes()
        check(raw[320:448]==bytes(128) and (new/name).read_bytes()==
              raw[:320]+tiles(base,AGES[j%8])+raw[448:],"Changed name, age or title bytes")
    return delta


def check_vram(old,new,base,tick,first):
    expected=bytearray((old/f"{tick}.vram").read_bytes())
    actual=(new/f"{tick}.vram").read_bytes()
    check(len(expected)==6784 and expected[:640]==base[DIGITS:DIGITS+640],"Changed native digit sheet")
    for j in range(4):
        pos=640+1024*j
        row=f"row{first+j+1:02}.bin"
        check(expected[pos:pos+1024]==(old/row).read_bytes(),"Missing original roster upload")
        expected[pos:pos+1024]=(new/row).read_bytes()
        at=640+4096+64*(7+4*j)+24
        for lower in (0,1):
            off=at+lower*64
            def halves(compact):
                q=queue((first+j)%8,compact)
                return q[3+lower*2:5+lower*2]+q[7+lower*2:9+lower*2]
            check(expected[off:off+4]==halves(False),"Unexpected original age map")
            expected[off:off+4]=halves(True)
    check(actual==expected,f"Changed uploaded graphics or neighboring tilemap at {tick}")


def check_page(old,new,shot,base,first):
    from PIL import ImageChops
    from . import status_panel,creation_grove
    a,b=(status_panel.screenshot(folder,shot)for folder in (old,new))
    check(a.size==b.size==(512,448),"Wrong roster resolution")
    diff=ImageChops.difference(a,b)
    for j in range(4):
        top=110+j*64
        age=AGES[(first+j)%8]
        def ink(im):
            return {(x-192,y-top)for y in range(top,top+32)for x in range(192,224)
                    if im.getpixel((x,y))==(8,8,8)}
        # Reconstruct the target from the real control screenshot. The
        # original positions come from the unchanged 16-pixel tilemap.
        original=ink(a)
        expected=set()
        for col,digit in enumerate(divmod(age,10)):
            group={(x,y)for x,y in original if x//16==col}
            left=min(x for x,y in group)
            width=max(x for x,y in group)-left+1
            offset=INSET+PITCH*col+(PITCH-width)//2
            check({(x-left,y)for x,y in group}=={(x,2*y+v)for x,y in glyph(base,digit)for v in (0,1)},
                  f"Wrong original age {age}")
            expected.update((offset+x-left,y)for x,y in group)
        actual=ink(b)
        check(actual==expected and len(expected)==len(original),f"Incorrect compact age {age}")
        if age==20:
            check((specimen(original),specimen(actual))==BIRCH,"Age 20 differs from Birch reference")
        for x,y in original^expected:
            diff.putpixel((x+192,y+top),(0,0,0))
    if diff.getbbox() and (shot in ("choice","roster") or shot.startswith("walk")) and first%8==0:
        creation_grove.check_pose(a,b,diff,4,"roster")
    if diff.getbbox() and shot=="choice" and first==0:
        # Mikhail's third-row walk can also straddle this capture. Both
        # complete poses occur in Spruce controls at ticks 296 and 325.
        box=(40,234,96,298)
        poses={"5b58c18ceb7b5bb2642ca733725752722d8d30033dcafbcd9ae5f98dfd42ad69",
               "4f58222afc170f41e45ff61e8988505276eb9b40fa56fccbdcb676fce59c1c2f"}
        check(all(r.sha(im.crop(box).tobytes()) in poses for im in (a,b)),
              "Unknown third portrait on choice")
        diff.paste(0,box)
    if diff.getbbox() and (shot=="selection" and first==4 or shot.startswith("walk")):
        box=(40,170,96,234)
        check(all(r.sha(im.crop(box).tobytes()) in SECOND_POSES[first%8] for im in (a,b)),
              f"Unknown second portrait on {shot}")
        diff.paste(0,box)
    check(diff.getbbox() is None,f"Changed outside ages on {new.name}/{shot} at {diff.getbbox()}")


def check_wide(old,new,shot,actor,*,grid=False,position=(112,46),custom="",**options):
    from PIL import ImageChops
    from . import creation_grove, maple_names, status_panel
    if grid:
        return maple_names.screen(old,new,shot,actor,grid=True,custom=custom,position=position,**options)
    # Both cartridges in the isolated trial already have proportional names.
    a,b=(status_panel.screenshot(folder,str(shot)) for folder in (old,new))
    diff=ImageChops.difference(a,b)
    creation_grove.check_pose(a,b,diff,actor,str(shot))
    maple_names.field(b,*position,custom)
    check(diff.getbbox() is None,"Changed custom profile")


def verify(root,base,image):
    from . import creation_cedar, status_panel
    check(apply(base)==image,"Expected isolated age changes")
    titles=status_panel.titles(base)
    delta=pages=rows=0
    for i,key in enumerate((*prompt.ROUTES,"wide")):
        old,new=(root/side/key for side in ("control","trial"))
        for folder,cart in ((old,base),(new,image)):
            digest=r.sha(cart)
            check((folder/"image.sha256").read_text().strip()==digest,"Wrong roster cartridge")
            if i<8:
                state=json.loads((folder/"snes9x.json").read_text())
                check(state["sha256"]==digest and state["core"]=="Snes9x" and state["frames"]==850
                      and state["state"]=={"850":{"hero":prompt.ACTORS[i],"seed":profile.SEEDS[i]}},
                      f"Changed {key} seed")
        count=4 if i<4 else 12 if i==8 else 8
        rows+=count
        delta=max(delta,check_rows(old,new,base,count,titles))
        first=0 if i<4 else 4
        screens=[("opening",296,0),("choice",325,first),("selection",488 if i<4 else 490,first)]
        if key=="decline":
            screens.append(("roster",840,8))
            for t in range(812,849,4):
                check_page(old,new,f"walk{t}",base,8)
        for shot,tick,start in screens:
            check_vram(old,new,base,tick,start)
            check_page(old,new,shot,base,start)
            pages+=1
        if key=="wide":
            creation_cedar.verify_wide(old,new,check_wide)
            continue
        trace=r.read_trace(new)
        decline=key=="decline"
        check(trace==r.read_trace(old) and trace[-1]==(850,"done","850"),f"Changed {key} intro timing")
        check([v for t,k,v in trace if k=="seed"]==([] if decline else ["4F"]),"Changed Mesen seed")
        check([(t,v) for t,k,v in trace if k=="scene"]==([] if decline else [(771,"800"),prompt.SCENES[i]]),
              "Changed selected hero")
        for shot in ("profile","no","roster") if decline else ("profile",):
            record=(new/(shot+".bin")).read_bytes()
            check(len(record)==256 and record==(old/(shot+".bin")).read_bytes(),"Changed actor bytes")
            if shot!="roster":
                from . import profile_guard
                profile_guard.frame(status_panel.screenshot(old,shot),status_panel.screenshot(new,shot),
                                    prompt.ACTORS[i],key+"/"+shot)
        check((new/"profile.bin").read_bytes()[0]==prompt.ACTORS[i],"Wrong protagonist")
        check((new/"buffer.bin").read_bytes()==prompt.expected_buffer(),"Changed prompt graphics")
    return dict(sha256=r.sha(image),heroes=8,pages=pages,ages=pages*4,rows=rows,walk=10,
                seeds=8,max_clock_delta=delta,custom="W"*8,decline=True)


def gallery(root,target):
    """Embed the four full emulator screens. Zoomed views use CSS clipping."""
    from base64 import b64encode
    chunks=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>C01 · Character ages</title>
<style>
*{box-sizing:border-box}
body{margin:auto;padding:20px;background:#f4f5ef;color:#172f40;max-width:1100px;
font:16px/1.5 system-ui}
header{background:#10293c;color:#f6f5ed;border-radius:14px;padding:24px}
header b{color:#ffcc72;font:650 12px monospace;letter-spacing:.13em}
h1,h2{font:normal 32px Georgia,serif;margin:.3em 0}
h2{font-size:26px;margin-top:1.25em}
header p{margin:0}p{max-width:84ch}a{color:#01625e}
header a{color:#baf3ea;margin-right:1em}
nav{margin-top:.9em}figure{margin:0;min-width:0}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
figcaption{font-size:15px;font-weight:650;color:white;background:#1c4554;
padding:8px 14px;border-radius:8px 8px 0 0}
img{display:block;max-width:100%;width:512px;image-rendering:pixelated}
.details{display:flex;margin:16px auto 0;gap:20px;flex-wrap:wrap;justify-content:center}
.sample{position:relative;width:192px;height:96px;overflow:hidden;border-radius:3px}
.sample img{width:1536px;max-width:none;position:absolute;left:-540px;top:-330px}
.sample span{display:none;position:absolute;top:0;height:96px;width:var(--unit);
outline:1px dashed #aa3f32;background:#fffae31a}
.sample span:first-of-type{left:var(--start)}
.sample span:last-of-type{left:calc(var(--start) + var(--unit))}
#grid:checked ~ section .sample span{display:block}
label{font-weight:600}input{accent-color:#165a53}
@media(max-width:830px){.pair{grid-template-columns:1fr}figure{max-width:512px;margin:auto}body{padding:12px}}
</style><header><b>ROMANCING SAGA 3 &nbsp; / &nbsp; C01-AGE</b>
<h1>Character ages</h1>
<p>The character list keeps the original numerals and moves them into 10-pixel columns.
Both sides show the running game.</p>
<nav><a href="#first">Male roster</a><a href="#second">Female roster</a></nav></header>
<p>Compare Julian’s 20 with Sarah’s 16 and Monika’s 19. The narrow 1 has the same column
width as every other digit. The enlarged samples show the first and third rows of each page.</p>
<input id="grid" type="checkbox"> <label for="grid">Show digit cells on enlarged samples</label>''']
    for anchor,key,title,names in (("first","Julian","Male roster",("Julian","Mikhail")),
                                   ("second","Monika","Female roster",("Sarah","Monika"))):
        chunks.append(f'<section id="{anchor}"><h2>{title}</h2><div class="pair">')
        for side,label,pitch,left in (("control","Original",16,192),("trial","Compact",10,202)):
            uri="data:image/png;base64,"+b64encode((root/side/key/"selection.png").read_bytes()).decode()
            chunks.append(f'<figure><figcaption>{label} · {pitch} pixels</figcaption>'
                          f'<img alt="{title} with {label.lower()} spacing" src="{uri}">'
                          f'<div class="details" style="--unit:{pitch*3}px;--start:{(left-180)*3}px">')
            for i,name in enumerate(names):
                chunks.append(f'<div>{name}<div class="sample"><img alt="{name} age detail" '
                              f'style="top:{-330-i*384}px" src="{uri}"><span></span><span></span></div></div>')
            chunks.append('</div></figure>')
        chunks.append('</div></section>')
    chunks.append('<p>Only the roster ages change. The year suffix and the values on the later setup pages '
                  'keep their original positions.</p></html>')
    target.write_text("".join(chunks))
