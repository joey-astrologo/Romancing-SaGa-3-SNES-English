"""Private optional Sitrep trials. Preserve the original army entry."""
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import army_next as army, ash, name_entry
from .remaster import check

r=army.r
ROOT=r.WORK/"army-sitrep"
SOURCE=ash.ROOT/"base/test.sfc"
PARENT=ash.SHA
MANUAL="1251403933e9928928e8f59694cd34872f2edd5d5b7a417ed557fae82b087588"
CORE=army.CORE


def script(manual=False):
    info=army.compile_events(report=True)
    p=info["pause"]-army.REPORT
    check(p==84 and info["report"][p:p+2]==bytes.fromhex("2c24"),"Changed page break")
    if not manual:
        # Native 2B pauses for two display ticks per argument.
        body=info["report"]
        info["report"]=body[:p]+bytes((0x2b,120))+body[p+1:]
        info["report_end"]+=1
        info["bits"]={i+int(info["pause"]<i<army.SPEECH) for i in info["bits"]}
    return info


def build(base,*,manual=False):
    check(r.sha(base)==PARENT,"Expected Ash")
    info=script(manual)
    orig=army.assemble(army.compile_events())
    code=bytearray(army.assemble(info))
    check(code[0x5d:0x61]==bytes.fromhex("5c7a1cc0") and code[0x100:]==orig[0x100:]==base[0x533900:0x53399a],
          "Changed transfer or name reader")
    delay=name_entry.assemble("army_sitrep",defines=("Manual",) if manual else ())
    code[0x5d:0x61]=bytes.fromhex("5c803853")
    code[0x80:0x80+len(delay)]=delay
    check(base[0x533800:0x533900]==orig[:0x100] and base[0x533000:0x533400]==base[0x133000:0x133400]
          and not any(base[0x540600:0x540680]) and base[0x3c327d:0x3c32c7]==r.rom_bytes()[0x3c327d:0x3c32c7],
          "Occupied report space")
    out=bytearray(base)
    out[0x3c3286:0x3c3288]=bytes.fromhex("4f5c")
    out[0x533800:0x533900]=code[:0x100]
    out[army.REPORT:info["report_end"]]=info["report"]
    for pc in info["bits"]:
        if pc<army.SPEECH:
            byte,bit=divmod(pc-0x530000,8)
            check(0x600<=byte<0x680 and 0x50<=out[pc]<=0x5f,"Invalid report marker")
            out[0x540000+byte]|=1<<bit
    return army.prev.inventory_heading.checksum(out)


AUTO="b7ec589fa7a434738156acef33fede8bb3cbf4388c5b1c1e87861c49dd02f78d"
# Video hashes cover every rendered scanline from combat entry into Loanne.
START=40376
STOP=50276
EXTRA=(0xd6,0xd9,0xe460,0xe46a,0xe474)


def worker(digest,press):
    """Run the existing cold route and record additional combat samples."""
    keys=army.inputs
    run=CORE.run
    library=ctypes.CDLL(str(r.CORES/"snes9x_libretro.dylib"))
    library.retro_get_memory_data.restype=ctypes.c_void_p
    refresh=None
    now=0
    def schedule(*_args,**_kwargs):
        moves,shots=keys(False)
        if press:
            moves[press-army.FIRST:press-army.FIRST+5]=[CORE.A]*5
        if digest!=PARENT:
            shots[39523]="report"
            del shots[39664]
            shots[39914]="second"
        return moves,shots
    def instrument(*args,**kwargs):
        original=CORE.button
        screenshot=CORE.png
        def png(path,data,w,h,pitch,fmt):
            check(fmt in (0,2),"Expected 16-bit video")
            screenshot(path,data,w,h,pitch,fmt)
        def buttons(frame,route):
            nonlocal now
            now=frame
            return original(frame,route)
        class VideoTap:
            def __getattr__(self,name):
                return getattr(library,name)
            def retro_set_video_refresh(self,callback):
                nonlocal refresh
                @type(callback)
                def listen(ptr,w,h,pitch):
                    callback(ptr,w,h,pitch)
                    if START<=now<=STOP:
                        raw=ctypes.string_at(ptr,pitch*h)
                        pixels=b"".join(raw[y*pitch:y*pitch+2*w] for y in range(h))
                        mem=bytearray(ctypes.string_at(library.retro_get_memory_data(2),0x20000))
                        value=bytes(mem[i] for i in EXTRA).hex()
                        for i in EXTRA:
                            mem[i]=0
                        ledger.write(f"{now} {w} {h} {r.sha(pixels)} {r.sha(mem)} {value}\n")
                refresh=listen
                library.retro_set_video_refresh(refresh)
        with open("army.tsv","w") as ledger,patch.object(CORE,"button",buttons),patch.object(CORE,"png",png),patch.object(ctypes,"CDLL",return_value=VideoTap()):
            run(*args,**kwargs)
    with patch.object(army,"inputs",schedule),patch.object(CORE,"run",instrument):
        army.worker(digest,False)


