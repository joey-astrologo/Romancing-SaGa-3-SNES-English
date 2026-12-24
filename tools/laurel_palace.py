"""Run the Larch throne scene after Laurel's Caldawing and palace changes."""
import ctypes
import json
from itertools import zip_longest
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zlib

from . import larch_palace as p, laurel
from .remaster import check


r=p.r
a=p.a
ROOT=r.WORK/"laurel-palace"
SOURCE=laurel.ROOT/"clean/test.sfc"
PARENT=laurel.SHA
SHA="72f051fe0dbe5e02c8f1cc6cff0d9067823522d0fd48ec538d5780491227b3b5"
AREAS=((p.SLOT,p.SLOT+5),(0x534627,0x53462b),(p.START,0x536b93),(0x537000,0x537083),
       (0x537100,0x537130),(0x537200,0x537680),(0x540d00,0x540d73))


def build(base):
    check(r.sha(base)==PARENT,"Expected Laurel")
    old=p.SOURCE.read_bytes()
    scene=p.build(old)
    check(r.sha(scene)==p.SHA,"Changed Larch scene")
    out=bytearray(base)
    p.larch.juniper_merge.overlay(out,old,scene,AREAS)
    return a.army.prev.inventory_heading.checksum(out)


EARLIER=2668
FIGHT=p.FIGHT-EARLIER
RESULT=71860
END=72681
approach=laurel.holly.approach


def actions(translated):
    keys,shots,start=approach()
    tail,late,_=p.actions(translated)
    check(len(keys)==66035-a.FIRST-EARLIER,"Unexpected approach")
    keys.extend(tail[66035-a.FIRST:68030-a.FIRST])
    shots={k:v for k,v in shots.items() if v!="idle"}
    shots.update({k-EARLIER:v for k,v in late.items() if 66030<k<68030})
    # The shorter approach leaves Khalid on the last technique.
    # Select Mikhail's second and Katarina's last command.
    commands={4:a.CORE.DOWN,8:a.CORE.UP}
    for i in range(185):
        keys.extend([commands.get(i,a.CORE.A)]*5+[None]*35)
    for i,name in ((0,"khalid"),(4,"mikhail"),(8,"katarina"),(22,"strike"),
                   (69,"counter"),(182,"after")):
        shots[65362+40*i+39]=name
    return keys,shots,start


def worker(digest,checkpoint=None):
    lib=a.library()
    run=a.CORE.run
    refresh=None
    now=0
    def record(*args,**kwargs):
        button=a.CORE.button
        def press(t,hero):
            nonlocal now
            now=t+(60341 if checkpoint else 0)
            if checkpoint and FIGHT-2<=now<=FIGHT+100:
                mem=ctypes.string_at(lib.retro_get_memory_data(2),0x20000)
                for i in (0x22a0,0x2a25,0x2c09):
                    memory_points.write(f"{now} {i:04X} {mem[i]}\n")
            return button(t,hero)
        class Tap:
            def __getattr__(self,name):
                return getattr(lib,name)
            def retro_set_video_refresh(self,callback):
                nonlocal refresh
                previous=0
                @type(callback)
                def collect(ptr,w,h,pitch):
                    nonlocal previous
                    callback(ptr,w,h,pitch)
                    if ptr and FIGHT<=now<=RESULT:
                        raw=ctypes.string_at(ptr,pitch*h)
                        pixels=b"".join(raw[y*pitch:y*pitch+2*w] for y in range(h))
                        memory=ctypes.string_at(lib.retro_get_memory_data(2),0x20000)
                        combat=memory[0x2000:0xb000]+memory[0xf000:0xf500]
                        current=int.from_bytes(combat,"little")
                        states.write(pack.compress((current^previous).to_bytes(len(combat),"little")))
                        previous=current
                        ledger.write(f"{now} {w} {h} {r.sha(pixels)} {r.sha(combat)} "
                                     f"{r.sha(memory[0x10000:])}\n")
                refresh=collect
                lib.retro_set_video_refresh(refresh)
        pack=zlib.compressobj(level=1)
        with open("points.tsv","w") as memory_points,open("boss.tsv","w") as ledger,open("boss.z","wb") as states,patch.object(a.CORE,"button",press), \
             patch.object(ctypes,"CDLL",return_value=Tap()):
            run(*args,**kwargs)
            states.write(pack.flush())
    with patch.object(laurel.holly,"approach",lambda:actions(digest!=PARENT)),patch.object(a.CORE,"run",record):
        a.worker(digest,checkpoint,forest_taps=laurel.holly.enemy.PULSES)


