"""Check the six remaining battle spells against the actor-guarded Hawthorn."""
from . import hawthorn as h, laurel_wide as wide, yew
from .remaster import check

r=h.r
ROOT=r.WORK/"hawthorn-wide"
PAIR=ROOT/"pair"
PARENT=h.ROOT/"actor"
CART=PARENT/"test.sfc"
throne=h.throne


def apply(image):
    check(r.sha(image)==h.SHA,"Expected actor-guarded Hawthorn")
    source=wide.CART.read_bytes()
    changes=wide.edits(source)
    trial=yew.join(image,source,changes)
    check(image[0x2a0f69:0x2a0f6c]==trial[0x2a0f69:0x2a0f6c]==bytes.fromhex("e8a35b")
          and image[0x5ba3d6:0x5ba400]==trial[0x5ba3d6:0x5ba400]
          and trial[0x5ba3e8:0x5ba3ff]==bytes.fromhex("a59e c97915 f006 eaea 5c44e1ff a580 8000 c90800 4c80a3"),
          "Lost Hawthorn actor guard")
    return yew.join(trial,trial,selector(trial))


def selector(trial):
    """Rebalance EA:0FD0 for Hawthorn's cold Khalid route."""
    check(r.sha(trial)=="1681f44cff32ad025e9210f323364325295fbae3457ff260c93cdd837530f81e",
          "Expected unbalanced Hawthorn spell overlay")
    check(trial[0x2cbfc:0x2cc03]==bytes.fromhex("20 0706 22 d00fea") and
          trial[0x20690:0x20695]==bytes.fromhex("a9fd 85ac 60") and
          trial[0x3eb585:0x3eb587]==bytes.fromhex("a51e"),"Changed source or stock measurement ABI")
    check(trial[0x2a0fc9:0x2a0fd0]==bytes.fromhex("5ca0da5b 000000") and
          trial[0x2a0fd0:0x2a0fe4]==bytes.fromhex("48a5acc9fdd022c220a5aa8931d0d0e95c48535b") and
          trial[0x2a0ff9:0x2a1000]==bytes.fromhex("e220685c85b5fe"),"Unexpected gate")
    doppel=trial[0x2a0fe5:0x2a0ff9]
    check(doppel==bytes.fromhex("d012ad4e16c90f18e220d00868a9038564a9046b")
          and trial[0x5b5352:0x5b5356]==bytes.fromhex("5ce50fea")
          and trial[0x5bdf80:0x5bdf98]==bytes(24),"Changed Doppelslasher exit")
    # C2:0607 returns FD in A for table spell names. Discriminate the
    # original exceptions first. Lower ordinary records avoid a bank switch.
    # Each matching JML needs a one-byte stack slot. PHB pushes exactly
    # one byte in 16-bit mode. The stock PLA discards it before reloading A.
    gate=bytes.fromhex("c9fd d0f5 c220 a5aa 8931d0 f00f c9a02e b00f "
                       "e220 38c200ea 5c85b5fe 8b5c48535b 8b5ca0da5b")
    return [(0x2a0fc9,bytes.fromhex("48a5ac802d")),(0x2a0fd0,gate),
            (0x5b5353,bytes.fromhex("80df5b")),(0x5bdf80,doppel+bytes.fromhex("5cf90fea"))]


SHA="4378578c61a385b25eb64fedef08d93d93952bf11376aa7fa94e9938167a74f4"


def capture(root,base,image):
    import shutil
    check(image==apply(base) and r.sha(image)==SHA,"Unexpected Hawthorn spell trial")
    shutil.copytree(throne.ROOT/"evidence/control",root/"throne/control")
    throne.capture(root/"throne/trial",image,candidate=SHA)
    for side,rom in (("control",base),("trial",image)):
        d=root/side
        if side=="control":
            d.mkdir()
            shutil.copyfile(PARENT/"magic/start.mss",d/"start.mss")
            (d/"sha256.txt").write_text(h.SHA+"\n")
        else:
            wide.a.art.capture(d,rom)
        (d/"test.sfc").write_bytes(rom)
        for key in wide.ROWS:
            for scene in wide.SCENES:
                wide.parent.short.yew.inventory.spell_menu.capture(
                    d/scene/f"{key:02x}",rom,script="laurel_wide.lua")
    wide.parent.short.yew.inventory.spell_menu.capture(root/"trial/c0",image,script="ash_actions.lua")


