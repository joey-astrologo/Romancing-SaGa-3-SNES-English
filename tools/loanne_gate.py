"""Controller route from the palace through Katarina's first return to Loanne."""
from contextlib import closing
import ctypes
import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch

from . import throne_resolve as q, yew_caldawing as enemy
from .remaster import check

p,a,r,f,h=q.p,q.a,q.r,q.f,q.h
ROOT=r.WORK/"loanne-gate"
PARENT=q.DOGWOOD
ACTOR="a3c5e3d9cc576b31c8566a8c5ffa6bdb221db7afdd333718345450d84cfd803a"
JOINED="ab737b8036d33a8e206a87a1de3a90644c030bd69e06dfb83bc0f5e89afbb178"
ACTOR_ROOT=r.WORK/"dogwood/actor/palace"
JOINED_ROOT=r.WORK/"dogwood/gate/palace"
SOURCE=q.JOINED/"test.sfc"
START=0x5363c0
MIRROR="4785f16cd8093bda4c35039d0d41b318585ec5f1183acf14dd796bb7177d64df"
REFUSAL=("I cannot return","here yet!")
SLOT=f.TABLE+5*0x496


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line IN "
                        "(50728,50735,50737,50768) ORDER BY line").fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    jp={n:b"".join(a.sfc.control(c)or rev[c]for c in a.sfc.symbols(json.loads(j)))for n,j,_ in rows}
    en={n:json.loads(e)for n,_,e in rows}
    check(en[50768]==[" ".join(REFUSAL),"*pause","",""],"Wrong Steam line")
    space=a.sfc.search_space(r.rom_bytes())
    for data,offset in ((jp[50728]+bytes.fromhex("282526")+jp[50735]+b"\x26"+jp[50737],0x3b340b),
                        (jp[50768],0x3b347f)):
        found=list(a.sfc.occurrences(data,space))
        check(found==[offset],f"Wrong match at {found}")
    return jp,en


def compile_event(base):
    jp,_=source()
    orig=r.rom_bytes()
    check(base[0x3b33d3:0x3b34a9]==orig[0x3b33d3:0x3b34a9] and base[SLOT-10:SLOT+5]==bytes(15),
          "Changed Loanne caller or refusal")
    masks=enemy.compile_events()["masks"]
    check(0x536200+len(masks)==START and base[0x536200:START]==masks and
          base[0x536800:0x536810]==bytes.fromhex("2b010b4a4f34044101660117204f3407"),"Changed neighbors")
    check(r.sha(base[START:0x536800])==MIRROR and
          base[START:0x536800]==base[0x1363c0:0x136800]==orig[0x1363c0:0x136800],"Occupied gate space")
    bits=p.x.markers(base)
    check(len(bits)==1823 and not any(base[0x540c78:0x540d00]),"Changed gate markers")
    script=bytearray(base[0x3b3474:0x3b347f])
    marks=[]
    for i,line in enumerate(REFUSAL):
        if i:
            script.append(0x24)
        n=(a.batch.width(line)+15)//16
        check(n<9,"Refusal overflow")
        for block in a.cartridge.encode_blocks(line,n,a.batch.FONT,limit=14):
            marks.append(START+len(script))
            script.extend(block)
    check(len(marks)==9 and jp[50768][-1]==0x2c,"Wrong dispatch count")
    # Twenty native steps including the explicit line break.
    script.extend(bytes.fromhex("4e0150")*10)
    stop=START+len(script)
    script.extend(base[0x3b3495:0x3b34a9])
    end=START+len(script)
    check(end<=0x536800,"Gate overflow")
    return dict(script=bytes(script),bits=sorted(bits+marks),marks=marks,stop=stop,events={0x496:(START,end)})


