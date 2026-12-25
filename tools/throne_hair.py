"""Katarina’s haircut and her first reply in B66 and B62."""
from contextlib import closing
import ctypes
from itertools import groupby
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import throne_farewell as f
from .remaster import check

t=f.t
a=f.a
r=f.r
ROOT=r.WORK/"throne-hair"
SOURCE=f.ROOT/"evidence/test.sfc"
PARENT=f.SHA
START=0x555d20
LINES=(72818,72822,72826,72747)
DATA="cf009b7d25fcf13141686df8e2cbc453ab47714fdd930854f379881abea54f69"
ACTOR=f.k.ACTORS[7]
PAGES=(("Katarina...",),("What happened","to your hair!?"),("Milady...",))


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line IN (72747,72818,72822,72826) ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Wrong Steam records")
        rev=a.sfc.reverse({bytes.fromhex(c):v for c,v in db.execute("SELECT code,glyph FROM glyphs")})
        check(db.execute("SELECT unity_en,raw FROM slots WHERE category='characters' AND slot=7").fetchone()
              ==(ACTOR[0],bytes.fromhex(ACTOR[1]).ljust(8,b"P")),"Changed Katarina name")
    jp=[b"".join(a.sfc.control(c) or rev[c] for c in a.sfc.symbols([v for v in json.loads(jp) if not v.startswith(";")]))
        for _,jp,_ in rows]
    values={"*NPCname $07":ACTOR[0],"*newline":"|","*pause":"|"}
    en="".join(values.get(v,v)for _,_,e in rows[1:]+rows[:1] for v in json.loads(e))
    check(tuple(row[0] for row in rows[1:]+rows[:1])==LINES and en.split("|")==[" ".join(page)for page in PAGES],
          "Changed Steam translation")
    hair=jp[1]+bytes.fromhex("2b20")+jp[2]+bytes.fromhex("41014b001720")+jp[3]+b"\x2a"
    reply=jp[0]+bytes.fromhex("2b302a4101480017204010344f1d")
    space=a.sfc.search_space(r.rom_bytes())
    check(list(a.sfc.occurrences(hair,space))==[0x3cd64c] and list(a.sfc.occurrences(reply,space))==[0x3cd58a],
          "Wrong hair scene")
    return hair,reply



def compile_event(base):
    hair,reply=source()
    check(base[0x3cd64c:0x3cd665]==hair and base[0x3cd58a:0x3cd59d]==reply,"Wrong hair scene")
    bits=f.k.s.f.bitmap(base)
    check(len(bits)==318 and max(bits)<START,"Changed prior markers")
    script=bytearray(hair[:2]*2)
    def pc():
        return START+len(script)
    def emit(text):
        count=(a.batch.width(text)+15)//16
        check(count<9,"Line overflow")
        for block in a.cartridge.encode_blocks(text,count,a.batch.FONT):
            bits.append(pc())
            script.extend(block)
    timer=pc()
    script.extend(hair[3:6])
    emit(PAGES[1][0])
    script.append(0x24)
    emit(PAGES[1][1])
    motion=pc()
    script.extend(hair[-8:])
    second=pc()
    emit(PAGES[2][0])
    script.extend(bytes.fromhex("4e0150")*5)
    hold=pc()
    script.extend(reply[5:])
    masks=a.name_window.default_masks(PAGES[0][0],a.batch.FONT,4)
    check(pc()<0x555e00 and len(masks)==256,"Hair dialogue overflow")
    return dict(script=bytes(script),bits=bits,masks=masks,timer=timer,motion=motion,hold=hold,
                events={0xb66:(START,second),0xb62:(second,pc())})


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-D",f"Return={(START+2)&65535}","-D",f'Limit={info["events"][0xb66][1]&65535}',
                        "-o","code.o",r.ROOT/"asm/throne_hair.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (d/"code.bin").read_bytes()


