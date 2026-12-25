"""Mikhail's final question and Katarina's refusal, B6C, B65 and B6D."""
from contextlib import closing
from itertools import groupby
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import chestnut_promise as cp
from .remaster import check

p=cp.p
a=p.a
r=p.r
f=p.f
h=p.h
t=p.t
ROOT=r.WORK/"throne-resolve"
PARENT=cp.SHA
SOURCE=cp.ROOT/"test.sfc"
LINES=(72914,72805,72807,72809,72935)
DATA="7df1358e820ca53e9fd0a4aae08ce0c0022de7a71971a70c0b9e7c74ac737afa"
START=0x536ba0
MIRROR="6505a998e15d56794683b5c31c7d89afae29330f42cc9a3d83cc57dd9f480055"
PAGES=(("There is nary a soldier in","the army who can match","you for skill in combat."),
       ("What foe managed to wrestle","the Masquerade from you?"),
       ("I...",),("I'm afraid I","cannot say..."),
       ("If you do not wish to confess,","then I will not force you.","Make haste!"))
NATIVE={0xb6c:(0x3cd741,0x3cd77a),0xb65:(0x3cd62a,0x3cd64c),0xb6d:(0x3cd77a,0x3cd79d)}


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line IN "
                        "(72914,72805,72807,72809,72935) ORDER BY line").fetchall()
        check(r.sha(json.dumps(rows).encode())==DATA,"Changed Steam question")
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        check(db.execute("SELECT unity_en,raw FROM slots WHERE category='items' AND slot=52").fetchone()
              ==("Masquerade",p.x.c.ITEM+b"PP"),"Changed sword")
    rev.update({"*item $10":b"\x3a\x10","一":b"\xe5"})
    def encode(j):
        # Discard the remaster-only pause and the new line after each original
        # automatic wrap. The other line breaks were explicit SFC controls.
        cells=[v for v in json.loads(j)if not v.startswith((";","*pause;"))]
        return b"".join(a.sfc.control(c)or rev[c] for c in a.sfc.symbols(cells))
    jp={n:encode(j) for n,j,_ in rows}
    native={0xb6c:jp[72914].replace(bytes.fromhex("7c2421e1"),bytes.fromhex("7c21e1")),
            0xb65:jp[72805]+bytes.fromhex("2b40")+jp[72807]+bytes.fromhex("2b20")+jp[72809],
            0xb6d:jp[72935].replace(bytes.fromhex("e724ee"),bytes.fromhex("e7ee"))+bytes.fromhex("2a2a41016d011720")}
    space=a.sfc.search_space(r.rom_bytes())
    for n,(start,end)in NATIVE.items():
        check(len(native[n])==end-start and list(a.sfc.occurrences(native[n],space))==[start],
              f"Wrong original {n:X} dialogue")
    values={"*item $10":"Masquerade","*newline":"","*pause":"|"}
    en={n:"".join(values.get(v,v)for v in json.loads(e))for n,_,e in rows}
    check([en[n]for n in LINES]==[" ".join(PAGES[0])+"|"+" ".join(PAGES[1])+"|",PAGES[2][0],"",
                                  " ".join(PAGES[3])+"|"," ".join(PAGES[4])+"|"],"Wrong Steam reflow")
    return native


