"""Controller trial of the shared goblin report and Khalid’s request to lead."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile

from . import batch, camp_juniper as jun, cartridge, directory_trial, event_direct
from . import field_dialogue as field, juniper_bank, name_window, regression as r
from .remaster import check

PARENT="c13edf69c9ab33b56728cccc5913a4fdd517d232728829020f465acfe1512ad9"
SOURCE="ab93a21b9bc5eb3e4a5327ad8952470296d83ae52407f355013a33fdf7d53adc"
EVENTS={0x859:(0x4378DD,0x437A58,0x421000),0x85A:(0x44749F,0x447698,0x422000)}
CODE,MASKS=0x454000,0x454200
SPANS={61700:(0x4378F9,0x437910),61709:(0x437915,0x437960),61715:(0x437966,0x4379C7),
       61737:(0x4379CC,0x4379EF),61746:(0x4379F3,0x4379FD),61751:(0x437A01,0x437A38),
       61763:(0x437A4E,0x437A56),61779:(0x4474A3,0x4474ED),61799:(0x4474F1,0x447503),
       61808:(0x447507,0x447521),61819:(0x447525,0x44753A),61827:(0x447540,0x44757E),
       61844:(0x44758C,0x4475C1),61865:(0x4475CC,0x4475E2),61876:(0x4475E6,0x447630),
       61883:(0x447634,0x447650),61892:(0x447654,0x44766D),61905:(0x447673,0x447698)}
BREAKS={
    61700:((),),61709:((5,),),61715:((7,6,6),(8,5)),61737:((4,4),),61746:((),),
    61751:((4,),),61763:((),),61779:((4,),(3,),(4,),(3,)),61799:((2,3),),
    61808:((),(4,4)),61819:((3,),),61827:((8,),(5,)),61844:((7,5,6),),
    61865:((),(4,),(3,)),61876:((3,3),),61883:((3,5),(3,4)),
    61892:((4,3),(3,3)),61905:((7,),(5,)),
}
WIDE={61700,61715,61827,61844,61905}
# Name, native bytes, lookup, draw offsets. A mask may cover both name and
# contiguous lettering to keep inter-word distances equal to the static font.
TOKENS={"*NPCname $06":("Monika","a49787","4a06",(1,2,3)),
        "*NPCname $30":("Godwin","cfd984b0ae","4a30",(1,2,3,4,5)),
        "*NPCname $FD":("Baron","21162166","4afd",(2,4)),
        "*place $08":("Loanne","ac82e598","3b08",(1,2,3,4))}
# The literal word Loanne on line 61715 is part of the Steam string.
LIVE={61715:("Monika",0,1,7),61779:("Godwin",1,0,0),61799:("Godwin",0,2,0),
      61808:("Baron",1,2,0),61844:("Godwin",0,3,3),61883:("Godwin",1,2,0),
      61892:("Loanne",0,1,3)}


def source_pages():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 61700 AND 61905 ORDER BY line").fetchall()
        check(r.sha(json.dumps(cells).encode())==SOURCE and [n for n,_,_ in cells]==list(SPANS),"Changed Steam cells")
        for key,(name,raw,op,_) in TOKENS.items():
            group="characters" if key.startswith("*NPCname") else "places"
            row=db.execute("SELECT unity_en,raw FROM slots WHERE category=? AND slot=?",
                           (group,int(key[-2:],16))).fetchone()
            check(row[0]==name and row[1].rstrip(b"P").hex()==raw and op.endswith(key[-2:].lower()),"Changed live token")
    result={}
    for n,_,s in cells:
        pages=[""]
        live=[]
        for t in json.loads(s):
            if t=="*pause":
                pages.append("")
            elif t=="*newline":
                pages[-1]+=" "
            elif t.startswith("*"):
                live.append((TOKENS[t][0],len(pages)-1))
                pages[-1]+=TOKENS[t][0]
            else:
                pages[-1]+=t
        check(live==([LIVE[n][:2]] if n in LIVE else []),"Unexpected name placement")
        check(not pages.pop().strip() and len(pages)==len(BREAKS[n]),"Changed Steam pauses")
        result[n]=tuple(" ".join(text.split()) for text in pages)
    return result


def layout():
    result={}
    for n,pages in source_pages().items():
        result[n]=[]
        for text,breaks in zip(pages,BREAKS[n]):
            words,rows=text.split(),[]
            for k in breaks:
                rows.append(" ".join(words[:k]))
                words=words[k:]
            rows.append(" ".join(words))
            check(" ".join(rows)==text and len(rows)<=(4 if n in WIDE else 3),"Changed words or clipped page")
            for s in rows:
                check(0<batch.width(s)<=(208 if n in WIDE else 128),f"Oversize line {n} {s}")
            result[n].append(tuple(rows))
    return result


ALT="cb569a305a4e57d5fe2a56dfca6caec77718701e57be2adb4a0475e7ba81837b"


def compile_events(image,*,center=True):
    check(r.sha(image) in (PARENT,ALT),"Expected integrated Juniper")
    items=layout()
    programs={}
    for event,(start,limit,dest) in EVENTS.items():
        data,bits,live,waits,moved=bytearray(),set(),{},[],{}
        pos=start
        def pc():
            return dest+len(data)
        def keep(end):
            for p in range(pos,end):
                moved[p]=pc()
                data.append(image[p])
        for n,(a,b) in SPANS.items():
            if not start<=a<limit:
                continue
            check(pos<a<b<=limit and image[b-1]==0x2C and image[a-1]==(0x24 if n in (61700,61763) else 0x29),
                  f"Unexpected window at {n}")
            keep(a)
            for i,page in enumerate(items[n]):
                for j,s in enumerate(page):
                    if i or j:
                        data.append(0x24)
                    if n==61763 and center:
                        s=" "*13+s
                    blocks=(batch.width(s)+15)//16
                    text=list(cartridge.encode_blocks(s,blocks,batch.FONT,limit=14))
                    if n in LIVE and LIVE[n][1:3]==(i,j):
                        name,_,_,offset=LIVE[n]
                        _,raw,op,ends=next(v for v in TOKENS.values() if v[0]==name)
                        stop=offset+len(ends)
                        check(name in s and offset<len(text) and stop<=(13 if n in WIDE else 8),"Name collision")
                        masks=name_window.default_masks(s,batch.FONT,max(blocks,stop))[64*offset:64*stop]
                        text[offset:stop]=[bytes.fromhex(op)]
                    for block in text:
                        if block[0] in (0x3B,0x4A):
                            live[n]=dict(resume=pc()+2,raw=raw,ends=ends,masks=masks)
                        else:
                            bits.add(pc()+1)
                        data.extend(block)
                waits.append((n,i,pc()))
                data.append(0x2C)
            pos=b
        keep(limit)
        moved[limit]=pc()
        check(pc()<=dest+4096,"Event exceeds slot allocation")
        programs[event]=dict(data=bytes(data),bits=bits,live=live,waits=waits,moved=moved,end=pc())
    return programs


def assemble(programs):
    args=[]
    masks=bytearray()
    for event,info in programs.items():
        args.extend(["-D",f'Limit{event:03X}={info["end"]&65535}'])
        for line,item in info["live"].items():
            args.extend(["-D",f'Return{line}={item["resume"]&65535}',"-D",f'Mask{line}={(MASKS+len(masks))&65535}'])
            masks.extend(item["masks"])
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/camp_elm.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code=(root/"name.bin").read_bytes()
    check(code[80:86]==bytes.fromhex("ad1bd5c95a08") and len(code)<=512 and len(masks)==1856,
          "Changed name guard layout")
    return code,bytes(masks)


def build(image,*,center=True):
    programs=compile_events(image,center=center)
    code,masks=assemble(programs)
    cart=bytearray(image)
    for lo,hi in ((0x421000,0x423000),(CODE,0x455000)):
        check(image[lo:hi]==image[lo-0x400000:hi-0x400000],"Reserved span occupied")
    check(image[0x414200:0x414600]==bytes(1024),"Used bitmap")
    check(image[0x453000:0x453016]==bytes.fromhex("ad1bd5 c95208 d008 ad20d5 c99a0d f006 e220 5c905bfa")
          and image[0x451163:0x451169]==bytes.fromhex("e2205c905bfa"),"Changed fallback")
    cart[0x453006:0x453010]=bytes.fromhex("9008 5c004045 eaeaeaea")
    cart[0x451163:0x451169]=bytes.fromhex("5c504045 eaea")
    cart[CODE:CODE+len(code)]=code
    cart[MASKS:MASKS+len(masks)]=masks
    for event,(a,b,dest) in EVENTS.items():
        info=programs[event]
        cart[dest:info["end"]]=info["data"]
        offset=directory_trial.TABLE+event*event_direct.SLOT.size
        check(event_direct.SLOT.unpack_from(image,offset)==(a&65535,a>>16,b&65535),"Wrong original slot")
        event_direct.SLOT.pack_into(cart,offset,dest&65535,dest>>16,info["end"]&65535)
        for p in info["bits"]:
            pos,bit=divmod((p-1)&65535,8)
            check(dest<p<info["end"] and 0x50<=cart[p-1]<=0x5F,"Wrong marker")
            cart[juniper_bank.BITMAP+pos]|=1<<bit
    checksum=sum(cart)&65535
    for p in (0xFFDC,0x40FFDC):
        struct.pack_into("<HH",cart,p,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Bad checksum")
    return bytes(cart)


def record(folder,hero,image,extras,*,alt=False):
    import os
    import sys
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        src=Path(tmp)/"test.sfc"
        src.write_bytes(image)
        with (folder/"run.log").open("w") as stream:
            subprocess.run([sys.executable,"-B","-m","tools.camp_elm",hero,
                            r.CORES/"snes9x_libretro.dylib",json.dumps(extras),str(int(alt))],cwd=tmp,stdout=stream,
                           stderr=subprocess.STDOUT,timeout=160,check=True,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(src.read_bytes()==image,"Changed cartridge")
        for f in (src.parent/"core.json",src.parent/"trace.tsv",*src.parent.glob("*.png")):
            f.rename(folder/f.name)
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def early(hero):
    return {t:k for t,k in field.SHOTS[hero].items() if t<(9196 if hero=="mikhail" else 26377)}


def cheer_gallery(old,left,center):
    from base64 import b64encode
    from . import grant_check
    out=["""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>The soldiers cheer · War camp</title>