def clone(base):
    keyboard=bytearray(base[0x557b00:0x557bd0])
    # Relative branches stay inside the keyboard clone. Redirect the
    # absolute loop jumps and intercept the end of the name for the dots.
    for i,old,new in ((0,"22807855","22002454"),
                      (0x9d,"d00ea91c004c187beaea","4ce07c"+"ea"*7),
                      (0xa7,"4c187b4c0a7b","4c187d4c0a7d")):
        old=bytes.fromhex(old)
        check(keyboard[i:i+len(old)]==old,"Changed farewell keyboard")
        keyboard[i:i+len(old)]=bytes.fromhex(new)
    return bytes(keyboard)


def build(base):
    check(r.sha(base)==PARENT,"Expected farewell image")
    info=compile_event(base)
    out=bytearray(base)
    code=assemble(info)
    check(len(code)<=256,"Hair reader overflow")
    for pos,data in ((START,info["script"]),(0x557c00,code),(0x557d00,clone(base)),(0x557e00,info["masks"])):
        check(base[pos:pos+len(data)]==base[pos-0x400000:pos-0x400000+len(data)],"Occupied hair space")
        out[pos:pos+len(data)]=data
    for pos,old,new in ((0x5577c7,"2d","2f"),(0x5577f7,"000000","4c007c"),(0x550079,"b2","04"),
                        (0x55007e,"00"*9,"c9660bd0a95ca07c55")):
        data=bytes.fromhex(new)
        check(base[pos:pos+len(data)]==bytes.fromhex(old),"Wrong nested reader")
        out[pos:pos+len(data)]=data
    for event,(pc,limit) in info["events"].items():
        at=f.TABLE+event*5
        check(base[at:at+5]==bytes(5),"Occupied directory slot")
        a.event_direct.SLOT.pack_into(out,at,pc&65535,0x55,limit&65535)
    for pc in info["bits"][318:]:
        idx,bit=divmod(pc-0x550000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x541000+idx]&(1<<bit),"Duplicate marker")
        out[0x541000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="fdad63a0ad56476077d103c2a98fea77d4c8b9bc7fac421d15d4c143e734a5fa"
STAMPS=(76380,76600,76875,77400)
TAPS=(*f.BRANCH_TAPS,76800)


EDITS=("I","W","Jo","WW","Luna","WWWWWWWW")


def worker(digest,checkpoint,route,name=None):
    lib=a.library()
    run=a.CORE.run
    def edit(*args,**kwargs):
        button=a.CORE.button
        saved=None
        def inject(frame,hero):
            nonlocal saved
            ram=lib.retro_get_memory_data(2)
            pc=int.from_bytes(ctypes.string_at(ram+0x78,3),"little")
            if name and pc==START:
                check(saved is None,"Repeated B66")
                saved=ctypes.string_at(ram+0xf000,1)+ctypes.string_at(ram+0xf300,8)
                ctypes.memmove(ram+0xf000,b"\x07",1)
                ctypes.memmove(ram+0xf300,a.camp_widths.encoded(name),8)
                print("edited",frame+t.ENTRY-1,name,saved.hex(),flush=True)
            if saved and pc==START+4:
                ctypes.memmove(ram+0xf000,saved[:1],1)
                ctypes.memmove(ram+0xf300,saved[1:],8)
                print("removed",frame+t.ENTRY-1,name,saved.hex(),flush=True)
                saved=b""
            return button(frame,hero)
        with patch.object(a.CORE,"button",inject):
            run(*args,**kwargs)
        check(not name or saved==b"","Missing name restore")
    with patch.object(a.CORE,"run",edit),patch.object(f,"BRANCH_STAMPS",STAMPS),patch.object(f,"BRANCH_TAPS",TAPS):
        f.branch_worker(digest,checkpoint,route)


def branch(folder,image,checkpoint,route,*,candidate=SHA,name=None):
    digest=r.sha(image)
    check(digest in (PARENT,candidate) and route in f.BRANCHES,"Wrong fixture")
    check(not name or (digest==candidate and name in EDITS),"Bad edited Katarina")
    _capture(folder,image,digest,str(checkpoint.resolve()),route,*([name] if name else []))


def _capture(folder,image,digest,*args,module="tools.throne_hair"):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m",module,digest,*args],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=240,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Changed sibling image")
        for file in path.parent.iterdir():
            if file.suffix in (".tsv",".json",".png",".z",".bin"):
                file.rename(folder/file.name)
    (folder/"sha256.txt").write_text(digest)