def build(base,*,parent=PARENT):
    check(parent in (PARENT,ACTOR)and r.sha(base)==parent,"Expected Dogwood")
    info=compile_event(base)
    out=bytearray(base)
    end=info["events"][0x496][1]
    out[START:end]=info["script"]
    a.event_direct.SLOT.pack_into(out,SLOT,START&65535,0x53,end&65535)
    for pc in info["marks"]:
        idx,bit=divmod(pc-0x530000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x540000+idx]&(1<<bit),"Duplicate marker")
        out[0x540000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="2c4ae3a1ce6b4fbeaa495413be84c099daf23ca7344175bbfbeccd0048ea52e3"
AREAS=((SLOT,SLOT+5),(START,0x536426),(0x540c79,0x540c7e))
ENTRY=18774
EDGE=(18802,18803,18804,18805,18806,18807,18850)
SHOTS={**q.KATARINA,18808:"ready",18824:"read"}


def worker(digest,mode,checkpoint=None):
    lib=a.library()
    old_run=a.CORE.run
    shift=ENTRY if checkpoint else 0
    def record(*args,**kwargs):
        button=a.CORE.button
        def instrument(frame,hero):
            if not checkpoint and frame==ENTRY+1:
                data=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(data,len(data)),"Missing checkpoint")
                Path("entry.bin").write_bytes(data.raw)
            if checkpoint and frame==1:
                raw=Path(checkpoint).read_bytes()
                check(lib.retro_unserialize(raw,len(raw)),"Bad state")
            if mode=="party":
                ram=lib.retro_get_memory_data(2)
                if frame+shift in (18777,18778,18779):
                    check(ctypes.string_at(ram+0xf485,1)==(b"\x0c"if frame+shift==18777 else b"\x0b"),"Wrong flag")
                    ctypes.memmove(ram+0xf485,b"\x0b"if frame+shift!=18779 else b"\x0c",1)
            return button(frame+shift,hero)
        with patch.object(a.CORE,"button",instrument):
            old_run(*args,**kwargs)
    def keys(frame,old):
        if mode=="party":
            return a.CORE.A if frame in (18900,18940) else None
        if checkpoint:
            return a.CORE.A if frame==int(mode)else None
        return q.keys(frame,old)
    photos=({18894:"talk",19030:"options",19120:"end"}if mode=="party"else
            {18810:"first",18940:"return"}if checkpoint else SHOTS)
    with patch.object(p,"keys",keys),patch.object(p,"KATARINA",{i-shift:v for i,v in photos.items()}),patch.object(a.CORE,"run",record):
        p.cold(digest)


def capture(folder,image,mode="cold",checkpoint=None):
    h._capture(folder,image,r.sha(image),str(mode),*([str(checkpoint.resolve())]if checkpoint else []),
               module="tools.loanne_gate")


def record(root,base,image,*,parent=PARENT,candidate=SHA,reference=q.JOINED):
    from concurrent.futures import ThreadPoolExecutor
    import shutil
    check(r.sha(base)==parent and r.sha(image)==candidate,"Wrong pair")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    shutil.copytree(reference/"trial",root/"control")
    def route(side,data):
        folder=root/("Katarina-"+side)
        capture(folder,data)
        for label in (*EDGE,"party"):
            capture(root/(str(label)+"-"+side),data,label,folder/"entry.bin")
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(route,side,data)for side,data in (("control",base),("trial",image))]
        jobs.extend((pool.submit(f.capture,root/"trial",image,candidate=candidate),
                     pool.submit(p.probes,root,image)))
        for job in jobs:
            job.result()


def verify_probes(root,base,image):
    with patch.object(p,"compile_event",return_value=compile_event(base)):
        return p.verify_probes(root,base,image)


def ink(path):
    from . import grant_check,latin
    actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(path))if v}
    expected={(48+i,119+16*j+v)for j,line in enumerate(REFUSAL)
              for i,v in latin.compose(line,a.batch.FONT)[0]}
    check(actual==expected,"Changed lettering "+str(path))
    return len(expected)


def read(folder,digest,label):
    cold=label=="Katarina"
    begin=0 if cold else ENTRY
    shots=SHOTS if cold else ({18894:"talk",19030:"options",19120:"end"}if label=="party"else
                              {18810:"first",18940:"return"})
    core=json.loads((folder/"core.json").read_text())
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x" and
          core["route"]=="field-katarina" and core["frames"]==max(shots)-begin and
          core["captures"]=={str(k-begin):v for k,v in shots.items()},"Wrong movie")
    rows=[v.split()for v in (folder/"field.tsv").read_text().splitlines()]
    taps=(18900,18940)if label=="party"else(()if cold else(label,))
    check(len(rows)==core["frames"]and all(len(v)==15 and int(v[0])==i and
          v[14]==str(q.keys(i+1,a.CORE.button)if cold else(a.CORE.A if i+1 in taps else None))
          for i,v in enumerate(rows,begin)),"Changed controller schedule")
    return rows