def compile_event(base):
    native=source()
    for n,(start,end) in NATIVE.items():
        slot=f.TABLE+n*5
        check(base[start:end]==native[n] and base[slot:slot+5]==bytes(5),"Unexpected event")
    check(base[0x555d83:0x555d88]==bytes.fromhex("4010344f1d"),"Wrong item assignment")
    check(r.sha(base[START:0x537000])==r.sha(base[START-0x400000:0x137000])==MIRROR and
          base[START:0x537000]==r.rom_bytes()[0x136ba0:0x137000],"Occupied B6C space")
    bits=p.x.markers(base)
    check(len(bits)==1752 and not any(base[0x540d74:0x540e00]),"Changed bank 53 markers")
    script=bytearray()
    stops=[]
    timers=[]
    marks=[]
    events={}
    def pc():
        return START+len(script)
    def emit(blocks):
        for block in blocks:
            marks.append(pc())
            script.extend(block)
    for i,page in enumerate(PAGES):
        if i in (0,2,4):
            start=pc()
        for j,line in enumerate(page):
            if j or i in (1,3):
                script.append(0x24)
            n=(a.batch.width(line)+15)//16
            check(n<(9 if i in (2,3)else 14),"Row overflow")
            blocks=list(a.cartridge.encode_blocks(line,n,a.batch.FONT,limit=14))
            if i==1 and j==1:
                emit(blocks[:1])
                script.extend(bytes.fromhex("3a10"))
                resume=pc()
                masks=a.name_window.default_masks(line,a.batch.FONT,n)[64:448]
                emit(blocks[7:])
            else:
                emit(blocks)
        if i==2:
            script.extend(native[0xb65][1:3])
            timers.append(pc())
            # Leave the middle Steam record silent for its seven dispatches.
            script.extend(bytes.fromhex("4e0150")*7)
            script.extend(native[0xb65][10:12])
            timers.append(pc())
        else:
            stops.append(pc())
            script.append(0x2c)
        if i==4:
            script.extend(native[0xb6d][-8:])
        if i in (1,3,4):
            events[{1:0xb6c,3:0xb65,4:0xb6d}[i]]=(start,pc())
    check(len(masks)==384 and pc()<=0x536e00,"Question overflow")
    return dict(script=bytes(script),masks=masks,bits=sorted(bits+marks),marks=marks,stops=stops,timers=timers,
                events=events,resume=resume)


def assemble(info):
    with tempfile.TemporaryDirectory()as tmp:
        d=Path(tmp)
        (d/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-D",f'ItemReturn={info["resume"]&65535}',
                        "-D",f'Limit={info["events"][0xb6c][1]&65535}',"-o","code.o",
                        r.ROOT/"asm/throne_resolve.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (d/"code.bin").read_bytes()


def build(base):
    check(r.sha(base)==PARENT,"Expected restored Chestnut")
    info=compile_event(base)
    code=assemble(info)
    check(len(code)<=128 and base[0x537aff:0x537b05]==bytes.fromhex("e2205c905bfa")
          and base[0x537a85:0x537a8b]==bytes.fromhex("a578c57bf002"),"Wrong dispatch")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x536e00,info["masks"]),(0x536f80,code),
                     (0x537aff,bytes.fromhex("4c806f"))):
        out[pos:pos+len(data)]=data
    for n,(start,end)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,f.TABLE+n*5,start&65535,0x53,end&65535)
    for pc in info["marks"]:
        idx,bit=divmod(pc-0x530000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x540000+idx]&(1<<bit),"Duplicate marker")
        out[0x540000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="8eed6e650b35b5ecc7ee6e75594b805c9f72ae18d08bc21534602378000c4be8"
AREAS=((f.TABLE+5*0xb65,f.TABLE+5*0xb66),(f.TABLE+5*0xb6c,f.TABLE+5*0xb6e),
       (START,0x536d1c),(0x536e00,0x536fc3),(0x537aff,0x537b02),(0x540d74,0x540da2))
STAMPS=(79030,79260,79660,79960,80300)
TAPS=(*p.TAPS,79060,79300,79700,80000)
KATARINA={11000:"cell",17064:"exile",17126:"monika",17217:"promise",17320:"after",17520:"talk",
          17650:"silence",17870:"sister",18070:"farewell",18145:"leave",18540:"gate",18560:"city",18845:"warning",18860:"outside",18940:"exit"}
ADVANCE=(17350,17550,17900,18100,18550,18850)
approach=p.keys
probes=p.probes


def keys(frame,old):
    if frame<17230:
        return approach(frame,old)
    return a.CORE.A if any(stamp<=frame<stamp+4 for stamp in ADVANCE)else None


LATE=(80300,80600,80900,81200,81500)
MORE=(80350,80650,80950,81250)


def worker(digest,route,checkpoint=None):
    if route=="Katarina":
        with patch.object(p,"keys",keys),patch.object(p,"KATARINA",KATARINA):
            p.cold(digest)
    else:
        late=route.endswith("-later")
        route=route.removesuffix("-later")
        taps=TAPS+(MORE if late else ())+((77600,)if route.startswith("B60")else ())
        with patch.object(f,"BRANCH_STAMPS",LATE if late else STAMPS),patch.object(f,"BRANCH_TAPS",taps):
            f.branch_worker(digest,Path(checkpoint),route)


def capture(folder,image,route,checkpoint=None,*,candidate=SHA):
    digest=r.sha(image)
    check(digest in (PARENT,candidate) and route.removesuffix("-later") in ("Katarina",*f.BRANCHES),"Wrong capture")
    check((route=="Katarina")== (checkpoint is None),"Bad checkpoint")
    h._capture(folder,image,digest,route,*([str(checkpoint.resolve())] if checkpoint else []),
               module="tools.throne_resolve")


JOINED=r.WORK/"dogwood/joined/palace"
DOGWOOD="04c3d7f7f3393ab9dea7775ed283824f362c675ba1e8bf2251036ab941a6d557"


def combined():
    base=(cp.GUARD/"test.sfc").read_bytes()
    check(r.sha(base)==cp.GUARDED,"Wrong guard")
    result=bytearray(base)
    source=SOURCE.read_bytes()
    study=build(source)
    check(r.sha(study)==SHA,"Changed isolated image")
    for lo,hi in AREAS:
        check(base[lo:hi]==source[lo:hi],"Changed Dogwood area")
        result[lo:hi]=study[lo:hi]
    image=a.army.prev.inventory_heading.checksum(result)
    check(r.sha(image)==DOGWOOD,"Wrong Dogwood")
    return base,image


def record_joined(root=JOINED):
    record(root,*combined(),candidate=DOGWOOD,parent=cp.GUARDED)


def record(root,base,image,*,candidate=SHA,parent=PARENT):
    from concurrent.futures import ThreadPoolExecutor
    import shutil
    check(r.sha(base)==parent and r.sha(image)==candidate and parent in (PARENT,cp.GUARDED),"Wrong pair")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    shutil.copytree((cp.ROOT if parent==PARENT else cp.GUARD)/"trial",root/"control")
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/("Katarina-"+side),data,"Katarina",candidate=r.sha(data))
              for side,data in (("control",base),("trial",image))]
        jobs.append(pool.submit(f.capture,root/"trial",image,candidate=candidate))
        jobs.append(pool.submit(probes,root,image))
        for route in (*f.BRANCHES,"B60-later","B61-later"):
            for side,data in (("control",base),("trial",image)):
                jobs.append(pool.submit(capture,root/(route+"-"+side),data,route,
                                        root/"control/address.bin",candidate=r.sha(data)))
        for job in jobs:
            job.result()