AREAS=((f.TABLE+5*0xb62,f.TABLE+5*0xb63),(f.TABLE+5*0xb66,f.TABLE+5*0xb67),
       (START,0x555d88),(0x541ba4,0x541bad),(0x557c00,0x557cf1),(0x557d00,0x557dd0),(0x557e00,0x557f00),
       (0x5577c7,0x5577c8),(0x5577f7,0x5577fa),(0x550079,0x55007a),(0x55007e,0x550087))
probes=t.probes


def verify_probes(root,base,image):
    info=compile_event(base)
    expected=bytearray(base)
    for event,(pc,end) in info["events"].items():
        a.event_direct.SLOT.pack_into(expected,f.TABLE+event*5,pc&65535,0x55,end&65535)
    check(f.k.s.f.bitmap(image)==info["bits"],"Wrong audience markers")
    with patch.object(t,"compile_event",return_value=dict(limit=0x555b6f,bits=info["bits"])):
        return t.verify_probes(root,expected,image)


def verify_pair(root,base,*,candidate=SHA,parent=PARENT):
    """Neither added event occurs on the unassisted Khalid route."""
    check(r.sha(base)==parent,"Wrong control")
    before,after=root/"control",root/"trial"
    control,stamps=f.read(before,parent)
    trial,shots=f.read(after,candidate)
    check(stamps==shots and trial==control,"Khalid field or memory changed")
    for item in ("battle.tsv","trace.tsv","boss.tsv","boss.z","entry.bin","address.bin","core.json",
                 *(v+".png"for v in stamps.values())):
        check((before/item).read_bytes()==(after/item).read_bytes(),"Changed earlier capture "+item)
    check(trial[-1][1:8]==["B69","04B","248","152","FCD324","D324","0"],"Missing street")
    return dict(field=len(trial),boss=len((after/"boss.tsv").read_text().splitlines()),pictures=len(shots))