def check_scene(left,right,info,tap):
    start=int(left[0][0])
    check(left[:18778-start]==right[:18778-start] and len(left)==len(right) and
          all(c[:5]==v[:5] and c[7:12]==v[7:12] and c[13:]==v[13:]for c,v in zip(left,right)),
          "Changed approach, activity, input, party or RNG")
    check(left[18777-start][5:7]==["FB33EB","3460"],"Changed player gate")
    advance=tap>=18807
    last=tap if advance else 18939
    for rows,lo,hi,pc in ((left,0xfb3474,0xfb34a9,0xfb3495),
                          (right,*info["events"][0x496],info["stop"])):
        def at(tick):
            return rows[tick-start]
        check(int(at(18778)[5],16)==lo and
              all(v[1]=="496"and lo<=int(v[5],16)<=hi and int(v[6],16)==hi&65535 and v[7:9]==["1","2"]
                  for v in rows[18778-start:min(last+9,18940)-start]),"Wrong refusal range")
        hits=[int(v[0])for v in rows if int(v[5],16)==pc]
        check(hits==list(range(18804,last+1)),"Wrong input window")
        if advance:
            check(int(at(tap+8)[5],16)==hi and
                  all(v[5:9]==[f"{lo>>16:02X}0E28","0E28","0","0"]for v in rows[tap+9-start:tap+19-start])
                  and at(tap+19)[1:9]==["43D","04B","248","745","FB1C40","1C72","1","0"] and
                  at(18939)[1:9]==["43D","04B","248","748","FB1C4C","1C72","1","0"],"Changed return")
    pcs=[int(v[5],16)for v in right[18784-start:18804-start]]
    marks=info["marks"]
    check(pcs==marks[:6]+[marks[6]-1]+marks[6:]+list(range(info["stop"]-30,info["stop"],3)),
          "Changed text dispatch")
    if advance:
        check(all(u[:12]==v[:12]for u,v in zip(left[tap+19-start:],right[tap+19-start:])),
              "Changed map dispatch")
    return dict(wait=[18804,last],accepted=advance,returned=tap+19 if advance else None)


def verify_katarina(root,base,*,parent=PARENT,candidate=SHA):
    check(r.sha(base)==parent,"Wrong control")
    info=compile_event(base)
    def pair(label):
        old,new=root/(str(label)+"-control"),root/(str(label)+"-trial")
        return old,new,read(old,parent,label),read(new,candidate,label)
    old,new,left,right=pair("Katarina")
    check((old/"field.tsv").read_bytes()==(q.JOINED/"Katarina-trial/field.tsv").read_bytes() and
          (old/"entry.bin").read_bytes()==(new/"entry.bin").read_bytes(),"Changed Dogwood route")
    result=check_scene(left,right,info,18850)
    pixels={}
    for key in SHOTS.values():
        path=new/(key+".png")
        if key in ("warning","ready","read"):
            pixels[key]=ink(path)
        else:
            check(path.read_bytes()==(old/path.name).read_bytes(),"Changed transition "+key)
    edges={}
    for tap in EDGE:
        before,after,c,v=pair(tap)
        check(c[:tap-1-ENTRY]==left[ENTRY:tap-1]and v[:tap-1-ENTRY]==right[ENTRY:tap-1],"Bad replay start")
        edges[str(tap)]=check_scene(c,v,info,tap)
        if tap>=18807:
            check((before/"return.png").read_bytes()==(after/"return.png").read_bytes(),"Changed return shot")
        else:
            ink(after/"return.png")
    before,after,c,v=pair("party")
    check(c==v and c[0]==left[ENTRY] and all(x[1]=="494"for x in c)
          and all((before/key).read_bytes()==(after/key).read_bytes()
                  for key in ("talk.png","options.png","end.png")),"Changed recruited branch")
    for pc,first,last in (("FB3427",18814,18900),("FB3428",18901,18944),("FB3440",18966,19119)):
        check([int(x[0])for x in c if x[5]==pc]==list(range(first,last+1)),"Wrong menu")
    return dict(field=len(left),pictures=len(SHOTS),ink=pixels,main=result,edges=edges,party=len(c))


