"""Measure branching and live names in a joined trial without selecting a menu label."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil

from . import inventory_heading, regression as r, tavern_84c as arrival
from .remaster import check

PROTOTYPE="Inventory"
DIGEST=inventory_heading.JOINED[PROTOTYPE]
ROOT=arrival.ROOT/DIGEST[:8]
CONTROL=arrival.ROOT/arrival.PAGER_TRIAL[:8]/"arrival"/"control"
ADDITIONAL=("thomas","sarah","ellen","khalid")
REFERENCE=("julian","monika")
# Frames saved from the pager control at idle B49, ordered by arrival.TEXTS.
ADVANCE={"julian":(210,210,180,180,180),"thomas":(240,210,180,180,150),
         "khalid":(210,180,210,210,180),"sarah":(210,240,240,210,210),
         "ellen":(210,210,210,240,240),"monika":(202,202,232,232,202)}


def images():
    base=(r.WORK/"elm-tests/trial.sfc").read_bytes()
    trial=(inventory_heading.ROOT/"join"/PROTOTYPE/"test.sfc").read_bytes()
    guard(base,trial)
    return base,trial


def guard(base,trial):
    check(r.sha(base)==arrival.PAGER and r.sha(trial)==DIGEST,"Wrong pager or joined prototype")
    check(trial==inventory_heading.combine(base,PROTOTYPE),"Unexpected joined build")


def capture(root,base,trial,*,controls=CONTROL):
    """Repeat all six protagonists. Reuse only matching unchanged pager controls."""
    guard(base,trial)
    jobs=[]
    for hero,text in arrival.cases(ADDITIONAL+REFERENCE):
        key=Path(text or "default")/hero
        folder=root/"control"/key
        if controls and hero in REFERENCE:
            arrival.read(controls/key,base,hero,text)
            shutil.copytree(controls/key,folder)
        else:
            jobs.append((folder,base,hero,text))
        jobs.append((root/key,trial,hero,text))
    def run(job):
        folder,image,hero,text=job
        end=(15500 if hero=="monika" else 11000)+(1400 if text else 0)
        arrival.record(folder,image,hero,dict(end=end,name=text,creation_delete=True))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,jobs))


def capture_reference(root,base,*,existing=CONTROL.parent):
    """Recheck the pre-heading 84C candidate on the identical keyboard schedules."""
    image=arrival.build_pager(base)
    jobs=[]
    for hero,text in arrival.cases(ADDITIONAL+REFERENCE):
        key=Path(text or "default")/hero
        folder=root/"arrival-only"/key
        if existing and hero in REFERENCE:
            arrival.read(existing/key,image,hero,text)
            shutil.copytree(existing/key,folder)
        else:
            jobs.append((folder,hero,text))
    def run(job):
        folder,hero,text=job
        arrival.record(folder,image,hero,dict(end=(15500 if hero=="monika" else 11000)+(1400 if text else 0),
                                               name=text,creation_delete=True))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,jobs))


# Each tuple identifies the condition in the pager control, its new address
# and the tested actor. The last two conditions select the forest speaker.
GATES={
    60379:(0x4265f7,0x530ccf,3),60548:(0x4267fa,0x53112b,0),
    60562:(0x42681f,0x53115f,1),60585:(0x42684a,0x531200,3),
    60703:(0x42695a,0x531581,6),60682:(0x42695f,0x531586,4),
}


def branch_samples(rows,image,hero,translated):
    """Check both outcomes of 33 xx CC, including the first skipped target."""
    actor=arrival.tavern.ROUTES[hero][1]
    addresses=[int(row[5],16) for row in rows]
    stamps={}
    for line,(before,after,slot) in GATES.items():
        pc=after if translated else before
        check(image[pc:pc+3]==bytes((0x33,0x30+slot,0xcc)),"Changed actor condition")
        if line==60682 and actor==6:
            check(pc not in addresses,"Monika reached the other forest branch")
            continue
        check(addresses.count(pc)==1,f"Expected one actor choice at {pc:06X}")
        i=addresses.index(pc)
        check(i+1<len(rows),f"Missing actor alternative at {pc:06X}")
        match=slot==actor
        target=pc+(3 if match else 5)
        if line==60703 and match:
            target=0x53161f if translated else 0xfc23e7
            check(rows[i+1][1]=="84D","Missing Monika forest script")
        check(addresses[i+1]==target,f"Wrong actor alternative at {pc:06X}")
        skip=(line in arrival.GATES and (translated or match or line in (60379,60548))) or (line==60682 and match)
        if skip:
            check(image[target]==0x4e and image[target+1]>0,f"Missing relative skip at {pc:06X}")
            end=target+2+image[target+1]
            check(i+2<len(rows) and addresses[i+2]==end,f"Wrong relative skip at {pc:06X}")
        stamps[line]=int(rows[i][0])
    return stamps


def name_branches(rows,info,hero,text):
    """The selector dispatches the expected normal, short or full-name layout in one tick."""
    actor=arrival.tavern.ROUTES[hero][1]
    pcs=[int(row[5],16)for row in rows]
    stamps={}
    for n,(slot,head,long,short,end) in info["choices"].items():
        selected=(n not in arrival.GATES or actor==slot) and (n!=60703 or actor==6)
        check(pcs.count(head)==int(selected),f"Wrong name selector count at {n}")
        if selected:
            i=pcs.index(head)
            dest=head+5 if not text or slot!=actor else short if len(text)<=2 else long
            check(i+1<len(rows) and pcs[i+1]==dest and int(rows[i+1][0])==int(rows[i][0])+1,
                  f"Wrong layout at {n}")
            stamps[n]=int(rows[i][0])
    return stamps


def compare_arrival(reference,candidate,reference_image,image,hero,text):
    """A menu-only change must leave the whole joined scene identical."""
    previous,times=arrival.read(reference,reference_image,hero,text)
    current,now=arrival.read(candidate,image,hero,text)
    check(times==now and current==previous,"Changed field timing after adding the menu")
    check((candidate/"core.json").read_bytes()==(reference/"core.json").read_bytes(),"Changed captures")
    expected={f"{pc:06x}.png" for pc in times.values()}|{"early.png","end.png"}
    for folder in (candidate,reference):
        check({v.name for v in folder.glob("*.png")}==expected,"Unexpected frame list")
    check(all((candidate/f).read_bytes()==(reference/f).read_bytes() for f in expected),
          "Changed image after adding the menu")
    return current,now


def verify(root,base,trial):
    guard(base,trial)
    info=arrival.compile_events(base)
    reference_image=arrival.build_pager(base)
    cases={}
    for hero,text in arrival.cases():
        key=Path(text or "default")/hero
        target=root/key
        control=root/"control"/key
        result=arrival.verify_route(target,control,info,hero,text,base,trial)
        check(result["control"]-result["trial"]==ADVANCE[hero][arrival.TEXTS.index(text)],
              f"Changed return to the forest for {key}")
        before,_=arrival.read(control,base,hero,text)
        current,shots=compare_arrival(root/"arrival-only"/key,target,reference_image,trial,hero,text)
        old=branch_samples(before,base,hero,False)
        new=branch_samples(current,trial,hero,True)
        check(old.keys()==new.keys() and all(old[n]>new[n] for n in old),"Wrong branch timeline")
        names=name_branches(current,info,hero,text)
        cases[str(key)]=dict(result,actor=arrival.tavern.ROUTES[hero][1],
                             gates={str(k):[old[k],new[k]] for k in old},
                             names_at={str(k):v for k,v in names.items()},
                             pictures=len(shots)+2,frames=len(current))
    return dict(control=r.sha(base),arrival=r.sha(reference_image),prototype=r.sha(trial),
                routes=cases)


def gallery(root,base,report):
    from base64 import b64encode
    from html import escape
    info=arrival.compile_events(base)
    focus={"julian":60548,"thomas":60379,"khalid":60531,"sarah":60577,"ellen":60562,"monika":60703}
    out=["""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Six routes through Sinon</title>
