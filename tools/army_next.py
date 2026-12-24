"""Khalid's second Sitrep and return to Loanne after the Godwin battle."""
from contextlib import closing
import ctypes
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import army_radom as prev, army_orders, batch, cartridge, name_window, pine_radom, regression as r, sfc
from .remaster import check

ROOT=r.WORK/"army-next"
PARENT=pine_radom.SHA
FIRST=39030
LAST=FIRST+12600
SOURCE="12c6b04273d197aac4d7ddeee83a74412a3bb50fd2796d3cb11c54e995f81e1f"
REPORT=0x533000
SPEECH=0x533400
CORE=prev.CORE


SHA="3dbb19bf94d0f71a916c49f449cc878620c3ca61f433ff6c1e75272699c30aa4"
DIAGNOSTIC="7c3dff1097748398a29f473bf92352df2c74f6e6fbd8aa5e734bab7f06573400"


def inputs(report=False,*,early=False):
    moves=[]
    shots={2500:"early",prev.FIRST+1275:"goblins",FIRST-1:"camp"}
    def add(key,n,label=None):
        moves.extend([key]*n)
        if label:
            shots[FIRST+len(moves)-4]=label
    def pulse(hold,wait,key=CORE.A,label=None):
        add(key,hold)
        add(None,wait,label)
    add(CORE.DOWN,40)
    add(CORE.RIGHT,26)
    pulse(8,170,label="orders")
    pulse(8,140)
    pulse(4,25,CORE.DOWN)
    pulse(4,25,CORE.DOWN,"sitrep")
    if early:
        pulse(8,37,label="report" if report else None)
        pulse(5,388,label="second" if report else "report")
    else:
        pulse(8,180,label="report")
        pulse(5,245,CORE.A if report else None,"second" if report else None)
    pulse(5,120)
    pulse(8,170)
    pulse(8,140,label="battle")
    pulse(5,1200,label="formation")
    pulse(5,300)
    pulse(5,360)
    pulse(5,600)
    pulse(5,100)
    pulse(5,20,CORE.DOWN)
    pulse(5,20,CORE.DOWN,"defense")
    pulse(5,2200,label="line")
    pulse(5,90)
    pulse(5,30,CORE.DOWN,"charge")
    pulse(5,2100,label="attack")
    add(None,2400,"victory")
    for _ in range(4):
        pulse(5,350)
    add(None,LAST-FIRST+1-len(moves))
    shots[LAST]="end"
    return moves,shots


def worker(digest,early):
    keys,_=army_orders.controls("battle")
    moves,shots=inputs(digest==DIAGNOSTIC,early=early)
    original=CORE.opening_state
    ram=None
    seen=set()
    cart=Path("test.sfc").read_bytes()
    check(r.sha(cart)==digest,"Wrong replay ROM")
    def sample(p):
        nonlocal ram
        ram=p
        return original(p)
    def button(t,hero):
        if ram:
            def read(addr,n=2):
                return int.from_bytes(ctypes.string_at(ram+addr,n),"little")
            if early and t in (39930,40044,40300,40800,41125,41500,41700,42200,42636,42800):
                Path(f"{t}.ram").write_bytes(ctypes.string_at(ram,0x20000))
            pc=read(0x78,3)
            trace.write(f"{t-1} {read(0xd51b):03X} {read(0xd0a7):03X} {read(0xd9aa)} {read(0xd9ac)} "
                        f"{pc:06X} {read(0x7b):04X} {read(0x76,1)} {read(0x77,1)} "
                        f"{ctypes.string_at(ram+0xd56d,8).hex()} {read(0x914)} {r.sha(ctypes.string_at(ram+0xf000,0x500))}\n")
            if 30137<=t-1<=37235 or t>=FIRST:
                battle.write(f"{t-1} {r.sha(ctypes.string_at(ram,0x20000))}\n")
            if (SPEECH<=pc<0x533800 or pc in (0xfc3256,0xfc325b)) and pc not in seen:
                if cart[pc if pc<0x800000 else pc-0xc00000]==0x2c:
                    seen.add(pc)
                    shots[t+11]=f"speech{len(seen)}"
        if t<army_orders.FIRST:
            return None if 7020<=t<7320 else prev.forest.inputs(t,"khalid","wait")
        if t<prev.FIRST:
            return keys[t-army_orders.FIRST]
        if t<FIRST:
            dt=t-prev.FIRST
            for at,key in prev.STEPS:
                if at<=dt<at+5:
                    return key
            for at in range(5370,7000,225):
                if at!=6045 and at<=dt<at+5:
                    return CORE.A
            return None
        return moves[t-FIRST]
    with open("trace.tsv","w") as trace,open("battle.tsv","w") as battle,patch.dict(CORE.NATURAL,{"khalid":shots}), \
         patch.object(CORE,"natural_shots",return_value=shots),patch.object(CORE,"button",button),patch.object(CORE,"opening_state",sample):
        CORE.run(r.CORES/"snes9x_libretro.dylib",Path.cwd()/"test.sfc",r.fills()["FF"],"khalid")