def panels(folder,route,name=None):
    from . import grant_check,latin
    counts=[]
    for n,(key,lines)in enumerate((("after",PAGES[0]),("talk",PAGES[0]+PAGES[1]),("sister",PAGES[2]))):
        x,y=((64,135)if n==2 else(24,39)) if route=="B61" else ((48,111)if n==2 else(32,119))
        raw=grant_check.foreground(folder/(key+".png"))
        actual={(i%256,i//256)for i,v in enumerate(raw)if v}
        expected={(x+i,y+16*j+v)for j,line in enumerate(lines)
                  for i,v in latin.compose(line.replace("Katarina",name) if name else line,a.batch.FONT)[0]}
        check(actual==expected,f"{folder.name}/{key} differs by {len(actual^expected)} pixels")
        counts.append(len(actual))
    return counts


def read(folder,digest,route,*,stamps=STAMPS):
    check((folder/"sha256.txt").read_text()==digest,"Wrong recording")
    core=json.loads((folder/"core.json").read_text())
    rows=[v.split()for v in (folder/"field.tsv").read_text().splitlines()]
    check(core["core"]=="Snes9x" and core["frames"]==stamps[-1]-t.ENTRY and
          all(core["captures"][str(tick-t.ENTRY)]==key for tick,key in zip(stamps,f.NAMES))
          and [int(v[0])for v in rows]==list(range(t.ENTRY,stamps[-1])) and all(len(v)==14 for v in rows),
          "Missing branch frames")
    log=(folder/"log").read_text().splitlines()
    monika=route=="B61"
    check(f"gate 74655 c0f0 {'00c0' if monika else '0cf0'}"in log and
          f"restored {74658 if monika else 74657} c0f0"in log,"Wrong assisted branch flags")
    return rows


def speech(rows,route,info=None,name=None):
    depth=1+int(route=="B60-nested")
    delta=int(route=="B61")
    first=76339+delta
    second=76809-2*delta
    following=76926-2*delta
    def at(tick):
        return rows[tick-t.ENTRY]
    def hold(pc):
        ticks=[int(v[0]) for v in rows if int(v[5],16)==pc]
        check(ticks and ticks==list(range(ticks[0],ticks[-1]+1)),f"Missing wait at {pc:06X}")
        return [ticks[0],ticks[-1]]
    check(at(first)[1]=="B66" and at(second)[1]=="B62" and at(following)[1]=="B63"
          and at(following)[5]=="FCD59D" and at(76968-2*delta)[5]=="FCD5BF","Wrong shared scene")
    section=rows[first-t.ENTRY:following-t.ENTRY]
    names=[int(v[0])for v in section if v[5]=="7ED56D"]
    raw=a.camp_widths.encoded(name)[:len(name)]if name else bytes.fromhex(ACTOR[1])
    values=[raw]
    if name and len(name)==1:
        values.append(raw)
    if not info:
        values.append(bytes.fromhex("a49787"))
    check(len(names)==len(values) and names[0]==first+1,"Missing live actor")
    for tick,value in zip(names,values):
        for j in range(len(value)+1):
            v=at(tick+j)
            check(int(v[5],16)==0x7ed56d+j and int(v[8])==depth+1 and int(v[6],16)==0xd56d+len(value)
                  and v[9].startswith(value.hex()),"Wrong name dispatch")
    check(sum(int(v[8])>depth for v in section)==sum(len(v)+1 for v in values),"Extra live name cursor")
    if info:
        for v in section:
            if int(v[8])==depth:
                lo,hi=info["events"][int(v[1],16)]
                check(lo<=int(v[5],16)<hi and int(v[6],16)==hi&65535,"Out of range speech")
        bits=info["bits"][318:]
        check([pc for pc,_ in groupby(int(v[5],16)for v in section) if pc in bits]==bits,"Bad marker order")
    timer=hold(info["timer"]+2 if info else 0xfcd651)
    pause=hold(info["motion"]+6 if info else 0xfcd663)
    reply=hold(info["hold"]+2 if info else 0xfcd591)
    offset=(max(2,len(name)) -4 if name and len(name)>1 else 0)
    check(timer==[first+9-int(bool(info))+offset,first+74-int(bool(info))+offset]
          and pause==[first+87+offset,76800] and reply==[second+10,second+109],"Wrong question timing")
    return dict(live=names,depth=depth+1,opening=timer,wait=pause,reply=reply,next=following)


def verify_branches(root,base,*,candidate=SHA):
    info=compile_event(base)
    result={}
    for route in f.BRANCHES:
        old,new=root/(route+"-control"),root/(route+"-trial")
        left=read(old,PARENT,route)
        right=read(new,candidate,route)
        before=speech(left,route)
        after=speech(right,route,info)
        check(left[:before["live"][0]-1-t.ENTRY]==right[:before["live"][0]-1-t.ENTRY],"Changed earlier flags or speech")
        check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
                  for u,v in zip(left,right)),"Changed route, position, party or random cursor")
        check(all(u[:12]==v[:12] for u,v in zip(left,right) if int(v[0])>after["next"]),
              "Changed next event")
        for key in ("boot","farewell"):
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed surrounding screen")
        result[route]=dict(control=before,trial=after,ink=panels(new,route),field=len(left))
    return result