def capture(folder,image,*,candidate=None,checkpoint=None):
    folder=folder.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    digest=r.sha(image)
    check(digest in (PARENT,candidate or SHA),"Wrong Laurel image")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.laurel_palace",digest]
            if checkpoint:
                args.append(str(checkpoint.resolve()))
            subprocess.run(args,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=300,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".json",".png",".bin",".z"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(digest)


def frames(folder):
    """Undo the delta compression and check every byte against the recorded digest."""
    rows=[s.split() for s in (folder/"boss.tsv").read_text().splitlines()]
    check([int(v[0]) for v in rows]==list(range(FIGHT,RESULT+1)) and
          all(v[1:3]==["256","224"] and len(v)==6 and all(len(bytes.fromhex(d))==32 for d in v[3:])
              for v in rows),"Missing throne battle samples")
    stream=zlib.decompressobj()
    packed=(folder/"boss.z").read_bytes()
    previous=0
    stride=0x9500
    for row in rows:
        delta=stream.decompress(packed,stride)
        packed=stream.unconsumed_tail
        check(len(delta)==stride,"Truncated combat state")
        previous^=int.from_bytes(delta,"little")
        raw=previous.to_bytes(stride,"little")
        check(r.sha(raw)==row[4],"Unexpected battle hash")
        yield row,raw
    check(stream.eof and not packed and not stream.unused_data,"Unexpected trailing state")


def battle(root):
    """Resolve each differing video callback to changed addresses and neighboring values."""
    differences=[]
    previous=None
    pending=[]
    for (left,before),(right,after) in zip_longest(frames(root/"control"),frames(root/"trial")):
        check(left[:4]==right[:4] and left[5]==right[5],"Changed picture or bank 7F at "+left[0])
        check(before[0x9000:]==after[0x9000:],"Changed party at "+left[0])
        for record in pending:
            addr=int(record["at"],16)-0x2000
            record["next"]=[before[addr],after[addr]]
        pending=[]
        if before!=after:
            for i,(u,v) in enumerate(zip(before,after)):
                if u!=v:
                    prior=None if previous is None else [previous[0][i],previous[1][i]]
                    pending.append(dict(frame=int(left[0]),at=f"{0x2000+i:04X}",prior=prior,
                                        values=[u,v],next=None))
            differences.extend(pending)
        previous=before,after
    return differences


def read(folder,digest):
    check((folder/"sha256.txt").read_text()==digest,"Wrong Laurel recording")
    info=json.loads((folder/"core.json").read_text())
    rows=[s.split() for s in (folder/"field.tsv").read_text().splitlines()]
    check(info["core"]=="Snes9x" and info["frames"]==END and info["route"]=="khalid" and
          [int(v[0]) for v in rows]==list(range(51629,END)) and all(len(v)==14 for v in rows),
          "Incomplete palace route")
    return rows,info["captures"]


def stops(rows,shots,info=None):
    """Align the clock with Larch to check the same input and name conditions."""
    original=[[str(int(v[0])+EARLIER),*v[1:]] for v in rows]
    result=p.stops(original,{str(int(t)+EARLIER):v for t,v in shots.items()},info)
    return dict(waits=[[lo-EARLIER,hi-EARLIER] for lo,hi in result["waits"]],
                live=[t-EARLIER for t in result["live"]])


def verify_pair(root,*,candidate=SHA):
    info=p.compile_event()
    before,oldshots=read(root/"control",PARENT)
    after,newshots=read(root/"trial",candidate)
    for name in ("trace.tsv","battle.tsv","entry.bin"):
        check((root/"control"/name).read_bytes()==(root/"trial"/name).read_bytes(),"Earlier campaign changed")
    for frame,label in oldshots.items():
        if not label.startswith("throne"):
            check(newshots[frame]==label and (root/"trial"/(label+".png")).read_bytes()==
                  (root/"control"/(label+".png")).read_bytes(),"Changed surrounding screen "+label)
    start=66328-EARLIER
    first=start-51629
    check(before[:first]==after[:first] and all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12]
          and u[13]==v[13] for u,v in zip(before,after)),"Changed field state, party or RNG cursor")
    check([int(v[0]) for v in after if v[1]=="B45"]==[54553,58633,60013,RESULT],"Changed fight returns")
    for t,event,scene,pc in ((60471,"860","050",0x534002),(62816,"B49","04C",0x53420f),
                             (start,"861","04F",p.START+1),(start+5,"B4A","04F",0xfcc905),
                             (FIGHT,"B4A","04F",info["moved"][0xfc3581]),(RESULT,"B45","04F",0xfcc890),
                             (RESULT+19,"B42","04F",0xfcc81a),(RESULT+42,"B59","04F",0x436000)):
        row=after[t-51629]
        check(row[1:3]==[event,scene] and int(row[5],16)==pc,f"Changed route at {t}")
    check([pc for pc,_ in p.groupby(int(row[5],16) for row in after[first:]) if pc in info["bits"]]
          ==info["bits"],"Changed glyph order")
    diffs=battle(root)
    return dict(field=len(after),identical_wram=first,control=stops(before[first:],oldshots),
                trial=stops(after[first:],newshots,info),pixels=p.panels(root/"trial"),
                boss=RESULT-FIGHT+1,summary=diagnose(diffs),differences=diffs)