def capture(folder,image,*,candidate=None,early=False):
    digest=r.sha(image)
    check(digest in ((candidate,) if candidate else (PARENT,SHA,DIAGNOSTIC)),"Unknown replay cartridge")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.army_next",digest,str(int(early))],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=260,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Modified image")
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".png",".json",".ram"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(r.sha(image))


def layout():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line IN (62031,62067) ORDER BY line").fetchall()
        check(r.sha(json.dumps(cells).encode())==SOURCE,"Changed Steam lines")
        reverse=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for slot,name,raw in ((0xfd,"Baron","21162166"),(0x30,"Godwin","cfd984b0ae")):
            record=db.execute("SELECT unity_en,raw FROM slots WHERE category='characters' AND slot=?",(slot,)).fetchone()
            check(record==(name,bytes.fromhex(raw).ljust(8,b"P")),"Unexpected title or surname")
    # Resolve the two unmapped glyphs from the displayed 旗本 and ただ一人.
    reverse["一"]=bytes.fromhex("e5")
    reverse["旗"]=bytes.fromhex("2336")
    rom=r.rom_bytes()
    data=sfc.search_space(rom)
    spans={62031:(0x3c3244,0x3c325c),62067:(0x3c3286,0x3c32c7)}
    result={
        62031:[("There's only one man","we're after:","Baron Godwin.","Let's be off!")],
        62067:[("Baron Godwin's vassals are","our foes this fine day."),
               ("The enemy has 4,000 men.","We also have 4,000 men.",
                "It may be a balanced fight, but","I know that we will secure victory!")]
    }
    for line,ja,en in cells:
        a,b=spans[line]
        tokens=sfc.symbols(json.loads(ja))
        raw=b"".join(sfc.control(k) or reverse[k] for k in tokens)
        if line==62067:
            check(raw[20]==0x24,"Changed report newline")
            raw=raw[:20]+raw[21:]
        check(raw==rom[a:b] and list(sfc.occurrences(raw,data))==[a],"Wrong Japanese reference")
        pages=[""]
        for s in json.loads(en):
            if s=="*pause":
                pages.append("")
            elif s=="*newline":
                pages[-1]+=" "
            elif s=="*NPCname $FD":
                pages[-1]+="Baron"
            elif s=="*NPCname $30":
                pages[-1]+="Godwin"
            else:
                check(not s.startswith("*"),"Unknown Steam command")
                pages[-1]+=s
        if line==62031:
            check(pages.pop()=="","Missing closing wait")
        check([s.strip()for s in pages]==[" ".join(rows) for rows in result[line]],"Changed wording")
    return result


