"""The B6A question and B69 answer shared by three palace routes."""
from contextlib import closing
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

from . import throne_katarina as k
from .remaster import check

t=k.t
a=k.a
r=k.r
ROOT=r.WORK/"throne-farewell"
SOURCE=k.ROOT/"evidence/test.sfc"
PARENT=k.SHA
START=0x555c00
TABLE=a.directory_trial.TABLE
DATA="1038c4b7c5aa44635b5e90b34f80bd400419b83c47470501af4b1594e442e274"
LINES=(72881,72851)
PAGES=(("What are your plans?",),
       ("Nothing really, though I'd given","some thought to going to Lance","to see the Matriarch's tomb."),
       ("Take care of your sister.",),("Lady Monika,","s'been a pleasure."))


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 72851 AND 72881 ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Changed Steam farewell")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for cat,slot,word,raw in (("characters",6,"Monika","a49787"+"50"*5),("places",14,"Lance","a8ae8e"+"50"*7)):
            check(db.execute("SELECT unity_en,raw FROM slots WHERE category=? AND slot=?",(cat,slot)).fetchone()
                  ==(word,bytes.fromhex(raw)),"Changed live reference")
    rev["墓"]=bytes.fromhex("23a5")
    rev["*place $0e"]=bytes.fromhex("3b0e")
    jp=[b"".join(a.sfc.control(c) or rev[c] for c in a.sfc.symbols([v for v in json.loads(jp) if not v.startswith(";")]))
        for _,jp,_ in rows]
    subs={"*place $0e":"Lance","*NPCname $06":"Monika","*newline":"","*pause":"|"}
    words="".join(subs.get(v,v)for _,_,en in reversed(rows)for v in json.loads(en))
    check(words.split("|")==[" ".join(page)for page in PAGES]+[""] and
          [n for n,_,_ in reversed(rows)]==list(LINES),"Wrong English farewell")
    native=jp[0]+bytes.fromhex("2a2a41016d0117202b18")+jp[1]
    check(list(a.sfc.occurrences(native[:90],a.sfc.search_space(r.rom_bytes())))==[0x3cd683] and
          list(a.sfc.occurrences(native[90:],a.sfc.search_space(r.rom_bytes())))==[0x3cd6dd],"Wrong FC:D683")
    return native


def compile_event(base):
    check(base[0x3cd683:0x3cd6e7]==source() and base[TABLE+5*0xb69:TABLE+5*0xb6b]==bytes(10),"Changed B69 or B6A")
    bits=k.s.f.bitmap(base)
    check(len(bits)==265 and max(bits)<START,"Wrong earlier markers")
    script=bytearray()
    masks=bytearray()
    stops=[]
    def pc():
        return START+len(script)
    def blocks(line):
        count=(a.batch.width(line)+15)//16
        check(count<14,"Row overflow")
        return list(a.cartridge.encode_blocks(line,count,a.batch.FONT,limit=14))
    def emit(parts):
        for block in parts:
            bits.append(pc())
            script.extend(block)
    def pause():
        stops.append(pc())
        script.append(0x2c)
    def newline():
        script.append(0x24)
    emit(blocks(PAGES[0][0]))
    script.extend(bytes.fromhex("4e0150")*2)
    pause()
    answer=pc()
    emit(blocks(PAGES[1][0]))
    newline()
    lance=PAGES[1][1]
    emit(blocks(lance)[:8])
    script.extend(bytes.fromhex("3b0e"))
    place=pc()
    masks.extend(a.name_window.default_masks(lance,a.batch.FONT,11)[8*64:])
    newline()
    emit(blocks(PAGES[1][2]))
    pause()
    newline()
    emit(blocks(PAGES[2][0]))
    pause()
    newline()
    lady=PAGES[3][0]
    emit(blocks(lady)[:1])
    script.extend(bytes.fromhex("4a06"))
    name=pc()
    script.extend(bytes.fromhex("4a06"))
    repeat=pc()
    emit(blocks(lady)[4:])
    masks.extend(a.name_window.default_masks(lady,a.batch.FONT,5)[64:256])
    masks.extend(a.name_window.default_masks("Lady",a.batch.FONT,2)[64:])
    after=pc()
    newline()
    emit(blocks(PAGES[3][1]))
    pause()
    script.extend(base[0x3cd6d3:0x3cd6dd])
    check(len(masks)==448 and pc()<=0x555e00,"Bad allocation")
    return dict(script=bytes(script),masks=bytes(masks),bits=bits,stops=stops,names=(place,name,repeat),
                after=after,limit=pc(),events={0xb6a:(START,answer),0xb69:(answer,pc())})


