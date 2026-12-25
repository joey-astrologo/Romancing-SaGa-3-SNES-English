"""Independent Chestnut spell replay matrix and action timing comparison."""
from concurrent.futures import ThreadPoolExecutor
import json
import shutil
from . import beech, battle_response as panels, magnolia_center as titles
from .remaster import check

r=beech.r
ROOT=r.WORK/"chestnut-spells"
SHA="f0f64a8df08271f716f37561d506ed5eb5f16f565f3bebb82eaf8da81d7642b5"
PARENT=beech.FINAL
REFERENCE=beech.TRIAL/"spells"
MATRIX=titles.matrix
w=MATRIX.sw


def jobs():
    yield "ordinary","combat_art.lua"
    yield "none","magnolia_slots.lua"
    changed=dict(titles.jobs())
    for side,path,script in w.jobs():
        if side=="trial":
            yield path,("magnolia_center.lua" if path in changed else script)
    for mode in titles.m.CASES:
        if mode!="none":
            yield mode,"magnolia_slots.lua"


def capture(folder,image,*,candidate=SHA,workers=3):
    check(r.sha(image)==candidate and 1<=workers<=3,"Wrong image or concurrency")
    check(r.sha((REFERENCE/"start.mss").read_bytes())=="7c1daec67b2c326fa189ad8c4e0e978af52852bcffcbad9768aea3c0b0d72eaa",
          "Wrong Beech checkpoint")
    folder.mkdir(parents=True)
    (folder/"test.sfc").write_bytes(image)
    shutil.copyfile(REFERENCE/"start.mss",folder/"start.mss")
    def replay(job):
        path,script=job
        if path=="ordinary":
            titles.m.art.capture(folder/path,image)
        elif script=="magnolia_slots.lua":
            titles.m.art.spell_menu.capture(folder/path,image,script=script,tavern_hold=5850,last=12601)
        else:
            titles.m.art.spell_menu.capture(folder/path,image,script=script)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(replay,jobs()))


def blanking(left,right):
    """Permit only horizontal offsets of brightness writes inside vertical blank."""
    a,b=[p.read_text().splitlines()for p in (left,right)]
    check(len(a)==len(b)>0,"Changed brightness write count")
    shifts=[]
    for i,(old,new) in enumerate(zip(a,b)):
        if old==new:
            continue
        x,y=old.split(),new.split()
        check(len(x)==len(y)==6 and x[:4]+x[5:]==y[:4]+y[5:] and 225<=int(x[3])<=261,
              "Changed brightness, frame, blanking or scanline")
        check(all(0<=int(line[4])<1364 for line in (x,y)),"Invalid horizontal clock")
        shifts.append([i,int(x[0]),int(x[4]),int(y[4])])
    return len(a),shifts


def compare(old,new,candidate,*,match=w._match):
    w.captured(old,PARENT)
    w.captured(new,candidate)
    def files(p):
        return {f.name for f in p.iterdir() if f.is_file() and
                (f.suffix in (".bin",".tsv",".srm") or f.name in ("speech.png","11199-label.png"))}
    names=files(old)
    check(names==files(new) and "initial.srm" in names,"Incomplete recordings "+str(new))
    match(old,new,sorted(names-{"light.tsv"}))
    writes,shifts=blanking(old/"light.tsv",new/"light.tsv")if "light.tsv" in names else (0,[])
    video=len((new/"layer.tsv").read_text().splitlines()) if "layer.tsv"in names else 0
    return dict(files=len(names),writes=writes,shifts=shifts,video=video)


def measure(shot,key,name,y=151):
    result=titles.m.measure(shot,name,y)
    delta=result["right"]-result["left"]
    if key in titles.LABELS:
        check(delta in (0,1) and result["mark"]==titles.LABELS[key][-1],"Moved centered spell")
    else:
        check(abs(delta)<10,"Unexpected title imbalance")
    return [result["left"],result["right"]]


