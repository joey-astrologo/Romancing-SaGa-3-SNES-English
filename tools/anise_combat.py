"""Recheck combined Anise against its own no-names control."""
from concurrent.futures import ThreadPoolExecutor
import sys
from unittest.mock import patch

from . import anise, anise_peck as q, clove_actions as n
from .remaster import check

r,a=n.r,n.a
ROOT=anise.ROOT/"combat"
BASE="902a7bfdd04dacaea532af2e2d715d175b8c84fae62c3836efafe3bb499cd4ca"
SHA="490cefeebbb75d6a1d31bb6379014919e1edf7d1455dcc08c21c198eae4066f2"
TAPE="8ca058535558885414cd9f1ba48d76a9f9ef0a70f6daabb4091a8de22267a977"
FRAMES=tuple(sorted(set(n.RANGE)|set(q.FRAMES)))
SIDES=("control","trial")


def pair_images():
    source=anise.road.parent()
    old,new=anise.read("no-names"),anise.read()
    blocks=q.combined_edits(source)
    check(r.sha(old)==BASE and r.sha(new)==SHA and len(blocks)==30 and
          anise.join(old,source,blocks)==new,"Unexpected combined name image")
    return old,new


def buttons():
    tape=anise.road.readable(n.th.tape())
    check(len(tape)==n.th.STOP and r.sha(tape)==TAPE,"Changed Thomas inputs")
    return tape


def worker(digest,route):
    check(digest in (BASE,SHA),"Unexpected Anise ROM")
    if route=="thomas":
        with patch.object(n,"RANGE",FRAMES),patch.object(n.th,"tape",return_value=buttons()):
            n.worker(digest)
    elif route=="monika":
        n.worker(digest,route)
    else:
        check(route=="street","Unknown Anise combat fixture")
        n.worker(digest,route)


if __name__=="__main__":
    worker(*sys.argv[1:])


def controller(root,image,key):
    n.th.loanne_gate.h._capture(root/key,image,r.sha(image),"street"if key=="khalid"else key,
                                module="tools.anise_combat")


def mesen(root,image):
    for i in range(len(n.PANELS)):
        n.probe(root/f"probe{i}",image,i)
    q.mesen(root,image)


def replay(root=ROOT):
    pair=tuple(zip((root/d for d in SIDES),pair_images()))
    def run(args):
        d,image=args
        for key in ("thomas","khalid","monika"):
            controller(d,image,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(run,pair))
    for d,image in pair:
        mesen(d,image)


# Concatenated per-tick WRAM digests on the independent read-full Anise route.
TRIAL_TRACE="d75cd1254f0b7aa930866740eba9fe4525a0d57b241e2eb542ef1342dc02fa53"
SNOW_EVENTS={
    90975:("fd3351 15a6 0105 0004 0010 42 50fd","fd3351 15a6 0107 0004 0010 42 a03f"),
    95367:("fd0b83 1597 1107 0003 020a 42 c2c9","fd0b80 1597 1107 0003 020a 42 c2c9"),
}
PECK=range(90978,91012)
LOBO=range(95372,95404)
LOWER={t:i for start,i,first,last in n.TURNS["thomas"]for t in range(first,last+1)}
SHOTS={t+20:i for t,i,*_ in n.TURNS["thomas"]}
SHOTS[95386]=None


