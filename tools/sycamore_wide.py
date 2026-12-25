"""Private 42-spell trial on the guarded Sycamore build."""
from . import hawthorn_wide as hw, sycamore as sy, yew
from .remaster import check

r=hw.r
ROOT=r.WORK/"sycamore-wide"
CART=sy.ROOT/"guard/test.sfc"


def apply(base):
    check(r.sha(base)==sy.PUNCT,"Expected guarded Sycamore")
    source=hw.wide.CART.read_bytes()
    before=hw.CART.read_bytes()
    changes=hw.wide.edits(source)
    intermediate=yew.join(before,source,changes)
    image=yew.join(base,source,changes)
    image=yew.join(image,intermediate,hw.selector(intermediate))
    check(image[0x2a0f69:0x2a0f6c]==base[0x2a0f69:0x2a0f6c]==bytes.fromhex("e8a35b")
          and image[0x5ba3d6:0x5ba400]==base[0x5ba3d6:0x5ba400],"Changed actor guard")
    return image


def build():
    return apply(sy.guarded())


SHA="b489d00aed8fbe4226da7cb35e4939e52ada53e4f6852989110893959ad8acd1"
wide=hw.wide
center=wide.parent
h=hw.h


def jobs():
    """Thomas's normal cast plus four earlier action fixtures and 37 three-state spells."""
    for k in wide.a.PINS:
        yield "trial",f"{k:02x}","ash_actions.lua"
    for scene in wide.SCENES:
        for k in (0xbe,0xb0,0xcb,0xcc,0xd1,0xd2):
            for side in ("control","trial"):
                yield side,f"{scene}/{k:02x}","laurel_wide.lua"
        for k in (*center.LABELS,*center.short.ROWS,*(i for i in center.parent.ROWS if i not in center.LABELS),
                  *h.h.magic.ROWS,*h.h.magic.parent.ROWS):
            driver=("holly_short" if k in center.short.ROWS else "holly_center" if k in center.LABELS
                    else "larch_strips" if k in center.parent.ROWS else "larch_magic")
            yield "trial",f"{scene}/{k:02x}",driver+".lua"


def check_trial(base,image,candidate):
    """Additional approved layers must keep the actor guard and the exact spell reader."""
    check(r.sha(base)==sy.PUNCT and r.sha(image)==candidate,"Unexpected trial or control")
    from . import magnolia_guard as guard, catalpa
    if candidate==catalpa.SHA:
        check(image==catalpa.combine(guard.protected(guard.m.combine(base)))[1],"Wrong Catalpa spells")
        return
    if candidate==guard.FINAL:
        check(image==guard.protected(guard.m.combine(base)),"Wrong protected spell reader")
        return
    expected=apply(base)
    if candidate==SHA:
        check(image==expected,"Wrong combined spells")
    else:
        source=wide.CART.read_bytes()
        edits=wide.edits(source)
        patches=hw.selector(yew.join(hw.CART.read_bytes(),source,edits))
        for pos,data in (*edits,*patches,(0x2a0f69,bytes(3)),(0x5ba380,bytes(128))):
            end=pos+len(data)
            check(image[pos:end]==expected[pos:end],f"Changed spell or actor code at {pos:06X}")


def capture(root,base,image,*,workers=1,candidate=SHA,controls=None):
    """Pass the expected SHA separately for a verified layered cartridge."""
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    check_trial(base,image,candidate)
    check(1<=workers<=4,"Unexpected replay concurrency")
    for side,rom in (("control",base),("trial",image)):
        if side=="control" and controls is not None:
            captured(controls,sy.PUNCT)
            check((controls/"test.sfc").read_bytes()==base,"Wrong recorded control")
            shutil.copytree(controls,root/side)
            continue
        wide.a.art.capture(root/side,rom)
        (root/side/"test.sfc").write_bytes(rom)
    def run(item):
        side,folder,script=item
        h.levels.costs.spell_menu.capture(root/side/folder,image if side=="trial" else base,script=script)
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(run,[item for item in jobs()if controls is None or item[0]=="trial"]))


