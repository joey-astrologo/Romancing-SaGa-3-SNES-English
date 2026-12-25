"""Monika objects to Katarina’s exile in B67 and Katarina answers in B64."""
from contextlib import closing
import ctypes
from itertools import groupby
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import throne_exile as x
from .remaster import check

a=x.a
r=x.r
f=x.f
h=x.h
t=x.t
ROOT=r.WORK/"throne-promise"
SOURCE=x.ROOT/"evidence/test.sfc"
PARENT=x.SHA
LINES=(72831,72788)
DATA="c45e1d4db76d71957e0a4be035b266ee6a0f3b5f81bd9cfbb6170496626e5190"
SLOT=f.TABLE+5*0xb67
ANSWER=f.TABLE+5*0xb64
START=0x5377b0
ACTOR=bytes.fromhex("a18785aa")
PAGES=(("Mikhail,","does that punishment","truly fit the crime!?"),
       ("Thank you, Milord.",),("I will return with the","Masquerade in hand."))


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line IN (72788,72831) ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Changed Steam records")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        for cat,slot,word,raw in (("items",52,"Masquerade",x.c.ITEM+b"PP"),("characters",5,"Mikhail",ACTOR+b"P"*4)):
            check(db.execute("SELECT unity_en,raw FROM slots WHERE category=? AND slot=?",(cat,slot)).fetchone()
                  ==(word,raw),"Changed live reference")
    rev.update({"*item $10":b"\x3a\x10","*NPCname $FC":b"\x4a\xfc"})
    jp=[b"".join(a.sfc.control(tok) or rev[tok]for tok in a.sfc.symbols([v for v in json.loads(j)if not v.startswith(";")]))
        for _,j,_ in reversed(rows)]
    jp[0]+=b"\x2a"
    jp[1]+=b"\x2a\x2a"
    for data,address in zip(jp,(0x3cd665,0x3cd5fd)):
        check(list(a.sfc.occurrences(data,a.sfc.search_space(r.rom_bytes())))==[address],"Wrong promise match")
    values={"*item $10":"Masquerade","*NPCname $05":"Mikhail","*newline":"","*pause":"|"}
    text="".join(values.get(v,v) for _,_,e in reversed(rows) for v in json.loads(e))
    check(text.split("|")==[" ".join(page)for page in PAGES]+[""],"Wrong promise wording")
    return tuple(jp)