def assemble(info):
    defines=dict(zip(("LanceReturn","MonikaReturn","SecondReturn","AfterComma","Limit"),
                    (*info["names"],info["after"],info["limit"])))
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/"link").write_text("[objects]\ncode.o\n")
        args=[v for key,value in defines.items()for v in ("-D",f"{key}={value&65535}")]
        subprocess.run(["wla-65816",*args,"-o","code.o",r.ROOT/"asm/throne_farewell.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (d/"code.bin").read_bytes()


def custom(base):
    # B69 alone needs a nested keyboard continuation. The clone retains
    # relative branches and the two jumps into its own name drawing loop.
    clone=bytearray(base[0x6a26f:0x6a33b])
    def replace(addr,before,after):
        before,after=bytes.fromhex(before),bytes.fromhex(after)
        at=addr-0xa26f
        check(clone[at:at+len(before)]==before and len(before)==len(after),"Changed keyboard loop")
        clone[at:at+len(before)]=after
    replace(0xa26f,"22002454","22807855")
    replace(0xa30e,"205ba35c765ced00","a91c004c187beaea")
    replace(0xa316,"4c87a24c79a2","4c187b4c0a7b")
    replace(0xa322,"205ba3","18eaea")
    return bytes(clone)+bytes.fromhex("5c3ba3c6")


def build(base):
    check(r.sha(base)==PARENT,"Wrong Katarina parent")
    info=compile_event(base)
    code=assemble(info)
    check(len(code)<=512,"Reader exceeds 55:7900")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x557700,code),(0x557900,info["masks"]),(0x557b00,custom(base))):
        check(base[pos:pos+len(data)]==base[pos-0x400000:pos-0x400000+len(data)],"Occupied farewell space")
        out[pos:pos+len(data)]=data
    for pos,old,new in ((0x3a5b3b,"54","cc"),(0x3a5b08,"ffffffff","5c107755"),
                        (0x536070,"5c905bfa","5c007755"),
                        (0x550009,"22","6b"),(0x550075,"00"*9,"c9690bd0b25c007855")):
        data=bytes.fromhex(new)
        check(base[pos:pos+len(data)]==bytes.fromhex(old),"Changed nested dispatch")
        out[pos:pos+len(data)]=data
    for event,(pc,end) in info["events"].items():
        a.event_direct.SLOT.pack_into(out,TABLE+event*5,pc&65535,0x55,end&65535)
    for pc in info["bits"][265:]:
        idx,bit=divmod(pc-0x550000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x541000+idx]&(1<<bit),"Bad marker")
        out[0x541000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="94ce1d30efba795f038381a3bac2ba57e494bfb18c5e7e7a9d812a147807c034"
EDITS=tuple((6,name)for name in ("I","W","Jo","WW","Luna","WWWWWWWW"))
STAMPS=(75080,75260,75460,75684,76180,76480)


def actions():
    keys,shots,start=k.actions()
    shots.update({75460:"sister"})
    return keys,shots,start


def worker(digest,*args):
    route=actions()
    with patch.object(t,"actions",return_value=route),patch.object(t,"STAMPS",STAMPS):
        t.worker(digest,*args)


def capture(folder,image,*,candidate=SHA,checkpoint=None,slot=None,name=None):
    digest=r.sha(image)
    check(digest in (PARENT,candidate),"Wrong farewell recording")
    if checkpoint:
        check(digest==candidate and (slot,name) in EDITS,"Wrong assisted name")
        _capture(folder,image,digest,str(checkpoint.resolve()),str(slot),name)
    else:
        _capture(folder,image,digest)


BRANCHES=("B60","B61","B60-nested")
BRANCH_STAMPS=(75260,75660,75860,76060,76780)
BRANCH_TAPS=(75300,75700,75900,76100)


def branch_worker(digest,checkpoint,route,name=None):
    """Select a sibling with a temporary change to the player's flag nibbles."""
    import ctypes
    check(route in BRANCHES,"Unknown scene branch")
    lib=a.library()
    run=a.CORE.run
    route_keys=actions()[0][:75000-a.FIRST]
    route_keys.extend([None]*(BRANCH_STAMPS[-1]+1-a.FIRST-len(route_keys)))
    for tap in BRANCH_TAPS+((75500,) if route.startswith("B60") else ()):
        route_keys[tap-a.FIRST:tap-a.FIRST+5]=[a.CORE.A]*5
    stamps=dict(zip(BRANCH_STAMPS,("after","talk","sister","farewell","next")))
    plan=route_keys,stamps,t.ENTRY+226
    def inject(*args,**kwargs):
        button=a.CORE.button
        original=None
        previous=None
        def gate(frame,hero):
            nonlocal original,previous
            ram=lib.retro_get_memory_data(2)
            pc=int.from_bytes(ctypes.string_at(ram+0x78,3),"little")
            if pc==0x555847:
                check(original is None,"Repeated choice")
                original=ctypes.string_at(ram+0xf484,2)
                selected=bytes((12,original[1])) if route.startswith("B60") else bytes((0,(original[1]&15)|192))
                ctypes.memmove(ram+0xf484,selected,2)
                if route=="B60-nested":
                    check(ctypes.string_at(ram+0x77,1)==b"\0","Wrong starting depth")
                    ctypes.memmove(ram+0x77,b"\1",1)
                    ctypes.memmove(ram+0xd51d,bytes.fromhex("280efb280e"),5)
                print("gate",frame+t.ENTRY-1,original.hex(),selected.hex(),flush=True)
            if pc in (0xfcd324,0xfcd48b) and original:
                check(pc==(0xfcd324 if route.startswith("B60")else 0xfcd48b),"Missed branch")
                ctypes.memmove(ram+0xf484,original,2)
                print("restored",frame+t.ENTRY-1,original.hex(),flush=True)
                original=b""
            if name and pc==0x555c28:
                check(previous is None,"Repeated name fixture")
                previous=ctypes.string_at(ram+0xf000,1)+ctypes.string_at(ram+0xf300,8)
                ctypes.memmove(ram+0xf000,b"\6",1)
                ctypes.memmove(ram+0xf300,a.camp_widths.encoded(name),8)
                print("edited",frame+t.ENTRY-1,name,previous.hex(),flush=True)
            if previous and pc==0x555d19:
                ctypes.memmove(ram+0xf000,previous[:1],1)
                ctypes.memmove(ram+0xf300,previous[1:],8)
                print("removed",frame+t.ENTRY-1,name,previous.hex(),flush=True)
                previous=b""
            return button(frame,hero)
        with patch.object(a.CORE,"button",gate):
            run(*args,**kwargs)
        check(original==b"" and (not name or previous==b""),"Failed to restore fixture")
    with patch.object(t.lp.laurel.holly,"approach",return_value=plan),patch.object(a.CORE,"run",inject):
        a.worker(digest,checkpoint,forest_taps=t.lp.laurel.holly.enemy.PULSES)


def branch(folder,image,checkpoint,route,*,candidate=SHA,name=None):
    digest=r.sha(image)
    check(digest in (PARENT,candidate) and route in BRANCHES,"Wrong fixture")
    check(not name or (digest==candidate and (6,name) in EDITS),"Bad edited name")
    _capture(folder,image,digest,str(checkpoint.resolve()),route,*([name] if name else []))


def _capture(folder,image,digest,*args):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.throne_farewell",digest,*args],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=240,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Changed sibling image")
        for file in path.parent.iterdir():
            if file.suffix in (".tsv",".json",".png",".z",".bin"):
                file.rename(folder/file.name)
    (folder/"sha256.txt").write_text(digest)