def verify(root,base,image,*,parent=PARENT,candidate=SHA):
    check(r.sha(base)==parent and r.sha(image)==candidate and (root/"test.sfc").read_bytes()==image,"Wrong pair")
    check((parent,candidate)in ((PARENT,SHA),(ACTOR,JOINED))and build(base,parent=parent)==image,"Wrong overlay")
    pair=dict(parent=parent,candidate=candidate)
    return dict(parent=parent,sha256=candidate,steam=50768,controller=h.verify_pair(root,base,**pair),
                katarina=verify_katarina(root,base,**pair),routing=verify_probes(root,base,image))


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Returning to the gate</title><style>
body{background:#101922;color:#ebeae8;font:17px/1.5 system-ui;margin:auto;padding:3vw;max-width:1100px}
h1,h2,small,a,th{color:#fad798}h1{font:clamp(2em,6vw,3.5em) Georgia;margin:.3em 0}p{max-width:76ch}
section{display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}figcaption{color:#afe4d6;margin:.4rem 0}
table{border-collapse:collapse}td,th{padding:.4rem .7rem;border-bottom:1px solid #455;text-align:left}
code{overflow-wrap:anywhere}</style><small>LOANNE · EVENT 496 · STEAM 50768</small>
<h1>Returning to the gate</h1><p>Katarina has just left the palace. Choosing Loanne from the map brings her to the gate, where she remembers the terms of her exile.</p>
<h2>Controller only · From power-on</h2><section>''']
    def panel(side,key,caption):
        data=b64encode((root/side/(key+".png")).read_bytes()).decode()
        caption=escape(caption)
        parts.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    panel("Katarina-trial","leave","Leaving the palace · 18,145")
    panel("Katarina-trial","gate","World map before selecting Loanne · 18,540")
    parts.append('</section><h2>The warning · Frame 18,845</h2><section>')
    panel("Katarina-control","warning","Dogwood · Japanese")
    panel("Katarina-trial","warning","Steam · I cannot return here yet!")
    parts.append('</section><p>Both versions take the same A press at frame 18,850. Katarina walks back out without another press.</p><section>')
    panel("Katarina-trial","outside","Leaving the gate · 18,860")
    panel("Katarina-trial","exit","Back to the map · 18,940")
    parts.append('''</section><h2>Single presses · Checkpoint replays</h2><p>Each replay starts just before the event branch. The interpreter reaches the wait at 18,804. A single A press first works three frames later on both versions.</p><table><tr><th>A press</th><th>Both versions</th><th>Return event</th></tr>''')
    for key,edge in report["katarina"]["edges"].items():
        result="Accepted"if edge["accepted"]else "Still waiting"
        tick=f'{edge["returned"]:,}' if edge["returned"]else "—"
        parts.append(f'<tr><td>{int(key):,}</td><td>{result}</td><td>{tick}</td></tr>')
    parts.append('''</table><h2>Alternate party branch · Assisted</h2><p>Two frames of a temporary party flag reveal a different speech and a choice in event 494. Both remain unchanged. This test stops before either choice takes effect.</p><section>''')
    panel("party-trial","talk","Katarina as a companion · 18,894")
    panel("party-trial","options","The two choices · 19,030")
    return "".join(parts)+'</section><p><a href="results.json">Measurements</a></p><code>'+report["sha256"]+'</code></html>'


def write(root,base,image,**kwargs):
    result=verify(root,base,image,**kwargs)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,result))
    return result

def joined():
    base=(ACTOR_ROOT.parent/"test.sfc").read_bytes()
    image=build(base,parent=ACTOR)
    check(r.sha(image)==JOINED and image==(JOINED_ROOT.parent/"test.sfc").read_bytes(),"Wrong joined candidate")
    return base,image


def record_joined(control=ACTOR_ROOT,trial=JOINED_ROOT):
    from . import throne_timed as timing
    base,image=joined()
    timing.record(control,base,candidate=ACTOR)
    result=timing.verify(control,base,candidate=ACTOR)
    (control/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    record(trial,base,image,parent=ACTOR,candidate=JOINED,reference=control)
    return write(trial,base,image,parent=ACTOR,candidate=JOINED)


def verify_joined(control=ACTOR_ROOT,trial=JOINED_ROOT):
    from . import throne_timed as timing
    base,image=joined()
    actor=timing.verify(control,base,candidate=ACTOR)
    result=verify(trial,base,image,parent=ACTOR,candidate=JOINED)
    check(json.loads((control/"results.json").read_text())==actor and
          json.loads((trial/"results.json").read_text())==result and
          (trial/"index.html").read_text()==gallery(trial,result),"Stale gate comparison")
    return dict(actor=actor,gate=result)


if __name__=="__main__":
    worker(*sys.argv[1:])
