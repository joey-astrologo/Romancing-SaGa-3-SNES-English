"""Cold-boot recordings of the three original 24F camp departures with Latin names."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import camp_literal as literal, juniper_names as names, shop_join, regression as r
from .remaster import check

ROOT=r.WORK/"camp-original"
BEFORE=names.juniper_tavern.EXPANDED
AFTER=shop_join.SHA
OLD=names.ROOT/BEFORE[:8]/"runs"
WIDE="WWWWWWWW"
# Extra delay, position and duration of the pause in the standard forest walk.
WALKS={("sarah","Luna"):(80,520,72),("monika","Luna"):(310,520,80),
       ("sarah",WIDE):(512,520,0),("monika",WIDE):(200,520,8),
       ("ellen",WIDE):(512,520,0),("ellen","Luna"):(310,520,32)}
EXTRA={("ellen","Luna"):(61,(8,520,24)),("sarah","Luna"):(473,(0,0,0)),
       ("sarah",WIDE):(101,(0,0,0))}


@contextmanager
def keyboard(candidate=AFTER):
    """Identify the already integrated English keyboard for the name checker."""
    earlier=names.english_keyboard
    with patch.object(names,"english_keyboard",lambda digest:digest==candidate or earlier(digest)):
        yield


def worker(hero,text,library,candidate=AFTER):
    image=Path("test.sfc").read_bytes()
    control=r.sha(image)==BEFORE
    check(r.sha(image)==candidate or (control and (hero,text) in EXTRA),"Wrong shop join")
    core=names.core
    original=core.run
    def instrument(*args,**kwargs):
        read=core.opening_state
        button=core.button
        shots=core.NATURAL["names"]
        ram=None
        def sample(ptr):
            nonlocal ram
            ram=ptr
            return read(ptr)
        def watch(frame,route):
            key=button(frame,route)
            if ram and hero=="sarah" and ctypes.string_at(ram+0x78,3)==bytes.fromhex("4c4b42"):
                shots[frame+11]="moving"
            return key
        with patch.object(core,"opening_state",sample),patch.object(core,"button",watch):
            original(*args,**kwargs)
    delay,walk=EXTRA[hero,text] if control else (61,WALKS[hero,text])
    with keyboard(candidate),patch.object(names,"walk_pauses",return_value=walk),patch.object(core,"run",instrument):
        names.worker(hero,text,library,delay)


def trial(root,image,hero,text,*,candidate=AFTER):
    check((r.sha(image)==candidate or (r.sha(image)==BEFORE and (hero,text) in EXTRA)) and
          (hero,text) in WALKS,"Unknown camp route")
    folder=(root/hero/text).resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.camp_original",hero,text,
                            r.CORES/"snes9x_libretro.dylib",candidate],cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=170,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Modified image")
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".png",".json",".z"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(r.sha(image))


def capture(root,control,image):
    check(r.sha(control)==BEFORE and r.sha(image)==AFTER,"Unexpected camp pair")
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda key:trial(root/"joined",image,*key),WALKS))
        list(pool.map(lambda key:trial(root/"control",control,*key),EXTRA))


def map_path(rows,event):
    from itertools import groupby
    sequence=[k for k,g in groupby((v[1],v[2]) for v in rows)]
    start=sequence.index(("B49","250"))
    path=[(step,"250") for step in ("B49","84E","B42","B43","B44","B41","84F","850")]
    path += [("850","24E"),("852","24E"),("852","24F"),("853","24F"),(event,"24F"),
             (event,"253"),("B35","253"),("B3A","253"),("B3E","253")]
    check(sequence[start:start+len(path)]==path,"Wrong forest or camp route")
    check(next(v[3:6] for v in rows if v[1]=="B35")==["96","1008","FCC718"],"Wrong exit position")


def depart(rows,event,info):
    from itertools import groupby
    start=next(i for i,v in enumerate(rows) if v[1]==event)
    end=next(i for i,v in enumerate(rows) if v[5]=="420D8B")
    active=rows[start:end]
    gate={"855":"4231AA","856":"4231AF","857":"4231A0"}[event]
    check(rows[start-1][1:6]==["853","24F","560","216",gate],"Wrong 853 gate")
    check(rows[end][5:7]==["420D8B","0D9A"] and rows[end][11]=="0","Wrong 852 resume")
    pcs=[int(row[5],16) for row in active]
    check(pcs and pcs[0]==info["start"] and pcs[-1]==info["end"],"Wrong script interval")
    check(all(v[1:5]==[event,"24F","560","216"] and v[7]=="1" and
              ((v[11]=="1" and v[6]==f'{info["end"]&0xffff:04X}') or
               (v[11]=="2" and v[5].startswith("7ED5"))) for v in active),"Wrong map or stack")
    expected=info["bits"]-({0x424b2e} if event=="856" else set())
    check([pc+1 for pc,g in groupby(pcs) if pc+1 in info["bits"]]==sorted(expected),
          "Wrong text marker order")
    stops=[(pc,len(list(group))) for pc,group in groupby(pcs) if pc in info["waits"]]
    check([pc for pc,count in stops]==info["waits"] and all(count>=14 for pc,count in stops),
          "Missed or unsettled page")
    return active


def final_name(folder,hero,text,info):
    label={"sarah":text+"!","monika":"Brother.","ellen":"Sarah."}[hero]
    y=175 if hero=="monika" else 31
    ink=names.line_mask(folder/f'{info["waits"][-1]:06x}.png',96,y,128)
    cols=sorted({x for x,y in ink})
    check(ink==names.glyphs(label) and cols[0]==1 and
          [b-a-1 for a,b in zip(cols,cols[1:]) if b>a+1]==[1]*(len(label)-1),
          "Wrong punctuation or name spacing")
    return label,cols[-1]


def verify_one(root,image,hero,text,info,*,candidate=AFTER,five=False):
    folder=root/hero/text
    with keyboard(candidate):
        basic=names.verify_one(root,image,hero,text,five=five)
    rows=[s.split() for s in (folder/"trace.tsv").read_text().splitlines()]
    event=names.OUTCOME[hero]
    map_path(rows,event)
    active=depart(rows,event,info)
    label,width=final_name(folder,hero,text,info)
    shots=[f"{pc:06x}" for pc in info["waits"]]
    if hero=="sarah":
        stamp=next(int(row[0]) for row in active if row[5]=="424B4C")
        data=json.loads((folder/"core.json").read_text())
        check(data["captures"][str(stamp+12)]=="moving" and
              names.line_mask(folder/"moving.png",144,119,96)==names.glyphs(literal.source_pages()[61436][0]),
              "Missing moving reply on the original map")
        shots.append("moving")
    result=dict(entry=int(active[0][0]),resume=int(active[-1][0])+1,
                exit=next(int(v[0]) for v in rows if v[1]=="B35"),live=basic["lookups"],
                label=label,width=width,branch=event,screens=shots)
    return result,[row[1:] for row in active]


def before(root,hero,text):
    return root/"control" if (hero,text) in EXTRA else OLD


def verify(root,control,image):
    check(r.sha(control)==BEFORE and r.sha(image)==AFTER,"Unexpected camp images")
    result={}
    events=literal.compile_events(r.rom_bytes())
    for event in events.values():
        a,b=event["start"],event["end"]
        check(control[a:b]==image[a:b]==event["data"],"Changed literal departure")
    for hero,text in WALKS:
        older=before(root,hero,text)
        info=events[names.OUTCOME[hero]]
        if hero=="sarah":
            left,right=(d/hero/text for d in (OLD,older))
            check((left/"trace.tsv").read_bytes()==(right/"trace.tsv").read_bytes() and
                  all(path.read_bytes()==(right/path.name).read_bytes() for path in left.glob("*.png")),
                  "New moving capture changed the Juniper control")
        a,prior=verify_one(older,control,hero,text,info)
        b,current=verify_one(root/"joined",image,hero,text,info)
        check(prior==current and a["screens"]==b["screens"],"Changed relative departure timing")
        for name in a["screens"]:
            p=Path(hero)/text/(name+".png")
            check((older/p).read_bytes()==(root/"joined"/p).read_bytes(),"Changed branch image "+name)
        result[hero+"/"+text]=dict(before=a,joined=b,matched=len(prior))
    return dict(control=BEFORE,joined=AFTER,routes=result)


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    out=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>War camp on the original maps</title>
<style>body{max-width:1080px;margin:auto;padding:1rem 3% 3rem;background:#101923;color:#fff8ed;font:17px/1.5 system-ui}
h1,h2,a,summary{color:#ffda88}p{max-width:82ch}summary{cursor:pointer}
h2{margin:2rem 0 .3rem;border-top:1px solid #455466;padding-top:1rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(355px,100%),1fr));gap:1rem}
figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{color:#c5ddec}
nav{display:flex;flex-wrap:wrap;gap:1rem}</style>
<h1>War camp on the original maps</h1>
<p>Each pair follows the same hero and keyboard edit, from the title screen through the forest.
The live departures on map 24F match in both versions. Earlier dialogue and the time spent waiting in the forest differ.</p>
<p><a href="spacing.html">Review earlier gaps around Monika’s name</a> ·
<a href="results.json">Timing details</a></p><nav>''']
    links={"ellen":"Ellen · 855","sarah":"Sarah · 856","monika":"Monika · 857"}
    for h,title in links.items():
        out.append(f'<a href="#{h}">{title}</a>')
    out.append("</nav>")
    for h,title in links.items():
        out.append(f'<h2 id="{h}">{title}</h2>')
        out.append({"ellen":"Ellen calls her sister Sarah by her usual name.",
                    "sarah":"Ellen calls out the name entered for Sarah. Her sister replies while moving.",
                    "monika":"Monika addresses Mikhail as Brother. Her own edited name appears earlier in the orders."}[h])
        for text in ("Luna",WIDE):
            item=report["routes"][h+"/"+text]
            new=item["joined"]
            out.append(f'<h3>{h.title()} entered as {text}</h3>'
                       f'<p>The line ending in “{new["label"]}” uses one pixel between letters and punctuation. '
                       f'The departure lasts {item["matched"]} frames on both cartridges.</p>')
            def pair(name):
                out.append("<section>")
                for version,folder in (("Juniper",before(root,h,text)),("Shop trial",root/"joined")):
                    actual=folder/h/text
                    shots=json.loads((actual/"core.json").read_text())["captures"]
                    frame=next(tick for tick,tag in shots.items() if tag==name)
                    label=f"{version} · frame {frame}"
                    src=b64encode((actual/(name+".png")).read_bytes()).decode()
                    out.append(f'<figure><figcaption>{label}</figcaption><img loading="lazy" alt="{escape(label)}" src="data:image/png;base64,{src}"></figure>')
                out.append("</section>")
            out.append("<details><summary>Keyboard and guard order</summary>")
            pair("typed")
            pair("423167")
            out.append("</details>")
            for name in new["screens"]:
                if name=="moving":
                    out.append("<h4>Moving reply · 12 frames after the cue</h4>")
                pair(name)
    return "".join(out)+"</html>"


def write(root,control,image):
    from . import camp_original_spacing
    report=verify(root,control,image)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"spacing.html").write_text(camp_original_spacing.generate(root/"joined"))
    (root/"index.html").write_text(gallery(root,report))
    return report


if __name__=="__main__":
    worker(*sys.argv[1:])
