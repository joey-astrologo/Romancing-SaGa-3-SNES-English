"""Pilot comparisons on the combined Myules and two-name battle trial."""
import json
import os
import shutil
import subprocess
import sys

from . import dogwood_sylvan as s, yew
from .remaster import check

f,r=s.f,s.r
ROOT=r.WORK/"hemlock/balanced/actions"
SHA="cd009fe88f64276d37d97d235f51a859445b334560d8ee9756d6b065c29e6b45"


def controls(image):
    """Compute the two matched controls without any modifications to town."""
    check(r.sha(image)==SHA,"Wrong Hemlock action cartridge")
    original=(r.WORK/"dogwood/gate/test.sfc").read_bytes()
    faye=f.apply(original)
    both=s.balanced(faye)
    def undo(edits,source):
        return yew.join(image,both,[(p,source[p:p+len(data)])for p,data in edits])
    actors=undo(f.edits(original),original)
    dart=undo(s.edits(faye,early=True),faye)
    check(yew.join(actors,original,f.edits(original))==image==yew.join(dart,faye,s.edits(faye,early=True)),
          "Conflicting scene or reader")
    return actors,dart


def _take(path,image,actors):
    path.mkdir(parents=True)
    (path/"test.sfc").write_bytes(image)
    shutil.copy(s.b.shortcuts.center.CONTROL/"start.mss",path/"start.mss")
    for label in (("actor",)if actors else ("defend","actor")):
        folder=path/"defend"if label=="defend"else path/"actor/defend"
        if label=="actor":
            folder.parent.mkdir()
            shutil.copy(path/"start.mss",folder.parent/"start.mss")
        script="dogwood_faye.lua"if label=="actor"else "dogwood_sylvan.lua"
        s.b.shortcuts.spell_menu.capture(folder,image,script=script,last=13300,tavern_hold=5850)
    for k in ((5,0,6)if actors else (5,0,6,2,1,3,4,7)):
        d=path/s._key(k)
        d.mkdir(parents=True)
        (d/"test.sfc").write_bytes(image)
        with (d/"run.log").open("w")as log:
            subprocess.run([sys.executable,"-B","-m","tools.dogwood_sylvan",str(k)],
                env=dict(os.environ,HOME=str(d),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),
                         RS3_CORES=str(r.CORES)),cwd=d,stdout=log,stderr=subprocess.STDOUT,
                timeout=220,check=True)
        print(path.name,k,flush=True)
    if not actors:
        s.camp_original.trial(path/"camp",image,"monika",s.camp_original.WIDE,candidate=r.sha(image))


def capture(root,image):
    base,_=controls(image)
    _take(root.resolve()/"trial",image,False)
    _take(root.resolve()/"original",base,True)


def verify(root,image):
    """Check the upper command against Faye, then the lower name with the same town code."""
    original,dart=controls(image)
    check(r.sha(original)=="5df6a0d836832ab6d6487b94d39d09f05cf4a94533db4155f4f4040141cd49fd"
          and r.sha(dart)=="63d23b08c720b204a2185d208130b828417d4b1ebc35ddd80c46a69a7bc4b127",
          "Changed actor or command overlay")
    pair=root/"original",root/"trial"
    for path,cart in zip(pair,(original,image)):
        check((path/"test.sfc").read_bytes()==cart,"Wrong joined actor image")
    actor_cases=[]
    for k,name,first,shot in f.SETS:
        extra={t:key for _,_,t,key in s.CASES[k]if t!=shot}
        actor_cases.append(f._item(pair,(original,image),k,name,first,shot,extra=extra))
    # The optional end-of-test image can catch different phases of the
    # moving forest. Both full images already occur in the earlier Dogwood
    # gate control and the stand-alone Faye control. Pin them exactly.
    end_pair=("9162a67b80923213a16d9d6ecb950de455e59ac148394fb12e5dfe45cce2da7f",
              "b45624858bc95585a166c38c644e21d9b6182626cf03f9789180161db04941c2")
    actor=f._mesen([p/"actor"for p in pair],(original,image),end_pair=end_pair)

    matched=s.ROOT/"control",root/"trial"
    base=(matched[0]/"test.sfc").read_bytes()
    check(r.sha(base)==s.BASE,"Wrong original Faye control")
    images=base,image
    changes=[]
    rows=[s._item([p/s._key(k)for p in matched],k,images,True,changes)for k in range(8)]
    check(len(changes)==666 and r.sha(repr(changes).encode())==s.PROBES[True],
          "Changed interval or temporary Sylvan Dart state")
    timing=s._timing(matched,images,True)
    monika=s._monika(matched,images)
    margins={tuple(v["margins"])for row in rows for v in row["scenes"]}
    check(margins=={(14,15)}and all(a["margins"]==[17,17]for a in actor_cases),"Unexpected margins")
    return dict(candidate=SHA,faye=dict(frames=sum(a["frames"]for a in actor_cases),
                cases=len(actor_cases),snapshots=15,margins=[17,17],mesen=actor),
                sylvan=dict(frames=sum(q["frames"]for q in rows),actions=sum(len(q["scenes"])for q in rows),
                snapshots=sum(q["snapshots"]for q in rows),margins=[14,15],mesen=timing),monika=monika)