def compile_event(base):
    native=source()
    check((base[0x3cd665:0x3cd673],base[0x3cd5fd:0x3cd62a])==native and
          base[SLOT:SLOT+5]==base[ANSWER:ANSWER+5]==bytes(5) and
          base[0x555d83:0x555d88]==bytes.fromhex("4010344f1d"),"Wrong promise calls")
    bits=x.markers(base)
    check(len(bits)==1722 and max(bits)<START,"Changed prior markers")
    script=bytearray()
    masks=bytearray()
    stops=[]
    returns=[]
    def pc():
        return START+len(script)
    for i,page in enumerate(PAGES):
        for j,line in enumerate(page):
            if i==2 or j:
                script.append(0x24)
            count=(a.batch.width(line)+15)//16
            check(count<9,"Promise row overflow")
            blocks=list(a.cartridge.encode_blocks(line,count,a.batch.FONT))
            if (i,j) in ((0,0),(2,1)):
                token,n=(b"\x4a\x05",4)if i==0 else (b"\x3a\x10",6)
                script.extend(token)
                returns.append(pc())
                masks.extend(a.name_window.default_masks(line,a.batch.FONT,max(count,n))[:64*n])
                blocks=blocks[n:]
            for block in blocks:
                bits.append(pc())
                script.extend(block)
        stops.append(pc())
        script.append(0x2c)
        if i==0:
            script.extend(native[0][-1:])
            second=pc()
    script.extend(native[1][-2:])
    check(pc()<0x537900 and len(masks)==640,"Promise bounds")
    return dict(script=bytes(script),masks=bytes(masks),bits=bits,stops=stops,returns=returns,
                events={0xb67:(START,second),0xb64:(second,pc())})


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/"link").write_text("[objects]\ncode.o\n")
        args=[v for key,value in zip(("NameReturn","ItemReturn","ObjectionLimit","ReplyLimit"),
                                      (*info["returns"],*(end for _,end in info["events"].values())))
              for v in ("-D",f"{key}={value&65535}")]
        subprocess.run(["wla-65816",*args,"-o","code.o",r.ROOT/"asm/throne_promise.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (d/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected exile parent")
    info=compile_event(base)
    code=assemble(info)
    check(len(code)<=320 and base[0x537a85:0x537a8b]==bytes.fromhex("a578c57bf002") and
          base[0x557b00:0x557bd0]==f.custom(base),"Wrong live name readers")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x537ac0,code),(0x537900,info["masks"][:256]),(0x537e80,info["masks"][256:])):
        check(base[pos:pos+len(data)]==base[pos-0x400000:pos-0x400000+len(data)],"Occupied promise space")
        out[pos:pos+len(data)]=data
    for pos,old,new in ((0x537a2e,"e22080eb","4cc07aea"),(0x550082,"a9","04"),(0x550087,"00000000","5c407b53")):
        data=bytes.fromhex(new)
        check(base[pos:pos+len(data)]==bytes.fromhex(old),"Wrong previous guard")
        out[pos:pos+len(data)]=data
    for event,(pc,end) in info["events"].items():
        a.event_direct.SLOT.pack_into(out,f.TABLE+event*5,pc&65535,0x53,end&65535)
    for pc in info["bits"][1722:]:
        idx,bit=divmod(pc-0x530000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x540000+idx]&(1<<bit),"Duplicate bank 53 marker")
        out[0x540000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="31863dc9ca233a476e87731308b8a327a766bedac88596c78eb1375545b23e74"
AREAS=((SLOT,SLOT+5),(ANSWER,ANSWER+5),(START,0x537849),(0x537900,0x537a00),(0x537ac0,0x537b7b),
       (0x537e80,0x538000),(0x537a2e,0x537a32),(0x550082,0x550083),(0x550087,0x55008b),(0x540ef6,0x540f09))
STAMPS=(78160,78460,78660,78860,79060)
TAPS=(*x.TAPS,78500,78700,78900)
EDITS=h.EDITS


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
                check(saved is None,"Repeated B67")
                saved=ctypes.string_at(ram+0xf000,1)+ctypes.string_at(ram+0xf300,8)
                ctypes.memmove(ram+0xf000,b"\x05",1)
                ctypes.memmove(ram+0xf300,a.camp_widths.encoded(name),8)
                print("edited",frame+t.ENTRY-1,name,saved.hex(),flush=True)
            if saved and pc==START+2:
                ctypes.memmove(ram+0xf000,saved[:1],1)
                ctypes.memmove(ram+0xf300,saved[1:],8)
                print("removed",frame+t.ENTRY-1,name,saved.hex(),flush=True)
                saved=b""
            return button(frame,hero)
        with patch.object(a.CORE,"button",inject):
            run(*args,**kwargs)
        check(not name or saved==b"","Missing name restore")
    taps=TAPS+((77600,)if route.startswith("B60")else ())
    with patch.object(a.CORE,"run",edit),patch.object(f,"BRANCH_STAMPS",STAMPS),patch.object(f,"BRANCH_TAPS",taps):
        f.branch_worker(digest,checkpoint,route)


def branch(folder,image,checkpoint,route,*,candidate=SHA,name=None):
    digest=r.sha(image)
    check(digest in (PARENT,candidate) and route in f.BRANCHES,"Wrong fixture")
    check(not name or (digest==candidate and name in EDITS),"Bad edited Mikhail")
    h._capture(folder,image,digest,str(checkpoint.resolve()),route,*([name] if name else []),module="tools.throne_promise")


probes=t.probes


def verify_probes(root,base,image):
    info=compile_event(base)
    for key in ("selector","markers53"):
        check((root/key/"sha256.txt").read_text().strip()==r.sha(image),"Wrong routing probe")
    rows=[]
    for n,_,lo,hi in a.sfc.event_ranges(r.rom_bytes()):
        start,bank,end=a.event_direct.SLOT.unpack_from(base,f.TABLE+n*5)
        if n in info["events"]:
            lo,hi=info["events"][n]
            start,bank,end=lo&65535,0x53,hi&65535
        if not bank:
            start,bank,end=lo&65535,0xc0+(lo>>16),hi&65535
        rows.append(f"{n:03X}\t{bank:02X}\t{start:04X}\t{end:04X}\t1")
    check(len(rows)==3072 and (root/"selector/lookups.tsv").read_text().splitlines()==rows,"Changed directory")
    earlier=f.k.s.f.bitmap(base)
    check(x.markers(image)==info["bits"] and f.k.s.f.bitmap(image)==earlier,"Wrong marker data")
    def sample(bank,points):
        active=set(points)
        return bytes(49 if bank+i-1 in active else 48 for i in range(65536))
    data=sample(0x530000,info["bits"])+b"0"*32769+sample(0x550000,earlier)+b"0"*65538
    check((root/"markers53/routes.bin").read_bytes()==data,"Wrong marker dispatch")
    return dict(slots=len(rows),bank53=len(info["bits"]),bank55=len(earlier),samples=len(data))


def verify_pair(root,base,*,candidate=SHA,parent=PARENT):
    return h.verify_pair(root,base,candidate=candidate,parent=parent)



KATARINA={11000:"cell",11170:"rescue",14000:"audience",16676:"hair",16774:"first",
          16857:"confess",16919:"ask",16949:"resolve",17007:"sentence",17064:"exile",
          17126:"talk",17158:"sister",17217:"farewell",17247:"next",17540:"reply",
          17605:"answer",17700:"leave",18070:"city"}


def keys(frame,old):
    if 11001<=frame<11017:
        return a.CORE.LEFT
    if 11017<=frame<11125:
        return a.CORE.DOWN
    if frame>=17100 and frame-frame%30 in (17100,17190):
        return None
    return old(frame,"wait")


def cold(digest,mode=None):
    """Read-only Snes9x trace from boot. No branch gate, name edits or state loads."""
    lib=a.library()
    path=Path.cwd()/"test.sfc"
    check(r.sha(path.read_bytes())==digest,"Wrong cold image")
    from . import dill_storm
    from . import fennel_input
    storm=dill_storm.inserted(path.read_bytes())
    bedroom=fennel_input.town(path.read_bytes())
    old=a.CORE.button
    def sample(frame,hero):
        button=pressure(mode,frame,old)if mode else keys(frame,old)
        if storm and 2610<=frame<=2673:
            button=dill_storm.button(frame-1)
        button=bedroom.get(frame-1,button)
        ram=lib.retro_get_memory_data(2)
        def read(pos,size=2):
            return int.from_bytes(ctypes.string_at(ram+pos,size),"little")
        log.write(f"{frame-1} {read(0xd51b):03X} {read(0xd0a7):03X} {read(0xd9aa)} {read(0xd9ac)} "
                  f"{read(0x78,3):06X} {read(0x7b):04X} {read(0x76,1)} {read(0x77,1)} "
                  f"{ctypes.string_at(ram+0xd56d,8).hex()} {read(0x914)} {r.sha(ctypes.string_at(ram+0xf000,0x500))} "
                  f"{r.sha(ctypes.string_at(ram,0x20000))} {ctypes.string_at(ram+0xf300,8).hex()} {button}\n")
        return button
    with open("field.tsv","w")as log,patch.object(a.CORE,"button",sample),patch.object(a.CORE,"natural_shots",return_value=PRESS[mode]if mode else KATARINA):
        a.CORE.run(r.CORES/"snes9x_libretro.dylib",path,r.fills()["FF"],"field-katarina")


def kat(folder,image,*,candidate=SHA):
    digest=r.sha(image)
    check(digest in (candidate,PARENT),"Unexpected cold image")
    h._capture(folder,image,digest,"katarina",module="tools.throne_promise")


def speech(rows,route,info=None,name=None):
    natural=route=="Katarina"
    level=1+int(natural or route=="B60-nested")
    first=17084 if natural else 78212+2*int(route=="B61")
    taps=(17130,17160,17220)if natural else TAPS[-3:]
    second=taps[0]+8
    next_tick=taps[2]+9+int(natural or route=="B61")
    origin=0 if natural else t.ENTRY
    def at(tick):
        return rows[tick-origin]
    check(at(next_tick)[1]=="B6C" and at(next_tick)[5]=="FCD741" and at(next_tick+16)[5]=="FCD74D",
          "Missing next speaker")
    limits=info["events"]if info else{0xb67:(0xfcd665,0xfcd673),0xb64:(0xfcd5fd,0xfcd62a)}
    for event,start,end in ((0xb67,first,taps[0]+4),(0xb64,second,taps[2]+5)):
        lo,hi=limits[event]
        check(int(at(start)[5],16)==lo and all(int(v[1],16)==event and
              (int(v[8])==level+1 or (int(v[8])==level and lo<=int(v[5],16)<hi and int(v[6],16)==hi&65535))
              for v in rows[start-origin:end-origin]),"Wrong event or range")
    section=rows[first-origin:next_tick-origin]
    if info:
        marks=info["bits"][1722:]
        check([pc for pc,g in groupby(int(v[5],16)for v in section)if pc in marks]==marks,"Wrong block order")
    actor=a.camp_widths.encoded(name)[:len(name)]if name else ACTOR if info else bytes.fromhex("552129ed")
    live=[int(v[0]) for v in section if v[5]=="7ED56D"]
    check(live==[first+(1 if info else 10),taps[1]+(11 if info else 5)],"Wrong live references")
    count=0
    for i,(stamp,raw)in enumerate(zip(live,(actor,x.c.ITEM))):
        offsets=(0,1,3,4)if not i and not info else range(len(raw)+1)
        for j,offset in enumerate(offsets):
            v=at(stamp+j)
            check(int(v[5],16)==0x7ed56d+offset and int(v[6],16)==0xd56d+len(raw)
                  and int(v[8])==level+1 and v[9].startswith(raw.hex()),"Bad live reference")
        count+=len(offsets)
        if info:
            check(int(at(stamp+len(offsets))[5],16)==info["returns"][i],"Wrong live return")
    check(sum(int(v[8])==level+1 for v in section)==count,"Extra live cursor")
    waits=[]
    starts=[first+19+len(actor),second+7,taps[1]+19]if info else[first+15,second+16,taps[1]+26]
    for stop,start,end in zip(info["stops"]if info else (0xfcd671,0xfcd611,0xfcd627),starts,taps):
        hits=[int(v[0])for v in section if int(v[5],16)==stop]
        check(hits==list(range(start,end+1)),"Wrong pause "+hex(stop))
        waits.append([start,end])
    return dict(depth=level+1,first=first,reply=second,live=live,waits=waits,next=next_tick)


def panels(folder,route,name=None):
    from . import grant_check,latin
    def draw(lines,left,top):
        return {(left+i,top+16*j+v)for j,line in enumerate(lines)
                for i,v in latin.compose(line,a.batch.FONT)[0]}
    def match(key,expected):
        actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(folder/(key+".png")))if v}
        check(actual==expected,f"{folder.name}/{key} differs by {len(actual^expected)} pixels")
        return actual
    if route=="Katarina":
        # This layout differs from both assisted views. The full B63 window
        # remains below Mikhail until he finishes the terms of exile.
        match("hair",draw(h.PAGES[0]+h.PAGES[1],48,143))
        match("first",draw(h.PAGES[2],64,135))
        for index,key in enumerate(("confess","ask")):
            match(key,draw(x.c.PAGES[index],16,135))
        for i,key in enumerate(("resolve","sentence","exile")):
            match(key,draw(sum(x.PAGES[:i+1],())[-4:],16,47)|draw(x.c.PAGES[1],16,135))
        first,second=(48,143),(64,135)
    elif route=="B61":
        first,second=(48,135),(64,143)
    else:
        first,second=(32,111),(48,111)
    objection=(name+",",*PAGES[0][1:])if name else PAGES[0]
    question=match("talk",draw(objection,*first))
    thanks=match("sister",draw(PAGES[1],*second))
    reply=match("farewell",draw(PAGES[1]+PAGES[2],*second))
    xs={u-second[0]for u,v in reply if v>=second[1]+32}
    for pivot in (64,76):
        check(min(u for u in xs if u>=pivot)-max(u for u in xs if u<pivot)-1==5,"Bad Masquerade gap")
    return [len(question),len(thanks),len(reply)]