def spell(folder,scene,key,path,*,candidate=SHA,match=w._match):
    old,new=REFERENCE/path,folder/(path or "ordinary")
    info=compare(old,new,candidate,match=match)
    shot="speech.png" if path else "11199-label.png"
    cast=(new/shot).is_file()
    menu=w.wide.a
    if not path:
        name="Squall"
        if candidate==SAGE:
            from . import sage_timing
            sage_timing.squall(folder,old,new,menu)
        else:
            menu.prior(old,new,name,yew=True)
        check((new/"combat.bin").stat().st_size==2306*2800 and cast,"Missing opening cast")
        info.update(frames=2800)
    elif key in menu.PINS:
        name,cells=("Water of Life",5) if key==0xc0 else menu.ROWS[key][2:4]
        menu.command(*(titles.m.art.picture(d/"command.png")for d in (old,new)),name,cells)
        raw=(new/"battle.bin").read_bytes()
        check(r.sha(raw)==menu.PINS[key][1] and len(raw)==2306*2800 and cast,"Wrong action data")
        info.update(frames=2800)
    else:
        if key in w.SPELLS:
            name,width,cost=w.SPELLS[key]
        else:
            name,_,width,cost=w.wide.ROWS[key]
        start=w.wide.parent.short.yew.MP[scene]
        enabled=start>0 if cost is None else start>=cost
        w.wide._picture(old,new,name,9 if width==10 else width,enabled,False)
        raw=(new/"frames.bin").read_bytes()
        stride=w.wide.parent.short.yew.STRIDE
        mp=raw[0x49c::stride]
        end=(0 if cost is None else start-cost)if cast else start
        check(len(raw)==stride*len(mp)>0 and mp[0]==start and mp[-1]==end and
              set(mp)=={start,end} and (enabled or not cast),"Changed MP for "+path)
        check((new/"C2CC37.bin").is_file()==cast,"Missing speech capture")
        info.update(frames=len(mp),mp=[start,end],enabled=enabled)
    if cast:
        info["margins"]=measure(new/shot,key,name)
    return dict(path=path or "ordinary",scene=scene,slot=f"{key:02X}",name=name,cast=cast,**info)


EXTRA={
    "none":("Julian",0xc6,"Sunshine",87),
    "plain38":("Thomas",0xbf,"Squall",151),
    "sarah38":("Sarah",0xbf,"Squall",55),
    "life":("Thomas",0xc0,"Water of Life",151),
    "wind":("Thomas",0xbf,"Squall",151),
}