AREAS=((TABLE+5*0xb69,TABLE+5*0xb6b),(0x541b80,0x541ba2),(START,0x555d19),
       (0x557700,0x5578b0),(0x557900,0x557ac0),(0x557b00,0x557bd0),
       (0x3a5b08,0x3a5b0c),(0x3a5b3b,0x3a5b3c),(0x536070,0x536074),
       (0x550009,0x55000a),(0x550075,0x55007e))
NAMES=("after","talk","sister","farewell")
ORIGINAL=(0xfcd6e6,0xfcd6b2,0xfcd6c4,0xfcd6d2)
# First B6A tick, first B69 tick, first original caller tick after B69, saved PC.
PATHS={"B5F":(74801,75106,75760,0xfcd305),"B60":(74803,75506,76158,0xfcd344),
       "B61":(74805,75306,76160,0xfcd4b9)}
probes=t.probes


def verify_probes(root,base,image):
    info=compile_event(base)
    expected=bytearray(base)
    for event,(start,end) in info["events"].items():
        a.event_direct.SLOT.pack_into(expected,TABLE+event*5,start&65535,0x55,end&65535)
    check(k.s.f.bitmap(image)==info["bits"],"Wrong farewell markers")
    values={"limit":0x555b6f,"bits":info["bits"]}
    with patch.object(t,"compile_event",return_value=values):
        return t.verify_probes(root,expected,image)


