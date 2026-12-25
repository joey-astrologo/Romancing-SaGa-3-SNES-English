"""Compare two existing B59 speaker timers without touching the frozen trials."""
from base64 import b64encode
import ctypes
from itertools import groupby
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from . import throne_follow as f
from .remaster import check

t=f.t
a=t.a
r=t.r
ROOT=r.WORK/"throne-pace"
EVIDENCE=f.ROOT/"evidence"
START=72646
STOP=73178
PARENT=f.SHA
WAITS=(0x55545e,0x5554da)


def build(base):
    check(r.sha(base)==PARENT,"Expected B59 continuation")
    out=bytearray(base)
    for cursor,old,new in zip(WAITS,(56,64),(88,80)):
        check(out[cursor-2:cursor]==bytes((0x2b,old)),"Changed B59 hold")
        out[cursor-1]=new
    return a.army.prev.inventory_heading.checksum(out)


def worker(mode):
    keys,shots,_=f.actions()
    if mode!="movie":
        key,hold=mode.split("-")
        for tick in range(72653,73161):
            if hold=="hold" or tick%20<5:
                keys[tick-a.FIRST]=int(key)
    plan=keys,{72790:"khalid",73025:"thomas",73972:"blink",74170:"reward",t.END:"after"},t.ENTRY+226
    lib=a.library()
    run=a.CORE.run
    refresh=None
    now=0
    seen={}
    timeline=[]
    def instrument(*args,**kwargs):
        button=a.CORE.button
        def press(frame,hero):
            nonlocal now
            now=t.ENTRY+frame
            return button(frame,hero)
        class Tap:
            def __getattr__(self,name):
                return getattr(lib,name)
            def retro_set_video_refresh(self,callback):
                nonlocal refresh
                @type(callback)
                def collect(ptr,w,h,pitch):
                    callback(ptr,w,h,pitch)
                    if ptr and START<=now<STOP:
                        raw=ctypes.string_at(ptr,pitch*h)
                        pixels=b"".join(raw[y*pitch:y*pitch+2*w] for y in range(h))
                        digest=r.sha(pixels)
                        if digest not in seen:
                            seen[digest]=len(seen)
                            a.CORE.png(Path(f"frame{seen[digest]}.png"),pixels,w,h,w*2,2)
                        timeline.append((now,seen[digest]))
                refresh=collect
                lib.retro_set_video_refresh(refresh)
        with patch.object(a.CORE,"button",press),patch.object(ctypes,"CDLL",return_value=Tap()):
            run(*args,**kwargs)
    digest=r.sha(Path("test.sfc").read_bytes())
    with patch.object(t.lp.laurel.holly,"approach",return_value=plan),patch.object(a.CORE,"run",instrument if mode=="movie" else run):
        a.worker(digest,EVIDENCE/"trial/address.bin",forest_taps=t.lp.laurel.holly.enemy.PULSES)
    if mode=="movie":
        check([v[0]for v in timeline]==list(range(START,STOP)),"Missing video samples")
        Path("movie.json").write_text(json.dumps([v[1]for v in timeline]))
    Path("sha256.txt").write_text(digest)