def _pair(left,right,start,after,origin):
    check(left[:start-origin]==right[:start-origin],"Changed approach")
    check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13:]==v[13:]
              for u,v in zip(left,right)),"Changed position, actor, party, activity, RNG or input")
    check(all(u[:12]==v[:12]for u,v in zip(left[after-origin:],right[after-origin:])),"Changed next scene")


def verify_katarina(root,base,*,candidate=SHA,parent=PARENT):
    check(r.sha(base)==parent,"Wrong Katarina control")
    old,new=root/"Katarina-control",root/"Katarina-trial"
    def read(folder,digest):
        check((folder/"sha256.txt").read_text()==digest,"Wrong controller replay")
        core=json.loads((folder/"core.json").read_text())
        check(core["core"]=="Snes9x" and core["route"]=="field-katarina" and core["frames"]==max(KATARINA)
              and core["captures"]=={str(k):v for k,v in KATARINA.items()},"Missing controller captures")
        rows=[v.split()for v in (folder/"field.tsv").read_text().splitlines()]
        check(len(rows)==core["frames"] and all(len(v)==15 and int(v[0])==i and
              v[14]==str(keys(i+1,a.CORE.button))for i,v in enumerate(rows)),"Changed controller movie")
        gates={11000:"40D",11122:"412",11824:"B59",16582:"B66",16688:"B62",16805:"B63",
               16927:"B6B",17084:"B67",17138:"B64",17230:"B6C",17314:"B65",17556:"B6D",
               17851:"494",18018:"496"}
        check(all(rows[i][1]==event and rows[i][13]=="8791a99650505050"for i,event in gates.items())
              and rows[-1][1:9]==["496","04B","248","736","FB0E28","0E28","0","0"],"Missed Katarina route")
        return rows
    left,right=read(old,parent),read(new,candidate)
    original=speech(left,"Katarina")
    translated=speech(right,"Katarina",compile_event(base))
    _pair(left,right,translated["first"],17225,0)
    for key in KATARINA.values():
        if key not in ("talk","sister","farewell"):
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed transition "+key)
    return dict(control=original,trial=translated,field=len(right),pictures=len(KATARINA),
                ink=panels(new,"Katarina"))