def diagnose(rows):
    """Track matched byte values around individual video refresh differences."""
    check(len(rows)==85 and len({v["frame"] for v in rows})==29 and
          r.sha(json.dumps(rows).encode())=="4b86478f71fb01adbcc3412301f17bf4c87f7198addd6d4e68b2c169e818333c",
          "Unexpected battle memory differences")
    extra=[]
    for v in rows:
        old,new=v["prior"],v["next"]
        check(new and new[0]==new[1] and (old is None or old[0]==old[1]),"Persistent battle difference")
        if not old or set(v["values"])!={old[0],new[0]}:
            extra.append((v["frame"],v["at"]))
    check(extra==[(65177,"22A0"),(65258,"2A25"),(65259,"2C09")],"Changed exceptional samples")
    return dict(frames=len({v["frame"] for v in rows}),bytes=len(rows),adjacent=len(rows)-len(extra))


def checkpoints(root,rows):
    reads=[]
    for label in ("control","trial"):
        base=root/label
        extra=root/"samples"/label
        for name in ("sha256.txt","boss.tsv","boss.z"):
            check((base/name).read_bytes()==(extra/name).read_bytes(),"Checkpoint diverged from cold replay")
        points={(int(t),at):int(value) for t,at,value in
                (line.split() for line in (extra/"points.tsv").read_text().splitlines())}
        check(len(points)==309,"Missing pre-frame samples")
        reads.append(points)
    out=[]
    for t,at in ((65177,"22A0"),(65258,"2A25"),(65259,"2C09")):
        values=[[d[t+i,at] for d in reads] for i in range(3)]
        sample=next(r for r in rows if r["frame"]==t and r["at"]==at)
        check(values[0][0]==values[0][1] and values[1]==sample["values"] and values[2]==sample["next"],
              "Unstable boundary value")
        out.append(dict(frame=t,at=at,initial=values[0][0],before=values[1][0],after=values[1][1],settled=values[2][0]))
    return out


def replay(root,base,image):
    from . import aspen_expansion
    check(image==build(base) and r.sha(image)==SHA,"Wrong Laurel image")
    for label,cart in (("control",base),("trial",image)):
        capture(root/label,cart)
        capture(root/"samples"/label,cart,checkpoint=root/label/"entry.bin")
    a.directory_trial.sweep(root,image,[],direct=True)
    aspen_expansion.marker_probe(root/"markers53",image,arrival=True)