def verify_pair(root,base,*,candidate=SHA,parent=PARENT):
    return h.verify_pair(root,base,candidate=candidate,parent=parent)


def verify_probes(root,base,image):
    with patch.object(p,"compile_event",return_value=compile_event(base)):
        return p.verify_probes(root,base,image)


def speech(rows,route,info=None):
    natural=route=="Katarina"
    level=1+int(route in ("Katarina","B60-nested"))
    taps=ADVANCE[:4]if natural else TAPS[-4:]
    start=17230 if natural else 78909+int(route=="B61")
    second=taps[1]+(4 if natural else 5)
    last=taps[2]+6
    origin=0 if natural else t.ENTRY
    def at(tick):
        return rows[tick-origin]
    limits=info["events"]if info else{n:(lo+0xc00000,hi+0xc00000)for n,(lo,hi)in NATIVE.items()}
    for event,first,end in ((0xb6c,start,taps[1]),(0xb65,second,taps[2]),(0xb6d,last,taps[3]+9)):
        lo,hi=limits[event]
        check(int(at(first)[5],16)==lo and all(int(v[1],16)==event and
              (int(v[8])==level+1 or (int(v[8])==level and lo<=int(v[5],16)<=hi and int(v[6],16)==hi&65535))
              for v in rows[first-origin:end+1-origin]),"Wrong event or range")
    section=rows[start-origin:taps[3]+10-origin]
    check(int(section[-1][5],16)==limits[0xb6d][1] and section[-1][1]=="B6D",
          "Caller did not reach B6D limit")
    if info:
        marks=info["marks"]
        check([pc for pc,g in groupby(int(v[5],16)for v in section)if pc in marks]==marks,"Wrong block order")
    actor=bytes.fromhex("8791a996")
    sword=p.x.c.ITEM
    live=[int(v[0])for v in section if v[5]=="7ED56D"]
    expected=[taps[0]+17]if info else [start+1,taps[0]+11,last+24]
    check(live==expected,"Unknown live call")
    count=0
    for stamp,raw in zip(live,[sword]if info else[actor,sword,actor]):
        for i in range(len(raw)+1):
            v=at(stamp+i)
            check(int(v[5],16)==0x7ed56d+i and int(v[6],16)==0xd56d+len(raw)
                  and int(v[8])==level+1 and v[9].startswith(raw.hex()),"Wrong actor or item")
        count+=len(raw)+1
    check(sum(int(v[8])==level+1 for v in section)==count,"Extra lookup")
    if info:
        check(int(at(live[0]+7)[5],16)==info["resume"],"Item resumed at wrong byte")
    def hold(pc,first,end):
        hits=[int(v[0])for v in section if int(v[5],16)==pc]
        check(hits==list(range(first,end+1)),"Wrong wait at "+hex(pc))
        return [first,end]
    starts=(start+27,taps[0]+26,second+217,last+29)if info else(start+16,taps[0]+50,second+224,last+30)
    stops=info["stops"]if info else (0xfcd74d,0xfcd779,0xfcd64b,0xfcd794)
    waits=[hold(pc,i,j)for pc,i,j in zip(stops,starts,taps)]
    clocks=info["timers"]if info else(0xfcd62d,0xfcd636)
    timers=[hold(clocks[0],second+3,second+132),hold(clocks[1],second+141,second+206)]
    return dict(first=start,reply=second,last=last,depth=level+1,live=live,waits=waits,timers=timers,
                limit=taps[3]+9)