def verify_branches(root,base,*,candidate=SHA,parent=PARENT):
    check(r.sha(base)==parent,"Wrong branch control")
    info=compile_event(base)
    result={}
    for route in f.BRANCHES:
        old,new=root/(route+"-control"),root/(route+"-trial")
        left=h.read(old,parent,route,stamps=STAMPS)
        right=h.read(new,candidate,route,stamps=STAMPS)
        original=speech(left,route)
        translated=speech(right,route,info)
        _pair(left,right,translated["first"],78905,t.ENTRY)
        for key in ("after","next"):
            check((new/(key+".png")).read_bytes()==(old/(key+".png")).read_bytes(),"Changed other speaker")
        result[route]=dict(control=original,trial=translated,field=len(right),ink=panels(new,route))
    return result


def verify_edits(root,base,*,candidate=SHA):
    info=compile_event(base)
    result={}
    for route in ("B60","B60-nested"):
        control=root/(route+"-trial")
        default=h.read(control,candidate,route,stamps=STAMPS)
        for name in EDITS:
            folder=root/(route+"-"+name)
            rows=h.read(folder,candidate,route,stamps=STAMPS)
            timing=speech(rows,route,info,name)
            start=timing["first"]
            end=start+2+len(name)
            log=(folder/"log").read_text().splitlines()
            check(f"edited {start} {name} 049ba9e5d950505050"in log and
                  f"removed {end} {name} 049ba9e5d950505050"in log,"Failed to restore the live name")
            raw=a.camp_widths.encoded(name).hex()
            check(all(v[13]==(raw if start<=int(v[0])<end else "9ba9e5d950505050")for v in rows),
                  "Wrong assisted name")
            check(all(u[:5]==v[:5] and u[7]==v[7] and u[10]==v[10] and
                      (start<=int(v[0])<end or u[11]==v[11]) for u,v in zip(default,rows)),"Changed player state")
            for key in ("after","sister","farewell","next"):
                check((folder/(key+".png")).read_bytes()==(control/(key+".png")).read_bytes(),
                      "Changed other dialogue")
            result[folder.name]=dict(timing=timing,ink=panels(folder,route,name))
    return result


