"""Katarina's WP and MP crowns. Keep assisted layout previews out of the cartridge."""
import os
from pathlib import Path
import subprocess
import tempfile
from . import digits_rowan as tech, regression as r, status_panel as panel
from .remaster import check

PREVIEWS={"moved":("Tech","Spell"),"short":("WP","MP")}
KEYS=("panel","again")
VALUES=((99,255),(255,255))


def capture(folder,image,points=99,maximum=255,*,room=None,preview=None):
    check(0<=points<=maximum<=255,"Unexpected crown points")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"crowns.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        script=r.TEST/"digits_rowan_crowns.lua"
        env.update(HOME=tmp,RS_OUT=str(folder),RS_DIRECT=str(r.TEST/"status_panel.lua"),
                   RS_CURRENT=str(points),RS_MAXIMUM=str(maximum))
        if room:
            check((room.parent/"image.sha256").read_text().strip()==r.sha(image),"Wrong crown checkpoint")
            env["RS_ROOM"]=str(room.resolve())
        else:
            check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed startup fixture")
            (folder/"initial.srm").write_bytes(r.fills()["FF"])
            env.update(RS_POWER=str(r.POWER),RS_BUSINESS=str(script))
            script=r.TEST/"opening.lua"
        if preview:
            check(preview in PREVIEWS and room is not None,"Invalid crown preview")
            env["RS_PREVIEW_LABELS"]="1"
            (folder/"labels.bin").write_bytes(b"".join(panel.tiles(t,2) for t in PREVIEWS[preview]))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=210",target,script],cwd=tmp,env=env,
                           stdout=log,stderr=subprocess.STDOUT,timeout=225,check=True)
        check(target.read_bytes()==image,"Crown cartridge changed")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def gallery(root,target):
    """Embed the full Mesen captures, with an enlarged view of both rows."""
    import base64
    rows=[]
    for points,maximum in reversed(VALUES):
        for key,word in zip(KEYS,PREVIEWS["moved"]):
            title=f"{word} crown · {points}/{maximum}"
            rows.append(f'<h2>{title}</h2><div class="grid">')
            for variant,caption in (("jp","Japanese · original"),("current","English · overlap"),
                                    ("moved","A · Tech and Spell"),("short","B · WP and MP")):
                data=(root/str(points)/variant/(key+".png")).read_bytes()
                src=base64.b64encode(data).decode()
                img=f'<img src="data:image/png;base64,{src}" alt="{title}, {caption}">'
                rows.append(f'<figure><figcaption>{caption}</figcaption><div class="crop">{img}</div>'
                            f'<details><summary>Full screen</summary>{img}</details></figure>')
            rows.append('</div>')
    target.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Equipment crowns · three digits</title>