def panels(folder,route):
    from . import grant_check,latin
    up,low={"Katarina":(47,(64,135)),"B61":(39,(64,143))}.get(route,(15,(48,111)))
    def draw(lines,left,top):
        return {(left+i,top+16*j+v)for j,line in enumerate(lines)
                for i,v in latin.compose(line,a.batch.FONT)[0]}
    def match(key,expected):
        actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(folder/(key+".png")))if v}
        check(actual==expected,f"{folder.name}/{key} differs by {len(actual^expected)} pixels")
        return actual
    first=draw(PAGES[0],16,up)
    question=draw((PAGES[0]+PAGES[1])[-4:],16,up)
    answer=draw(PAGES[2]+PAGES[3],*low)
    release=draw((PAGES[1]+PAGES[4])[-4:],16,up)
    counts=[len(match("after",first)),len(match("talk",question))]
    if route=="Katarina":
        counts.append(len(match("silence",question|draw(PAGES[2],*low))))
    counts.extend([len(match("sister",question|answer)),len(match("farewell",release|answer))])
    xs={u-16 for u,v in question if up+48<=v<up+64}
    for pivot in (18,85):
        check(min(u for u in xs if u>=pivot)-max(u for u in xs if u<pivot)-1==5,"Wrong live gap")
    return counts


def _compare(left,right,route,info):
    old=speech(left,route)
    new=speech(right,route,info)
    check(left[:new["first"]-int(left[0][0])]==right[:new["first"]-int(right[0][0])],"Changed approach")
    check(all(u[:5]==v[:5] and u[7]==v[7] and u[10:12]==v[10:12] and u[13:]==v[13:]
              for u,v in zip(left,right)),"Changed field, activity, RNG, party or input")
    check(all(u[:9]==v[:9]for u,v in zip(left,right)if int(u[0])>new["limit"]),"Changed caller after B6D")
    return dict(control=old,trial=new,field=len(left))


