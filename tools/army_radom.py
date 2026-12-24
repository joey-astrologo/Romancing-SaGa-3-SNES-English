"""Controller victory against the goblins followed by Radom's report."""
from contextlib import closing
import ctypes
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import army_orders as orders, batch, cartridge, directory_trial, event_direct, inventory_heading
from . import juniper_forest as forest, name_window, regression as r, sfc
from .remaster import check

ROOT=r.WORK/"army-radom"
BASE=orders.SETTLED
SHA="ee662836a59028facabbc5df5148b09f67a0f752ab294393d4760637fd8f862d"
SLOT=directory_trial.TABLE+0x85b*event_direct.SLOT.size
START=0x532800
A,B=0x3c30ca,0x3c31d8
SPANS={61940:(0x3c3109,0x3c3159),61960:(0x3c315a,0x3c31aa),61974:(0x3c31ab,0x3c31d3)}
SOURCE="bc4f8fab320ccd3da61640816225502c49b5e1fd94787fb5a750029081f45cf0"
CORE=forest.field.core
FIRST=31424
STEPS=((0,CORE.A),(305,CORE.A),(670,CORE.A),(1135,CORE.A),
       (1210,CORE.DOWN),(1235,CORE.DOWN),(1260,CORE.DOWN),(1285,CORE.A))
GODWIN="cfd984b0ae"
BREAKS={61940:((4,6,4),),61960:((7,6),(7,)),61974:((5,7),)}


def worker(trial,candidate=None):
    keys,_=orders.controls("battle")
    shots={2500:"early",orders.FIRST-1:"field",FIRST:"formation",FIRST+1275:"command",
           FIRST+3700:"result",FIRST+7600:"end"}
    sample=CORE.opening_state
    ram=None
    seen=set()
    image=Path("test.sfc").read_bytes()
    check(r.sha(image)==((candidate or SHA) if trial else BASE),"Wrong battle image")
    def observe(ptr):
        nonlocal ram
        ram=ptr
        return sample(ptr)
    def command(frame,hero):
        if ram:
            def read(addr,n=2):
                return int.from_bytes(ctypes.string_at(ram+addr,n),"little")
            pc=read(0x78,3)
            if 30137<=frame-1<=37235:
                battle.write(f"{frame-1} {r.sha(ctypes.string_at(ram,0x20000))}\n")
            log.write(f"{frame-1} {read(0xd51b):03X} {read(0xd0a7):03X} {read(0xd9aa)} {read(0xd9ac)} "
                      f"{pc:06X} {read(0x7b):04X} {read(0x76,1)} {read(0x77,1)} "
                      f"{ctypes.string_at(ram+0xd56d,8).hex()} {read(0x914)} {r.sha(ctypes.string_at(ram+0xf000,0x500))}\n")
            if (START<=pc<0x532c00 or 0xfc3109<=pc<0xfc31d3) and pc not in seen:
                if image[pc if pc<0x800000 else pc-0xc00000]==0x2c:
                    seen.add(pc)
                    shots[frame+11]=f"speech{len(seen)}"
        if frame<orders.FIRST:
            return None if 7020<=frame<7320 else forest.inputs(frame,"khalid","wait")
        if frame<FIRST:
            return keys[frame-orders.FIRST]
        tick=frame-FIRST
        for at,key in STEPS:
            if at<=tick<at+5:
                return key
        for at in range(5370,7000,225):
            if trial and at==6045:
                continue
            if at<=tick<at+5:
                return CORE.A
    with open("trace.tsv","w") as log,open("battle.tsv","w") as battle,patch.dict(CORE.NATURAL,{"khalid":shots}), \
         patch.object(CORE,"natural_shots",return_value=shots),patch.object(CORE,"button",command),patch.object(CORE,"opening_state",observe):
        CORE.run(r.CORES/"snes9x_libretro.dylib",Path.cwd()/"test.sfc",r.fills()["FF"],"khalid")


