"""Wider and longer battle spell strips on the private Yew follow-up."""
from . import yew_magic as parent
from .remaster import check

r=parent.r
a=parent.a
ROOT=r.WORK/"larch-magic"
CART=parent.ROOT/"pair/trial/test.sfc"
CODE=0x5b7900
# Command cells map to the first x, adjusted mark x and byte count per tile row.
STRIPS={6:(128,204,176),7:(128,218,208)}
ROWS={
    0xad:("Binding Thorns",7,4),
    0xbd:("Gilded Touch",7,6),
    0xc7:("Heat Wave",7,4),
    0xcf:("Soul Freeze",7,6),
    0xb5:("Birdsong",6,3),
    0xb7:("Revive",6,16),
    0xbc:("Earth Heal",6,4),
    0xc6:("Sunshine",6,1),
    0xc9:("Daybreak",6,7),
    0xce:("Moonglow",6,2),
}


def speech(name,cells):
    x0,mark,n=STRIPS[cells]
    ink=a.letters(name)
    left=mark-4-max(x for x,y in ink)
    pixels=bytearray(b"\x00\xff"*n)
    for x,y in ink:
        x+=left-x0
        check(0<=x<n//2 and 0<=y<16,"Clipped announcement")
        p=y//8*n+x//8*16+2*(y%8)
        mask=128>>(x%8)
        pixels[p]|=mask
        pixels[p+1]^=mask
    return bytes(pixels)


def edits(image):
    check(r.sha(image)==parent.SHA,"Expected Yew magic")
    source=parent.CART.read_bytes()
    check(parent.apply(source)==image,"Unrecognized previous spell changes")
    check(image[CODE:0x5ba000]==image[CODE-0x400000:0x1ba000],"Occupied mirror")
    check(image[0x5b63fc:0x5b63ff]==bytes.fromhex("4c0f58") and
          image[0x5b6576:0x5b6579]==bytes.fromhex("4cd450"),"Changed previous fallback")
    names=parent.inventory.names(source)
    code=a.art.name_entry.assemble("larch_magic")
    check(len(code)<0x600,"Overlapping spell code")
    data=bytearray(code.ljust(0x600,b"\0"))
    for key,(name,cells,_) in ROWS.items():
        check(names[key]["name"]==name and names[key]["glyphs"]==cells,"Changed name or frame")
        data.extend(a.label(name,cells))
        data.extend(speech(name,cells))
    check(CODE+len(data)==0x5b9dc0,"Unexpected tile alignment")
    return [(0x5b63fd,b"\x00\x79"),(0x5b6577,b"\x40\x7b"),(CODE,bytes(data))]


def apply(image):
    return parent.yew.join(image,image,edits(image))


def draw(left,right,slot,dim,cast):
    name,cells,_=ROWS[slot]
    panels=[a.art.picture(d/"command.png") for d in (left,right)]
    if dim:
        ink=a.letters(name)
        edge={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
        for tone,want in ((156,ink),(8,edge)):
            got={(x-32,y-31) for x in range(30,24+cells*16) for y in range(31,47)
                 if panels[1].getpixel((x,y))==(tone,)*3}
            check(got==want,"Changed disabled label or outline")
        for tone in (24,222):
            marks=[{(x,y) for x in range(8,248) for y in range(2,52)
                    if not (30<=x<24+cells*16 and 31<=y<47) and pic.getpixel((x,y))==(tone,)*3}
                   for pic in panels]
            check(marks[0]==marks[1] and any(x>=184 for x,y in marks[0]),"Changed cost or frame")
    else:
        a.command(*panels,name,cells)
    stages=[("C2380F","C23817",0xa30,a.label(name,cells))]
    if cast:
        before,after=[a.art.picture(d/"speech.png") for d in (left,right)]
        x0,mark,n=STRIPS[cells]
        ink=a.letters(name)
        dx=mark-4-max(u for u,v in ink)
        expected=before.copy()
        for y in range(151,167):
            for x in range(x0,max(mark+15,x0+n//2)):
                native=x==mark and before.getpixel((x+14,y))==(24,)*3
                expected.putpixel((x,y),(24,)*3 if (x-dx,y-151) in ink or native else (123,107,90))
        check(a.art.ImageChops.difference(after,expected).getbbox() is None,"Changed speech or mark")
        stages.append(("C2CC1A","C2CC1E",0x2900+2*(x0-128),speech(name,cells)))
    for enter,leave,at,words in stages:
        for pc in (enter,leave):
            old=bytearray((left/(pc+".bin")).read_bytes())
            if pc==leave:
                n=len(words)//2
                for i in (0,1):
                    p=at+i*512
                    old[p:p+n]=words[i*n:i*n+n]
            check(len(old)==12288 and old==(right/(pc+".bin")).read_bytes(),"Stray battle tiles at "+pc)


def compare(root,slot,scene,*,trial=None,candidate=None):
    name,cells,cost=ROWS[slot]
    left,right=[root/side/scene/f"{slot:02x}" for side in ("control","trial")]
    if trial is not None:
        right=trial/scene/f"{slot:02x}"
    for d,sha in ((left,parent.SHA),(right,candidate or SHA)):
        check((d/"sha256.txt").read_text().strip()==sha,"Wrong action cartridge")
    rows=[ln.split() for ln in (left/"spell.tsv").read_text().splitlines()]
    fixtures={"list":"0606 74 74 88 88","dim":"0600 74 74 88 88","assisted":"6363 999 999 999 999"}
    check(rows[:3]==[["10400","before","0606","74","74","88","88"],
                     ["10400","battle",*fixtures[scene].split()],
                     ["10516","list","14E2","BF",f"{slot:02X}"]],"Changed test fixture")
    seen={v[1]:v for v in rows}
    cast=scene=="assisted" or (scene=="list" and slot in (0xad,0xbd,0xc7,0xcf,0xb5,0xc6))
    check(len(seen)==len(rows) and ("C2CC1A" in seen)==cast and
          seen["C2380F"][2:9]==[f"FD{0x27c0+slot*10:04X}","0404",f"{cells:04X}","1579","0A","00",f"{slot:02X}"],
          "Changed spell row or activation")
    if cast:
        for pc,origin in (("C2CC1E",0x1319-cells),("C2CC37",0x1319+cells)):
            check(seen[pc][3]==f"{origin:04X}","Unexpected native cursor")
            seen[pc][3]=f"{origin-2:04X}"
    check(rows==[ln.split() for ln in (right/"spell.tsv").read_text().splitlines()],
          "Changed action or timing")
    frames=(left/"frames.bin").read_bytes()
    total=int(rows[-1][0])-10400
    check(len(frames)==parent.STRIDE*total and frames==(right/"frames.bin").read_bytes(),
          "Changed actors, HP, MP or RNG")
    start=parent.MP[scene]
    remaining=start-cost if cast else start
    samples=frames[0x49c::parent.STRIDE]
    check(samples[0]==start and samples[-1]==remaining and sorted(set(samples))==sorted({start,remaining})
          and samples==bytes(sorted(samples,reverse=True)),"Changed MP trajectory")
    check(int(seen["end"][2],16)==remaining and (not cast or int(seen["C2CC1A"][9],16)==remaining),
          "Wrong MP on announcement")
    irq=parent.registers(left,right)
    times=[[int(line.split()[-1]) for line in (d/"slots.tsv").read_text().splitlines()]
           for d in (left,right)]
    elapsed=times[1][-1]-times[0][-1]
    lo,hi=(25458,25766) if cells==6 else (29502,29664)
    check(times[0][:2]==times[1][:2] and lo<=elapsed<=hi,"Unexpected command duration")
    draw(left,right,slot,parent.MP[scene]<cost,cast)
    return dict(slot=f"{slot:02X}",steam=slot+1,name=name,scene=scene,frames=total,start=start,
                remaining=remaining,extra_master_clocks=elapsed,
                speech=int(seen["C2CC1E"][0])+18 if cast else None,interrupt=irq)


SHA="0c663c096b2da98e8e0605da9a790d4bbb915acbfc6cb82cf163408b6628218a"


def replay(root,base,image):
    """Use the two cartridges' own Thomas checkpoints for all 30 pairs."""
    import shutil
    check(image==apply(base) and r.sha(image)==SHA,"Unexpected spell variant")
    root.mkdir(parents=True)
    for side,cart in (("control",base),("trial",image)):
        d=root/side
        if side=="control":
            d.mkdir()
            shutil.copyfile(CART.parent/"start.mss",d/"start.mss")
            (d/"sha256.txt").write_text(parent.SHA+"\n")
        else:
            a.art.capture(d,cart)
        (d/"test.sfc").write_bytes(cart)
        for slot in ROWS:
            for scene in parent.SCENES:
                parent.inventory.spell_menu.capture(d/scene/f"{slot:02x}",cart,script="larch_magic.lua")


def verify(root,base,image):
    check(image==apply(base) and r.sha(image)==SHA,"Wrong ten-spell image")
    for side,rom in (("control",base),("trial",image)):
        d=root/side
        check((d/"test.sfc").read_bytes()==rom and (d/"sha256.txt").read_text().strip()==r.sha(rom),
              "Wrong source recording")
    check((root/"control/start.mss").read_bytes()==(CART.parent/"start.mss").read_bytes(),
          "Wrong Thomas checkpoint")
    a.prior(CART.parent,root/"trial","Squall",yew=True)
    for path in ("trace.tsv","labels.tsv","use.tsv","combat.bin","state.bin","11199-label.png",
                 "10572-C23817.bin"):
        check((CART.parent/path).read_bytes()==(root/"trial"/path).read_bytes(),
              "Ordinary Squall changed at "+path)
    rows=[]
    for k in ROWS:
        for scene in parent.SCENES:
            info=compare(root,k,scene)
            check(not info["interrupt"],"Unexpected interrupted PC")
            rows.append(info)
    return dict(sha256=SHA,frames=sum(item["frames"] for item in rows),cases=rows)


def follow(root,image):
    from . import army_next
    import shutil
    check(r.sha(image)==SHA,"Wrong follow-up")
    d=root/"army"
    d.mkdir()
    shutil.copytree(parent.ROOT/"army/control",d/"control")
    army_next.capture(d/"trial",image,candidate=SHA)
    a.spells.follow(root,image)
    for k in a.PINS:
        parent.inventory.spell_menu.capture(root/"trial"/f"{k:02x}",image,script="ash_actions.lua")
    for k in parent.ROWS:
        for scene in parent.SCENES:
            parent.inventory.spell_menu.capture(root/"trial"/scene/f"{k:02x}",image,script="larch_magic.lua")


def verify_follow(root):
    from . import army_next,forest_outcome as fo
    army=army_next.verify_pair(root/"army",candidate=SHA)
    for file in ("trace.tsv","battle.tsv"):
        check((parent.ROOT/"army/trial"/file).read_bytes()==(root/"army/trial"/file).read_bytes(),
              "Changed army trace")
    frames=shots=0
    for i in range(8):
        old,new=[folder/"forest"/str(i) for folder in (parent.ROOT,root)]
        data=fo.record(old,parent.SHA,i)
        check(data==fo.record(new,SHA,i),f"Changed forest route {i}")
        frames+=len(data)//fo.S
        for key in fo.forest.frames(i,True,None).values():
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed item "+key)
            shots+=1
    def same(sub,files):
        left,right=[d/sub for d in (CART.parent,root/"trial")]
        check((left/"sha256.txt").read_text().strip()==parent.SHA and
              (right/"sha256.txt").read_text().strip()==SHA,"Wrong prior spell capture")
        for file in files:
            check((left/file).read_bytes()==(right/file).read_bytes(),"Changed prior spell "+sub+" "+file)
    same("",("trace.tsv","labels.tsv","use.tsv","combat.bin","state.bin","11199-label.png"))
    a.prior(CART.parent,root/"trial","Squall",yew=True)
    for slot in a.PINS:
        sub=f"{slot:02x}"
        left,right=CART.parent/sub,root/"trial"/sub
        same(sub,["actions.tsv","speech.png"]+[p.name for p in left.glob("*.bin")])
        if slot==0xc0:
            # The ten additional comparisons precede the Water of Life
            # fallback. Only these two probes have a different clock.
            a.prior(left,right,"Water of Life",yew=True)
            clocks=(left/"clocks.tsv").read_text()
            for before,after in (("4131096438 222","4131096922 222"),
                                 ("4131171260 14","4131171756 15")):
                check(clocks.count(before)==1,"Changed control clock")
                clocks=clocks.replace(before,after)
            check(clocks==(right/"clocks.tsv").read_text(),"Changed Water of Life timing")
        else:
            same(sub,["clocks.tsv"])
            _,_,name,cells,_=a.ROWS[slot]
            a.command(*(a.art.picture(d/"command.png") for d in (left,right)),name,cells)
    previous=14000
    for k in parent.ROWS:
        for scene in parent.SCENES:
            sub=f"{scene}/{k:02x}"
            left,right=CART.parent/sub,root/"trial"/sub
            names=[p.name for p in left.iterdir() if p.suffix in (".tsv",".bin") or p.name=="speech.png"]
            check({"frames.bin","slots.tsv","spell.tsv"}<=set(names),"Incomplete control")
            same(sub,names)
            # The moving field below the tinted panel has two known phases.
            # Verify all lettering, cost, border and the unblended tile data.
            parent.draw(left,right,k,scene=="dim",False)
            previous+=(CART.parent/sub/"frames.bin").stat().st_size//parent.STRIDE
    return dict(army=army["battle_frames"],items=frames,screens=shots,previous_spells=previous)


def gallery(root,base,image):
    import json
    import os
    info=verify(root,base,image)
    prior=os.path.relpath(parent.ROOT/"pair/index.html",root)
    casts=sum(c["speech"] is not None for c in info["cases"])
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Larch · Ten additional spells</title>
<style>
body{margin:auto;max-width:1390px;color:#edf6ff;background:#102133;padding:18px;font:16px/1.5 system-ui}
h1,h2,strong{color:#ffdd99}p{max-width:85ch}a{color:#b6e3ff}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
article{background:#1a3246;border-radius:9px;padding:0 14px 16px}article a{display:block;margin-top:8px}
img{image-rendering:pixelated;display:block;width:100%;margin-top:2px}
.crop{width:100%;aspect-ratio:256/55;overflow:hidden;position:relative}
.crop img{position:absolute;top:-4%}
.speech{aspect-ratio:144/42}
.speech img{width:177.777778%;left:-77.777778%;top:-334%}
details{padding:12px 0}
@media(max-width:880px){.grid{grid-template-columns:1fr}article{max-width:560px}}
</style>
''' f'''<h1>Thomas · Ten additional battle spells</h1>
<p>Paired Mesen screenshots. All branches put one spell in Thomas’s temporary list.
The six-MP comparison keeps the opening stats. Revive and Daybreak need more than six MP. The zero-MP comparison tests all ten disabled commands.
The 99-MP branch also gives both enemies 999 HP so every cast can finish its announcement.
Select any crop for the original frame. <a href="{prior}">Earlier six spells</a></p>
<p><strong>{info['frames']:,} paired samples</strong> matched on actor data, MP, HP and the random cursor.
All {casts} announcements retain the native exclamation mark with three clear pixels before it.</p>''']
    for slot,(name,_,cost) in ROWS.items():
        key=f"{slot:02x}"
        note=f"{cost} MP · Steam {slot+1} · SFC {slot:02X}"
        html.append(f'<h2>{name} · {note}</h2><div class="grid">')
        for scene,title in (("list","Opening stats"),("dim","No MP"),("assisted","Display test")):
            result=next(c for c in info["cases"] if c["scene"]==scene and c["slot"]==key.upper())
            seq=[("command","Command · 10597")]
            status="Disabled" if parent.MP[scene]<cost else "Victory before the cast"
            if result["speech"]:
                seq.append(("speech",f'Announcement · {result["speech"]}'))
                status=f'MP {result["start"]} → {result["remaining"]}'
            html.append(f"<article><h3>{title} · {status}</h3>")
            for stem,caption in seq:
                for side,label in (("control","Before"),("trial","After")):
                    href=f"{side}/{scene}/{key}/{stem}.png"
                    html.append(f'<a href="{href}">{label} · {caption}<div class="crop {stem}">'
                                f'<img src="{href}" alt="{name} {stem} {label}"></div></a>')
            html.append("</article>")
        html.append("</div>")
    html.append('<p><a href="report.json">Measurements</a></p></html>')
    (root/"index.html").write_text("\n".join(html)+"\n")
    (root/"report.json").write_text(json.dumps(info,indent=2)+"\n")
    return info