def verify_throne(root):
    """Independent cold route plus exact agreement with the actor-guarded replay."""
    d=root/"throne"
    result=throne.verify_pair(d,candidate=SHA)
    check((d/"control/sha256.txt").read_text().strip()==throne.PARENT,"Wrong throne control")
    original=PARENT/"throne/trial"
    check((original/"sha256.txt").read_text().strip()==h.SHA,"Wrong actor reference")
    for file in ("trace.tsv","battle.tsv","field.tsv","entry.bin","boss.tsv","boss.z"):
        check((original/file).read_bytes()==(d/"trial"/file).read_bytes(),
              "Changed Khalid throne evidence "+file)
    return {k:result[k]for k in ("field","boss","summary")}


def _gate(old,folder,key,cast):
    rows=[row.split()for row in (old/"gate.tsv").read_text().splitlines()]
    if cast:
        mark=next(i for i,row in enumerate(rows)if row[0]=="EA0FD0")
        # PHB supplies a disposable byte. FE:B585 reloads A from $1E in
        # its first instruction. All other inputs must match exactly.
        measure=rows[mark+1]
        check(measure[0]=="FEB585" and measure[5]=="01FD","Wrong speech measurement")
        measure[5]="017E"
        measure[-1]=str(int(measure[-1])+10)
        clocks={0xb0:16,0xbe:16,0xcb:-8,0xcc:4,0xd1:4,0xd2:28}[key]
        for row in rows[mark+2:]:
            row[-1]=str(int(row[-1])+clocks)
    actual=[row.split()for row in (folder/"gate.tsv").read_text().splitlines()]
    check(actual==rows,"Changed speech timing or registers")


def compare(root,key,scene):
    slot=f"{key:02x}"
    name,width,w,cost=wide.ROWS[key]
    # Keep the original six-spell guard on its immutable inputs. Require
    # direct equivalence of that evidence and the independent Hawthorn run.
    reference=wide.compare(wide.PAIR,key,scene)
    start=wide.parent.short.yew.MP[scene]
    cast=reference["speech"] is not None
    for side,digest in (("control",h.SHA),("trial",SHA)):
        folder=root/side/scene/slot
        old=wide.PAIR/side/scene/slot
        check((folder/"sha256.txt").read_text().strip()==digest,"Wrong Hawthorn spell image")
        _gate(old,folder,key,cast and side=="trial")
        for name0 in ("frames.bin","layer.tsv","layer.bin","spell.tsv","slots.tsv",
                      "C2380F.bin","C23817.bin")+(("C2CC1A.bin","C2CC37.bin") if cast else ()):
            check((old/name0).read_bytes()==(folder/name0).read_bytes(),
                  f"Changed {slot} {scene} {side} {name0}")
    left,right=[root/sub/scene/slot for sub in ("control","trial")]
    check(wide._registers(left,right,w)==reference["registers"],"Changed register timing")
    check(wide._picture(left,right,name,w,start>=cost,cast)==reference["margins"],"Changed spacing")
    check(wide._layers(left,right,reference["command_upload"],reference["speech"],key,start>=cost)
          ==reference["layers"],"Changed PPU evidence")
    blank=wide.parent.parent.brightness(left,right)
    check(blank["writes"]==reference["blank"]["writes"] and blank["max_clocks"]<=40,
          "Changed display timing")
    return dict(reference,blank=blank)


def verify(root,base,image):
    check(image==apply(base) and r.sha(image)==SHA,"Wrong combined trial")
    for side,rom in (("control",base),("trial",image)):
        d=root/side
        check((d/"test.sfc").read_bytes()==rom and
              (d/"sha256.txt").read_text().strip()==r.sha(rom),"Wrong capture input")
    check((root/"control/start.mss").read_bytes()==(PARENT/"magic/start.mss").read_bytes(),
          "Wrong Thomas control")
    old,new=PARENT/"magic",root/"trial"
    wide.a.prior(old,new,"Squall",yew=True)
    for file in ("trace.tsv","labels.tsv","use.tsv","combat.bin","state.bin","11199-label.png"):
        check((old/file).read_bytes()==(new/file).read_bytes(),"Changed Squall "+file)
    before,after=old/"c0",new/"c0"
    check((after/"sha256.txt").read_text().strip()==SHA,"Wrong Water of Life capture")
    shots=[wide.a.art.picture(d/"command.png")for d in (before,after)]
    check([r.sha(pic.tobytes()) for pic in shots]==[
        "22b2ca8ca0cfbea3f3a1fcc806e064890a9cfaa24ba02bca051475f04928d4b3",
        wide.a.PRIOR["Water of Life"][4][0]],"Changed Water of Life animation phase")
    wide.a.command(*shots,"Water of Life",5)
    for file in ("actions.tsv","speech.png",*[f.name for f in before.glob("*.bin")]):
        check((before/file).read_bytes()==(after/file).read_bytes(),"Changed Water of Life "+file)
    clocks=(before/"clocks.tsv").read_text()
    for u,v in (("4129253022 180","4129253008 180"),("4131019602 165","4131019582 165"),
                ("4131097694 222","4131097974 223"),("4131172516 15","4131172802 16")):
        check(clocks.count(u)==1,"Unknown Water of Life source timing")
        clocks=clocks.replace(u,v)
    check(clocks==(after/"clocks.tsv").read_text(),"Changed Water of Life timing")
    cases=[compare(root,k,scene) for k in wide.ROWS for scene in wide.SCENES]
    return dict(parent=h.SHA,trial=SHA,cases=cases,throne=verify_throne(root),
                frames=sum(c["frames"]for c in cases),layers=sum(c["layers"]for c in cases),
                brightness=sum(c["blank"]["writes"]for c in cases),
                max_clocks=max(c["blank"]["max_clocks"]for c in cases))