<style>body{max-width:1180px;margin:auto;padding:16px;background:#f5f4ed;color:#16313b;font:16px/1.5 system-ui}
header{padding:20px;background:#183c42;color:#fff9f0;border-radius:12px}
h1,h2{font:34px/1.2 Georgia,serif;margin:6px 0}h2{font-size:26px;margin-top:24px}p{max-width:84ch}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px 16px}figure{margin:0}figcaption{font-weight:650}
summary{cursor:pointer;color:#00655c;margin:5px 0}img{width:100%;height:auto;image-rendering:pixelated;display:block}
.crop{position:relative;aspect-ratio:192/68;overflow:hidden}
.crop img{position:absolute;width:266.666667%;left:-137.5%;top:-182.352941%}
footer{margin-top:25px;border-top:1px solid #b7c7bc}@media(max-width:680px){.grid{grid-template-columns:1fr}}</style>
<header><h1>Equipment crowns with three digits</h1>
<p>The crown covers the beginning of each English label. Both previews move the labels one tile right,
leaving four empty pixels after the crown. With all three digits visible, option A leaves 23 pixels
between Tech and the number and 11 pixels after Spell. Option B uses the battle abbreviations.</p></header>
<main>"""+"".join(rows)+"""</main><footer><p>Assisted Mesen captures at frames 8050 and 8230. Temporary
point totals give Katarina each crown in turn. The test uses 255 to check the display limit.
The previews change video memory only. Open a full screen to see the surrounding panel.</p></footer></html>""")


def replay(root,image):
    """Start each cartridge from power once, then reuse its own room snapshot."""
    rooms={}
    for points,maximum in reversed(VALUES):
        for variant in ("jp","current",*PREVIEWS):
            key="jp" if variant=="jp" else "current"
            folder=root/str(points)/variant
            capture(folder,r.rom_bytes() if key=="jp" else image,points,maximum,
                    room=rooms.get(key),preview=variant if variant in PREVIEWS else None)
            rooms.setdefault(key,folder/"room.mss")


# The overlapped English label is a known defect. Keep an exact record of
# the affected rows alongside the Japanese control and proposed placements.
ROWS={
    "jp":("d83d411ebf79aa4d5de8e7f21c5ea9cf76e45cab711c98f07c7f411b18f768cf",
          "67dd8bc73d48ee645786cae78f84da65a976fdded82df4cf6e4d6875bdbda565"),
    "current":("61370493ec06238cedcb8d3f5f6802fec797b26ffbe77c1d4a891f2751296c04",
               "4763870ced01e960f9f77f102c733e34f53b14db5c41bd420ad0f18a05a6cac3"),
    "moved":("2c70cacbf55398542dcd7dbe0c30a48be010373f14c3fa021c5935a1f0763d06",
             "bb811046500aaa43ae42ed0e1b9747b6f875ab2e7ba7f2653cc3d6a83ec8b1af"),
    "short":("7950c6c5345cedcca719410a8565cce866a2ffc103017458b060c5f1fcc04fe3",
             "a0012c4946c409bab7a0cbee3b3aa129226206d7c5b9650f229b9ed1b26061a8"),
}


def _numbers(screen,image,variant,pairs):
    for row,pair in enumerate(pairs):
        for j,(n,box) in enumerate(zip(pair,tech.BOXES)):
            crop=screen.crop((box[0],box[1]+32*row,box[2],box[3]+32*row))
            compact=variant!="jp" and row==0
            expected={(x,2*y+dy) for x,y in tech.layout(image,n,bool(j),compact=compact) for dy in (0,1)}
            color=tech.lp.COLORS[0 if j else tech._palette(pair)]
            actual={(x,y)for x in range(48)for y in range(32) if crop.getpixel((x,y)) in tech.lp.COLORS}
            check(actual==expected and all(crop.getpixel(p)==color for p in actual),
                  f"Changed crown digits {variant}, row {row}, value {n}")


def _labels(screen,japanese,current,variant):
    from PIL import ImageChops
    from . import batch, latin
    diff=ImageChops.difference(screen,current)
    diff.paste(0,(288,126,336,190))
    diff.paste(0,(32,30,112,98))  # animated walking pose
    check(diff.getbbox() is None,"Crown preview affected another field")
    bounds=(264,126,304,190)
    check(screen.crop(bounds).tobytes()==japanese.crop(bounds).tobytes(),"Crown covered by letters")
    for row,text in enumerate(PREVIEWS[variant]):
        expected={(x-1,2*y+dy)for x,y in latin.compose(text,batch.FONT)[0] for dy in (0,1)}
        actual={(x,y)for x in range(32)for y in range(32)
                if screen.getpixel((304+x,126+32*row+y))==tech.lp.COLORS[0]}
        check(actual==expected,"Incomplete crown label "+text)


def _trace(folder,variant,amount):
    trace=[t for t in r.read_trace(folder) if t[0]>=7960]
    expected=[(7960,"screen","menu")]
    for i,key in enumerate(KEYS):
        tick=7970+i*180
        values="0/0 "+amount if i else amount+" 0/0"
        expected.extend(((tick,"stats",values),(tick+13,"title","1CA8"),(tick+13,"sex","FA0C"),
                         (tick+15,"buffer","1140 0200 0026"),(tick+15,"complete",str(i+1))))
        if variant!="jp":
            expected.append((tick+17,"overlay",f"{i+1} 1000 0C00 0119"))
        if variant in PREVIEWS:
            expected.extend((tick+50,"preview",tile) for tile in ("270","278"))
        expected.append((tick+80,"screen",key))
        if i==0:
            expected.append((8140,"screen","back"))
    expected.extend(((8340,"screen","equipment"),(8350,"done","8350")))
    check(trace==expected,"Changed crown menu timing")


def verify(root,image):
    jp=r.rom_bytes()
    for points,maximum in VALUES:
        path=root/str(points)
        for variant in ROWS:
            folder=path/variant
            cart=jp if variant=="jp" else image
            check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Wrong crown cartridge")
            _trace(folder,variant,f"{points}/{maximum}")
            if variant in PREVIEWS:
                check((folder/"labels.bin").read_bytes()==b"".join(panel.tiles(t,2) for t in PREVIEWS[variant]),
                      "Changed crown preview source")
                for key in ("menu","panel","back","again","equipment"):
                    name=key+".bin"
                    check((folder/name).read_bytes()==(path/"current"/name).read_bytes(),"Changed preview party")
            for i,key in enumerate(KEYS):
                pairs=[(0,0),(0,0)]
                pairs[i]=(points,maximum)
                party=(folder/(key+".bin")).read_bytes()
                check(len(party)==256 and party[0]==7 and party[2]==4 and
                      party[26:30]==bytes(pairs[0]+pairs[1]),"Wrong crown points or character")
                screen=panel.screenshot(folder,key)
                check(r.sha(screen.crop((264,126,336,190)).tobytes())==ROWS[variant][i],
                      "Changed crown or label in "+variant)
                _numbers(screen,cart,variant,pairs)
                if variant in PREVIEWS:
                    _labels(screen,panel.screenshot(path/"jp",key),panel.screenshot(path/"current",key),variant)
    return dict(screens=16,crowns=["Tech","Spell"],values=list(VALUES),x=304,clearance=4,
                current_overlap=True,preview_only=True)