def compile_events(*,report=False):
    text=layout()
    rom=r.rom_bytes()
    with_report=report
    report=bytearray()
    speech=bytearray(rom[0x3c3238:0x3c3244])
    bits=set()
    def encode(row,count):
        return list(cartridge.encode_blocks(row,(batch.width(row)+15)//16,batch.FONT,limit=count))
    def add(blocks,data,start):
        for block in blocks:
            bits.add(start+len(data))
            data.extend(block)
    for i,page in enumerate(text[62067]):
        for j,row in enumerate(page):
            if i or j:
                report.append(0x24)
            add(encode(row,13),report,REPORT)
        if i==0:
            pause=REPORT+len(report)
            report.append(0x2c)
    if not with_report:
        report.clear()
        bits.clear()
        pause=None
    for i,row in enumerate(text[62031][0]):
        if i:
            speech.append(0x24)
        blocks=encode(row,8)
        if i==2:
            check(len(blocks)==5,"Changed live block layout")
            masks=name_window.default_masks(row,batch.FONT,5).ljust(448,b"\x00")
            speech.extend((0x4a,0xfd,0x4a,0x30))
            godwin=SPEECH+len(speech)
            first=SPEECH+len(speech)
            speech.append(0x2c)
        else:
            add(blocks,speech,SPEECH)
    final=SPEECH+len(speech)
    speech.append(0x2c)
    speech.extend(rom[0x3c325c:0x3c327d])
    check(len(report)<0x400 and len(speech)<0x400 and len(masks)==448,"Insufficient script space")
    return dict(report=bytes(report),speech=bytes(speech),pause=pause,first=first,final=final,masks=masks,
                baron=godwin-2,godwin=godwin,bits=bits,
                report_end=REPORT+len(report),speech_end=SPEECH+len(speech))


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        (path/"link").write_text("[objects]\nname.o\n")
        args=["-D","ShowReport=1"] if info["report"] else []
        for label,key in (("SpeechLimit","speech_end"),("ReportLimit","report_end"),("Baron","baron"),("Godwin","godwin")):
            args.extend(["-D",f"{label}={info[key]&65535}"])
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/army_next.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=tmp,check=True)
        return (path/"name.bin").read_bytes()


def build(base,*,report=False):
    check(r.sha(base)==PARENT,"Wrong Pine Radom control")
    info=compile_events(report=report)
    code=assemble(info)
    check(base[0x533000:0x534000]==base[0x133000:0x134000] and not any(base[0x540600:0x540800]) and
          len(code)<=512,"Changed reservation")
    out=bytearray(base)
    for p,old,new in ((0x3c3238,"4b12","4f5c"),(0x3c3286,"20e1","4f5c"),
                      (0x532c55,"5c2a2154","5c003953"),(0x532d3d,"5c8c1cc0","5c003853")):
        if not report and p==0x3c3286:
            continue
        length=len(bytes.fromhex(old))
        check(base[p:p+length]==bytes.fromhex(old),f"Wrong hook at {p:06X}")
        out[p:p+length]=bytes.fromhex(new)
    for p,content in ((REPORT,info["report"]),(SPEECH,info["speech"]),(0x533800,code),(0x533a00,info["masks"])):
        out[p:p+len(content)]=content
    for pc in info["bits"]:
        i,bit=divmod(pc-0x530000,8)
        check(0x600<=i<0x700 and 0x50<=out[pc]<=0x5f,"Bad marker")
        out[0x540000+i]|=1<<bit
    expected=[(0x85b,0x3c3106,1),(0x85c,0x3c3238,1)]
    if report:
        expected.append((0x85d,0x3c3286,1))
    check([(n,out.find(b"\x4f\x5c",lo,hi),out.count(b"\x4f\x5c",lo,hi))
           for n,_,lo,hi in sfc.event_ranges(r.rom_bytes()) if out.find(b"\x4f\x5c",lo,hi)>=0]==expected,
          "Unexpected 4F 5C caller")
    return prev.inventory_heading.checksum(out)


def guard_probe(folder,image):
    """Exercise the installed guard, with return jumps in a disposable copy only."""
    check(r.sha(image)==SHA,"Wrong guard image")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    fixture=bytearray(image)
    for reset in (0xff00,0x40ff00):
        fixture[reset:reset+4]=bytes.fromhex("5c001cc0")
    init=bytes.fromhex("78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A A0 A5 5A 6477 6479 647B 9C1BD5 4C 20 1C")
    fixture[0x1c00:0x1c00+len(init)]=init
    fixture[0x1c20:0x1c29]=bytes.fromhex("e220 a2b800 5c002254")
    for p in (0x1c8c,0x542206,0x2095,0x1c7a):
        fixture[p:p+4]=bytes.fromhex("5c201cc0")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"probe.sfc"
        path.write_bytes(fixture)
        with (folder/"log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=45",path,r.TEST/"army_next.lua"],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=65,check=True,
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)))
        check(path.read_bytes()==fixture,"Guard cartridge changed")
    (folder/"sha256.txt").write_text(r.sha(image))