def gallery(root,image):
    from base64 import b64encode
    summary=verify(root,image)
    parts=['''<!doctype html><meta charset="utf-8"><title>Hemlock · Faye and Sylvan Dart</title>
<style>body{margin:2em auto;max-width:1080px;background:#142133;color:#f8f4ec;font:17px/1.55 system-ui}
h1,h2{margin-bottom:.35em}p{max-width:78ch}a,small,figcaption{color:#bfdef8}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em;margin:1em 0 2em}
figure{margin:0}img{width:100%;image-rendering:pixelated}details{border-top:1px solid #59768a;padding:1em 0}
summary{cursor:pointer}</style><h1>Faye and Sylvan Dart</h1>
<p>The first three comparisons change only the attacker’s name. The remaining pairs isolate the command at the top. These are Snes9x recordings. Each battle starts with assisted equipment and uses the same controller input. The game chooses the attacks.</p>
<p>The actor and command checks share three item recordings. Across all eight setups, 54,517 state samples and 40 full work RAM snapshots match. The separate actor comparison also checks 15 full snapshots.</p>
<h2>Faye · 17 pixels on each side</h2><p>Both sides use the same Myules and attack changes. The control restores the original name for the third enemy.</p>''']
    def scene(first,second,caption):
        parts.append(f"<small>{caption}</small><section>")
        for path,word in ((first,"Before"),(second,"Hemlock")):
            encoded=b64encode(path.read_bytes()).decode("ascii")
            parts.append(f'<figure><figcaption>{word}</figcaption><img loading="lazy" src="data:image/png;base64,{encoded}" alt="{word} · {caption}"></figure>')
        parts.append("</section>")
    for k,name,_,shot in f.SETS:
        scene(root/"original"/name/"wind.png",root/"trial"/name/"wind.png",
              f"{s.ITEMS[k]} · Third enemy · Frame {shot}")
    parts.append('''<h2>Sylvan Dart · 14 left and 15 right</h2><p>These comparisons use the earlier Faye name trial as the control. The Myules scenes are outside these recordings. Every changed pixel is inside the action panel.</p>''')
    for k in range(8):
        parts.append(f'<details{" open"if k==0 else ""}><summary>{s.ITEMS[k]} · {len(s.CASES[k])} uses</summary>')
        for _,actor,shot,label in s.CASES[k]:
            path=s._key(k)+"/"+label+".png"
            who="Second"if actor=="15a6"else "Third"
            scene(s.ROOT/"control"/path,root/"trial"/path,f"{who} enemy · Frame {shot}")
        parts.append("</details>")
    (root/"index.html").write_text("\n".join(parts))
    (root/"results.json").write_text(json.dumps(summary,indent=2)+"\n")
    return summary