def read(folder,digest,route="B5F",name=None):
    check((folder/"sha256.txt").read_text()==digest,"Wrong image recording")
    data=json.loads((folder/"core.json").read_text())
    assisted=route!="B5F" or name
    shift=t.ENTRY if assisted else 0
    stamps=BRANCH_STAMPS if route!="B5F" else STAMPS
    expected=(*NAMES,"next")if route!="B5F"else (*NAMES,"gateview","streetview")
    shots=data["captures"]
    rows=[v.split()for v in (folder/"field.tsv").read_text().splitlines()]
    check(data["core"]=="Snes9x" and data["route"]=="khalid" and data["frames"]==stamps[-1]-shift and
          all(shots[str(stamp-shift)]==label for stamp,label in zip(stamps,expected)) and
          [int(v[0])for v in rows]==list(range(shift or 51629,stamps[-1])) and all(len(v)==14 for v in rows),
          "Incomplete farewell coverage")
    if route!="B5F":
        lines=(folder/"log").read_text().splitlines()
        monika=route=="B61"
        check(f"gate 74655 c0f0 {'00c0'if monika else '0cf0'}" in lines and
              f"restored {74658 if monika else 74657} c0f0" in lines,"Missing branch setup")
        if name:
            check(f"edited {75306 if monika else 75506} {name} 049ba9e5d950505050" in lines and
                  f"removed {76111 if monika else 76109} {name} 049ba9e5d950505050" in lines,
                  "Name fixture not restored")
    return rows,shots