PRESS={ "single":{17126:"talk",17300:"released"},
        "rapid":{17126:"talk",18015:"road",18240:"released"},
        "gate":{17126:"talk",18145:"warning",18240:"released"},
        "timed":{17126:"talk",17158:"sister",17217:"farewell",18070:"city"} }
TIMED="ff528ef9ddb558d0c66e709c6b75fd36f8b309f89760b93a032c2c61a0bc784d"


def delayed(base):
    """Diagnostic only. Add native skip commands to align both B64 wait PCs."""
    info=compile_event(base)
    script=bytearray(info["script"])
    for i,n in ((2,7),(1,9)):
        stop=info["stops"][i]
        script[stop-START:stop-START]=bytes.fromhex("4e0150")*n
        def shift(points):
            return [pt+3*n if pt>=stop else pt for pt in points]
        for key in ("stops","returns","bits"):
            info[key]=shift(info[key])
        info["events"][0xb64]=tuple(shift(info["events"][0xb64]))
    info["script"]=bytes(script)
    check(info["events"][0xb64][1]<0x537900,"Diagnostic overflow")
    with patch.object(sys.modules[__name__],"compile_event",return_value=info):
        image=build(base)
    check(r.sha(image)==TIMED,"Changed diagnostic")
    return image


def pressure(mode,frame,old):
    if frame<=17070:
        return keys(frame,old)
    if mode=="single" and frame>=17190:
        return a.CORE.A if frame==17190 else None
    if mode=="gate" and frame>=17900:
        return a.CORE.A if frame==18150 else None
    if mode=="rapid" and frame>18063:
        return None
    return old(frame,"wait")