def verify_katarina(root,base,*,candidate=SHA,parent=PARENT):
    check(r.sha(base)==parent,"Wrong Katarina control")
    old,new=root/"Katarina-control",root/"Katarina-trial"
    def read(folder,digest):
        check((folder/"sha256.txt").read_text()==digest,"Wrong controller replay")
        core=json.loads((folder/"core.json").read_text())
        check(core["core"]=="Snes9x" and core["route"]=="field-katarina" and core["frames"]==max(KATARINA)
              and core["captures"]=={str(k):v for k,v in KATARINA.items()},"Missing shots")
        rows=[v.split()for v in(folder/"field.tsv").read_text().splitlines()]
        check(len(rows)==core["frames"]and all(len(v)==15 and int(v[0])==i and
              v[14]==str(keys(i+1,a.CORE.button)) for i,v in enumerate(rows)),"Changed controller movie")
        check(all(rows[i][1]==event and rows[i][13]=="8791a99650505050" for i,event in
                  ((11122,"412"),(11824,"B59"),(16582,"B66"),(16927,"B6B"),(17084,"B67"),(17138,"B64"),
                   (18611,"494"),(18778,"496"),(18869,"43D"))) and all(v[1]!="B6E"for v in rows) and
              rows[-1][1:9]==["43D","04B","248","748","FB1C4C","1C72","1","0"],"Wrong Katarina route")
        return rows
    left,right=read(old,parent),read(new,candidate)
    result=_compare(left,right,"Katarina",compile_event(base))
    for key in KATARINA.values():
        if key not in ("after","talk","silence","sister","farewell"):
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed transition "+key)
    check(all(v[9].startswith("8791a996")for v in left[17930:]) and
          all(v[9].startswith("a08e87ab83d9")for v in right[17930:]),"Unexpected live text tail")
    result.update(ink=panels(new,"Katarina"),pictures=len(KATARINA),next=18611)
    return result


def verify_branches(root,base,*,candidate=SHA,parent=PARENT):
    check(r.sha(base)==parent,"Wrong branch control")
    info=compile_event(base)
    result={}
    for route in f.BRANCHES:
        old,new=root/(route+"-control"),root/(route+"-trial")
        left=h.read(old,parent,route,stamps=STAMPS)
        right=h.read(new,candidate,route,stamps=STAMPS)
        report=_compare(left,right,route,info)
        following=80116 if route=="B61"else 80082
        at=following-t.ENTRY
        check(right[at][1]=="B70" and right[at][5]=="FCD80C" and right[at+4][5]=="7ED56D"
              and all(u[:12]==v[:12]for u,v in zip(left[at+4:],right[at+4:])),"Missing Julian")
        check((old/"next.png").read_bytes()==(new/"next.png").read_bytes(),"Changed next speaker")
        report.update(ink=panels(new,route),next=following)
        if route!="B60-nested":
            folders=[root/(route+"-later-"+side)for side in ("control","trial")]
            extra=[h.read(folder,digest,route,stamps=LATE)for folder,digest in zip(folders,(parent,candidate))]
            check(extra[0][:len(left)]==left and extra[1][:len(right)]==right,"Wrong extended replay")
            check(all(u[:12]==v[:12] and u[13]==v[13]for u,v in zip(*extra)if int(u[0])>=following+4),
                  "Changed Julian branch")
            start=80655+int(route=="B61")
            check(all(extra[1][tick-t.ENTRY][1]==event and extra[1][tick-t.ENTRY][5]==pc
                      for tick,event,pc in ((80497,"B71","FCD834"),(start,"B6E","FCD79D"),
                                            (80958,"B6E","7ED56D"),(81253,"B72","FCD83F"))),
                  "Missing Princess Guard interview")
            for key in ("after","talk","sister","farewell","next"):
                check((folders[0]/(key+".png")).read_bytes()==(folders[1]/(key+".png")).read_bytes(),
                      "Changed Julian or Monika screenshot")
            report["interview"]=start
        result[route]=report
    return result


def verify(root,base,image,*,candidate=SHA,parent=PARENT):
    check((parent,candidate)in ((PARENT,SHA),(cp.GUARDED,DOGWOOD)) and r.sha(base)==parent
          and r.sha(image)==candidate and (root/"test.sfc").read_bytes()==image,"Unknown pair")
    if candidate==SHA:
        check(build(base)==image,"Changed trial")
    else:
        check(combined()==(base,image),"Changed joined build")
    pair=dict(parent=parent,candidate=candidate)
    return dict(parent=parent,sha256=candidate,lines=list(LINES),controller=verify_pair(root,base,**pair),
                katarina=verify_katarina(root,base,**pair),branches=verify_branches(root,base,**pair),
                routing=verify_probes(root,base,image))