def panels(folder,route="B5F",name=None):
    from . import grant_check,latin
    qx,qy,y0={"B5F":(64,55,135),"B60":(48,31,95),"B61":(56,23,95)}[route[:3]]
    counts=[]
    for i,key in enumerate(NAMES):
        pixels=grant_check.foreground(folder/(key+".png"))
        actual={(k%256,k//256)for k,v in enumerate(pixels) if v}
        expected=set()
        lines=sum(PAGES[1:i+1],())[-4:]
        layers=[(16,y0,lines)]
        if i==0 or not route.startswith("B60"):
            layers.append((qx,qy,PAGES[0]))
        for x,y,rows in layers:
            for j,line in enumerate(rows):
                if name:
                    line=line.replace("Monika",name)
                expected.update((x+u,y+16*j+v)for u,v in latin.compose(line,a.batch.FONT)[0])
        check(actual==expected,f"{folder.name}/{key} differs by {len(expected^actual)} pixels")
        if i:
            boundary=29 if i==3 else 135
            top=y0+(32 if i==3 else 16)
            xs={x-16 for x,y in actual if top<=y<top+16}
            gap=min(x for x in xs if x>=boundary)-max(x for x in xs if x<boundary)-1
            check(gap==5,"Wrong name gap")
        counts.append(len(actual))
    return counts


def dialogue(rows,route="B5F",info=None,name=None):
    first,answer,depart,pc=PATHS[route[:3]]
    if name and route=="B5F":
        first=74776
    nested=int(route=="B60-nested")
    depth=1+nested
    offset=int(rows[0][0])
    section=rows[first-offset:depart-offset]
    def at(tick):
        return rows[tick-offset]
    check(at(first)[1]=="B6A" and at(answer)[1]=="B69" and int(at(depart)[5],16)==pc and
          at(depart)[8]==str(nested),"Wrong shared call or return")
    controls=k.TAPS if route=="B5F" else BRANCH_TAPS
    events=info["events"] if info else {0xb6a:(0xfcd6dd,0xfcd6e7),0xb69:(0xfcd683,0xfcd6dd)}
    for event,tick in ((0xb6a,first),(0xb69,answer)):
        start,limit=events[event]
        check(int(at(tick)[5],16)==start and int(at(tick)[6],16)==limit&65535,"Wrong event address")
        for v in section:
            if int(v[1],16)==event and int(v[8])==depth:
                check(start<=int(v[5],16)<=limit and int(v[6],16)==limit&65535,"Out-of-range text cursor")
    stops=[]
    for stop,tap in zip(info["stops"]if info else ORIGINAL,controls):
        ticks=[int(v[0])for v in section if int(v[5],16)==stop]
        check(ticks and ticks==list(range(ticks[0],tap+1)),"Wrong button response")
        stops.append([ticks[0],tap])
    expected=[bytes.fromhex("a8ae8e"),a.camp_widths.encoded(name)[:len(name)]if name else bytes.fromhex("a49787")]
    if name and len(name)<=2:
        expected.append(expected[-1])
    live=[int(v[0])for v in section if v[5]=="7ED56D"]
    check(len(live)==len(expected),"Wrong lookup count")
    for stamp,raw in zip(live,expected):
        for index in range(len(raw)+1):
            row=at(stamp+index)
            check(int(row[5],16)==0x7ed56d+index and int(row[6],16)==0xd56d+len(raw)
                  and int(row[8])==depth+1 and row[9].startswith(raw.hex()),"Wrong live name")
    check(sum(int(v[8])>depth for v in section)==sum(len(raw)+1 for raw in expected),"Unexpected extra lookup")
    if info:
        bits=info["bits"][265:]
        visited=[p for p,g in groupby(int(v[5],16)for v in section) if p in bits]
        check(visited==[p for p in bits if not name or p!=info["names"][2]],"Changed drawing order")
    return dict(stops=stops,live=live,depth=depth+1,resume=depart)


def compare(root,route,info,candidate):
    prefix="" if route=="B5F" else route+"-"
    old,new=root/(prefix+"control"),root/(prefix+"trial")
    before,prior=read(old,PARENT,route)
    after,shots=read(new,candidate,route)
    first,_,depart,_=PATHS[route[:3]]
    check(prior==shots,"Different screenshot timing")
    for label in prior.values():
        if label not in NAMES:
            check((old/(label+".png")).read_bytes()==(new/(label+".png")).read_bytes(),
                  "Changed surrounding picture "+label)
    check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13]==v[13]
              for u,v in zip(before,after)),"Changed event, location, activity, RNG or party")
    offset=int(before[0][0])
    check(before[:first-offset]==after[:first-offset],"Changed prior gameplay")
    check(all(u[:12]==v[:12] for u,v in zip(before[depart-offset:],after[depart-offset:])),
          "Changed next scene")
    control=dialogue(before,route)
    trial=dialogue(after,route,info)
    check([new[0]-old[0] for old,new in zip(control["stops"],trial["stops"])]==[0,-12,-7,4],
          "Changed pause timing")
    check([y-x for x,y in zip(control["live"],trial["live"])]==[1,1],"Changed lookup timing")
    result=dict(field=len(before),control=control,trial=trial,ink=panels(new,route),after=len(after)-depart+offset)
    if route=="B5F":
        for key in ("entry.bin","trace.tsv","battle.tsv","boss.tsv","boss.z"):
            check((old/key).read_bytes()==(new/key).read_bytes(),"Changed approach or fight "+key)
        boss=(old/"boss.tsv").read_text().splitlines()
        check([int(v.split()[0])for v in boss]==list(range(t.lp.FIGHT,t.lp.RESULT+1)),"Incomplete fight")
        check(after[75788-offset][2]=="04B" and after[-1][1:8]==["B69","04B","248","152","FCD324","D324","0"],
              "Missing street")
        result["boss"]=len(boss)
    else:
        check(after[-1][1:3]==["B66","04F"] and after[-1][5]=="FCD663","Missing next conversation")
    return result


def verify_pair(root,base,*,candidate=SHA):
    return compare(root,"B5F",compile_event(base),candidate)


def verify_branches(root,base,*,candidate=SHA):
    info=compile_event(base)
    return {route:compare(root,route,info,candidate) for route in BRANCHES}