def capture(folder,image,*,candidate=None):
    check(r.sha(image) in ((candidate,) if candidate else (BASE,SHA)),"Unexpected battle image")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.army_radom",str(int(r.sha(image)!=BASE))]
            if candidate:
                args.append(candidate)
            subprocess.run(args,cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=210,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Modified image")
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".png",".json"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(r.sha(image))


def layout():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line in (61940,61960,61974) order by line").fetchall()
        check(r.sha(json.dumps(rows).encode())==SOURCE,"Unexpected Steam testimony")
        reverse=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        check(db.execute("SELECT unity_en,raw FROM slots WHERE category='characters' AND slot=48").fetchone()==
              ("Godwin",bytes.fromhex(GODWIN)+b"PPP"),"Wrong Godwin slot")
    rom=r.rom_bytes()
    space=sfc.search_space(rom)
    # The only unmapped character is the first in 義父, visible on page two.
    reverse["義"]=bytes.fromhex("2275")
    result={}
    for line,jp,en in rows:
        start,stop=SPANS[line]
        tokens=sfc.symbols(json.loads(jp))
        data=b"".join(sfc.control(k) or reverse[k] for k in tokens)
        check(rom[start:stop]==data and list(sfc.occurrences(data,space))==[start],"Wrong Japanese speech")
        pages=[""]
        for cell in json.loads(en):
            if cell=="*pause":
                pages.append("")
            elif cell=="*newline":
                pages[-1]+=" "
            elif cell=="*NPCname $30":
                pages[-1]+="Godwin"
            else:
                check(not cell.startswith("*"),"Unknown English control")
                pages[-1]+=cell
        check(pages.pop()=="" and len(pages)==len(BREAKS[line]),"Changed English stops")
        result[line]=[]
        for text,breaks in zip(pages,BREAKS[line]):
            words=text.split()
            lines=[]
            for k in breaks:
                lines.append(" ".join(words[:k]))
                words=words[k:]
            lines.append(" ".join(words))
            check(" ".join(lines)==text.strip() and len(lines)<=4 and all(0<batch.width(s)<=208 for s in lines),
                  "Missing text or oversize line")
            result[line].append(tuple(lines))
    return result


def compile_event():
    rom=r.rom_bytes()
    data=bytearray()
    pages=layout()
    pos=0x3c3106
    bits=set()
    waits=[]
    moved={}
    def pc():
        return START+len(data)
    def copy(stop):
        nonlocal pos
        while pos<stop:
            moved[pos+0xc00000]=pc()
            data.append(rom[pos])
            pos+=1
    for n,(a,b) in SPANS.items():
        copy(a)
        for i,page in enumerate(pages[n]):
            for j,row in enumerate(page):
                if i or j:
                    data.append(0x24)
                count=(batch.width(row)+15)//16
                blocks=list(cartridge.encode_blocks(row,count,batch.FONT,limit=13))
                if row.startswith("Godwin's"):
                    masks=name_window.default_masks(row,batch.FONT,count)[:320]
                    data.extend((0x4a,0x30))
                    name_end=pc()
                    blocks=blocks[5:]
                for block in blocks:
                    bits.add(pc())
                    data.extend(block)
            waits.append(pc())
            data.append(0x2c)
        pos=b
    copy(B)
    moved[B+0xc00000]=pc()
    check(pc()<=0x532c00 and len(masks)==320,"Radom space exceeded")
    return dict(data=bytes(data),bits=bits,waits=waits,moved=moved,limit=pc(),name_end=name_end,masks=masks)


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        (path/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816","-D",f'Limit={info["limit"]&65535}',"-D",f'NameEnd={info["name_end"]&65535}',
                        "-o","name.o",r.ROOT/"asm/army_radom.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=tmp,check=True)
        return (path/"name.bin").read_bytes()


def build(base):
    check(r.sha(base)==BASE,"Expected settled army orders")
    info=compile_event()
    code=assemble(info)
    check(base[A:B]==r.rom_bytes()[A:B] and event_direct.SLOT.unpack_from(base,SLOT)==(0,0,0)
          and base[START:0x533000]==base[START-0x400000:0x133000] and not any(base[0x540500:0x540600])
          and len(code)<=0x200,"Changed event or reservation")
    check(base[0x542111:0x542113]==bytes.fromhex("d017") and
          base[0x54212a:0x542130]==bytes.fromhex("e2205c905bfa") and
          base[0x54217c:0x542184]==bytes.fromhex("5cac5cfa00000000"),"Unexpected name guard")
    cart=bytearray(base)
    for at,data in ((START,info["data"]),(0x532c00,code),(0x532e00,info["masks"]),
                    (0x542112,b"\x6d"),(0x542180,bytes.fromhex("5c002c53"))):
        cart[at:at+len(data)]=data
    check(base[0x3c3106:0x3c3108]==bytes.fromhex("4b01") and
          base[0x542247:0x54224b]==bytes.fromhex("5c8c1cc0") and
          base[0x3b2c:0x3b2e]==bytes.fromhex("9520") and
          base[0x2095:0x209d]==bytes.fromhex("c220e678e220a778"),"Changed 4B dispatch")
    cart[0x3c3106:0x3c3108]=bytes.fromhex("4f5c")
    cart[0x542247:0x54224b]=bytes.fromhex("5c002d53")
    for p in info["bits"]:
        slot,bit=divmod(p-0x530000,8)
        check(0x500<=slot<0x580 and 0x50<=cart[p]<=0x5f,"Invalid marker")
        cart[0x540000+slot]|=1<<bit
    # Scan every original event, including data bytes. Only Radom gains a
    # 4F 5C. Existing relocated Sinon callers stay on their old branch.
    ranges=list(sfc.event_ranges(r.rom_bytes()))
    check([(n,cart.find(b"\x4f\x5c",lo,hi),cart.count(b"\x4f\x5c",lo,hi))
           for n,_,lo,hi in ranges if cart.find(b"\x4f\x5c",lo,hi)>=0]==[(0x85b,0x3c3106,1)],
          "Changed native 4F 5C callers")
    return inventory_heading.checksum(cart)


def guard_probe(folder,image):
    """Exercise the installed guard, with return jumps in a disposable copy only."""
    check(r.sha(image)==SHA,"Wrong guard image")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    fixture=bytearray(image)
    for reset in (0xff00,0x40ff00):
        fixture[reset:reset+4]=bytes.fromhex("5c001cc0")
    init=bytes.fromhex("78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A A0 A5 5A 4C 20 1C")
    fixture[0x1c00:0x1c00+len(init)]=init
    fixture[0x1c20:0x1c29]=bytes.fromhex("e220 a2b800 5c002254")
    for p in (0x1c8c,0x542206,0x2095):
        fixture[p:p+4]=bytes.fromhex("5c201cc0")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"probe.sfc"
        path.write_bytes(fixture)
        with (folder/"log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=45",path,r.TEST/"army_radom.lua"],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=65,check=True,
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)))
        check(path.read_bytes()==fixture,"Guard cartridge changed")
    (folder/"sha256.txt").write_text(r.sha(image))