def _fields(pair,images):
    import json
    from hashlib import sha256
    from itertools import zip_longest
    for d,img in zip(pair,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(img),"Wrong Thomas image")
    meta=json.loads(a.SAME(pair,"core.json"))
    th=n.th
    check(meta["route"]=="field-thomas"and meta["frames"]==th.STOP and
          meta["captures"]=={str(t):f"t{t}"for t in th.SHOTS},"Unexpected Thomas controller run")
    for name in meta["captures"].values():
        a.SAME(pair,name+".png")
    tape=buttons()
    trace=sha256()
    rows={}
    altered=set()
    outcomes=[]
    amounts=[]
    with (pair[0]/"field.tsv").open()as old,(pair[1]/"field.tsv").open()as new:
        for t,(x,y)in enumerate(zip_longest(old,new)):
            v,w=x.split(),y.split()
            check(len(v)==len(w)==16 and int(v[0])==t and v[:14]==w[:14]and
                  int(v[-1])==int(w[-1])==tape[t],f"Changed gameplay or controls at {t}")
            trace.update(bytes.fromhex(w[14]))
            if t>=36999:
                if v[1]=="B45":
                    outcomes.append(t)
                if not amounts or amounts[-1][1]!=int(v[11]):
                    amounts.append((t,int(v[11])))
            if v[14]!=w[14]:
                altered.add(t)
            rows[t]=v[14],w[14]
    check(len(rows)==th.STOP and v[1:5]==["531","000","216","168"]and v[7:9]==["0","0"]and
          tuple(outcomes)==th.RESULTS and tuple(amounts)==th.PURSE and trace.hexdigest()==TRIAL_TRACE,
          "Changed replay, route endpoint, victories or money")
    for t in th.RAM:
        buf=a.SAME(pair,f"w{t}.bin",131072)
        check(r.sha(buf)==rows[t][0],"Stale Thomas checkpoint")
        th.check_ram(t,buf)
    expected_phase=sorted([*n.WINDOWS["thomas"][2],*SNOW_EVENTS])
    check(n._events(pair,"thomas")==expected_phase,"Changed draw schedule")
    with (pair[0]/"turns.tsv").open()as old,(pair[1]/"turns.tsv").open()as new:
        for t,(x,y)in enumerate(zip(old,new),8000):
            if t in SNOW_EVENTS:
                check((x.strip().split(" ",1)[1],y.strip().split(" ",1)[1])==SNOW_EVENTS[t],
                      "Changed snow draw")
    return rows,altered


def _buffers(pair,rows,altered):
    from hashlib import sha256
    from itertools import zip_longest
    changes=set()
    digest=sha256()
    common=set(range(0x1f28,0x1f6f))|set(range(0x9fa,0x9fd))|set(range(0xa77,0xaa2))
    cursor={t+d for t,*_ in n.TURNS["thomas"]for d in (3,4)}|set(SNOW_EVENTS)
    active={t:i for s,i,first,last in n.TURNS["thomas"]for t in range(s,last+2)}
    for (t,x),(u,y)in zip_longest(*(n.z.stream(d/"memory.z",131072,FRAMES)for d in pair)):
        check(t==u and (r.sha(x),r.sha(y))==rows[t],"Stale WRAM capture")
        if x==y:
            continue
        changes.add(t)
        limits=common.copy()
        if t in cursor:
            limits.update(range(0x91d,0x9ae))
        strips=[]
        if t in active:
            loc,width=n.PANELS[active[t]][6:8]
            strips.append((loc,2*width))
        if 90975<=t<=91010:
            strips.append((0x8430,144))
        if 95367<=t<=95402:
            strips.append((0xa450,80))
        for address,count in strips:
            for start in (address,address+512):
                limits.update(range(start,start+count))
        extra=set(n.z.changes(x,y))-limits
        check(not extra,f"Unexpected RAM at {t} / {sorted(extra)[:4]}")
        digest.update(t.to_bytes(4,"little")+x+y)
    check(altered==changes,"Unexpected WRAM change outside the monitored intervals")
    return digest.hexdigest()