def verify_edits(root,base,*,candidate=SHA):
    info=compile_event(base)
    results={}
    for run in ("B5F","B61","B60-nested"):
        for slot,name in EDITS:
            label=("edit6"if run=="B5F"else run)+"-"+name
            folder=root/label
            rows,_=read(folder,candidate,run,name)
            timing=dialogue(rows,run,info,name)
            edited=a.camp_widths.encoded(name).hex()
            if run=="B5F":
                check(all(v[13]==edited for v in rows) and rows[-1][2]=="04B","Missing edited hero")
            else:
                _,start,end,_=PATHS[run[:3]]
                check(all(v[13]==(edited if start<=int(v[0])<end-49 else "9ba9e5d950505050")for v in rows)
                      and (folder/"next.png").read_bytes()==(root/(run+"-trial")/"next.png").read_bytes(),
                      "Name changed a later event")
            results[label]=dict(ink=panels(folder,run,name),timing=timing)
    return results


def verify(root,base,image):
    check(r.sha(base)==PARENT and build(base)==image and r.sha(image)==SHA,"Wrong farewell build")
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),routing=verify_probes(root,base,image),
                controller=verify_pair(root,base),branches=verify_branches(root,base),edits=verify_edits(root,base))


def record(root,base,image,*,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==PARENT and r.sha(image)==candidate,"Unexpected recording inputs")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        old=pool.submit(capture,root/"control",base,candidate=candidate)
        capture(root/"trial",image,candidate=candidate)
        old.result()
        jobs=[pool.submit(probes,root,image)]
        for route in BRANCHES:
            for label,data in (("control",base),("trial",image)):
                jobs.append(pool.submit(branch,root/f"{route}-{label}",data,root/label/"address.bin",
                                        route,candidate=candidate))
        saved=root/"trial/address.bin"
        for slot,name in EDITS:
            jobs.append(pool.submit(capture,root/f"edit6-{name}",image,candidate=candidate,
                                    checkpoint=saved,slot=slot,name=name))
            for route in ("B61","B60-nested"):
                jobs.append(pool.submit(branch,root/f"{route}-{name}",image,saved,route,candidate=candidate,name=name))
        for job in jobs:
            job.result()


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Khalid’s farewell</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#141f25;color:#eceae4;font:17px/1.5 system-ui}
h1,h2,small,a{color:#ffcf94}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B6A AND B69 &nbsp; / &nbsp; PRIVATE TRIAL</small>
<h1>Khalid’s farewell</h1>
<p>The audience ended several days ago. Mikhail asks Khalid about his plans. Both controller runs start at power-on and use the same four taps. All images come from Snes9x.</p>
<nav><a href="#branches">Other scenes</a><a href="#names">Edited names</a><a href="results.json">Measurements</a></nav>''']
    def frame(directory,key,label):
        data=b64encode((root/directory/(key+".png")).read_bytes()).decode()
        title=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{title}"><figcaption>{title}</figcaption></figure>')
    for index,(key,heading) in enumerate(zip(NAMES,("The question","Lance","A parting request","Lady Monika"))):
        page.append(f"<h2>{heading} · frame {STAMPS[index]:,}</h2><section>")
        frame("control",key,"Japanese")
        frame("trial",key,"Steam "+str(LINES[int(index>0)]))
        page.append("</section>")
    page.append("<h2>Back in Loanne</h2><p>Both runs reach the same street at frame 75,788. The exterior screenshots match.</p><section>")
    frame("trial","gateview","Outside the gate")
    frame("trial","streetview","After leaving the palace")
    page.append('''</section><h2 id="branches">Other scenes · assisted</h2>
<p>B60 and B61 call the same two scripts from different positions. These replays restore a checkpoint, briefly change the route flags, then restore the original flags when the scene begins. Both lead to the question about Katarina’s hair, still in Japanese.</p>''')
    for route in ("B60","B61"):
        page.append("<h3>"+route+"</h3><section>")
        for key in ("talk","farewell","next"):
            frame(route+"-control",key,"Original · "+route)
            frame(route+"-trial",key,"Trial · "+route)
        page.append("</section>")
    page.append('''<h2 id="names">Edited names · assisted</h2>
<p>The title is five pixels from the first letter of the name. These B61 examples substitute a keyboard name for Monika during her farewell. The checks also cover the same names with a deeper script stack in B60 and from an earlier checkpoint in Khalid’s route.</p><section>''')
    for slot,name in EDITS:
        frame("B61-"+name,"farewell","Monika → "+name)
    return "".join(page)+'</section><code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    if len(sys.argv)>=4 and sys.argv[3] in BRANCHES:
        branch_worker(sys.argv[1],Path(sys.argv[2]),*sys.argv[3:])
    else:
        worker(sys.argv[1],*([Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4]]if len(sys.argv)>2 else []))