def verify_joined(root=JOINED):
    report=verify(root,*combined(),candidate=DOGWOOD,parent=cp.GUARDED)
    report["restored"]=cp.campaign()
    # Check the new, longer Katarina movie on both matched builds too.
    standalone=ROOT/"evidence"
    for side,digest in (("control",PARENT),("trial",SHA)):
        folder="Katarina-"+side
        check((standalone/folder/"sha256.txt").read_text()==digest,"Unexpected reference")
        for key in ("core.json","field.tsv",*(v+".png" for v in KATARINA.values())):
            check((standalone/folder/key).read_bytes()==(root/folder/key).read_bytes(),
                  "Different Katarina reference "+key)
    return report


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    label="DOGWOOD"if report["sha256"]==DOGWOOD else "STANDALONE"
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Mikhail’s question</title>
<style>
body{margin:auto;max-width:1120px;padding:2rem 4%;background:#121d24;color:#f5f1e6;font:17px/1.5 system-ui}
h1,h2,small,a,summary{color:#ffd49a}h1{font:clamp(2.1rem,6vw,3.8rem) Georgia;margin:.5rem 0}
h2{margin-top:2rem;border-top:1px solid #577;padding-top:1.3rem}p{max-width:80ch}figure{margin:0 0 1em}
img{display:block;image-rendering:pixelated;width:100%}figcaption{margin-top:.4rem;color:#c0ebdc}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}
nav{display:flex;gap:1rem;flex-wrap:wrap}
</style><small>LOANNE PALACE &nbsp; / &nbsp; B6C · B65 · B6D &nbsp; / &nbsp; '''+label+'''</small>
<h1>Mikhail’s question</h1><p>Katarina refuses to say how she lost the Masquerade. These Snes9x captures compare the same controller inputs on the two cartridges, from power-on to the world map.</p>
<nav><a href="#outside">Leaving Loanne</a><a href="#B60">Mikhail’s view</a>
<a href="#B61">Monika’s view</a><a href="#interview">Julian’s arrival</a><a href="results.json">Measurements</a></nav>''']
    def frame(directory,key,text):
        data=b64encode((root/directory/(key+".png")).read_bytes()).decode()
        caption=escape(text)
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
    def compare(route):
        for key,name in (("after","Mikhail · 72914"),("talk","The sword · 72914"),
                         ("silence","The hesitation · 72805"),("sister","The refusal · 72809"),
                         ("farewell","The dismissal · 72935")):
            if key=="silence":
                if route!="Katarina":
                    continue
                page.append('<p>Steam leaves the middle record empty. The game holds “I...” through both original delays before showing the rest of her answer.</p>')
            tick=next(t for t,k in KATARINA.items()if k==key)if route=="Katarina"else STAMPS[("after","talk","sister","farewell").index(key)]
            page.append("<section>")
            frame(route+"-control",key,f"Japanese · frame {tick:,}")
            frame(route+"-trial",key,"Steam · "+name)
            page.append("</section>")
    page.append('<h2>Controller only · Katarina</h2><p>The English script keeps the live sword name. Steam omits Katarina’s name in both of Mikhail’s speeches.</p>')
    compare("Katarina")
    page.append('<h2 id="outside">Leaving Loanne</h2><p>Katarina leaves before Julian arrives. She can try to re-enter the city, where the game shows the exile warning. The map label and warning are still in Japanese.</p><section>')
    for key,text in (("leave","Leaving the audience"),("gate","Selecting Loanne"),
                     ("warning","The warning"),("exit","Return to the map")):
        frame("Katarina-trial",key,text)
    page.append("</section>")
    for route,name in (("B60","Mikhail"),("B61","Monika")):
        page.append(f'<h2 id="{route}">Assisted replay · {name} · {route}</h2><p>Temporary branch flags select this view from a post-boss checkpoint. The original flags return on entry.</p>')
        compare(route)
    page.append('<h2 id="interview">Julian’s arrival</h2><p>Both assisted routes continue to the Princess Guard interview. These untranslated screens identify the next exchange.</p><section>')
    for key,text in (("after","B70 · A summons"),("talk","B71 · Julian arrives"),("sister","B6E · The invitation"),
                     ("farewell","B6E · The Princess Guard")):
        frame("B61-later-trial",key,text)
    return "".join(page)+'</section><code style="overflow-wrap:anywhere">'+report["sha256"]+'</code></html>'


def write(root,base=None,image=None):
    report=verify_joined(root)if base is None and image is None else verify(root,base,image)
    (root/"index.html").write_text(gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    worker(*sys.argv[1:])