def read(folder,digest):
    check((folder/"sha256.txt").read_text()==digest,"Unexpected army replay")
    lines=[u.split() for u in (folder/"trace.tsv").read_text().splitlines()]
    data=json.loads((folder/"core.json").read_text())
    check(data["core"]=="Snes9x" and data["frames"]==39024 and data["route"]=="khalid" and
          [int(v[0]) for v in lines]==list(range(2500,39024)) and all(len(v)==12 for v in lines),
          "Incomplete battle recording")
    return lines,data["captures"]


def battle(folder):
    rows=[s.split() for s in (folder/"battle.tsv").read_text().splitlines()]
    check([int(s[0]) for s in rows]==list(range(30137,37236)) and all(len(bytes.fromhex(s[1]))==32 for s in rows),
          "Incomplete battle memory samples")
    return rows


def panels(folder):
    from . import grant_check,latin
    # Both windows retain their own rows, including the upper scroll and
    # Radom's last line above his final reply in the lower window.
    visible=[[],[]]
    counts=[]
    for index,rows in enumerate(page for pages in layout().values() for page in pages):
        layer=int(index in (0,3))
        visible[layer]=(visible[layer]+list(rows))[-4:]
        wanted={(16+x,15+112*k+16*j+y) for k,lines in enumerate(visible) for j,text in enumerate(lines)
                for x,y in latin.compose(text,batch.FONT)[0]}
        actual={(i%256,i//256) for i,v in enumerate(grant_check.foreground(folder/f"speech{index+1}.png")) if v}
        check(wanted==actual,f"Wrong lettering in Radom frame {index+1}")
        counts.append(len(actual))
    return counts


def stops(rows,shots,pcs):
    times=[]
    for i,pc in enumerate(pcs,1):
        ticks=[int(v[0]) for v in rows if int(v[5],16)==pc]
        check(len(ticks)>=14 and ticks==list(range(ticks[0],ticks[-1]+1)) and
              shots[str(ticks[0]+12)]==f"speech{i}","Wrong pause or capture time")
        times.append((ticks[0],ticks[-1]))
    check(len(shots)==6+len(pcs),"Extra speech")
    return times


def verify_pair(root,*,candidate=None):
    from itertools import groupby
    info=compile_event()
    control=root/"control"
    trial=root/"trial"
    old,prior=read(control,BASE)
    new,shots=read(trial,candidate or SHA)
    check(battle(control)==battle(trial),"Mass battle WRAM changed")
    check(old[:37236-2500]==new[:37236-2500] and
          all(a[:5]==b[:5] and a[7]==b[7] and a[10:]==b[10:] for a,b in zip(old,new)),
          "Changed field state, inventory or RNG cursor")
    for key in ("early","field","formation","command","result","end"):
        check((control/(key+".png")).read_bytes()==(trial/(key+".png")).read_bytes(),
              "Changed scene at "+key)
    for tick,event,scene,pc in ((30137,"85B","262","FC30CA"),(30144,"85B","262","FC30E8"),
                                (37235,"B40","24E","FC3106"),(37236,"B40","24E","532802"),
                                (38370,"B40","24E","532A67"),(38371,"B40","24E","532A6A")):
        row=new[tick-2500]
        check(row[1:3]==[event,scene] and row[5]==pc,"Wrong battle control flow")
    check(all(v[1:9]==["B40","262","128","128","532A6C","2A6C","0","0"]
              for v in new[-50:]),"Failed to return to camp")
    first=next(int(v[0]) for v in new if v[7]=="0" and int(v[0])>36908)
    before=stops(old,prior,(0xfc3131,0xfc3158,0xfc318d,0xfc31a9,0xfc31d2))
    after=stops(new,shots,info["waits"])
    check([b for a,b in before[1:]]==[b for a,b in after],"Changed later input frames")
    ids=[int(row[5],16) for row in new]
    check([pc for pc,g in groupby(ids) if pc in info["bits"]]==sorted(info["bits"]),"Wrong glyph dispatch")
    index=ids.index(info["name_end"]-2)
    check(ids[index+1:index+8]==[*range(0x7ed56d,0x7ed573),info["name_end"]] and
          all(row[6:9]==["D572","1","1"] and row[9].startswith(GODWIN) for row in new[index+1:index+7])
          and ids[37236-2500:].count(0x7ed56d)==1,"Changed Godwin substitution")
    return dict(frames=len(new),battle_frames=7099,control=before,translated=after,pixels=panels(trial),
                marked=len(info["bits"]),godwin=int(new[index][0]),idle=first)


def verify(root,base,image):
    check(image==build(base) and r.sha(image)==SHA,"Wrong Radom build")
    for folder in ("guard","markers53"):
        check((root/folder/"sha256.txt").read_text()==SHA,"Wrong probe cartridge")
    paths=(root/"guard/paths.txt").read_text().splitlines()
    check(paths==["sinon" if b==0x53 else "report" if b==0xfc else "stock" for b in range(256)]+
          ["stock"]*16,"Incorrect dispatch fallback")
    old={0x530000+8*i+j for i,octet in enumerate(base[0x540000:0x541000])
         for j in range(8) if octet&(1<<j)}
    marked=old|compile_event()["bits"]
    expected=bytes(49 if 0x530000+i-1 in marked else 48 for i in range(65536))+b"0"*(65536+3*32769)
    check(len(old)==1145 and len(marked)==1270 and (root/"markers53/routes.bin").read_bytes()==expected,
          "Changed earlier glyphs or Radom dispatch")
    return dict(sha256=SHA,parent=BASE,guard=len(paths),markers=len(marked),samples=len(expected),
                field=verify_pair(root))


def replay(root,base,image):
    from . import aspen_expansion
    check(image==build(base),"Wrong army trial")
    capture(root/"control",base)
    capture(root/"trial",image)
    guard_probe(root/"guard",image)
    aspen_expansion.marker_probe(root/"markers53",image,arrival=True)


def gallery(root):
    from base64 import b64encode
    out=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Radom after the goblin battle</title><style>
body{max-width:1080px;margin:auto;padding:1rem 3% 3rem;background:#101923;color:#fff8ed;font:17px/1.5 system-ui}
h1,h2,a,b{color:#ffda88}p{max-width:82ch}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:1rem}
figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{color:#c5ddec}
aside{background:#2b2d36;padding:.4rem 1rem;margin:1rem 0;border-left:4px solid #f9c866}
</style><h1>Radom after the goblin battle</h1>
<p>Khalid’s route, recorded from a blank save. The two cartridges used the same field and army commands.
The English dialogue below follows Steam. The earlier army screens still use Japanese.</p>
<aside><p><b>Review line 61940.</b> In Japanese, Radom says he should have hurried to Mikhail’s side and that he himself deserves death for serving his father-in-law Godwin.
The remaster shifts responsibility to Godwin. The trial keeps the remaster’s sentence, including its single name reference.</p></aside>''']
    def frame(folder,name,label):
        data=b64encode((root/folder/(name+".png")).read_bytes()).decode()
        return f'<figure><figcaption>{label}</figcaption><img loading="lazy" alt="{label}" src="data:image/png;base64,{data}"></figure>'
    for line,old,new in ((61940,(1,2),(1,)),(61960,(3,4),(2,3)),(61974,(5,),(4,))):
        out.append(f'<h2>Steam line {line}</h2><section>')
        for version,pages,title in (("control",old,"Japanese"),("trial",new,"Steam")):
            out.append("<div>")
            for index in pages:
                out.append(frame(version,"speech"+str(index),f"{title} · page {index}"))
            out.append("</div>")
        out.append("</section>")
    out.append('''<h2>Formation and movement</h2><p>All 7,099 full work RAM samples from entry into event 85B through the first speaker instruction matched between these recordings.
Both return to the field at frame 38,448.</p><section>''')
    for name,title in (("formation","Choose a formation"),("command","All-out attack"),
                       ("result","Goblins retreat"),("end","Back on map 262")):
        out.append(frame("trial",name,title))
    return "".join(out)+'</section><p><a href="results.json">Frame and dispatch checks</a></p></html>'


def write(root,base,image):
    report=verify(root,base,image)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root))
    return report


if __name__=="__main__":
    worker(bool(int(sys.argv[1])),*sys.argv[2:])
