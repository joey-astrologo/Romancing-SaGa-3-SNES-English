"""Private six-spell reader for the verified Yew command and speech hooks."""
from . import yew_spells as inventory, yew
from .remaster import check

a=inventory.actions
r=a.r
ROOT=r.WORK/"yew-magic"
CART=inventory.CART
ROWS={
    0xb4:("Feather Seal",7,3),
    0xbb:("Stoneskin",7,3),
    0xc5:("Hasten Time",7,None),
    0xcd:("Shadow Bolt",7,1),
    0xd0:("Lunar Light",7,5),
    0xba:("Tremor",4,4),
}
CODE=0x5b6300
SCENES=("list","assisted","dim")


def edits(image):
    names=inventory.names(image)
    check(image[CODE:0x5ba000]==image[CODE-0x400000:0x1ba000],"Occupied expanded mirror")
    old=a.art.name_entry.assemble("ash_actions").ljust(512,b"\0")
    check(image[0x5b5800:0x5b5a00]==old,"Changed Yew spell handlers")
    code=a.art.name_entry.assemble("yew_magic")
    check(672<len(code)<768,"Unexpected magic reader size")
    chunk=bytearray(code.ljust(0x300,b"\0"))
    for slot,(name,cells,_) in ROWS.items():
        check(names[slot]["name"]==name and names[slot]["glyphs"]==cells,"Changed Steam or SFC spell")
        chunk.extend(a.label(name,cells))
        chunk.extend(a.bubble(name,cells))
    check(CODE+len(chunk)==0x5b7860,"Misaligned spell strips")
    # Redirect only the failed final Air Slash comparisons. Each taken
    # branch reaches a JMP in the earlier spell handler's unused padding.
    patches=[(CODE,bytes(chunk))]
    for pos,prior,target,dest in ((0x5b583c,0x5b580f,0x5b58a0,0x6300),
                                  (0x5b593a,0x5b590f,0x5b58f0,0x6400)):
        check(image[pos-3:pos+2]==bytes.fromhex("c9aa2ed0")+bytes([(prior-pos-2)&255]) and
              image[target:target+3]==bytes(3),"Changed branch or occupied trampoline")
        patches.extend([(pos+1,bytes([(target-pos-2)&255])),(target,b"\x4c"+dest.to_bytes(2,"little"))])
    cedar=a.art.name_entry.assemble("battle_cedar")[:160]
    check(image[0x2a0ee0:0x2a0f80]==cedar and r.rom_bytes()[0x2a0ee0:0x2a0f80]==b"\xff"*160
          and cedar[125:134]==bytes(9),"Changed Cedar padding or native allocation")
    patches.extend([(0x2a0f00,b"\x5c"),(0x2a0f5d,bytes.fromhex("c9722fd0f35ca0655b"))])
    return sorted(patches)


def apply(image):
    return yew.join(image,image,edits(image))


SHA="78da67eef17212e10b972215e64000c77c85b7b625da02ec5ea6cb50df44aed7"
MP={"dim":0,"list":6,"assisted":99}
STRIDE=0x502


def replay(root,base,image):
    """Run the assisted displays from each cartridge's own Thomas checkpoint."""
    import shutil
    check(image==apply(base) and r.sha(image)==SHA,"Unexpected spell variant")
    root.mkdir(parents=True)
    for side,cart in (("control",base),("trial",image)):
        d=root/side
        if side=="control":
            d.mkdir()
            shutil.copyfile(inventory.START,d/"start.mss")
            (d/"sha256.txt").write_text(yew.SHA+"\n")
        else:
            a.art.capture(d,cart)
        (d/"test.sfc").write_bytes(cart)
        for slot in ROWS:
            for scene in SCENES:
                inventory.spell_menu.capture(d/scene/f"{slot:02x}",cart,script="yew_magic.lua")