PARENT=sy.ROOT/"guard"
PALACE=sy.ROOT/"wide"
MAGIC=PARENT/"routes/magic"
SOURCE=wide.parent.short.yew.inventory
SPELLS={**center.parent.ROWS,**center.short.ROWS,**h.h.magic.ROWS,**h.h.magic.parent.ROWS}


def captured(path,digest):
    check((path/"sha256.txt").read_text().strip()==digest,"Wrong recording "+str(path))


def _match(left,right,files):
    for f in files:
        check((left/f).read_bytes()==(right/f).read_bytes(),f"Changed {right.name}/{f}")


def _prior(root,key,scene,candidate=SHA):
    sub=f"{scene}/{key:02x}"
    old,new=MAGIC/sub,root/"trial"/sub
    captured(old,sy.PUNCT)
    captured(new,candidate)
    name,cells,cost=SPELLS[key]
    start=wide.parent.short.yew.MP[scene]
    active=start>0 if cost is None else start>=cost
    cast=(old/"speech.png").exists()
    files=[f.name for f in old.iterdir() if (f.suffix==".bin" and not f.name.startswith("dp-")) or
           (f.suffix==".tsv" and f.name not in ("slots.tsv","light.tsv"))]
    check("frames.bin" in files and "spell.tsv" in files and "C23817.bin" in files,
          "Incomplete reference spell "+sub)
    _match(old,new,files)
    if cast:
        _match(old,new,["speech.png"])
    reg=center.parent.registers(old,new)
    check(reg["stage"][0]==reg["stage"][1],"Changed draw frame "+sub)
    if (old/"light.tsv").exists():
        blank=center.parent.brightness(old,new)
    else:
        blank=None
    wide._picture(old,new,name,9 if cells==10 else cells,active,False)
    trace=[line.split() for line in (new/"spell.tsv").read_text().splitlines()]
    check(trace[2]==["10516","list","14E2","BF",f"{key:02X}"] and
          any(t[1]=="C2CC37" for t in trace)==cast,"Changed slot or cast")
    frames=(new/"frames.bin").read_bytes()
    n=wide.parent.short.yew.STRIDE
    mp=frames[0x49c::n]
    final=(0 if cost is None else start-cost) if cast else start
    check(len(frames)==n*(int(trace[-1][0])-10400) and mp[0]==start and mp[-1]==final and
          set(mp)=={start,final},"Changed MP trajectory "+sub)
    return dict(slot=f"{key:02X}",scene=scene,name=name,frames=len(mp),mp=[start,final],
                cast=cast,registers=reg,blank=blank)


def _action(root,key,candidate=SHA):
    if key==0xbf:
        old,new=root/"control",root/"trial"
        captured(old,sy.PUNCT)
        captured(new,candidate)
        wide.a.prior(old,new,"Squall",yew=True)
        _match(old,new,("trace.tsv","use.tsv","labels.tsv","combat.bin","state.bin","11199-label.png"))
        check(r.sha((new/"combat.bin").read_bytes())==
              "7d293902bf37004bacb8ea9d1c54c5a88efae3a8d01dad58df7bade09d07e446","Changed Squall")
        return dict(slot="BF",name="Squall",scene="ordinary",cast=True)
    slot=f"{key:02x}"
    old,new=MAGIC/slot,root/"trial"/slot
    captured(old,sy.PUNCT)
    captured(new,candidate)
    _match(old,new,["actions.tsv","speech.png",*[f.name for f in old.glob("*.bin")]])
    check(r.sha((new/"battle.bin").read_bytes())==wide.a.PINS[key][1],"Wrong first battle")
    before,after=[[s.split() for s in (d/"clocks.tsv").read_text().splitlines()]for d in (old,new)]
    check([v[:2]for v in before]==[v[:2]for v in after],"Changed action timing")
    shifts=[(x[1],int(y[2])-int(x[2]))for x,y in zip(before,after) if x!=y]
    name,cells=("Water of Life",5)if key==0xc0 else wide.a.ROWS[key][2:4]
    wide.a.command(*(wide.a.art.picture(d/"command.png") for d in (old,new)),name,cells)
    return dict(slot=slot.upper(),scene="assisted",name=name,cast=True,shifts=shifts)