def record_edges(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==PARENT and r.sha(image)==SHA,"Wrong edge images")
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(h._capture,root/(mode+"-"+label),data,r.sha(data),mode,module="tools.throne_promise")
              for mode in PRESS for label,data in ((("trial",delayed(base)),)if mode=="timed"
                                                  else (("control",base),("trial",image)))]
        for job in jobs:
            job.result()



def verify_edges(root):
    def read(mode,label,digest):
        folder=root/(mode+"-"+label)
        check((folder/"sha256.txt").read_text()==digest,"Wrong input test")
        core=json.loads((folder/"core.json").read_text())
        check(core["core"]=="Snes9x" and core["route"]=="field-katarina" and core["frames"]==max(PRESS[mode])
              and core["captures"]=={str(k):v for k,v in PRESS[mode].items()},"Missing edge captures")
        rows=[v.split()for v in (folder/"field.tsv").read_text().splitlines()]
        check(len(rows)==core["frames"] and all(len(v)==15 and int(v[0])==i and
              v[14]==str(pressure(mode,i+1,a.CORE.button))for i,v in enumerate(rows)),"Changed input movie")
        return rows
    def between(rows,pc,first,last):
        check(all(v[5]==pc for v in rows[first:last+1]) and rows[first-1][5]!=pc,"Wrong wait at "+pc)
    for mode in ("single","rapid","gate"):
        left,right=read(mode,"control",PARENT),read(mode,"trial",SHA)
        _pair(left[:17191],right[:17191],17084,17191,0)
        between(left,"FCD627",17186,17190)
        between(right,"537846",17179,17190)
        check(right[17200][5]=="FCD741","Missed early press")
        if mode=="single":
            between(left,"FCD627",17186,17299)
            between(right,"FCD74D",17216,17299)
            check(all(u[10:12]==v[10:12] for u,v in zip(left,right)),"Single tap changed party")
            continue
        check(left[17230][5]=="FCD741" and all(a[1:11]==b[1:11] for a,b in
              zip(left[17230:18061],right[17200:18031])),"Unexpected events on fast advance")
        if mode=="gate":
            check(all(v[5]=="FB3495"for rows in (left,right)for v in rows[18060:18151])
                  and all(rows[18169][5]=="FB1C40"for rows in (left,right)),"Unrequested city exit")
            check(all(u[:12]==v[:12]for u,v in zip(left[18060:],right[18060:])),"Changed street state")
        else:
            check(left[18079][5]==right[18049][5]=="FB1C40" and
                  all(u[:12]==v[:12]for u,v in zip(left[18162:],right[18162:])),"Different final exit")
    diagnostic=read("timed","trial",TIMED)
    between(diagnostic,"537835",17154,17160)
    between(diagnostic,"537876",17186,17190)
    check(diagnostic[17200][5]=="FCD741","Unexpected delayed trial")
    return dict(single=["B64","B6C"],rapid=[18079,18049],gate=[18169,18169],
                diagnostic=dict(sha256=TIMED,waits=[17154,17186],next=17200))