<style>body{margin:auto;padding:1rem;max-width:1600px;background:#14222c;color:#fff9ee;font:17px/1.5 system-ui}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(395px,100%),1fr));gap:14px}
h1,h2{color:#f8d386}h2{font-size:1.2rem}img{width:100%;image-rendering:pixelated}</style>
<h1>“Hurrah!” · The soldiers answer Khalid</h1>
<p>Three Snes9x captures on the same controller route. All four speakers share a window.
Both English versions use the Steam wording. Only the starting position changes.</p><main>"""]
    for folder,label in ((old,"Original Japanese line"),(left,"Steam · aligned left"),(center,"Steam · centered")):
        path=Path(folder)/"61763a.png"
        raw=grant_check.foreground(path)
        cols=[x for x in range(56,200) if any(raw[y*256+x] for y in range(55,71))]
        tick=next(k for k,v in json.loads((path.parent/"core.json").read_text())["captures"].items() if v=="61763a")
        data=b64encode(path.read_bytes()).decode()
        out.append(f'<section><h2>{label}</h2><img src="data:image/png;base64,{data}" alt="{label}">'
                   f'<p>Frame {tick} · text spans x = {min(cols)}–{max(cols)}</p></section>')
    return "\n".join(out+["</main><p>The first capture uses the existing Japanese cheer in the English trial. "
                         "The event waits for input after the line in all three cases.</p></html>"])


# End-of-wait screenshots, with a one-frame margin before the next A press.
STOPS=(9239,9269,9299,9329,9389,9419,9449,9479,9539,9569,9779,9809,9839,
       9869,9899,9959,10019,10079,10109,10169,10199)
KHALID=(27659,27689,27779,27839,27899,27929,27959,27989)
ORIGIN={
    61779:(88,135),61799:(16,63),61808:(80,63),61819:(24,47),61827:(16,15),61844:(16,39),
    61865:(16,79),61876:(48,31),61883:(88,79),61892:(48,31),61905:(16,31),
    61700:(16,31),61709:(48,31),61715:(16,31),61737:(80,63),61746:(88,135),
    61751:(16,79),61763:(56,55),
}


def views(hero,center):
    rows=[]
    pages=layout()
    for n in ORIGIN:
        if hero=="mikhail" and n<61779:
            break
        if n!=61700:
            rows=[]
        for i,page in enumerate(pages[n]):
            if n==61763 and center:
                page=(" "*13+page[0],)
            rows.extend(page)
            yield n,f"{n}{chr(97+i)}",rows[-(4 if n in WIDE else 3):]


def shots(hero,alt,changed):
    if hero=="mikhail":
        times=STOPS
        result={11200:"late"}
    else:
        times=tuple(t+17430 for t in STOPS)+KHALID
        result={29100:"late"}
    if changed:
        result.update({t:name for t,(_,name,_) in zip(times,views(hero,False))})
    elif hero=="khalid":
        result[27779]="61763a"
    if alt and hero=="khalid":
        result={k-300:v for k,v in result.items()}
    return result


def capture(root,parent,image):
    alt=r.sha(parent)==ALT
    for label,cart in (("control",parent),("field",image)):
        for hero in jun.HEROES:
            record(Path(root)/label/hero,hero,cart,shots(hero,alt,label=="field"),alt=alt)


def read(folder,image,hero,extras):
    from unittest.mock import patch
    with patch.dict(field.SHOTS,{hero:early(hero)}):
        return jun.read(folder,image,hero,extras)[1]


def pixels(folder,hero,center):
    from . import grant_check,latin
    count=0
    for n,key,rows in views(hero,center):
        x0,y0=ORIGIN[n]
        raw=grant_check.foreground(folder/(key+".png"))
        found={(x,y) for y in range(16*len(rows)) for x in range(208 if n in WIDE else 128)
               if raw[256*(y+y0)+x0+x]}
        wanted={(x,16*j+y) for j,s in enumerate(rows) for x,y in latin.compose(s,batch.FONT)[0]}
        check(found==wanted,"Wrong visible lettering "+key)
        if n==61763:
            cols={x+x0 for x,y in found}
            check((min(cols),max(cols))==((109,146) if center else (57,94)),"Cheer position")
        count+=1
    return count


def verify_transfer(folder,key,programs,digest,*,center=True):
    from . import after_call_routes,combined,linked_check,opening_english
    normal=key=="passages859"
    trace=r.read_trace(folder)
    check((folder/"sha256.txt").read_text().strip()==digest and
          (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong grant fixture")
    check(trace[-1]==(14600 if normal else 12100,"done","7"),"Truncated grant trace")
    first=programs[0x859]
    outer=first["end"]&65535
    path={"passages859":(7993,0x421019),"fifth":(7887,0x421013),"sixth":(7888,0x421015)}
    tick,pc=path[key]
    expected={7861:f"859 42 1000 {outer:04X}",tick:"85A 42 2000 265C"}
    check(all((t,"event",detail) in trace for t,detail in expected.items()),"Missing transfer")
    if not normal:
        tag,bag=(("capped","0163C0010004"+"00"*58) if key=="fifth" else
                 ("full","".join(f"{i:02X}01" for i in range(64,96))))
        check((tick,tag,bag) in trace,"Missing grant failure")
    # Stop at the first completion. Katarina's room can be activated again.
    rows=[]
    for row in linked_check.records(folder):
        rows.append(row)
        if row[1]=="done":
            break
    pos=next(i for i,v in enumerate(rows) if v[1:4]==("step",0x85A,0x422000))
    before,after=rows[pos-1:pos+1]
    saved=0x42101B if normal else 0x421007
    check(before[:8]==(tick,"step",0xB3B,pc,outer,0,0x421007,outer) and
          after[4:8]==(0x265C,int(normal),saved,outer),"Wrong depth or saved return")
    if normal:
        after_call_routes.check_return(rows,11861,0x85A,saved,outer)
        check(rows[-1][:6]==(13407,"done",0x85A,first["end"],outer,0),"Missing 859 finish")
    else:
        check(rows[-2][:6]==(11681,"pop",0x85A,0x42265C,0x265C,0) and
              rows[-1][:6]==(11866,"done",0x85A,0x42265C,0x265C,0) and
              all(v[3]!=0x42101B for v in rows),"Failed grant resumed caller")
    targets=[programs[0x85A]]+([first] if normal else [])
    waits=[p for info in targets for n,i,p in info["waits"]]
    pauses=[(v[3],v[0]) for v in rows if v[1]=="step" and v[3] in waits]
    check([pc for pc,t in pauses]==waits,"Wrong pages after grant")
    stamps=[]
    for i,((n,key,lines),(_,t)) in enumerate(zip(views("khalid",center),pauses),1):
        if n==61763:
            lines=["",*lines]
        page=combined.LetteredPage(tuple(lines),(),glyphs=batch.FONT)
        width,height=(14,4) if n in WIDE else (9,3)
        # Compare all pattern bytes in the active window, including blank
        # cells. The top visible row can begin at a nonzero tile after scroll.
        data=(folder/f"page{i}.bin").read_bytes()
        stamp=opening_english.verify_tiles(data,page,(),slots=width,height=height)
        check(stamp==t+12,"Wrong VRAM capture "+key)
        stamps.append(stamp)
    markers=set().union(*(info["bits"] for info in targets))
    visited=[]
    for line in (folder/"windows.tsv").read_text().splitlines():
        frame,event,kind,address,*_=line.split()
        if int(frame)>rows[-1][0]:
            break
        if kind=="glyph" and event=="85A" and address.startswith("42"):
            visited.append(int(address,16))
    check(visited==[p for info in targets for p in sorted(info["bits"])],"Wrong grant glyphs")
    return dict(transfer=tick,depth=int(normal),resume=f"{saved:06X}",done=rows[-1][0],
                pages=len(stamps),markers=len(markers))


def capture_transfers(root,image,jobs=1):
    from concurrent.futures import ThreadPoolExecutor
    from . import linked_check,multibank_check as mc
    root=Path(root).resolve()/"items"
    root.mkdir(parents=True)
    opts=dict(mc.routes({"events":["859"]}))
    def run(case):
        opts[case]["last"]=14600 if case=="passages859" else 12100
        linked_check.replay(root,case,image,**opts[case])
        (root/case/"sha256.txt").write_text(r.sha(image))
    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(run,("passages859","fifth","sixth")))


def verify_route(root,hero,parent,image,programs,center):
    from itertools import groupby
    alt=r.sha(parent)==ALT
    control=root/"control"/hero
    folder=root/"field"/hero
    b=read(control,parent,hero,shots(hero,alt,False))
    v=read(folder,image,hero,shots(hero,alt,True))
    first=next(t for t,u in b.items() if u[0] in ("859","85A"))
    check(b.keys()==v.keys() and all(b[t]==v[t] for t in b if t<first),"Changed pre-camp timing")
    for k in ("opening",*early(hero).values()):
        check((control/(k+".png")).read_bytes()==(folder/(k+".png")).read_bytes(),"Earlier image changed")
    def route(d):
        return [k for k,g in groupby(d.values(),key=lambda u:u[:4]+u[6:])]
    check(route(b)==route(v),"Changed movement or activity")
    # Compare non-dialogue states in order, including the return to the
    # final lines of 858. Only map bytes that were actually copied.
    mapping={p:q for info in programs.values() for p,q in info["moved"].items()}
    new=set(mapping.values())
    def unchanged(d):
        for t,u in d.items():
            if t<first:
                continue
            a=int(u[4],16)
            if 0x7ED56D<=a<=0x7ED575:
                continue
            if a in mapping:
                a=mapping[a]
            elif a not in new and (0x421000<=a<0x423000 or any(lo<=a<hi for lo,hi,_ in EVENTS.values())):
                continue
            yield t,(*u[:4],a,u[6])
    def transitions(d):
        return [(next(group)[0],state) for state,group in groupby(unchanged(d),key=lambda x:x[1])]
    old=transitions(b)
    now=transitions(v)
    check([s for t,s in old]==[s for t,s in now] and now[-1][0]-old[-1][0]==210 and now[-1][1][-1]==0,
          "Altered non-dialogue path")
    targets=[programs[0x85A]]+([programs[0x859]] if hero=="khalid" else [])
    markers=set().union(*(info["bits"] for info in targets))
    allbits=programs[0x859]["bits"]|programs[0x85A]["bits"]
    check(({int(u[4],16)+1 for u in v.values()}&allbits)==markers,"Wrong field markers")
    pauses=[]
    for n,i,pc in (w for info in targets for w in info["waits"]):
        intervals=[t for t,u in v.items() if int(u[4],16)==pc]
        check(len(intervals)>=4 and intervals==list(range(intervals[0],intervals[-1]+1)),"Missing pause")
        pauses.append((intervals[0],intervals[-1]))
    schedule=shots(hero,alt,True)
    check([t-1 for _,t in pauses]==[t for t,k in schedule.items() if k!="late"],"Mistimed field shot")
    live=[call for info in targets for call in info["live"].values()]
    for call in live:
        pc=call["resume"]
        t=next(t for t,u in v.items() if int(u[4],16)==pc-2)
        positions=(0,*call["ends"])
        check([v[t+1+i][4:6] for i in range(len(positions))]==[
            (f"{0x7ED56D+a:06X}",f"{0xD56D+positions[-1]:04X}") for a in positions]
              and int(v[t+1+len(positions)][4],16)==pc,"Incorrect live name")
    return dict(first=first,samples=len(v),markers=len(markers),lookups=len(live),transitions=len(old),
                holds=pauses,screens=pixels(folder,hero,center),idle=now[-1][0])


def verify(root,parent,image,*,center=True,transfers=True):
    root=Path(root)
    programs=compile_events(parent,center=center)
    check(image==build(parent,center=center),"Wrong Elm image")
    result=dict(parent=r.sha(parent),sha256=r.sha(image),center=center,
                heroes={h:verify_route(root,h,parent,image,programs,center) for h in jun.HEROES})
    if transfers:
        result["transfers"]={key:verify_transfer(root/"items"/key,key,programs,r.sha(image),center=center)
                             for key in ("passages859","fifth","sixth")}
    return result


def gallery(root,report):
    from base64 import b64encode
    from html import escape
    root=Path(root)
    out=["""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>The goblin report and Khalid’s offer</title>
<style>body{margin:auto;padding:1rem;max-width:1100px;background:#14222c;color:#fff9ee;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(395px,100%),1fr));gap:14px}
h1,h2,h3,a{color:#f8d386}figure{margin:0}img{width:100%;image-rendering:pixelated}summary{cursor:pointer}
details{margin-top:1rem}small{color:#bdcfda}</style>
<h1>The goblin report and Khalid’s offer</h1>
<p>Milord receives news of the enemy’s advance. The two playable routes share the first
21 screens. Khalid then offers to take command. Every image is a controller capture on the original map.
The script uses Steam’s wording, including the em dash in “This Radom—is he a good general?”</p>"""]
    digest=report["sha256"]
    alt=report["parent"]==ALT
    out.append(f'<p><a href="cheer.html">Compare the soldiers’ cheer</a> · '
               f'<a href="{digest[:8]}/results.json">Replay checks</a></p>')
    for hero,first,title in (("mikhail",True,"The report · Mikhail"),("khalid",False,"Khalid takes command"),
                             ("khalid",True,"The report · Khalid")):
        separate=hero=="khalid" and first
        out.append(f'<details><summary>{title}</summary>' if separate else f'<h2>{title}</h2>')
        out.append("<section>")
        times={label:t for t,label in shots(hero,alt,True).items()}
        for line,key,rows in views(hero,report["center"]):
            if first!=(line>=61779):
                continue
            data=b64encode((root/"field"/hero/(key+".png")).read_bytes()).decode()
            label=f"Steam {line} · {ord(key[-1])-96} of {len(BREAKS[line])} · frame {times[key]}"
            out.append(f'<figure><img src="data:image/png;base64,{data}" loading="lazy" '
                       f'alt="{escape(" ".join(rows))}"><figcaption>{label}</figcaption></figure>')
        out.append("</section>"+("</details>" if separate else ""))
    if "transfers" in report:
        out.append("<h2>Inventory checks</h2><p>Three separate Mesen tests in Katarina’s room cover a normal "
                   "call, a capped fifth grant and a sixth grant with a full bag. All 71 window tile buffers "
                   "match the Steam dialogue, including the names.</p>")
    return "\n".join(out+[f"<small>Private trial {digest[:8]} · Snes9x</small></html>"])


if __name__=="__main__":
    import sys
    hero,library,extra,alt=sys.argv[1:]
    if hero=="khalid":
        if int(alt):
            original=field.press
            field.press=lambda frame,route: None if 4410<=frame<4470 else original(frame,route)
        else:
            field.WALK[hero]-=60
    field.SHOTS[hero]=early(hero)
    field.worker(hero,Path(library),json.loads(extra))