def verify(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Wrong Laurel image")
    for sub in ("selector","markers53"):
        check((root/sub/"sha256.txt").read_text().strip()==SHA,"Wrong probe")
    expected=[]
    for n,_,lo,hi in a.sfc.event_ranges(r.rom_bytes()):
        first,bank,last=a.event_direct.SLOT.unpack_from(image,a.directory_trial.TABLE+n*5)
        if not bank:
            first,bank,last=lo&65535,0xc0+(lo>>16),hi&65535
        expected.append(f"{n:03X}\t{bank:02X}\t{first:04X}\t{last:04X}\t1")
    check(len(expected)==3072 and (root/"selector/lookups.tsv").read_text().splitlines()==expected,
          "Unexpected event lookup")
    bits={0x530000+8*i+j for i,x in enumerate(base[0x540000:0x541000]) for j in range(8) if x&(1<<j)}
    markers=bits|set(p.compile_event()["bits"])
    samples=bytes(49 if 0x530000+i-1 in markers else 48 for i in range(65536))+b"0"*(65536+3*32769)
    check(len(bits)==1499 and len(markers)==1662 and (root/"markers53/routes.bin").read_bytes()==samples,
          "Wrong glyph routing")
    campaign=verify_pair(root)
    return dict(parent=PARENT,sha256=SHA,slots=len(expected),markers=len(markers),samples=len(samples),
                campaign=campaign,boundaries=checkpoints(root,campaign["differences"]))


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    body=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Laurel · Loanne throne room</title>
<style>
body{background:#151d22;color:#f6f3e9;font:17px/1.55 system-ui;margin:auto;padding:2rem 4%;max-width:1100px}
h1,h2,small,a{color:#f6cb86}h1{font:clamp(2rem,6vw,4rem) Georgia;margin:.5rem 0}
p{max-width:80ch}figure{margin:0}nav{display:flex;gap:1em;flex-wrap:wrap}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:1.3rem}
img{display:block;width:100%;image-rendering:pixelated}figcaption{padding:.5rem 0 1rem}
h2{margin-top:2em;border-top:1px solid #597577;padding-top:1em}
table{border-collapse:collapse}th,td{padding:.5rem 1rem;text-align:left;border-bottom:1px solid #597577}
</style><small>LAUREL &nbsp; / &nbsp; PRIVATE TRIAL &nbsp; / &nbsp; EVENT 861</small>
<h1>Loanne throne room</h1>
<p>Khalid, Mikhail and Katarina approach the throne. Both recordings begin at power-on and follow the same path from the forest. The English script adds one pause in the first speech.</p>
<nav><a href="#talk">Dialogue</a><a href="#boss">Battle</a><a href="#memory">Memory checks</a><a href="results.json">Results</a></nav>
<h2 id="talk">The confrontation</h2>
<p>The captions give only the new words. Earlier rows sometimes stay visible in either window.</p>''']
    def panel(folder,key,caption):
        data=b64encode((root/folder/(key+".png")).read_bytes()).decode()
        body.append(f'<figure><img alt="{escape(caption)}" src="data:image/png;base64,{data}">'
                    f'<figcaption>{escape(caption)}</figcaption></figure>')
    index=0
    for line,pages in p.PAGES.items():
        body.append(f"<h3>Steam line {line}</h3>")
        for rows in pages:
            index+=1
            body.append("<section>")
            if index==2:
                panel("control","throne3","Japanese · both halves of the next sentence")
            else:
                panel("control",f"throne{index}",f"Japanese · frame {p.TAPS[index-1]-EARLIER-12:,}")
            panel("trial",f"throne{index}",("Extra pause · " if index==2 else "")+" ".join(rows))
            body.append("</section>")
    body.append('''<h2 id="boss">From the challenge to victory</h2>
<p>All 6,684 displayed battle frames match between the recordings. The players choose the same techniques and reach the victory branch on frame 71,860. Some command labels remain in Japanese.</p><section>''')
    for key,label in (("entry","Approach"),("khalid","Khalid"),("mikhail","Mikhail"),
                      ("katarina","Katarina"),("counter","Attack"),("after","Next scene")):
        panel("trial",key,label)
    body.append('''</section><h2 id="memory">Memory checks</h2>
<p>During 29 frames, 85 byte samples in bank 7E differed. Every address agreed again on the next frame.
In 82 cases one recording already showed the next value while the other still held the previous value.
A second replay confirmed these three remaining cases. Values are hexadecimal.</p>
<table><tr><th>Frame</th><th>Address</th><th>Previous</th><th>Japanese</th><th>English</th><th>Next</th></tr>''')
    for x in report["boundaries"]:
        body.append(f'<tr><td>{x["frame"]:,}</td><td>7E:{x["at"]}</td>'+
                    ''.join(f'<td>{x[k]:02X}</td>'for k in ("initial","before","after","settled"))+'</tr>')
    return "".join(body)+'</table><p>The rendered battle, bank 7F, party data and outcome agree. The exact cause of the intermediate values is unresolved.</p></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,report))
    return report


if __name__=="__main__":
    worker(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else None)