def gallery(root):
    from base64 import b64encode
    parts=['''<!doctype html><html lang=en><meta charset="utf-8">
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Into Loanne · Khalid’s route</title><style>
body{max-width:1110px;margin:auto;padding:1.2rem 3% 3rem;background:#0e1821;color:#edf4ef;font:17px/1.55 system-ui}
h1,h2,b,a{color:#ffdc92}p{max-width:80ch}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:1.3rem}
figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{color:#bad7e3}
aside{padding:1px 1.2rem 1rem;border-left:4px solid #fa906f;background:#2c242a;margin-top:2rem}
</style><h1>Into Loanne</h1><p>In Khalid’s opening the army has defeated Godwin’s forces. The original Japanese and the new English screens below advance on the same two button presses. Both the title and surname come from the game’s character table.</p>
<h2>Steam line 62031</h2><section>''']
    def panel(folder,name,label):
        data=b64encode((root/folder/(name+".png")).read_bytes()).decode()
        parts.append(f'<figure><figcaption>{label}</figcaption><img alt="{label}" loading="lazy" src="data:image/png;base64,{data}"></figure>')
    for i,t in enumerate((50554,50909),1):
        panel("control",f"speech{i}",f"Japanese · waiting for input {t}")
        panel("trial",f"speech{i}",f"English · waiting for input {t}")
    parts.append('''</section><p>The five blank pixels between “Baron” and “Godwin” match the regular spaces in this font. The next sentence scrolls the first line out of view.</p>
<h2>Same battle and return to play</h2><p>All 18,347 full memory samples match across the two battle recordings. These screens were identical in each pair.</p><section>''')
    for name,label in (("defense","Choose a defense"),("charge","Order a charge"),("attack","Clash with Godwin’s troops"),("end","Back in control in Loanne")):
        panel("trial",name,label)
    parts.append('''</section><aside><h2>Separate experiment · line 62067</h2>
<p><b>Excluded from the Loanne build.</b> This version of the earlier Sitrep renders all the Steam text but changes the battle that follows. Both players pressed A on the same frames, including an extra press while the Japanese text was still drawing. The soldiers diverged despite identical orders.</p><section>''')
    panel("alternate","report","Japanese Sitrep · one page")
    panel("diagnostic","report","Experimental translation · page 1")
    panel("diagnostic","second","Experimental translation · page 2")
    parts.append('</section><h2>Why the report stays separate</h2><section>')
    panel("alternate","attack","Japanese report · frame 47,440")
    panel("diagnostic","attack","Translated report · frame 47,440")
    return "".join(parts)+'</section></aside><p><a href="results.json">Recorded checks</a></p></html>'