<style>
body{margin:auto;padding:1rem;max-width:1040px;background:#14222c;color:#fff9ee;font:16px/1.55 system-ui}
h1,h2,a,summary{color:#f8d386}nav{display:flex;flex-wrap:wrap;gap:1rem}
figure{margin:0}img{width:100%;image-rendering:pixelated}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(310px,100%),1fr));gap:16px}
table{border-collapse:collapse;width:100%}td,th{text-align:right;border-bottom:1px solid #53636b;padding:.3rem}
th:first-child,td:first-child{text-align:left}small{color:#bdcfda}details{overflow:auto}summary{cursor:pointer}
</style><h1>Six routes through Sinon</h1>
<p>The examples show the same speech with the default name and four keyboard edits.
Each image is a full Snes9x capture from the title-screen route.
The menu heading in this prototype is still under review.</p>
<p><a href="story.html">Compare the full dialogue with the earlier translation</a> ·
<a href="results.json">Frame data</a></p><nav>"""]
    for hero in arrival.HEROES:
        out.append(f'<a href="#{hero}">{hero.title()}</a>')
    out.append("</nav>")
    for hero in arrival.HEROES:
        line=focus[hero]
        pc=info["choices"][line][-1]
        out.append(f'<h2 id="{hero}">{hero.title()} · Steam {line}</h2><section>')
        table=[]
        for text in arrival.TEXTS:
            key=Path(text or "default")/hero
            screen=(root/key/f"{pc:06x}.png").read_bytes()
            data=b64encode(screen).decode()
            name=text or hero.title()
            words=next(rows for n,i,address,rows in arrival.views(info,hero,text) if address==pc)
            out.append(f'<figure><img loading="lazy" alt="{escape(" ".join(words))}" src="data:image/png;base64,{data}">'
                       f'<figcaption>{name}</figcaption></figure>')
            result=report["routes"][str(key)]
            cells=[]
            for n in GATES:
                pair=result["gates"].get(str(n))
                cells.append("—" if pair is None else f"{pair[0]} → {pair[1]}")
            cells.append(f"{result['control']} → {result['trial']}")
            table.append("<tr><td>"+name+"</td>"+"".join(f"<td>{v}</td>" for v in cells)+"</tr>")
        out.append("</section><details><summary>Actor conditions and return to the forest</summary>"
                   "<p>Frames on the pager control → joined prototype. The paired arrival-only trial and the "
                   "joined prototype have identical traces. Monika takes 84D before Khalid’s forest condition.</p>"
                   "<table><tr><th>Name</th>"+"".join(f"<th>{n}</th>" for n in GATES)+
                   "<th>Idle</th></tr>"+"".join(table)+"</table></details>")
    return "".join(out)+"</html>"


def write(root,base,trial):
    report=verify(root,base,trial)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"story.html").write_text(arrival.gallery(root,base))
    (root/"index.html").write_text(gallery(root,base,report))
    return report