def extra(folder,path,*,candidate=SHA,match=w._match):
    old,new=REFERENCE/path,folder/path
    info=compare(old,new,candidate,match=match)
    actor,key,name,y=EXTRA[path]
    m=titles.m
    _,draw,mp,start,win,assist=m.CASES[path]
    count=2950 if path=="none" else 2200
    if path!="none":
        a,b=[(new/file).read_bytes()for file in ("before.bin","after.bin")]
        check(len(a)==len(b)==1280 and
              {i:(x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y}==assist,"Changed assistance")
    raw=(new/"frames.bin").read_bytes()
    check(len(raw)==2306*count and r.sha(raw)==m.PINS[path][0],"Changed party, actors or RNG")
    events=[line.split()for line in (new/"spell.tsv").read_text().splitlines()]
    check([int(e[0])for e in events if e[1]=="C2E09C"]==([win] if win else []),"Changed victory")
    first=12600-count
    values=raw[mp:2306*((win or 12600)-first):2306]
    check(values[draw-first-1]==start-1 and set(values)=={start,start-1} and
          list(values)==sorted(values,reverse=True),"Changed MP")
    m._pictures(old,new,path)
    if path in ("sarah38","life"):
        MATRIX.slots._picture(old,new,path)
    elif path=="plain38":
        w.wide.a.command(*(m.art.picture(d/"command.png") for d in (old,new)),name,4)
    margins=measure(new/"speech.png",key,name,y)
    return dict(path=path,actor=actor,slot=f"{key:02X}",name=name,cast=True,mp=[start,start-1],
                assisted=bool(assist),margins=margins,frames=count,victory=win,**info)


def audit(folder,*,candidate,match=w._match):
    check(r.sha((folder/"test.sfc").read_bytes())==candidate,"Wrong spell image")
    check((folder/"start.mss").read_bytes()==(REFERENCE/"start.mss").read_bytes() and
          r.sha((folder/"start.mss").read_bytes())=="7c1daec67b2c326fa189ad8c4e0e978af52852bcffcbad9768aea3c0b0d72eaa",
          "Different warm start")
    rows=[spell(folder,*args,candidate=candidate,match=match)for args in MATRIX.paths()]
    more=[extra(folder,key,candidate=candidate,match=match)for key in titles.m.CASES]
    rendered={int(v["slot"],16):v["name"]for v in rows if v["cast"]}
    check(rendered=={k:info["name"]for k,info in w.SOURCE.names(w.SOURCE.CART.read_bytes()).items()},
          "Spell IDs do not match local Steam")
    changes={q["path"]:q["shifts"]for q in rows+more if q["shifts"]}
    digest=r.sha(json.dumps(changes,sort_keys=True).encode())
    summary=dict(count=len(rows),casts=sum(q["cast"]for q in rows),distinct=len(rendered),slots=len(more),
                 centered=sum(int(v["slot"],16)in titles.LABELS for v in rows),
                 files=sum(t["files"]for t in rows+more),video=sum(t["video"]for t in rows+more),
                 frames=sum(t["frames"]for t in rows),extra_frames=sum(t["frames"]for t in more),
                 writes=sum(t["writes"]for t in rows+more),shifted=len(changes),
                 shifts=sum(map(len,changes.values())),
                 max_shift=max((abs(a-b)for group in changes.values()for _,_,a,b in group),default=0))
    check((summary["count"],summary["casts"],summary["distinct"],summary["slots"],summary["centered"],
           summary["frames"],summary["extra_frames"])==(116,57,42,5,38,128510,11750),"Incomplete matrix")
    check((summary["files"],summary["video"],summary["writes"])==(1663,2854,125830),
          "Different recording coverage")
    return dict(parent=PARENT,trial=candidate,summary=summary,brightness=digest,cases=rows,extra=more)


FINAL=ROOT/"final"
HEMLOCK="cd009fe88f64276d37d97d235f51a859445b334560d8ee9756d6b065c29e6b45"
REDWOOD="dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6"
CLOVE="5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b"
ANISE='490cefeebbb75d6a1d31bb6379014919e1edf7d1455dcc08c21c198eae4066f2'
SAGE='ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1'
THYME_ALIGNED='e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610'
THYME='403d830cbf73b759334cdc7f696316fbf5ad5436ed015463e89898baccd23586'
BASIL='7207fcf81dca9d0ee08c0ca7975b14c381a9eb5ea42168809e8474e30194d890'
SAFFRON='20b79fbe3bdb5ad5bb637c4f465c685d9175e5f9841a981a0932dfbc2a43b7af'
PHASES={
    SAGE:"52f5865582402959af418773c189bf82940abd3917942ab9736da5e42ec405be",
    THYME_ALIGNED:"52f5865582402959af418773c189bf82940abd3917942ab9736da5e42ec405be",
    THYME:"f6aab8207ea222681908c4413d5e4ccff4a6eb6420cbc69308b0487a32286bab",
    # Basil and Saffron match each other on all 80 light.tsv files.
    BASIL:"0b5baa35b5ccaf00d5ccce583ac9fc50b7d1b68c83e426e165fb33b206a04f1e",
    # The combined Saffron A capture matches all 80 Anise brightness files.
    SAFFRON:"0b5baa35b5ccaf00d5ccce583ac9fc50b7d1b68c83e426e165fb33b206a04f1e",
    # Seven writes in the first spell route follow the lower enemy title reader.
    ANISE:'0b5baa35b5ccaf00d5ccce583ac9fc50b7d1b68c83e426e165fb33b206a04f1e',
    # The revised Impale dispatch restores the Cinnamon trace.
    CLOVE:"2174f4e26e41452349584ac33d4188d817d3ee41f9495cc9fe54dfeaa6c2db1d",
    # Nutmeg adds 36 same-scanline differences. The isolated Impale replay reproduces every one.
    '29177d3b9a8d536f281cc149c95b8f63bf1a64194089a5bad0903467d98932a6':"d8b373ba6f22feffe0a9bc3097743d40fba67b3d67b080f8e0ebfd919cfc7033",
    'd2172844cc1d7f73d056bee4b4124fe6b2eaeea78a82ce50f8576feb831e6052':"d8b373ba6f22feffe0a9bc3097743d40fba67b3d67b080f8e0ebfd919cfc7033",
    'e245e2ffe25c9815d84ebae3094ef1fc60bca7581ad0deb7f496dd894e3237e0':"2174f4e26e41452349584ac33d4188d817d3ee41f9495cc9fe54dfeaa6c2db1d",
    # Sequoia also matches every horizontal brightness change.
    '4922b7f10b50c5b0bf0e65d78e396dc2ddb394a47a1477ab825941644b8bc074':"2174f4e26e41452349584ac33d4188d817d3ee41f9495cc9fe54dfeaa6c2db1d",
    # Redwood retained the complete ordered Hemlock trace.
    REDWOOD:"2174f4e26e41452349584ac33d4188d817d3ee41f9495cc9fe54dfeaa6c2db1d",
    # Hemlock, balanced Sylvan Dart. All 334 offsets remain on the original blank scanlines.
    HEMLOCK:
        "2174f4e26e41452349584ac33d4188d817d3ee41f9495cc9fe54dfeaa6c2db1d",
    panels.GATE:"522a099e7d28f67d513fb0b83ad8855e0afbb17c99376ea815ffb36cad165980",
    panels.TIMED:"74c119ab6aba6ea0ec13b4e75950af4b0bae2ff5a04708569771d79474191179",
    panels.GUARDED:"b5c04d2d6d7e7cae083f5740bce00ed9252f68644fc19c92fe4293d673d261fd",
    panels.RESTORED:"44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
    SHA:"d3317cc9bb96ba5b7ce8076bdbde74e774de78de5ce74dee42d33efa971298ec",
}


def verify(folder=FINAL,*,candidate=panels.GUARDED):
    evidence=audit(folder,candidate=candidate)
    check(candidate in PHASES and evidence["brightness"]==PHASES[candidate],
          "Unreviewed horizontal brightness timing")
    return evidence


def gallery(folder=FINAL,*,candidate=panels.GUARDED):
    return render(folder,verify(folder,candidate=candidate))


def render(folder,report):
    from html import escape
    candidate=report["trial"]
    stats=report["summary"]
    faces={int(q["slot"],16):q for q in reversed(report["cases"]) if q["cast"]}
    check(len(faces)==42,"Missing announcement")
    shots={"ordinary":"Controller only · from power-on","assisted":"Assisted spell list",
           "list":"Assisted list · 6 MP","dim":"Assisted list · 0 MP"}
    examples={"none":"Controller only · from power-on · first row",
              "plain38":"Controller only · checkpoint · first row",
              "sarah38":"Assisted MP and school · first row",
              "life":"Assisted spell list · second row below Squall",
              "wind":"Assisted school · second row below Wind Dart"}
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chestnut · Spell commands and calls</title>
<style>
*{box-sizing:border-box}body{background:#111c29;color:#e4ebf1;font:17px/1.5 system-ui,sans-serif;max-width:1140px;padding:24px;margin:auto}
h1,h2,h3{font-family:Georgia,serif;line-height:1.22;color:#ffde99}h1{font-size:clamp(2.1rem,5.5vw,4.2rem);margin-bottom:.1em}
h2{font-size:2.1rem;margin:1.2em 0 .3em}h3{font-size:1.45rem;margin:0 0 4px}
a{color:#a6e7da}nav{display:flex;gap:12px;flex-wrap:wrap}small,figcaption{color:#a6cce4}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
article{border:1px solid #37556d;background:#1b2a3b;border-radius:8px;padding:18px;margin:18px auto}
figure{margin:10px 0}img{width:100%;display:block;image-rendering:pixelated}
figcaption{margin:0 0 3px}p{max-width:78ch}strong{color:#f6d99f}
@media(max-width:680px){body{padding:10px}section{grid-template-columns:1fr}article{padding:12px}}
</style>
<small>ROMANCING SAGA 3 &nbsp; / &nbsp; CHESTNUT &nbsp; / &nbsp; MESEN</small>
<h1>Spells in battle</h1>''']
    titles_by_build={HEMLOCK:"Hemlock",REDWOOD:"Redwood",CLOVE:"Clove",ANISE:"Anise",
                     SAFFRON:"Saffron A",BASIL:"Basil",THYME:"Thyme trial",THYME_ALIGNED:"Thyme",SAGE:"Sage"}
    if candidate in titles_by_build:
        title=titles_by_build[candidate]
        out=[part.replace("Chestnut",title).replace("CHESTNUT",title.upper()) for part in out]
    if candidate in (panels.TIMED,panels.GATE):
        out=[part.replace("Chestnut","Dogwood").replace("CHESTNUT","DOGWOOD") for part in out]
    if candidate==panels.TIMED:
        out.append("<p><strong>Earlier diagnostic.</strong> This build still changes roaming after Faerie Stone and Monika’s long name test.</p>")
    if candidate==SHA:
        out.append("<p><strong>Rejected candidate.</strong> This earlier build changed Khalid’s forest route.</p>")
    out.append(f'''<p>All 42 spell names use the installed Steam spelling. Each card shows one command and its spoken announcement. Select either image for the original Mesen screenshot.</p>
<p>The Beech comparison covers 116 spell recordings with 57 casts and five more casts across different actors and rows. All {stats["frames"]+stats["extra_frames"]:,} sampled battle states agree. {stats["shifts"]:,} of {stats["writes"]:,} brightness writes moved horizontally inside vertical blank. The frame, scanline and brightness values agree.</p>
<p>Julian’s Sunshine and Thomas’s ordinary Squall use only controller input. The other cases use a normal checkpoint. Some change the spell list, school or MP. In the 99 MP cases the test gives each enemy 999 HP to keep the fight going. Additional links below each card show the tested command states.</p>
<nav><a href="#positions">Actor and row checks</a><a href="#catalog">42 spell names</a><a href="results.json">All 121 checks</a></nav>
<h2 id="positions">Actor and row checks</h2>''')

    def card(q,actor,caption,links):
        path=q["path"]
        command="second.png" if path in ("wind","life")else "command.png"
        speech="11199-label.png" if path=="ordinary"else "speech.png"
        left,right=q["margins"]
        heading=f'{q["slot"]} · {actor} · {escape(q["name"])}'
        out.append(f'<article><h3>{heading}</h3><small>{caption} · Margins {left} / {right} px · 3 px before !</small><section>')
        for file,title in ((command,"Command"),(speech,"Announcement")):
            uri=path+"/"+file
            check((folder/uri).is_file(),"Missing screenshot")
            out.append(f'<figure><figcaption>{title}</figcaption><a href="{uri}"><img loading="lazy" src="{uri}" alt="{heading}, {title}"></a></figure>')
        out.append("</section>")
        if links:
            out.append('<nav>'+''.join(f'<a href="{item["path"]}/command.png">{shots[item["scene"]]}</a>'for item in links)+'</nav>')
        out.append('</article>')

    for q in report["extra"]:
        card(q,q["actor"],examples[q["path"]],[])
    out.append('''<h2 id="catalog">42 spell names</h2>
<p>The numbers give the space between the lettering and the two flat edges of the bubble. Fourteen titles that originally differed by ten pixels or more are centered. Any odd pixel goes on the right. Sunshine keeps its existing 36 / 31 spacing.</p>''')
    for key,q in sorted(faces.items()):
        links=[entry for entry in report["cases"]if entry["slot"]==q["slot"] and entry!=q]
        caption=shots[q["scene"]]
        if q["path"].startswith("assisted/"):
            caption+=" · 99 MP · 999 enemy HP"
        card(q,"Thomas",caption,links)
    out.append("</html>")
    (folder/"index.html").write_text("\n".join(out))
    (folder/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return stats