def record(root,base,image,*,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==PARENT and r.sha(image)==candidate,"Unexpected promise images")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        old=pool.submit(f.capture,root/"control",base,candidate=PARENT)
        f.capture(root/"trial",image,candidate=candidate)
        old.result()
        jobs=[pool.submit(probes,root,image)]
        for label,data in (("control",base),("trial",image)):
            jobs.append(pool.submit(kat,root/("Katarina-"+label),data,candidate=candidate))
            for route in f.BRANCHES:
                jobs.append(pool.submit(branch,root/(route+"-"+label),data,root/label/"address.bin",route,candidate=candidate))
        for route in ("B60","B60-nested"):
            for name in EDITS:
                jobs.append(pool.submit(branch,root/(route+"-"+name),image,root/"trial/address.bin",route,
                                        candidate=candidate,name=name))
        for job in jobs:
            job.result()
    if candidate==SHA:
        record_edges(root,base,image)


def verify(root,base,image):
    check(r.sha(base)==PARENT and r.sha(image)==SHA and build(base)==image and (root/"test.sfc").read_bytes()==image,
          "Wrong promise images")
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),controller=verify_pair(root,base),
                katarina=verify_katarina(root,base),branches=verify_branches(root,base),
                edits=verify_edits(root,base),routing=verify_probes(root,base,image),edges=verify_edges(root))


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    title="Chestnut"if report["sha256"]!=SHA else "Palace trial"
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Katarina’s promise</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#121d24;color:#f5f1e6;font:17px/1.5 system-ui}
h1,h2,small,a,summary{color:#ffd49a}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem;color:#c0ebdc}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}details{margin-top:1rem}summary{cursor:pointer;margin:.5rem 0}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B67 + B64 &nbsp; / &nbsp; '''+title.upper()+'''</small>
<h1>Katarina’s promise</h1>
<p>On Katarina’s route, Monika questions Mikhail’s sentence. Katarina promises to retrieve the Masquerade. Each pair below shows the same frame in Snes9x with matching controller inputs from power-on.</p>
<nav><a href="#approach">From the cell</a><a href="#B60">Other viewpoints</a>
<a href="#names">Edited names</a><a href="results.json">Measurements</a></nav>''']
    def frame(directory,key,label):
        data=b64encode((root/directory/(key+".png")).read_bytes()).decode()
        caption=escape(label)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    def compare(route,ticks):
        for key,stamp,label in zip(("talk","sister","farewell"),ticks,("Monika · 72831","Katarina · 72788","Katarina · 72788")):
            page.append("<section>")
            frame(route+"-control",key,f"Japanese · frame {stamp:,}")
            frame(route+"-trial",key,"Steam · "+label)
            page.append("</section>")
    page.append('<h2>Controller only · Katarina</h2>')
    compare("Katarina",(17126,17158,17217))
    page.append('''<p>The Japanese dialogue uses a family title for Mikhail. Steam addresses him by name. The game looks up his name and the sword while it draws the lines. Both versions reach the next speaker on frame 17,230.</p>
<h2 id="approach">From the cell to the city</h2><p>The player moves left and down to exit the cell. Event 412 leads to the audience and a second view of the throne room. The final pair shows how far this trial reaches.</p>''')
    for left,right in ((("cell","The cell"),("rescue","Event 412")),
                       (("hair","The haircut"),("first","Milady")),
                       (("confess","The confession"),("ask","Katarina’s request")),
                       (("resolve","Mikhail’s answer"),("sentence","The sword")),
                       (("exile","The sentence"),("next","B6C still in Japanese")),
                       (("leave","Leaving the palace"),("city","Outside Loanne"))):
        page.append("<section>")
        for key,label in (left,right):
            frame("Katarina-trial",key,label)
        page.append("</section>")
    for route,actor in (("B60","Mikhail"),("B61","Monika")):
        page.append(f'<h2 id="{route}">Assisted replay · {actor} · {route}</h2>')
        page.append('<p>These views start from a post-battle checkpoint. Temporary flags select the speaker’s branch. The original flags return on entry.</p>')
        compare(route,STAMPS[1:4])
    page.append('''<h2 id="names">Assisted name edits</h2>
<p>For this test, Mikhail temporarily becomes the player during the name lookup. The same six names passed at both call depths. Each comma sits beside the last letter.</p><section>''')
    for name in EDITS:
        frame("B60-nested-"+name,"talk",name+" · nested B60")
    page.append("</section>")
    if "edges"in report:
        page.append('''<h2>One early press</h2><p>A single frame of A at 17,190 advances the English version once. The Japanese version still waits for input. These are separate controller runs with no further presses.</p><section>''')
        for side,label in (("control","Japanese · B64"),("trial","English trial · B6C")):
            frame("single-"+side,"released",label+" · frame 17,300")
        page.append("</section>")
    return "".join(page)+'<code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    mode=sys.argv[2]
    if mode=="katarina":
        cold(sys.argv[1])
    elif mode in PRESS:
        cold(sys.argv[1],mode)
    else:
        worker(sys.argv[1],Path(sys.argv[2]),*sys.argv[3:])