def _wide(root,key,scene,candidate=SHA):
    """Recheck the two Sycamore sides against both measured Hawthorn recordings."""
    sub=f"{scene}/{key:02x}"
    data=hw.compare(hw.PAIR,key,scene)
    for side,digest in (("control",sy.PUNCT),("trial",candidate)):
        old,new=hw.PAIR/side/sub,root/side/sub
        captured(new,digest)
        _match(old,new,[f.name for f in old.iterdir() if f.suffix in (".bin",".tsv") or f.name=="speech.png"])
    name,_,w,cost=wide.ROWS[key]
    old,new=root/"control"/sub,root/"trial"/sub
    margins=wide._picture(old,new,name,w,data["mp"][0]>=cost,data["speech"] is not None)
    check(margins==data["margins"],"Changed placement "+sub)
    return dict(data,cast=data["speech"] is not None)


def forest(root,*,candidate=SHA):
    from . import forest_outcome as fo
    frames=shots=0
    for i in range(8):
        before,after=[folder/"forest"/str(i) for folder in (PARENT,root)]
        x,y=fo.record(before,sy.PUNCT,i),fo.record(after,candidate,i)
        check(x==y,"Changed extended forest state")
        frames+=len(x)//fo.S
        pictures=[k+".png"for k in fo.forest.frames(i,True,None).values()]
        _match(before,after,pictures)
        shots+=len(pictures)
    return dict(frames=frames,shots=shots)


def palace(image,folder=PALACE):
    check(r.sha(image)==SHA and (folder/"test.sfc").read_bytes()==image,"Wrong story candidate")
    proof=sy.story(folder,image,candidate=SHA)
    _match(PARENT/"trial",folder/"trial",("field.tsv","battle.tsv","entry.bin","boss.tsv","boss.z","trace.tsv"))
    return proof


def spell_checks(root,base,image,*,candidate=SHA):
    check_trial(base,image,candidate)
    for side,rom in (("control",base),("trial",image)):
        check((root/side/"test.sfc").read_bytes()==rom,"Unexpected Thomas replay image")
    rows=[_action(root,k,candidate)for k in (0xbf,*wide.a.PINS)]
    for scene in wide.SCENES:
        rows.extend(_wide(root,key,scene,candidate)for key in wide.ROWS)
        rows.extend(_prior(root,key,scene,candidate)for key in SPELLS)
    import json
    from . import magnolia_guard as guard, catalpa
    # Only the initial C2:384F observation on Wind Dart and Air Slash
    # changes by two master clocks. Both return on the same scanline.
    expected=("76503f95d4cc2a36ea9cb0f705528ce80a47a22e1c6380972bc805f9c512af13" if candidate in (guard.FINAL,catalpa.SHA)
              else "f0bd6c11805418516e24ba0fa76d8ca6f5ef57299d3e902b1eb27fe0c3cbadf1")
    check(r.sha(json.dumps(rows,sort_keys=True).encode())==expected,
          "Unreviewed spell timing or state")
    names=SOURCE.names(SOURCE.CART.read_bytes())
    check({int(row["slot"],16):row["name"]for row in rows if row["cast"]}==
          {k:entry["name"]for k,entry in names.items()},"Missing or incorrect Steam spell")
    earlier=[row for row in rows if int(row["slot"],16)in SPELLS]
    wider=[row for row in rows if int(row["slot"],16)in wide.ROWS]
    return dict(count=len(names),pairs=len(rows),casts=sum(row["cast"]for row in rows),
                prior_frames=sum(row["frames"]for row in earlier),
                wide_frames=sum(row["frames"]for row in wider),cases=rows)


def verify(root,base,image,*,audience=PALACE):
    return dict(parent=sy.PUNCT,trial=SHA,spells=spell_checks(root,base,image),
                forest=forest(root),palace=palace(image,audience))


def gallery(root,base,image,*,candidate=SHA):
    """A self-contained comparison of every tested first-slot announcement."""
    from base64 import b64encode
    from html import escape
    report=spell_checks(root,base,image,candidate=candidate)
    names=SOURCE.names(SOURCE.CART.read_bytes())
    body=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thomas · 42 battle spells</title>