def record(root,image,mode):
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with (root/"log").open("w") as log:
        subprocess.run([sys.executable,"-B","-m","tools.throne_pace",mode],cwd=root,stdout=log,
                       stderr=subprocess.STDOUT,check=True,timeout=120,
                       env=dict(os.environ,HOME=str(root),RS3_CORES=str(r.CORES),
                                PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
    check((root/"test.sfc").read_bytes()==image,"Changed preview")


SHA="ff4a87dee7e182278b7151e07e71654deb6bbd7ec30ba25ee3945282547f00a2"
BUTTONS=(("A",8),("B",0),("X",9),("Y",1),("Start",3))


def capture(root):
    import tempfile
    base=(EVIDENCE/"test.sfc").read_bytes()
    for label,image in zip("AB",(base,build(base))):
        directory=root/label
        record(directory,image,"movie")
        for control,key in BUTTONS:
            for style in ("tap","hold"):
                folder=directory/f"{control}-{style}"
                with tempfile.TemporaryDirectory(dir=root) as tmp:
                    case=Path(tmp)/"case"
                    record(case,image,f"{key}-{style}")
                    folder.mkdir()
                    for path in case.iterdir():
                        if path.name!="test.sfc":
                            path.rename(folder/path.name)


def inspect(root):
    from .grant_check import foreground
    def read(d,digest):
        rows=[v.split()for v in (d/"field.tsv").read_text().splitlines()]
        check((d/"sha256.txt").read_text()==digest and [int(v[0]) for v in rows]==list(range(t.ENTRY,t.END)),
              "Wrong pace recording")
        return rows
    results={}
    campaigns=[]
    base=(root/"A/test.sfc").read_bytes()
    check(build(base)==(root/"B/test.sfc").read_bytes() and r.sha(build(base))==SHA,"Wrong pace cartridge")
    for label,digest in zip("AB",(PARENT,SHA)):
        d=root/label
        rows=read(d,digest)
        campaigns.append(rows)
        waits=[]
        for pc in (*WAITS,0x5555bf):
            stamps=[int(v[0])for v in rows if int(v[5],16)==pc]
            check(stamps==list(range(stamps[0],stamps[-1]+1)),"Split timer")
            waits.append([stamps[0],len(stamps)])
        check(waits==([[72721,116],[72914,132],[73815,186]] if label=="A" else
                     [[72721,180],[72978,164],[73911,90]]),"Changed duration")
        frames=json.loads((d/"movie.json").read_text())
        check(len(frames)==STOP-START,"Wrong film length")
        for tick,key,i in ((72790,"khalid",7),(73025,"thomas",8)):
            check((d/f"frame{frames[tick-START]}.png").read_bytes()==(d/(key+".png")).read_bytes()
                  and foreground(d/(key+".png"))==foreground(EVIDENCE/"trial"/f"speech{i}.png"),"Changed exchange image")
        for button,_ in BUTTONS:
            for style in ("tap","hold"):
                changed=read(d/f"{button}-{style}",digest)
                check(all(u[:12]==v[:12] and u[13]==v[13] for u,v in zip(rows,changed)),
                      f"{button} {style} changed the script")
        results[label]=dict(sha256=digest,waits=waits,frames=len(frames),input_runs=2*len(BUTTONS))
    for before,after in zip(*campaigns):
        check(before[:5]==after[:5] and before[7]==after[7] and before[10:12]==after[10:12]
              and before[13]==after[13],"Changed map, party or RNG")
        if int(before[0])>=73911:
            check(before[:12]==after[:12],"Failed to align at the next tap")
    for shot in ("reward","after"):
        check((root/"A"/(shot+".png")).read_bytes()==(root/"B"/(shot+".png")).read_bytes(),"Wrong outcome")
    return results


def pack(root):
    """Lossless tile dictionary across both recordings, retaining all original frames."""
    from PIL import Image
    index={}
    streams=[]
    for label in "AB":
        folder=root/label
        tiles={}
        timeline=json.loads((folder/"movie.json").read_text())
        for key in sorted(set(timeline)):
            with Image.open(folder/f"frame{key}.png") as shot:
                check(shot.size==(256,224),"Wrong video size")
                raw=shot.convert("RGB").tobytes("raw","BGRX")
            pixels=[]
            for top in range(0,224*1024,16384):
                for left in range(0,1024,64):
                    tile=b"".join(raw[y:y+64] for y in range(top+left,top+left+16384,1024))
                    pixels.append(index.setdefault(tile,len(index)))
            tiles[key]=pixels
        previous=[-1]*224
        stream=[]
        for num in timeline:
            current=tiles[num]
            stream.append([v for i,k in enumerate(current)if previous[i]!=k for v in (i,k)])
            previous=current
        streams.append(stream)
    check(len(index)<65536,"Tile index overflow")
    height=(len(index)+31)//32*16
    width=32*16
    atlas=bytearray(width*height*4)
    for tile,k in index.items():
        origin=(k//32*width+k%32)*64
        for y in range(16):
            at=origin+y*width*4
            atlas[at:at+64]=tile[64*y:64*y+64]
    a.CORE.png(root/"atlas.png",atlas,width,height,width*4,1)
    return b64encode((root/"atlas.png").read_bytes()).decode(),streams


def write(root):
    report=inspect(root)
    atlas,streams=pack(root)
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Compare reading time</title>
<style>
body{background:#121d22;color:#f7f2ea;font:16px/1.45 system-ui;max-width:1090px;padding:1rem 3%;margin:auto}
h1{font:clamp(2rem,5vw,3rem) Georgia;margin:.4rem 0}h1,small,h2{color:#ffcf94}h2{margin:.5rem 0;font-size:1.18rem}
p{max-width:84ch;margin:.5rem 0}#panels{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin:.6rem 0}
canvas{display:block;width:100%;image-rendering:pixelated;background:black;border-radius:3px}
button,input{font:inherit;accent-color:#ffc683}button{cursor:pointer;padding:.45rem .86rem;color:#f7f2ea;border-radius:6px;border:1px solid #739092;background:#1b3036}
button[aria-pressed=true],#play{background:#ffcf94;color:#171c20;border-color:#ffcf94}
nav,.tools{display:flex;align-items:center;gap:.5rem;flex-wrap:wrap}
nav{padding-top:1rem}input{flex:auto;min-width:80px}output{font-variant-numeric:tabular-nums}
#panels[data-show=A] .b,#panels[data-show=B] .a{display:none}
#panels:not([data-show=both]){display:block;max-width:640px;margin:auto}
time{display:block;color:#cae9dd;margin:.3rem 0}
@media(max-width:650px){#panels{grid-template-columns:1fr;gap:.4em}button{font-size:.9rem}time{font-size:.85rem}}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B59 &nbsp; / &nbsp; READING TIME</small>
<h1>How long should the replies stay up?</h1>
<p>Both are real, silent Snes9x recordings from the same palace checkpoint. A keeps the original timers. B changes only the two automatic waits. The text and windows stay the same.</p>
<nav><button data-view="both" aria-pressed="true">Side by side</button><button data-view="A">A alone</button><button data-view="B">B alone</button></nav>
<div id="panels" data-show="both">
<section class="a"><h2>A · Original</h2><canvas width="256" height="224" id="A"></canvas>
<time>Khalid · 1.93 s &nbsp; / &nbsp; Thomas · 2.20 s</time></section>
<section class="b"><h2>B · More reading time</h2><canvas width="256" height="224" id="B"></canvas>
<time>Khalid · 3.00 s &nbsp; / &nbsp; Thomas · 2.73 s</time></section>
</div>
<div class="tools"><button id="play" disabled>Play</button><button id="reset">Restart</button>
<input id="scrub" type="range" min="0" max="531" value="0" aria-label="Replay position"><output id="clock"></output></div>
<p>Play each version separately to judge the pace. The times above measure how long each completed exchange waits before closing, at about 60 frames per second. The clip ends as the next speaker begins.</p>
<p>In 20 tests, tapping or holding A, B, X, Y or Start did not advance these replies early. B adds 1.60 seconds in total. Both versions reached the next manual pause before the same recorded button press.</p>
<script>
const atlas=new Image(),streams=STREAMS;
const frames=streams.map(changes=>{const tiles=new Uint16Array(224);return changes.map(diff=>{
 for(let i=0;i<diff.length;i+=2)tiles[diff[i]]=diff[i+1];return tiles.slice();});});
const $=id=>document.getElementById(id),panels=$('panels'),scrub=$('scrub'),play=$('play'),clock=$('clock');
const sheets=['A','B'].map(k=>$(k).getContext('2d'));
const total=frames[0].length;
let frame=0,start=0,request=0,running=false,ready=false;
function draw(n){
 if(!ready)return;
 frame=Math.min(n,total-1);
 sheets.forEach((ctx,j)=>{frames[j][frame].forEach((tile,i)=>{
   ctx.drawImage(atlas,tile%32*16,Math.floor(tile/32)*16,16,16,i%16*16,Math.floor(i/16)*16,16,16);});});
 scrub.value=frame;
 clock.textContent=(frame/60).toFixed(2)+' / '+((total-1)/60).toFixed(2)+' s';
}
function pause(){cancelAnimationFrame(request);running=false;play.textContent=frame>=total-1?'Replay':'Play';}
function next(time){
 if(!running)return;
 draw(Math.max(0,Math.floor((time-start)*60/1000)));
 if(frame>=total-1)pause();else request=requestAnimationFrame(next);
}
function begin(){
 if(!ready)return;
 if(frame>=total-1)draw(0);
 start=performance.now()-frame*1000/60;running=true;play.textContent='Pause';request=requestAnimationFrame(next);
}
play.onclick=()=>running?pause():begin();
$('reset').onclick=()=>{pause();draw(0);begin()};
scrub.oninput=()=>{draw(Number(scrub.value));pause()};
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{
 panels.dataset.show=b.dataset.view;
 document.querySelectorAll('[data-view]').forEach(o=>o.setAttribute('aria-pressed',o===b));
 pause();draw(0);begin();
});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
atlas.onload=()=>{ready=true;play.disabled=false;draw(0);};
atlas.src='data:image/png;base64,ATLAS';
</script></html>'''
    (root/"index.html").write_text(page.replace("STREAMS",json.dumps(streams,separators=(",",":"))).replace("ATLAS",atlas))
    (root/"measurements.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(sys.argv[1])