def _band(t):
    spans=[]
    if t in LOWER:
        _,_,origin,_,_,_,dest,width,*_=n.PANELS[LOWER[t]]
        spans.append((dest%512//2,(origin>>8)*8-1,width))
    if t in PECK:
        spans.append((32,7,64))
    if t in LOBO:
        spans.append((40,135,40))
    return sorted(spans,key=lambda row:row[1])


def _check_delta(t,x,y):
    pos=0
    for left,top,width in _band(t):
        start=top*512+2*left
        check(x[pos:start]==y[pos:start]and
              all(x[p+2*width:p+512]==y[p+2*width:p+512]for p in range(start,start+16*512,512)),
              "Delta outside the panels at "+str(t))
        pos=start+16*512
    check(x[pos:]==y[pos:],"Unexpected lower raster change at "+str(t))


def _dual(paths,file):
    from PIL import Image,ImageChops
    old,new=[Image.open(p/file).convert("RGB")for p in paths]
    delta=ImageChops.difference(old,new)
    check(delta.getbbox()==(32,7,142,214),"Changed joint action box")
    _,lower,edge=n.layout(10)
    _,peck=a.b.layout("Peck",64)
    border={(x+i,y+j)for x,y in peck for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-peck
    for left,right,offset,top,ink,outline in ((50,150,56,199,lower,edge),(32,96,32,7,peck,border)):
        for value,points in ((222,ink),(24,outline)):
            visible={(x-offset,y-top)for x in range(left,right)for y in range(top,top+16)
                     if new.getpixel((x,y))==(value,)*3}
            check(visible==points,"Changed combined label")


def _pictures(pair,write):
    from hashlib import sha256
    from itertools import zip_longest
    from tempfile import TemporaryDirectory
    from pathlib import Path
    seen=set()
    digest=sha256()
    logs=[[v.split()for v in (d/"frames.tsv").read_text().splitlines()]for d in pair]
    check(all(len(log)==len(FRAMES)for log in logs),"Incomplete Thomas picture count")
    for k,((t,x),(u,y))in enumerate(zip_longest(*(n.z.stream(d/"screens.z",114688,FRAMES)for d in pair))):
        check(t==u and all(log[k]==[str(t),"256","224",r.sha(raw)]for log,raw in zip(logs,(x,y))),
              "Changed video packet")
        if x==y:
            continue
        _check_delta(t,x,y)
        digest.update(t.to_bytes(4,"little")+x+y)
        seen.add(t)
        if t in SHOTS:
            file=f"{t}.png"
            with TemporaryDirectory()as tmp:
                for directory,raw in zip(pair,(x,y)):
                    p=Path(tmp)/file
                    n.z.gate.a.CORE.png(p,raw,256,224,512,2)
                    if write:
                        (directory/file).write_bytes(p.read_bytes())
                    check(p.read_bytes()==(directory/file).read_bytes(),"Stale Thomas review")
            if t in LOBO:
                q.wolf_picture(pair,file)
            elif t in PECK:
                _dual(pair,file)
            else:
                n.scene(pair,file,SHOTS[t])
    check(seen==set(LOWER)|set(PECK)|set(LOBO),"Different combined panel duration")
    return digest.hexdigest(),len(seen)


def thomas(root,images,write):
    pair=[root/d/"thomas"for d in SIDES]
    rows,altered=_fields(pair,images)
    buffers=_buffers(pair,rows,altered)
    pictures,total=_pictures(pair,write)
    return dict(frames=len(rows),temporary=len(altered),visible=total,buffers=buffers,video=pictures,
                samples=len(FRAMES),labels=len(n.TURNS["thomas"])+2)


def monika(root,images):
    from itertools import zip_longest
    import json
    pair=[root/d/"monika"for d in SIDES]
    for d,img in zip(pair,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(img),"Unexpected Monika image")
    meta=json.loads(a.SAME(pair,"core.json"))
    check(meta["frames"]==37000 and meta["captures"]["36203"]=="upper"and
          meta["captures"]["36666"]=="lower","Missing post-camp frames")
    for name in meta["captures"].values():
        if name not in ("upper","lower"):
            a.SAME(pair,name+".png")
    for file in ("trace.tsv","states.z","fight.z"):
        a.SAME(pair,file)
    with (pair[0]/"battle.tsv").open()as old,(pair[1]/"battle.tsv").open()as new:
        changes=[]
        for t,(v,w)in enumerate(zip_longest(old,new),8000):
            check(int(v.split()[0])==int(w.split()[0])==t,"Missing Monika fight sample")
            if v!=w:
                changes.append((v.strip(),w.strip()))
    check(t==36999 and changes==[
        ("36187 fd1081 15a6 0e09 0007 0036 42 c2c9","36187 fd1082 15a6 0e0b 0007 0036 42 c2c9"),
        ("36650 fd1081 1597 1909 0007 0083 42 c2c9","36650 fd1082 1597 190b 0007 0083 42 c2c9")],
        "Disconnected Monika state")
    return [n.scene(pair,file,i)for file,i in (("upper.png",8),("lower.png",3))]


def gallery(root=ROOT):
    from base64 import b64encode
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Anise · Enemy names and actions</title>
<style>body{font:17px/1.42 system-ui;color:#e9eef5;background:#131922;max-width:1070px;margin:2rem auto}
h1,h2{color:#fff3ce}p{color:#d5dfeb}section{display:grid;grid-template-columns:1fr 1fr;gap:1.1rem}
figure{margin:0}img{width:100%;display:block;image-rendering:pixelated;margin-top:.55rem}
details{padding:.7rem 0;border-bottom:1px solid #42516a}summary{cursor:pointer;padding:.35rem 0}</style>
<h1>Anise · Enemy names and actions</h1>
<p>Both cartridges contain the same dialogue and roster edits. Each pair compares the original battle labels on the left
with the joined translation on the right. The panels use the original frames.</p>"""
    def row(folder,name,caption):
        block=f"<details open><summary>{caption}</summary><section>"
        for key,label in zip(SIDES,("Control","Anise")):
            data=b64encode((root/key/folder/name).read_bytes()).decode("ascii")
            block+=f'<figure><figcaption>{label}</figcaption><img alt="{label} · {caption}" src="data:image/png;base64,{data}"></figure>'
        return block+"</section></details>"
    html+="<h2>Thomas in the snow</h2><p>Peck and Helldiver appear together. The second pair shows Lobo using Bite.</p>"
    for t,title in ((90989,"Peck · Helldiver"),(95386,"Bite · Lobo")):
        html+=row("thomas",f"{t}.png",f"{title} · frame {t:,}")
    for hero,title in (("thomas","Thomas before the snow"),("khalid","Khalid on the street")):
        html+=f"<h2>{title}</h2>"
        seen=set()
        for first,i,_,_ in n.TURNS[hero]:
            if i in seen or i==10:
                continue
            seen.add(i)
            name=n.NAMES[n.PANELS[i][0]][1]
            x,y=n.layout(i)[0]
            html+=row(hero,f"{first+20}.png",f"{name} · frame {first+20:,} · {x} px left, {y} px right")
    html+="<h2>Monika after camp</h2><p>The controller replay uses the test name WWWWWWWW.</p>"
    for t,key in ((36203,"upper"),(36666,"lower")):
        html+=row("monika",key+".png",f"Archanoid · frame {t:,}")
    html+="<h2>Assisted display checks</h2><p>Three more placements first seen on a prior route. These tests supply the name, actor and position during the Defend battle.</p>"
    for _,i in n.LEGACY:
        html+=row(f"probe{i}/defend","91.png",n.NAMES[n.PANELS[i][0]][1]+" · assisted")
    (root/"index.html").write_text(html)


THOMAS_HASHES=("69ca2752504221ef9515ee3fd8f39411d4ffc62947b3d1d660c62cfe0da47f7e",
               "1c76379d82f9b190a8affc9ed5c78a07aa15ac65c4cb822b3312ed60f84ffbf2")


def assisted(root,images):
    pair=[root/d for d in SIDES]
    panels=n.probes(pair,images)
    check([v["master"]for v in panels]==[-6,0,4,0,-12,0,-6,-6,0,-6,0]and
          [v["next"]for v in panels]==[-6,0,4,0,-12,0,-12,-12,0,0,0],"Changed draw phase")
    return panels,q.probes(pair,images)


def verify(root=ROOT,*,write=False):
    import json
    images=pair_images()
    field=thomas(root,images,write)
    check((field["buffers"],field["video"])==THOMAS_HASHES and
          (field["temporary"],field["visible"])==(12987,380),"Changed Thomas evidence")
    street=n.controller(root,"khalid",images=images,write=write)
    check((street["buffers"],street["video"],street["phase"])==n.WINDOWS["khalid"],"Changed Khalid evidence")
    extra=monika(root,images)
    panels,guards=assisted(root,images)
    report=dict(base=BASE,image=SHA,tape=TAPE,thomas=field,khalid=street,monika=extra,panels=panels,guards=guards)
    if write:
        gallery(root)
        (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report