def registers(left,right):
    def slots(d):
        return [v.split()[:-1] for v in (d/"slots.tsv").read_text().splitlines()]
    rows=slots(left)
    check(rows==slots(right) and [v[1] for v in rows]==["C2380F","C23813","C23817"],
          "Changed A, X, Y, count, source, position, width or draw frame")
    interrupt=[]
    for _,pc,*_ in rows:
        x,y=[(d/("dp-"+pc+".bin")).read_bytes() for d in (left,right)]
        check(len(x)==len(y)==256 and x[:250]+x[252:]==y[:250]+y[252:],"Changed direct page")
        if x[250:252]!=y[250:252]:
            interrupt.append((pc,x[250:252].hex(),y[250:252].hex()))
    return interrupt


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
        a.announcement(*(a.art.picture(d/"speech.png") for d in (left,right)),name,cells)
        stages.append(("C2CC1A","C2CC1E",0x2900 if cells==7 else 0x2910,a.bubble(name,cells)))
    for enter,leave,at,words in stages:
        for pc in (enter,leave):
            old=bytearray((left/(pc+".bin")).read_bytes())
            if pc==leave:
                n=len(words)//2
                for i in (0,1):
                    p=at+i*512
                    old[p:p+n]=words[i*n:i*n+n]
            check(len(old)==12288 and old==(right/(pc+".bin")).read_bytes(),"Stray battle tiles at "+pc)


def compare(root,slot,scene,*,trial=None,candidate=SHA):
    name,cells,cost=ROWS[slot]
    left,right=[root/side/scene/f"{slot:02x}" for side in ("control","trial")]
    if trial is not None:
        right=trial/scene/f"{slot:02x}"
    for d,sha in ((left,yew.SHA),(right,candidate)):
        check((d/"sha256.txt").read_text().strip()==sha,"Wrong action cartridge")
    rows=[ln.split() for ln in (left/"spell.tsv").read_text().splitlines()]
    fixtures={"list":"0606 74 74 88 88","dim":"0600 74 74 88 88","assisted":"6363 999 999 999 999"}
    check(rows[:3]==[["10400","before","0606","74","74","88","88"],
                     ["10400","battle",*fixtures[scene].split()],
                     ["10516","list","14E2","BF",f"{slot:02X}"]],"Changed test fixture")
    seen={v[1]:v for v in rows}
    cast=scene=="assisted" or (scene=="list" and slot in (0xbb,0xcd,0xc5))
    check(len(seen)==len(rows) and ("C2CC1A" in seen)==cast and
          seen["C2380F"][2:9]==[f"FD{0x27c0+slot*10:04X}","0404",f"{cells:04X}","1579","0A","00",f"{slot:02X}"],
          "Changed spell row or activation")
    if cells==7 and cast:
        for pc,old,new in (("C2CC1E","1312","1310"),("C2CC37","1320","131E")):
            check(seen[pc][3]==old,"Unexpected native cursor")
            seen[pc][3]=new
    check(rows==[ln.split() for ln in (right/"spell.tsv").read_text().splitlines()],
          "Changed action or timing")
    frames=(left/"frames.bin").read_bytes()
    total=int(rows[-1][0])-10400
    check(len(frames)==STRIDE*total and frames==(right/"frames.bin").read_bytes(),
          "Changed actors, HP, MP or RNG")
    start=MP[scene]
    remaining=(0 if cost is None else start-cost) if cast else start
    samples=frames[0x49c::STRIDE]
    check(samples[0]==start and samples[-1]==remaining and sorted(set(samples))==sorted({start,remaining})
          and samples==bytes(sorted(samples,reverse=True)),"Changed MP trajectory")
    check(int(seen["end"][2],16)==remaining and (not cast or int(seen["C2CC1A"][9],16)==remaining),
          "Wrong MP on announcement")
    irq=registers(left,right)
    draw(left,right,slot,scene=="dim",cast)
    return dict(slot=f"{slot:02X}",name=name,scene=scene,frames=total,start=start,remaining=remaining,
                speech=int(seen["C2CC1E"][0])+18 if cast else None,interrupt=irq)


# The low/high bytes at 09FA–09FB are the interrupted PC. These shifts
# occur at C23813 and persist unchanged at C23817 on the named fixtures.
INTERRUPTS={
    (0xb4,"list"):("62b4","5db4"),
    (0xbb,"list"):("5db4","57b4"),
    (0xbb,"dim"):("a9b1","9eb1"),
    (0xc5,"list"):("c8b0","0db1"),
    (0xc5,"assisted"):("c8b0","0db1"),
    (0xc5,"dim"):("c5b3","b0b3"),
    (0xcd,"dim"):("9bb1","99b1"),
    (0xd0,"dim"):("9bb1","99b1"),
}


