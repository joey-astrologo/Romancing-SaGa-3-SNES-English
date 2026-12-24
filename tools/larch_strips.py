"""Wider and longer battle spell strips on the private Larch follow-up."""
from . import larch_magic as parent
from .remaster import check

r=parent.r
a=parent.a
ROOT=r.WORK/"larch-strips"
CART=parent.ROOT/"trial/test.sfc"
CODE=0x5b9e00
# Command cells map to the first x, adjusted mark x and byte count per tile row.
STRIPS={5: (136, 204, 160), 8: (112, 218, 240), 9: (112, 232, 256), 10: (96, 232, 288)}
ROWS={
    0xae:("Suction",5,5),
    0xac:("Dancing Leaves",8,5),
    0xc3:("Sparkling Mist",10,2),
    0xd3:("Shadow Servant",9,10),
    0xaf:("Tornado",5,8),
    0xb9:("Berserk",5,3),
    0xb2:("Flashfire",8,2),
    0xb3:("Self-immolation",8,5),
    0xb6:("Wall of Fire",8,7),
    0xb8:("Stone Bullet",8,1),
    0xc2:("Water Column",8,6),
    0xc4:("Thunderclap",8,7),
    0xc8:("Star Fixer",8,5),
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
    check(r.sha(image)==parent.SHA,"Expected Larch magic")
    source=parent.CART.read_bytes()
    check(parent.apply(source)==image,"Unrecognized previous spell changes")
    check(image[CODE:0x5bf000]==image[CODE-0x400000:0x1bf000],"Occupied mirror")
    check(image[0x5b7aa4:0x5b7aa7]==bytes.fromhex("4c0f58") and
          image[0x5b7db6:0x5b7db9]==bytes.fromhex("4cd450"),"Changed previous fallback")
    names=parent.parent.inventory.names(parent.parent.CART.read_bytes())
    code=a.art.name_entry.assemble("larch_strips")
    check(len(code)<0x600,"Overlapping spell code")
    data=bytearray(code.ljust(0x600,b"\0"))
    for key,(name,cells,_) in ROWS.items():
        check(names[key]["name"]==name and names[key]["glyphs"]==cells,"Changed name or frame")
        data.extend(a.label(name,cells))
        data.extend(speech(name,cells))
    check(CODE+len(data)==0x5bd380,"Unexpected tile alignment")
    # For widths below seven the taken BCC replaces a redundant REP #$20
    # of equal duration. Width seven enters the original Cedar reader.
    check(image[0x2a0ee6:0x2a0eeb]==bytes.fromhex("c90700d06a") and
          image[0x2a0f55:0x2a0f5d]==bytes.fromhex("c22068285c40e1ff") and
          image[0x2a0f66:0x2a0f6c]==bytes(6),"Occupied Cedar slack")
    return [(0x2a0eea,b"\x7b"),(0x2a0f66,bytes.fromhex("90ef5c80a35b")),
            (0x5b7aa5,b"\x00\x9e"),(0x5b7db7,b"\x40\xa0"),(CODE,bytes(data))]


def apply(image):
    return parent.parent.yew.join(image,image,edits(image))


def draw(left,right,slot,dim,cast):
    name,cells,_=ROWS[slot]
    # C3's rail starts at x176, one tile before the nominal ten-cell edge.
    extent=9 if cells==10 else cells
    panels=[a.art.picture(d/"command.png") for d in (left,right)]
    if dim:
        ink=a.letters(name)
        edge={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
        for tone,want in ((156,ink),(8,edge)):
            got={(x-32,y-31) for x in range(30,24+extent*16) for y in range(31,47)
                 if panels[1].getpixel((x,y))==(tone,)*3}
            check(got==want,"Changed disabled label or outline")
        for tone in (24,222):
            marks=[{(x,y) for x in range(8,248) for y in range(2,52)
                    if not (30<=x<24+extent*16 and 31<=y<47) and pic.getpixel((x,y))==(tone,)*3}
                   for pic in panels]
            check(marks[0]==marks[1] and any(x>=184 for x,y in marks[0]),"Changed cost or frame")
    else:
        a.command(*panels,name,extent)
    raw=a.label(name,cells)
    if cells==10:
        raw=raw[:304]+raw[320:624]
    stages=[("C2380F","C23817",0xa30,raw)]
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
        # Verify the mark uses its original 9-pixel native glyph and that no
        # residual Japanese or neighboring tile changed at its final draw.
        for folder,x in ((left,mark+14),(right,mark)):
            old=bytearray((folder/"C2CC1E.bin").read_bytes())
            written=(folder/"C2CC37.bin").read_bytes()
            edits=[(j,src^dest)for j,(src,dest) in enumerate(zip(old,written)) if src!=dest]
            column=0x2800+x//8*16
            check(len(old)==len(written)==12288 and len(edits)==18 and
                  all((j-column)%512<16 and 0<=j-column<528 and bits==128>>(x%8)
                      for j,bits in edits),"Changed native punctuation")
            if folder==left:
                glyph=[j-column for j,bits in edits]
            else:
                check(glyph==[j-column for j,bits in edits],"Changed native mark shape")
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
    left,right=[side/scene/f"{slot:02x}" for side in (root/"control",trial or root/"trial")]
    for d,sha in ((left,parent.SHA),(right,candidate or SHA)):
        check((d/"sha256.txt").read_text().strip()==sha,"Wrong action cartridge")
    rows=[ln.split() for ln in (left/"spell.tsv").read_text().splitlines()]
    fixtures={"list":"0606 74 74 88 88","dim":"0600 74 74 88 88","assisted":"6363 999 999 999 999"}
    check(rows[:3]==[["10400","before","0606","74","74","88","88"],
                     ["10400","battle",*fixtures[scene].split()],
                     ["10516","list","14E2","BF",f"{slot:02X}"]],"Changed test fixture")
    seen={v[1]:v for v in rows}
    cast=scene=="assisted" or (scene=="list" and slot in (0xb3,0xb8,0xb9,0xc8))
    check(len(seen)==len(rows) and ("C2CC1A" in seen)==cast and
          seen["C2380F"][2:9]==[f"FD{0x27c0+slot*10:04X}","0404",f"{cells:04X}","1579","0A","00",f"{slot:02X}"],
          "Changed spell row or activation")
    if cast:
        for pc,origin in (("C2CC1E",0x1319-cells),("C2CC37",0x1319+cells)):
            check(seen[pc][3]==f"{origin:04X}","Unexpected native cursor")
            seen[pc][3]=f"{origin-2:04X}"
    if cells==5 and yew.MP[scene]>=cost:
        check(seen["C23817"][0]=="10572","Unexpected active command timing")
        seen["C23817"][0]="10573"
    check(rows==[ln.split() for ln in (right/"spell.tsv").read_text().splitlines()],
          "Changed action or timing")
    frames=(left/"frames.bin").read_bytes()
    total=int(rows[-1][0])-10400
    check(len(frames)==yew.STRIDE*total and frames==(right/"frames.bin").read_bytes(),
          "Changed actors, HP, MP or RNG")
    start=yew.MP[scene]
    remaining=start-cost if cast else start
    samples=frames[0x49c::yew.STRIDE]
    check(samples[0]==start and samples[-1]==remaining and sorted(set(samples))==sorted({start,remaining})
          and samples==bytes(sorted(samples,reverse=True)),"Changed MP trajectory")
    check(int(seen["end"][2],16)==remaining and (not cast or int(seen["C2CC1A"][9],16)==remaining),
          "Wrong MP on announcement")
    moved=registers(left,right)
    blank=brightness(left,right)
    draw(left,right,slot,yew.MP[scene]<cost,cast)
    onset=visible(left,right,cells,cast)
    return dict(slot=f"{slot:02X}",steam=slot+1,name=name,scene=scene,frames=total,start=start,
                remaining=remaining,display=onset,registers=moved,blank=blank,
                speech=int(seen["C2CC1E"][0])+18 if cast else None)


SHA="11a6eee9b638c1f21480b58b127e23e78855b7b9e98e30581550d2b08cbe4e67"
yew=parent.parent
PAIR=ROOT/"pair"
LAYER=0x5000+544+512


def registers(left,right):
    """Compare command state including the bytes saved by NMI."""
    controls,trial=[[(s.split()) for s in (p/"slots.tsv").read_text().splitlines()]for p in (left,right)]
    check([s[1] for s in controls]==["C2380F","C23813","C23817"] and
          [s[1:-1] for s in controls]==[s[1:-1] for s in trial],"Changed CPU or draw arguments")
    original,patched=[[int(s[0])for s in v]for v in (controls,trial)]
    check(original==patched or (original,patched) in
          (([10571,10572,10572],[10571,10572,10573]),([10572,10574,10574],[10572,10573,10574])),
          "Unexpected staging timing")
    interrupts={}
    for row in controls:
        pc=row[1]
        a0,b0=[(d/("dp-"+pc+".bin")).read_bytes() for d in (left,right)]
        check(len(a0)==len(b0)==256 and a0[:250]+a0[253:]==b0[:250]+b0[253:],"Changed direct page")
        if a0!=b0:
            interrupts[pc]=[z[250:253][::-1].hex()for z in (a0,b0)]
    return dict(stage=[original,patched],interrupt=interrupts,
                clocks=[int(v[-1])-int(u[-1])for u,v in zip(controls,trial)])


def brightness(left,right):
    def load(d):
        values=[list(map(int,[t,y,x,f]))+[a,v] for t,a,v,y,x,f in
                (s.split()for s in (d/"light.tsv").read_text().splitlines())]
        check(values and all(225<=s[1]<=261 and s[-1] in ("80","0F")for s in values),
              "Missing or active-display brightness write")
        return values
    old,new=load(left),load(right)
    check(len(old)==len(new) and all(a[:2]+a[3:]==b[:2]+b[3:] for a,b in zip(old,new)),
          "Changed blank or reveal scanline")
    delta=max(abs(a[2]-b[2]) for a,b in zip(old,new))
    check(delta<=80,"Excess horizontal change inside vblank")
    return dict(writes=len(old),max_clocks=delta)


def visible(left,right,cells,cast):
    """Direct BG3 tiles, maps, OAM, CGRAM and layer state during both reveals."""
    controls,trial=[(d/"layer.bin").read_bytes()for d in (left,right)]
    total=27+18*cast
    check(len(controls)==len(trial)==total*LAYER,"Incomplete PPU data")
    left_rows,right_rows=[(d/"layer.tsv").read_text().splitlines()for d in (left,right)]
    origin={5:10578,8:10579,9:10580,10:10580}[cells]
    names=[("C23817",0xa00,origin)]
    times=list(range(10571,10598))
    if cast:
        tick=next(int(s.split()[0])for s in (left/"spell.tsv").read_text().splitlines() if " C2CC1E " in s)
        times+=list(range(tick+1,tick+19))
        names.append(("C2CC37",0x2800,tick+5))
    check(left_rows==right_rows==[f"{t} 1 23 17 0 8192 6144 0 0"for t in times],
          "Changed BG3 state or scanout")
    expected=bytearray(controls)
    for pc,at,first in names:
        old,new=[(d/(pc+".bin")).read_bytes()[at:at+1024]for d in (left,right)]
        check(len(old)==len(new)==1024 and old!=new,"Missing staged label")
        for i,t in enumerate(times):
            if (i<27)!=(pc=="C23817"):
                continue
            p=i*LAYER+at+0xe00
            for buf,src in ((controls,old),(trial,new)):
                check((buf[p:p+1024]==src)==(t>=first),f"Changed tile transfer frame at {pc} {t}")
            if t>=first:
                expected[p:p+1024]=new
    check(expected==trial,"Changed unrelated VRAM, OAM or palette")
    return dict(command=origin,announcement=names[-1][2] if cast else None,samples=total)


def replay(root,base,image):
    """Fresh recordings use one cold boot and each build's own checkpoint."""
    import shutil
    check(r.sha(image)==SHA and image==apply(base),"Unexpected longer-strip variant")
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
            for scene in yew.SCENES:
                yew.inventory.spell_menu.capture(d/scene/f"{slot:02x}",cart,script="larch_strips.lua")


def verify(root,base,image):
    import json
    check(r.sha(image)==SHA and image==apply(base),"Unexpected spell cartridge")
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
    rows=[compare(root,k,scene)for k in ROWS for scene in yew.SCENES]
    check(r.sha(json.dumps(rows,sort_keys=True).encode())==PROOF,
          "Changed instruction times, NMI returns or display timings")
    return dict(sha256=SHA,frames=sum(c["frames"]for c in rows),
                brightness=sum(c["blank"]["writes"]for c in rows),
                ppu_samples=sum(c["display"]["samples"]for c in rows),cases=rows)


def scroll_cases():
    """All active five-cell and disabled eight-cell returns crossed by NMI."""
    for k,(_,width,cost) in ROWS.items():
        for scene,mp in yew.MP.items():
            if (width==5 and mp>=cost) or (width==8 and mp<cost):
                yield scene,f"{k:02x}"


def prior_cases():
    yield "list",0xc5
    yield "dim",0xc5
    for k in (*parent.ROWS,*yew.ROWS):
        yield "assisted",k


def follow(root,image):
    import shutil
    from . import army_next
    check(r.sha(image)==SHA,"Wrong supplementary image")
    d=root/"army"
    d.mkdir()
    shutil.copytree(parent.ROOT/"army/control",d/"control")
    army_next.capture(d/"trial",image,candidate=SHA)
    a.spells.follow(root,image)
    for side,cart in (("control",CART.read_bytes()),("trial",image)):
        dest=root/"scroll"/side
        dest.mkdir(parents=True)
        shutil.copyfile(root/side/"start.mss",dest/"start.mss")
        for scene,k in scroll_cases():
            yew.inventory.spell_menu.capture(dest/scene/k,cart,script="larch_strips_scroll.lua")
    for k in a.PINS:
        yew.inventory.spell_menu.capture(root/"trial"/f"{k:02x}",image,script="ash_actions.lua")
    for scene,k in prior_cases():
        yew.inventory.spell_menu.capture(root/"trial"/scene/f"{k:02x}",image,script="larch_magic.lua")


# Pin every command register return, duration and saved interruption address.
PROOF="6eaad2e8c758292aa65878bf38073372bf73c8f59482ce153b46e4b88991b2e7"
SCROLL={
    5:"186e48b766ab5e6672fc8a7d11903ecd918239a7ad50747a297a7146a05ee5c0",
    8:"bef19c2fa58c8a8d4780431be894506f71387455458e53232c90792f8977b269",
}


def verify_scroll(root):
    """The 15 staging shifts require identical per-scanline scroll writes."""
    total=0
    for scene,slot in scroll_cases():
        width=ROWS[int(slot,16)][1]
        for side,digest in (("control",parent.SHA),("trial",SHA)):
            d=root/"scroll"/side/scene/slot
            check((d/"sha256.txt").read_text().strip()==digest and
                  (d/"slots.tsv").read_bytes()==(root/side/scene/slot/"slots.tsv").read_bytes(),
                  "Wrong scroll replay")
            raw=(d/"scroll.tsv").read_bytes()
            check(r.sha(raw)==SCROLL[width],"Changed panel motion or timing")
        total+=len(raw.splitlines())
    return total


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
            # The thirteen additional comparisons precede the Water of Life
            # fallback. Only these two probes have a different clock.
            # Mesen also returned this phase on the unedited parent at
            # 10597. All staging bytes and every opaque pixel must match.
            cells,_,_,_,known=a.PRIOR["Water of Life"]
            pics=[a.art.picture(d/"command.png") for d in (left,right)]
            phases=known+("22b2ca8ca0cfbea3f3a1fcc806e064890a9cfaa24ba02bca051475f04928d4b3",)
            check(all(r.sha(pic.tobytes()) in phases for pic in pics),"Changed water command")
            a.command(*pics,"Water of Life",cells)
            clocks=(left/"clocks.tsv").read_text()
            for before,after in (("4131096922 222","4131097584 222"),
                                 ("4131171756 15","4131172412 15")):
                check(clocks.count(before)==1,"Changed control clock")
                clocks=clocks.replace(before,after)
            check(clocks==(right/"clocks.tsv").read_text(),"Changed Water of Life timing")
        else:
            same(sub,["clocks.tsv"])
            _,_,name,cells,_=a.ROWS[slot]
            a.command(*(a.art.picture(d/"command.png") for d in (left,right)),name,cells)
    previous=14000
    for scene,k in prior_cases():
        sub=f"{scene}/{k:02x}"
        left,right=CART.parent/sub,root/"trial"/sub
        names=[p.name for p in left.iterdir() if p.suffix in (".tsv",".bin") or p.name=="speech.png"]
        check({"frames.bin","slots.tsv","spell.tsv"}<=set(names),
              "Incomplete control")
        same(sub,names)
        module=parent if k in parent.ROWS else yew
        module.draw(left,right,k,scene=="dim",False)
        previous+=(left/"frames.bin").stat().st_size//yew.STRIDE
    return dict(army=army["battle_frames"],items=frames,screens=shots,
                previous_spells=previous,scroll_writes=verify_scroll(root))


def gallery(root,base,image):
    import json
    import os
    info=verify(root,base,image)
    prior=os.path.relpath(parent.ROOT/"index.html",root)
    info["scroll_writes"]=verify_scroll(root)
    casts=sum(c["speech"] is not None for c in info["cases"])
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Larch · Thirteen additional spells</title>
<style>
body{margin:auto;max-width:1390px;color:#edf6ff;background:#102133;padding:18px;font:16px/1.5 system-ui}
h1,h2,strong{color:#ffdd99}p{max-width:85ch}a{color:#b6e3ff}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
article{background:#1a3246;border-radius:9px;padding:0 14px 16px}article a{display:block;margin-top:8px}
img{image-rendering:pixelated;display:block;width:100%;margin-top:2px}
.crop{width:100%;aspect-ratio:256/55;overflow:hidden;position:relative}
.crop img{position:absolute;top:-4%}
.speech{aspect-ratio:172/42}
.speech img{width:148.837209%;left:-48.837209%;top:-334%}
details{padding:12px 0}
@media(max-width:880px){.grid{grid-template-columns:1fr}article{max-width:560px}}
</style>
''' f'''<h1>Thomas · Thirteen additional battle spells</h1>
<p>Paired Mesen screenshots. All branches put one spell in Thomas’s temporary list.
The six-MP comparison keeps the opening stats. Tornado, Wall of Fire, Thunderclap and Shadow Servant need more than six MP. The zero-MP comparison tests all thirteen disabled commands.
The 99-MP branch also gives both enemies 999 HP so every cast can finish its announcement.
Select any crop for the original frame. <a href="{prior}">Earlier ten spells</a></p>
<p><strong>{info['frames']:,} paired samples</strong> matched on actor data, MP, HP and the random cursor.
All {casts} announcements retain the native exclamation mark with three clear pixels before it.</p>
<p>Fifteen tests crossed a frame boundary while drawing into temporary memory. The paired
cartridges loaded each panel into video memory on the same frame. They also matched on
{info["scroll_writes"]:,} scroll writes and {info["brightness"]:,} display brightness writes by
frame, scanline and value. Each card lists when the tiles loaded.</p>''']
    for slot,(name,_,cost) in ROWS.items():
        key=f"{slot:02x}"
        note=f"{cost} MP · Steam {slot+1} · SFC {slot:02X}"
        html.append(f'<h2>{name} · {note}</h2><div class="grid">')
        for scene,title in (("list","Opening stats"),("dim","No MP"),("assisted","Display test")):
            result=next(c for c in info["cases"] if c["scene"]==scene and c["slot"]==key.upper())
            seq=[("command","Command · 10597")]
            status="Disabled" if yew.MP[scene]<cost else "Victory before the cast"
            if result["speech"]:
                seq.append(("speech",f'Announcement · {result["speech"]}'))
                status=f'MP {result["start"]} → {result["remaining"]}'
            html.append(f"<article><h3>{title} · {status}</h3>")
            for stem,caption in seq:
                for side,label in (("control","Before"),("trial","After")):
                    href=f"{side}/{scene}/{key}/{stem}.png"
                    html.append(f'<a href="{href}">{label} · {caption}<div class="crop {stem}">'
                                f'<img src="{href}" alt="{name} {stem} {label}"></div></a>')
            video=result["display"]
            lines=f'Command tiles · {video["command"]}'
            if result["speech"]:
                lines+=f' · Speech tiles · {video["announcement"]}'
            html.append(f"<p>{lines}</p></article>")
        html.append("</div>")
    html.append('<p><a href="report.json">Measurements</a></p></html>')
    (root/"index.html").write_text("\n".join(html)+"\n")
    (root/"report.json").write_text(json.dumps(info,indent=2)+"\n")
    return info