<style>
body{margin:0 auto;padding:24px;max-width:1120px;background:#141921;color:#e9eef1;font:16px/1.5 system-ui}
p{max-width:840px}article{padding:14px;background:#1d2836;border-radius:8px;margin:12px 0}
h1,h2,h3{color:#ffe1a0;margin:.45em 0}h4{margin:3px 0}a,small,summary{color:#bddef3}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:start}
svg,img{width:100%;display:block;image-rendering:pixelated;margin:7px auto 16px}
summary{cursor:pointer;margin:.75em 0}.book{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:12px}
@media(max-width:660px){body{padding:8px}.pair{gap:6px}article{padding:7px}.book{grid-template-columns:1fr}}
</style><h1>Thomas · All 42 battle spells</h1>
<p>This review covers the first spell slot in Thomas’s opening battle. Squall occurs naturally.
The other spells use a temporary list substitution. The six wider examples and most earlier
ones have 99 battle MP and two enemies with 999 HP so Thomas can act.</p>
<p><a href="#new">Six wider spells</a> &nbsp;·&nbsp; <a href="#old">36 previously translated spells</a></p>
<h2 id="new">Six wider commands</h2>
<p>Each announcement leaves three pixels before the exclamation mark.
The margin counts exclude the two curved pixels at each end of the paper.</p>''']
    def shot(path,area):
        src="data:image/png;base64,"+b64encode(path.read_bytes()).decode()
        body.append(f'<svg viewBox="{area}" role="img" aria-label="{path.stem}">'
                    f'<image href="{src}" width="256" height="224"/></svg>')
    def caption(k):
        item=names[k]
        body.append(f'<h3>{escape(item["name"])}</h3><small>{k:02X} · Steam {k+1} · {escape(item["ja"])}</small>')
    for key in (0xbe,0xb0,0xcb,0xcc,0xd1,0xd2):
        records={entry["scene"]:entry for entry in report["cases"] if entry["slot"]==f"{key:02X}"}
        slot=f"{key:02x}"
        row=records["assisted"]
        ml,mr=row["margins"]
        body.append('<article>')
        caption(key)
        body.append(f'<p>{wide.ROWS[key][3]} MP · {ml} px left and {mr} px right · '
                    f'announcement at frame {row["speech"]}</p><div class="pair">')
        for side,label in (("control","Guarded Sycamore"),("trial","Wider spells")):
            d=root/side/"assisted"/slot
            body.append(f'<div><h4>{label}</h4>')
            shot(d/"command.png","0 0 256 56")
            shot(d/"speech.png","96 136 160 48")
            body.append('</div>')
        body.append('</div><details><summary>Opening stats and disabled commands</summary>')
        for scene in ("list","dim"):
            rec=records[scene]
            start,end=rec["mp"]
            status="Cast" if rec["cast"] else "Disabled" if start<wide.ROWS[key][3] else "Battle ended first"
            body.append(f'<p>{status} · {start} → {end} MP</p><div class="pair">')
            for side in ("control","trial"):
                d=root/side/scene/slot
                body.append('<div>')
                shot(d/"command.png","0 0 256 56")
                if rec["cast"]:
                    shot(d/"speech.png","96 136 160 48")
                body.append('</div>')
            body.append('</div>')
        body.append('</details></article>')
    body.append('<h2 id="old">Previously translated commands</h2><div class="book">')
    for key in sorted(set(names)-set(wide.ROWS)):
        d=root/"trial"
        if key in SPELLS:
            d=d/"assisted"/f"{key:02x}"
        elif key!=0xbf:
            d=d/f"{key:02x}"
        body.append('<article>')
        caption(key)
        shot(d/"command.png","0 0 256 56")
        shot(d/("11199-label.png" if key==0xbf else "speech.png"),"72 136 184 48")
        body.append('</article>')
    body.append(f'</div><p>{report["pairs"]} matched cases · {report["casts"]} casts</p>'
                f'<small>{candidate}</small></html>')
    (root/"index.html").write_text("\n".join(body))
    return report