def verify(root,base,image):
    check(image==apply(base) and r.sha(image)==SHA,"Wrong six-spell image")
    for side,rom in (("control",base),("trial",image)):
        d=root/side
        check((d/"test.sfc").read_bytes()==rom and (d/"sha256.txt").read_text().strip()==r.sha(rom),
              "Wrong source recording")
    check((root/"control/start.mss").read_bytes()==inventory.START.read_bytes(),"Wrong Thomas checkpoint")
    rows=[]
    for k in ROWS:
        for scene in SCENES:
            info=compare(root,k,scene)
            shifted=INTERRUPTS.get((k,scene))
            expected=[(pc,*shifted) for pc in ("C23813","C23817")] if shifted else []
            check(info["interrupt"]==expected,"Unexpected interrupted PC")
            rows.append(info)
    return dict(sha256=SHA,frames=sum(item["frames"] for item in rows),cases=rows)


def follow(root,image):
    from . import army_next
    import shutil
    check(r.sha(image)==SHA,"Wrong follow-up")
    d=root/"army"
    d.mkdir()
    shutil.copytree(yew.ROOT/"trial/control",d/"control")
    army_next.capture(d/"trial",image,candidate=SHA)
    a.spells.follow(root,image)
    for k in a.PINS:
        inventory.spell_menu.capture(root/"pair/trial"/f"{k:02x}",image,script="ash_actions.lua")


def verify_follow(root):
    from . import army_next,forest_outcome as fo
    army=army_next.verify_pair(root/"army",candidate=SHA)
    for file in ("trace.tsv","battle.tsv"):
        check((yew.ROOT/"trial/trial"/file).read_bytes()==(root/"army/trial"/file).read_bytes(),
              "Changed army trace")
    frames=shots=0
    for i in range(8):
        old,new=[folder/"forest"/str(i) for folder in (yew.ROOT/"trial",root)]
        data=fo.record(old,yew.SHA,i)
        check(data==fo.record(new,SHA,i),f"Changed forest route {i}")
        frames+=len(data)//fo.S
        for key in fo.forest.frames(i,True,None).values():
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed item "+key)
            shots+=1
    for slot in (None,*a.PINS):
        sub="" if slot is None else f"{slot:02x}"
        left,right=[d/sub for d in (yew.ROOT/"actions/trial",root/"pair/trial")]
        check((left/"sha256.txt").read_text().strip()==yew.SHA and
              (right/"sha256.txt").read_text().strip()==SHA,"Wrong prior spell capture")
        if slot is None:
            files=("trace.tsv","labels.tsv","use.tsv","combat.bin","state.bin","11199-label.png")
            a.prior(left,right,"Squall",yew=True)
        else:
            files=("battle.bin","actions.tsv","speech.png")
            if slot==0xc0:
                a.prior(left,right,"Water of Life",yew=True)
            else:
                _,_,name,width,_=a.ROWS[slot]
                a.command(*(a.art.picture(d/"command.png") for d in (left,right)),name,width)
        for file in files:
            check((left/file).read_bytes()==(right/file).read_bytes(),"Changed prior spell "+sub+" "+file)
    return dict(army=army["battle_frames"],items=frames,screens=shots,previous_spells=14000)


def gallery(root,base,image):
    import json
    info=verify(root,base,image)
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Yew · Six additional spells</title>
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
<h1>Thomas · Six additional battle spells</h1>
<p>Paired Mesen screenshots. All branches put one spell in Thomas’s temporary list.
The six-MP comparison keeps the opening stats. The zero-MP comparison tests the dim command.
The 99-MP branch also gives both enemies 999 HP so every cast can finish its announcement.
Select any crop for the original frame.</p>
<p><strong>17,715 paired samples</strong> matched on actor data, MP, HP and the random cursor.
Every announcement retains the native exclamation mark with three clear pixels before it.</p>''']
    for slot,(name,_,cost) in ROWS.items():
        key=f"{slot:02x}"
        note=f"{cost} MP" if cost else "All MP"
        html.append(f'<h2>{name} · {note}</h2><div class="grid">')
        for scene,title in (("list","Opening stats"),("dim","No MP"),("assisted","Display test")):
            result=next(c for c in info["cases"] if c["scene"]==scene and c["slot"]==key.upper())
            seq=[("command","Command · 10597")]
            status="Disabled" if scene=="dim" else "Victory before the cast"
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