def verify_edits(root,base,*,candidate=SHA):
    info=compile_event(base)
    result={}
    for route in f.BRANCHES:
        control=root/(route+"-trial")
        for name in EDITS:
            folder=root/(route+"-"+name)
            rows=read(folder,candidate,route)
            timing=speech(rows,route,info,name)
            start=timing["live"][0]-1
            end=timing["opening"][0]-2
            log=(folder/"log").read_text().splitlines()
            check(f"edited {start} {name} 049ba9e5d950505050"in log and
                  f"removed {end} {name} 049ba9e5d950505050"in log,"Failed to restore the live name")
            raw=a.camp_widths.encoded(name).hex()
            check(all(v[13]==(raw if start<=int(v[0])<end else "9ba9e5d950505050")for v in rows),
                  "Wrong assisted name")
            for key in ("sister","farewell"):
                check((folder/(key+".png")).read_bytes()==(control/(key+".png")).read_bytes(),
                      "Changed later dialogue")
            result[folder.name]=dict(timing=timing,ink=panels(folder,route,name))
    return result


def verify(root,base,image):
    check(r.sha(base)==PARENT and r.sha(image)==SHA and image==build(base),"Unexpected shared scene")
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),routing=verify_probes(root,base,image),
                controller=verify_pair(root,base),branches=verify_branches(root,base),edits=verify_edits(root,base))


def record(root,base,image,*,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==PARENT and r.sha(image)==candidate,"Wrong recording parent")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        left=pool.submit(f.capture,root/"control",base,candidate=PARENT)
        f.capture(root/"trial",image,candidate=candidate)
        left.result()
        jobs=[pool.submit(probes,root,image)]
        for route in f.BRANCHES:
            jobs.append(pool.submit(branch,root/(route+"-control"),base,root/"control/address.bin",route))
            jobs.extend(pool.submit(branch,root/(route+"-"+(name or "trial")),image,root/"trial/address.bin",
                                    route,name=name,candidate=candidate)for name in (None,*EDITS))
        for job in jobs:
            job.result()


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Katarina’s hair</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1,h2,small,a{color:#ffcf94}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B66 AND B62 &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>What happened to your hair!?</h1>
<p>Monika and Mikhail see the same dialogue from different positions. These Snes9x captures use a checkpoint and temporary branch flags to reach each scene. The ordinary Khalid controller route exits the palace earlier.</p>
<nav><a href="#B61">Monika’s view</a><a href="#names">Edited names</a><a href="#more">Next scene</a><a href="results.json">Measurements</a></nav>''']
    def frame(directory,key,label):
        data=b64encode((root/directory/(key+".png")).read_bytes()).decode()
        caption=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    for route,actor in (("B60","Mikhail"),("B61","Monika")):
        page.append(f'<h2 id="{route}">{actor} · {route}</h2>')
        for key,caption,stamp in zip(f.NAMES,("Katarina...","What happened to your hair!?","Milady..."),STAMPS):
            page.append("<section>")
            frame(route+"-control",key,f"Japanese · frame {stamp:,}")
            frame(route+"-trial",key,caption)
            page.append("</section>")
    page.append('''<h2 id="names">Edited names · assisted</h2>
<p>Each replay substitutes an English name during the live lookup. The three periods stay attached to the name. A one-letter name may need a second cell for its punctuation.</p><section>''')
    for name in EDITS:
        frame("B61-"+name,"talk","Katarina → "+name)
    page.append('''</section><h2 id="more">Katarina’s confession</h2>
<p>The next screen uses the live item Masquerade. It is still Japanese in this trial. Both routes match their controls at this point.</p><section>''')
    for route in ("B60","B61"):
        frame(route+"-trial","farewell","B63 via "+route)
    return "".join(page)+'</section><code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(sys.argv[1],Path(sys.argv[2]),*sys.argv[3:])