def capture(folder,image,press=0):
    digest=r.sha(image)
    check(digest in (PARENT,AUTO,MANUAL),"Wrong Sitrep image")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.army_sitrep",digest,str(press)],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=240,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Cartridge changed")
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".png",".json"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(digest)
    (folder/"press.txt").write_text(str(press))


# Assisted comparison. The state is made by the controller route before 85D.
CHECKPOINT=39480
EDGE_END=43000
PULSES=(0,39514,39526,39525)
STATE="4d6afddb26baf3e02c2f7f3775d2d980c0f7cb45e1f0f1df61119762b7653d12"


def edge_worker(digest,path,create=False):
    lib=ctypes.CDLL(str(r.CORES/"snes9x_libretro.dylib"))
    lib.retro_serialize_size.restype=ctypes.c_size_t
    lib.retro_get_memory_data.restype=ctypes.c_void_p
    for fn in (lib.retro_serialize,lib.retro_unserialize):
        fn.argtypes=(ctypes.c_void_p,ctypes.c_size_t)
        fn.restype=ctypes.c_bool
    image=Path("test.sfc").read_bytes()
    check(r.sha(image)==digest,"Wrong probe image")
    run=CORE.run
    def instrument(*args,**kwargs):
        button=CORE.button
        state=None
        if create:
            shots={1:"boot",CHECKPOINT:"before"}
        else:
            payload=path.read_bytes()
            check(r.sha(payload)==STATE,"Unknown camp checkpoint")
            state=ctypes.create_string_buffer(payload,len(payload))
            shots={1:"boot"}
            shots[1+len(PULSES)*(EDGE_END-CHECKPOINT+1)]="defense-39525"
        keys=army.inputs()[0]
        def command(frame,hero):
            if create:
                if frame==CHECKPOINT:
                    buf=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(buf,len(buf)),"Checkpoint failure")
                    path.write_bytes(buf.raw)
                return button(frame,hero)
            if frame==1:
                return None
            idx,step=divmod(frame-2,EDGE_END-CHECKPOINT+1)
            t=step+CHECKPOINT
            if not step:
                check(lib.retro_unserialize(state,len(state)),"Could not restore Ash checkpoint")
            mem=lib.retro_get_memory_data(2)
            def read(p,k):
                return ctypes.string_at(mem+p,k).hex()
            press=PULSES[idx]
            if t>=START:
                log.write(f"{press} {t-1} {read(0x361,2)} {read(0xf30d,1)} {r.sha(ctypes.string_at(mem+0x10000,0x10000))}\n")
            return CORE.A if press<=t<press+5 else keys[t-army.FIRST]
        with open("edge.tsv","w") as log,patch.object(CORE,"button",command),patch.object(CORE,"natural_shots",return_value=shots):
            run(*args,**kwargs)
    with patch.object(CORE,"run",instrument):
        army.worker(digest,False)