def panels(folder,speech=True):
    from . import grant_check,latin
    if speech:
        rows=layout()[62031][0]
        pages=(("speech1",rows[:3]),("speech2",rows[1:]))
        start,top=96,15
    else:
        pages=zip(("report","second"),layout()[62067])
        start,top=16,63
    counts=[]
    for name,visible in pages:
        wanted={(start+x,top+16*i+y) for i,row in enumerate(visible)
                for x,y in latin.compose(row,batch.FONT)[0]}
        actual={(i%256,i//256) for i,v in enumerate(grant_check.foreground(folder/(name+".png"))) if v}
        check(actual==wanted,"Unexpected ink in "+name)
        counts.append(len(actual))
    return counts


def read(folder,digest):
    check((folder/"sha256.txt").read_text()==digest,"Wrong campaign image")
    data=json.loads((folder/"core.json").read_text())
    rows=[s.split() for s in (folder/"trace.tsv").read_text().splitlines()]
    check(data["core"]=="Snes9x" and data["frames"]==LAST and data["route"]=="khalid" and
          [int(v[0]) for v in rows]==list(range(2500,LAST)) and all(len(v)==12 for v in rows),
          "Incomplete campaign")
    battle=[s.split() for s in (folder/"battle.tsv").read_text().splitlines()]
    check([int(v[0]) for v in battle]==[*range(30137,37236),*range(FIRST-1,LAST)] and
          all(len(bytes.fromhex(v[1]))==32 for v in battle),"Incomplete memory digests")
    return rows,battle,data["captures"]


def pauses(rows,shots,pcs):
    found=[]
    for i,pc in enumerate(pcs,1):
        ticks=[int(v[0]) for v in rows if int(v[5],16)==pc]
        check(len(ticks)>12 and ticks==list(range(ticks[0],ticks[-1]+1))
              and shots[str(ticks[0]+12)]==f"speech{i}","Wrong pause or capture time")
        found.append((ticks[0],ticks[-1]))
    return found


def verify_pair(root,*,candidate=None):
    from itertools import groupby
    control=root/"control"
    trial=root/"trial"
    old,ram0,shots0=read(control,PARENT)
    new,ram1,shots1=read(trial,candidate or SHA)
    info=compile_events()
    check(old[:50277-2500]==new[:50277-2500] and
          all(a[:5]==b[:5] and a[7]==b[7] and a[10:]==b[10:] for a,b in zip(old,new)),
          "Changed field state, inventory, event, input or random cursor")
    check(ram0[:18347]==ram1[:18347] and ram0[18346][0]=="50276","Mass battle WRAM changed")
    check(len(shots0)==len(shots1)==16,"Unexpected additional speech")
    for t,name in inputs()[1].items():
        check(shots0[str(t)]==shots1[str(t)]==name and
              (control/(name+".png")).read_bytes()==(trial/(name+".png")).read_bytes(),
              "Changed scene at "+name)
    for t,event,scene,pc in ((39486,"85D","262","FC327D"),(40375,"85D","262","FC327D"),
                             (40376,"85C","262","FC31D8"),(50276,"B4B","04B","FC3238"),
                             (50277,"B4B","04B","533402"),(50914,"B49","04B","FCC8CC")):
        v=new[t-2500]
        check(v[1:3]==[event,scene] and v[5]==pc,"Bad control flow at "+str(t))
    before=pauses(old,shots0,(0xfc3256,0xfc325b))
    after=pauses(new,shots1,(info["first"],info["final"]))
    check([v[1] for v in before]==[v[1] for v in after]==[50554,50909],"Different input frame")
    pcs=[int(v[5],16) for v in new]
    check([pc for pc,g in groupby(pcs) if pc in info["bits"]]==sorted(info["bits"]),"Bad marker path")
    idx=pcs.index(info["baron"]-2)
    check(pcs[idx+1:idx+12]==[0x7ed56d,0x7ed56f,0x7ed571,info["baron"],
                             *range(0x7ed56d,0x7ed573),info["godwin"]] and
          all(v[6:9]==["D571","1","1"] and v[9].startswith("21162166") for v in new[idx+1:idx+4]) and
          all(v[6:9]==["D572","1","1"] and v[9].startswith(prev.GODWIN) for v in new[idx+5:idx+11]),
          "Missing title or surname")
    check(new[50996-2500][7]=="1" and all(v[1:9]==["B49","04B","248","616","533480","3480","0","0"]
          for v in new[50997-2500:]),"Failed to return to Loanne")
    return dict(frames=len(new),battle_frames=18347,control=before,translated=after,idle=50997,
                baron=idx+2501,godwin=idx+2505,pixels=panels(trial),marked=len(info["bits"]))


def diagnostic(root):
    """Check that the saved trial still reproduces the rejected battle divergence."""
    from itertools import groupby
    alternate=root/"alternate"
    diagnostic=root/"diagnostic"
    old,ram0,shots0=read(alternate,PARENT)
    new,ram1,shots1=read(diagnostic,DIAGNOSTIC)
    check(inputs(early=True)[0]==inputs(True,early=True)[0],"Different diagnostic controller input")
    check(old[:39489-2500]==new[:39489-2500] and
          all(a[:5]==b[:5] and a[7]==b[7] and a[10]==b[10] for a,b in zip(old,new)),
          "Wrong diagnostic progression")
    info=compile_events(report=True)
    check([p for p,g in groupby(int(v[5],16) for v in new) if p in info["bits"]]==sorted(info["bits"]),
          "Diagnostic report failed to dispatch")
    check(shots0["39914"]==shots1["39521"]=="report" and shots1["39914"]=="second" and
          shots0["47440"]==shots1["47440"]=="attack","Wrong diagnostic screenshots")
    check(ram0[:7559]==ram1[:7559] and ram0[7558][0]=="39488","Different diagnostic setup")
    first=next(int(a[0]) for a,b in zip(old,new) if a[11]!=b[11])
    check(first==42604 and (alternate/"attack.png").read_bytes()!=(diagnostic/"attack.png").read_bytes(),
          "Did not reproduce the Sitrep battle divergence")
    return dict(sha256=DIAGNOSTIC,pixels=panels(diagnostic,False),first_party_change=first,
                extra_press=39525,included=False)


def verify(root,base,image):
    check(image==build(base) and r.sha(image)==SHA and r.sha(build(base,report=True))==DIAGNOSTIC,
          "Changed build")
    for p in ("guard","markers53"):
        check((root/p/"sha256.txt").read_text().strip()==SHA,"Wrong probe cartridge")
    paths=(root/"guard/paths.txt").read_text().splitlines()
    expected=[]
    for label in ("radom","victory","stock"):
        expected.extend("sinon" if b==0x53 else label if b==0xfc else "stock" for b in range(256))
        expected.extend(["stock"]*16)
    check(paths==expected,"Wrong selector behavior")
    prior={0x530000+8*i+j for i,octet in enumerate(base[0x540000:0x541000])
           for j in range(8) if octet&(1<<j)}
    marked=prior|compile_events()["bits"]
    expected=bytes(49 if 0x530000+i-1 in marked else 48 for i in range(65536))+b"0"*(65536+3*32769)
    check(len(prior)==1270 and len(marked)==1286 and (root/"markers53/routes.bin").read_bytes()==expected,
          "Changed glyph dispatch")
    return dict(parent=PARENT,sha256=SHA,guards=len(paths),markers=len(marked),samples=len(expected),
                field=verify_pair(root),diagnostic=diagnostic(root))


def replay(root,base,image):
    from . import aspen_expansion
    check(image==build(base),"Wrong army trial")
    capture(root/"control",base)
    capture(root/"trial",image)
    capture(root/"alternate",base,early=True)
    capture(root/"diagnostic",build(base,report=True),early=True)
    guard_probe(root/"guard",image)
    aspen_expansion.marker_probe(root/"markers53",image,arrival=True)


def write(root,base,image):
    result=verify(root,base,image)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root))
    return result


if __name__=="__main__":
    worker(sys.argv[1],bool(int(sys.argv[2])))