def gallery(root,base,image):
    import base64
    import json
    result=verify(root,base,image)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hawthorn · Six remaining spells</title>
<style>
body{max-width:1100px;margin:auto;padding:24px;background:#131920;color:#e7ebef;font:16px/1.45 system-ui}
h1,h2{color:#ffdf98}h3,p{margin:.45em 0}section{border-top:1px solid #607385;margin-top:32px}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
svg,img{display:block;width:100%;image-rendering:pixelated;margin:8px auto}
small,summary{color:#b1cedd}summary{cursor:pointer;margin:1em 0}
@media(max-width:640px){body{padding:10px}.pair{gap:5px}h3{font-size:15px}}
</style><h1>Hawthorn · Six remaining spells</h1>
<p>Left shows Hawthorn. Right shows the additional English spells. The three empty
pixels before the exclamation mark appear in every English announcement.</p>
<p>These are assisted Mesen replays of Thomas’s first spell slot. The main shots
use 99 MP and 999 enemy HP. Expand each section for the original six MP and
the disabled commands.</p>''']
    def shot(path,crop=None):
        data="data:image/png;base64,"+base64.b64encode(path.read_bytes()).decode()
        if crop:
            page.append(f'<svg role="img" aria-label="{path.stem}" viewBox="{crop}">'
                        f'<image href="{data}" width="256" height="224"/></svg>')
        else:
            page.append(f'<img src="{data}" alt="{path.stem}">')
    for k in (0xbe,0xb0,0xcc,0xcb,0xd1,0xd2):
        name,short,width,cost=wide.ROWS[k]
        slot=f"{k:02x}"
        rows={c["scene"]:c for c in result["cases"] if c["slot"]==slot.upper()}
        info=rows["assisted"]
        ml,mr=info["margins"]
        page.append(f'<section><h2>{name} · {cost} MP</h2><p>{slot.upper()} · Steam {k+1}'
                    f' · {short} → {width} cells · {ml} px left and {mr} px right</p><div class="pair">')
        for side,label in (("control","Hawthorn"),("trial","Wider spells")):
            d=root/side/"assisted"/slot
            page.append(f'<div><h3>{label}</h3><small>Command at 10597</small>')
            shot(d/"command.png","0 0 256 56")
            page.append(f'<small>Announcement at {info["speech"]}</small>')
            shot(d/"speech.png","96 136 160 48")
            shot(d/"speech.png")
            page.append("</div>")
        page.append("</div><details><summary>Opening stats and disabled commands</summary>")
        for scene in ("list","dim"):
            row=rows[scene]
            start,end=row["mp"]
            outcome="Cast" if row["speech"] else "Disabled" if start<cost else "Battle ended first"
            page.append(f'<p>{outcome} · {start} → {end} MP</p><div class="pair">')
            for side in ("control","trial"):
                d=root/side/scene/slot
                page.append("<div>")
                shot(d/"command.png","0 0 256 56")
                if row["speech"]:
                    shot(d/"speech.png","96 136 160 48")
                page.append("</div>")
            page.append("</div>")
        page.append("</details></section>")
    page.append(f'<h2>Throne battle</h2><p>The full Khalid route still returns to victory on '
                f'frame {throne.RESULT:,}. All {result["throne"]["boss"]:,} battle frames matched '
                'Hawthorn. The two panels below show the same moment.</p><div class="pair">')
    for path in (PARENT,root):
        shot(path/"throne/trial/strike.png")
    page.append('</div></html>')
    (root/"index.html").write_text("\n".join(page))
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