def edges(folder,base,*,checkpoint=None):
    check(r.sha(base)==PARENT,"Expected Ash")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    def record(label,cart,state,create=False):
        target=folder/label
        target.mkdir()
        with tempfile.TemporaryDirectory(dir=target) as tmp:
            path=Path(tmp)/"test.sfc"
            path.write_bytes(cart)
            with (target/"log").open("w") as log:
                subprocess.run([sys.executable,"-B","-m","tools.army_sitrep",r.sha(cart),"edge",state,str(int(create))],
                               cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=160,
                               env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                        PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
            check(path.read_bytes()==cart,"Changed probe cartridge")
            for f in path.parent.iterdir():
                if f.suffix in (".tsv",".png",".json"):
                    f.rename(target/f.name)
        (target/"sha256.txt").write_text(r.sha(cart))
    if checkpoint is None:
        checkpoint=folder/"checkpoint.bin"
        record("boot",base,checkpoint,True)
    for label,cart in (("control",base),("trial",build(base)),("manual",build(base,manual=True))):
        record(label,cart,checkpoint)


def probes(folder,image):
    from . import aspen_expansion
    check(r.sha(image)==AUTO,"Wrong report image")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        # Use the Loanne CPU probe with the new report end one byte later.
        fixture=(r.TEST/"army_next.lua").read_text()
        check(fixture.count("0x3118")==1,"Changed report fixture")
        (Path(tmp)/"army_next.lua").write_text(fixture.replace("0x3118","0x3119"))
        with patch.object(army,"SHA",AUTO),patch.object(r,"TEST",Path(tmp).resolve()):
            army.guard_probe(folder/"guard",image)
    aspen_expansion.marker_probe(folder/"markers53",image,arrival=True)


def read_edges(folder):
    # Independent input probes from a shared, pre-Sitrep Snes9x state.
    def read(label,digest):
        here=folder/label
        check((here/"sha256.txt").read_text()==digest,"Wrong probe cartridge")
        rows=[s.split() for s in (here/"edge.tsv").read_text().splitlines()]
        check([(int(v[0]),int(v[1])) for v in rows]==[(press,t) for press in PULSES for t in range(START-1,EDGE_END)],
              "Incomplete timing probe")
        return rows
    control=read("control",PARENT)
    result={}
    for label,digest,expected in (("trial",AUTO,(None,None,42604,42604)),
                                  ("manual",MANUAL,(40401,42604,42636,None))):
        trial=read(label,digest)
        reports={}
        for press,first in zip(PULSES,expected):
            pairs=[(x,y) for x,y in zip(control,trial) if int(x[0])==press]
            diffs=[next((int(x[1]) for x,y in pairs if x[j]!=y[j]),None) for j in (2,3,4)]
            check(diffs[1]==first and (first is not None or not any(diffs)),"Changed army diagnostic")
            reports[str(press)]=dict(first_0361=diffs[0],first_f30d=diffs[1],first_7f=diffs[2])
        same=(folder/"control/defense-39525.png").read_bytes()==(folder/label/"defense-39525.png").read_bytes()
        check(same==(label=="manual"),"Changed 39,525 defense frame")
        result[label]=reports
    return result


def verify_pair(folder):
    from itertools import groupby
    old,ram0,shots0=army.read(folder/"control",PARENT)
    new,ram1,shots1=army.read(folder/"trial",AUTO)
    check(all((folder/c/"press.txt").read_text()=="0" for c in ("control","trial")),"Extra button press")
    check(all(a[:5]==b[:5] and a[7:]==b[7:] for a,b in zip(old,new)) and
          [int(a[0]) for a,b in zip(old,new) if a!=b]==list(range(39489,40044)),
          "Different field results or unexpected transfer")
    check(ram0[:7559]==ram1[:7559] and ram0[7558][0]=="39488","Different pre-report WRAM")
    for tick,event,pc in ((39486,"85D","FC327D"),(39489,"85D","533000"),(39510,"85D","533054"),
                          (39754,"85D","533057"),(39802,"85D","533119"),(39918,"85D","533119"),
                          (40044,"AAC","532001"),(40375,"85D","FC327D"),(40376,"85C","FC31D8"),
                          (50277,"B4B","533402"),(50997,"B49","533480")):
        v=new[tick-2500]
        check((int(v[0]),v[1],v[5])==(tick,event,pc),"Unexpected timing at "+str(tick))
    expected=sorted(i for i in script()["bits"] if i<army.SPEECH)
    check(len(expected)==59 and [int(p,16) for p,g in groupby(v[5] for v in new) if int(p,16) in expected]==expected,
          "Missed or repeated report block")
    check(shots0["39664"]==shots1["39523"]=="report" and shots1["39914"]=="second" and
          len(shots0)==16 and len(shots1)==17,"Incomplete screenshots")
    for t,name in shots0.items():
        if name!="report":
            check(shots1[t]==name and (folder/"control"/(name+".png")).read_bytes()==
                  (folder/"trial"/(name+".png")).read_bytes(),"Changed screen "+name)
    logs=[]
    for side in ("control","trial"):
        rows=[v.split() for v in (folder/side/"army.tsv").read_text().splitlines()]
        check([int(v[0]) for v in rows]==list(range(START,STOP+1)) and
              all(v[1:3]==["256","224"] and len(v[3])==len(v[4])==64 and len(v[5])==10 for v in rows),
              "Missing battle frames")
        logs.append(rows)
    compare=list(zip(*logs))
    check(all(a[:4]==b[:4] for a,b in compare),"Changed army pixels")
    transition=[int(a[0]) for a,b in compare if a[4]!=b[4]]
    check(transition==[*range(40379,40383),*range(49960,49966)],"Different masked RAM")
    check(all(a[5]=="2b04020504" and b[5]=="2ab5030605" for a,b in compare if 40383<=int(a[0])<=49958),
          "Unexpected scratch or field timers during combat")
    return dict(frames=len(old),screens=15,pixels=army.panels(folder/"trial",False),combat_video=len(compare),
                memory_exceptions=[hex(x) for x in EXTRA],transition=transition,advance=39918,idle=50997)


def verify(folder,base,image):
    check(image==build(base) and r.sha(image)==AUTO and r.sha(build(base,manual=True))==MANUAL,
          "Unexpected Ash overlay")
    for sub in ("markers53","guard"):
        check((folder/sub/"sha256.txt").read_text().strip()==AUTO,"Unrelated probe images")
    paths=(folder/"guard/paths.txt").read_text().splitlines()
    expected=[]
    for tag in ("radom","victory","report"):
        expected.extend("sinon" if b==0x53 else tag if b==0xfc else "stock" for b in range(256))
        expected.extend(["stock"]*16)
    check(paths==expected,"Earlier or unmatched dispatch changed")
    mask={0x530000+8*i+j for i,x in enumerate(base[0x540000:0x541000]) for j in range(8) if x&(1<<j)}
    mask|=script()["bits"]
    samples=bytes(49 if 0x530000+i-1 in mask else 48 for i in range(65536))+b"0"*(65536+3*32769)
    check(len(mask)==1345 and (folder/"markers53/routes.bin").read_bytes()==samples,"Wrong marker table")
    return dict(parent=PARENT,automatic=AUTO,manual=MANUAL,guards=len(paths),markers=len(mask),
                samples=len(samples),natural=verify_pair(folder),assisted=read_edges(folder/"edges"))


def replay(folder,base,image):
    check(image==build(base),"Wrong Sitrep")
    capture(folder/"control",base)
    capture(folder/"trial",image)
    edges(folder/"edges",base)
    probes(folder,image)


def gallery(folder):
    from base64 import b64encode
    pages=['''<!doctype html><html lang=en><meta charset="utf-8">
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Godwin’s forces · Sitrep experiment</title>
<style>body{max-width:1070px;margin:auto;padding:1.5rem 3%;background:#121c27;color:#fff8ed;font:17px/1.5 system-ui}
b,h1,h2,a{color:#ffda88}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(350px,100%),1fr));gap:1rem}
p{max-width:76ch}figure{margin:0}figcaption{color:#d8e9ff}img{width:100%;image-rendering:pixelated}
aside{padding:.1rem 1rem 1rem;border-left:4px solid #ff9281;background:#30232b}</style>
<h1>Godwin’s forces · optional Sitrep</h1>
<p><b>Private timing experiment.</b> Both English pages use the Steam text. The first page stays up for about four seconds. The second waits for the same button press that closes the Japanese report.</p>
<h2>Controller replay from power-on</h2><section>''']
    def frame(sub,name,label):
        image=b64encode((folder/sub/(name+".png")).read_bytes()).decode()
        pages.append(f'<figure><figcaption>{label}</figcaption><img alt="{label}" src="data:image/png;base64,{image}"></figure>')
    frame("control","report","Ash · Japanese Sitrep")
    frame("trial","report","Timed page · frame 39,523")
    frame("trial","second","Waiting for A · frame 39,914")
    pages.append('''</section><h2>The standard route matches</h2><p>All 9,901 frames from battle entry to Loanne’s first speaker match. Both armies received the same orders on the same frames.</p><section>''')
    for key,caption in (("defense","Defend"),("attack","Godwin’s troops retreat")):
        frame("control",key,"Ash · "+caption)
        frame("trial",key,"Timed · "+caption)
    pages.append('''</section><aside><h2>Why the trial stays separate</h2>
<p>These two runs restored one checkpoint before opening the report. Both include an additional five-frame press of A starting at 39,525. Look at the soldiers below the menu. The troops now occupy different positions on frame 43,000.</p><section>''')
    frame("edges/control","defense-39525","Ash · additional A press")
    frame("edges/trial","defense-39525","Timed · additional A press")
    return "".join(pages)+'</section></aside><p><a href="results.json">Controller and checkpoint measurements</a></p></html>'


def write(folder,base,image):
    result=verify(folder,base,image)
    (folder/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (folder/"index.html").write_text(gallery(folder))
    return result


if __name__=="__main__":
    if sys.argv[2]=="edge":
        edge_worker(sys.argv[1],Path(sys.argv[3]),bool(int(sys.argv[4])))
    else:
        worker(sys.argv[1],int(sys.argv[2]))
