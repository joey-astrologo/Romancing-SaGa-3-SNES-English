"""The soldier prompt, four shared orders and goblin report after Khalid's camp."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from . import batch, cartridge, directory_trial, event_direct, inventory_heading, regression as r, sfc
from . import tavern_84c as tavern
from .remaster import check

ROOT=r.WORK/"camp-radom"
PARENT=inventory_heading.JOINED["Inventory"]
SOURCE="1d00e0f847cc12d2a2aabe75657b2a9e16afd121aa1146bcd36984b5d3cb124a"
SITES={18759:(0x3ca596,0x3ca59e),18795:(0x3ca5e6,0x3ca624),
       55976:(0x3c703f,0x3c7047),55978:(0x3c704d,0x3c7055),
       55980:(0x3c705b,0x3c7064),55982:(0x3c706a,0x3c7071)}
TARGETS={0xaac:(0x3ca595,0x3ca624,0x532000),0x95f:(0x3c7039,0x3c7074,0x532400)}
CALLERS=(0xaac,0xab1,0xab4,0xab9,0xabc,0xabe,0xac1,0xac3,0xac5,0xac8)


def source():
    rom=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line in (18759,18795,55976,55978,55980,55982) order by line").fetchall()
        check(r.sha(json.dumps(rows).encode())==SOURCE,"Changed soldier archive")
        reverse=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        check(db.execute("SELECT count(*) FROM events WHERE command='<combts0>'").fetchone()==(10,),"Changed order callers")
    # These two unindexed characters are visible on the third Japanese option.
    reverse.update({"況":bytes.fromhex("21c3"),"説":bytes.fromhex("213d")})
    bounds={n:(a,b) for n,_,a,b in sfc.event_ranges(rom)}
    check(tuple(n for n,(a,b) in bounds.items() if b'\x09\x5f' in rom[a:b])==CALLERS,
          "Changed 95F caller list")
    for n in CALLERS[1:]:
        p=bounds[n][0]
        check(rom[p:p+11]==bytes.fromhex("095f2f")+(n+1).to_bytes(2,"big")+bytes.fromhex("0ab04e022e2e"),
              "Changed shared choice table")
    check(rom[0x3ca5d6:0x3ca5e6]==bytes.fromhex("095f338055085d2f085b0aad4e022e2e"),
          "Changed 95F call, return or selection")
    check(all(bounds[n]==pair[:2] for n,pair in TARGETS.items()),"Changed original script bounds")
    text={}
    for n,ja,en in rows:
        a,b=SITES[n]
        raw=b"".join(sfc.control(k) or reverse[k] for k in sfc.symbols(json.loads(ja)))
        check(raw==rom[a:b],"Wrong Japanese span "+str(n))
        if n>=55976:
            check(rom[a-6:a]==b"\x26"+b"\xe6"*5,"Missing menu opener or indent")
        text[n]=json.loads(en)
    return text


def layout():
    result={}
    for n,cells in source().items():
        rows=[s for s in cells if s not in ("*newline","*pause")]
        if n==18795:
            check(cells[1:3]==["*pause","*newline"] and len(rows)==4,"Changed report pauses")
            result[n]=[rows[0],rows[1].rstrip(),rows[2]," ".join(rows[3].split()[:6])," ".join(rows[3].split()[6:])]
        else:
            result[n]=rows
        check(" ".join(result[n])==" ".join(" ".join(rows).split()) and
              all(batch.width(line)<=(128 if n!=18795 else 208) for line in result[n]),"Changed words or clipped row")
    return result


def compile_events(image,*,settle=True):
    check(r.sha(image)==PARENT,"Wrong Inventory prototype")
    rows=layout()
    result={}
    for n,(start,end,dest) in TARGETS.items():
        check(image[start:end]==r.rom_bytes()[start:end],"Changed original script")
        pc=start
        data=bytearray()
        markers=set()
        moved={}
        def copy(stop):
            nonlocal pc
            while pc<stop:
                moved[pc]=dest+len(data)
                data.append(image[pc])
                pc+=1
        for line,(a,b) in SITES.items():
            if not start<=a<end:
                continue
            copy(a)
            moved[a]=dest+len(data)
            for i,s in enumerate(rows[line]):
                if i:
                    if i==1:
                        data.append(0x2c)
                    data.append(0x24)
                for block in cartridge.encode_blocks(s,(batch.width(s)+15)//16,batch.FONT,limit=13):
                    markers.add(dest+len(data))
                    data.extend(block)
            if image[b-1]==0x24:
                data.append(0x24)
            if settle and line in (18759,55982):
                data.extend(bytes.fromhex("4e01ff")*(1 if line==18759 else 2))
            pc=b
        copy(end)
        moved[end]=dest+len(data)
        check(0<len(data)<=0x400,"Event space exhausted")
        result[n]=dict(data=bytes(data),markers=markers,moved=moved)
    return result


def build(image,*,settle=True):
    result=compile_events(image,settle=settle)
    cart=bytearray(image)
    check(image[0x532000:0x532800]==image[0x132000:0x132800] and
          image[0x540400:0x540500]==bytes(256),"Used event or marker allocation")
    for n,record in result.items():
        dest=TARGETS[n][2]
        end=dest+len(record["data"])
        cart[dest:end]=record["data"]
        pos=directory_trial.TABLE+n*event_direct.SLOT.size
        check(event_direct.SLOT.unpack_from(image,pos)==(0,0,0),"Occupied event slot")
        event_direct.SLOT.pack_into(cart,pos,dest&65535,0x53,end&65535)
        for pc in record["markers"]:
            i,bit=divmod(pc-tavern.START,8)
            check(0x50<=cart[pc]<=0x5f and 0x400<=i<0x500,"Invalid marker")
            cart[tavern.BITMAP+i]|=1<<bit
    return inventory_heading.checksum(cart)

FIRST=27830
TRIAL="530d98bf8ce9fee2b0e66ce7c00b50a926428e5b4de3c8c911f01f0844e5d062"
SETTLED="e68889666faeffcca034b1de8b74282d8cab3f2321a32c5ced9f91bc4e7d2088"


def controls(route,translated=True):
    core=tavern.field.core
    check(route in ("prep","battle"),"Unknown route")
    steps=[(40,core.DOWN),(26,core.RIGHT)]
    shots={2500:"early",FIRST-1:"field"}
    def key(delay,button,label=None):
        steps.extend(((4,button),(delay-4,None)))
        if label:
            shots[FIRST+sum(n for n,k in steps)-5]=label
    key(180,core.A,"orders")
    key(150,core.A,"menu")
    if route=="prep":
        key(48,core.DOWN,"prep")
        key(320,core.A,"tactics")
    else:
        key(48,core.UP,"standby")
        key(110,core.A,"idle")
        key(180,core.A)
        key(150,core.A)
        key(48,core.DOWN)
        key(48,core.DOWN,"sitrep")
        key(200,core.A,"report")
        key(220,core.A if translated else None,"second" if translated else None)
        key(120,core.A)
        key(180,core.A)
        key(150,core.A)
        key(120,0)
        key(180,core.A)
        key(150,core.A)
        key(1300,core.A,"army")
    return [k for n,k in steps for _ in range(n)],shots


def translated(image,candidate=None):
    digest=r.sha(image)
    if candidate is None:
        check(digest in (PARENT,TRIAL,SETTLED),"Wrong army image")
        return digest!=PARENT
    check(digest==candidate and len(image)==0x800000,"Unexpected combined cartridge")
    check(event_direct.SLOT.unpack_from(image,directory_trial.TABLE+0xAAC*event_direct.SLOT.size)==
          (0x2000,0x53,0x2170) and
          event_direct.SLOT.unpack_from(image,directory_trial.TABLE+0x95F*event_direct.SLOT.size)==
          (0x2400,0x53,0x2467),"Missing settled soldier scripts")
    return True


def worker(route,candidate=None):
    import ctypes
    from unittest.mock import patch
    from . import juniper_forest as forest
    core=tavern.field.core
    sample=core.opening_state
    ram=None
    keys,shots=controls(route,translated(Path("test.sfc").read_bytes(),candidate))
    def read(ptr):
        nonlocal ram
        ram=ptr
        return sample(ptr)
    def button(frame,hero):
        if ram:
            def word(address,n=2):
                return int.from_bytes(ctypes.string_at(ram+address,n),"little")
            state=ctypes.string_at(ram+0xf000,0x500)
            log.write(f"{frame-1} {word(0xd51b):03X} {word(0xd0a7):03X} {word(0xd9aa)} {word(0xd9ac)} "
                      f"{word(0x78,3):06X} {word(0x7b):04X} {word(0x76,1)} {word(0x77,1)} "
                      f"{word(0xd3bf,1)} {word(0xd3c1,1)} {word(0x914)} {r.sha(state)}\n")
        if frame<FIRST:
            return None if 7020<=frame<7320 else forest.inputs(frame,"khalid","wait")
        return keys[frame-FIRST]
    with open("trace.tsv","w") as log, patch.dict(core.NATURAL,{"khalid":shots}), \
         patch.object(core,"button",button),patch.object(core,"opening_state",read):
        core.run(r.CORES/"snes9x_libretro.dylib",Path.cwd()/"test.sfc",r.fills()["FF"],"khalid")


def record(root,image,route,*,candidate=None):
    import os,subprocess,sys,tempfile
    translated(image,candidate)
    folder=(root/route).resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            args=[sys.executable,"-B","-m","tools.army_orders",route]
            if candidate is not None:
                args.append(candidate)
            subprocess.run(args,cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=180,
                           env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                    PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Modified image")
        for f in path.parent.iterdir():
            if f.suffix in (".tsv",".png",".json"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(r.sha(image))


def record_all(root,base,image):
    from . import aspen_expansion
    check(r.sha(base)==PARENT and image==build(base),"Unknown soldier trial")
    for key,rom in (("parent",base),("settled",image)):
        for route in ("battle","prep"):
            record(root/key,rom,route)
    directory_trial.sweep(root/"settled",image,[],direct=True)
    aspen_expansion.marker_probe(root/"settled/markers53",image,arrival=True)


def routing(folder,base,image,info):
    """Compare each selector entry to the parent slot or the original event boundaries."""
    for kind in ("markers53","selector"):
        check((folder/kind/"sha256.txt").read_text()==r.sha(image),"Wrong routing cartridge")
    expected=[]
    for n,_,a,b in sfc.event_ranges(r.rom_bytes()):
        pos=directory_trial.TABLE+n*event_direct.SLOT.size
        first,bank,last=event_direct.SLOT.unpack_from(base,pos)
        if n in TARGETS:
            dest=TARGETS[n][2]
            first,bank,last=dest&65535,0x53,(dest&65535)+len(info[n]["data"])
        elif not bank:
            first,bank,last=a&65535,0xc0+(a>>16),b&65535
        expected.append(f"{n:03X}\t{bank:02X}\t{first:04X}\t{last:04X}\t1")
    check(len(expected)==3072 and (folder/"selector/lookups.tsv").read_text().splitlines()==expected,
          "Unexpected selector entry")
    old={0x530000+8*i+j for i,octet in enumerate(base[0x540000:0x541000])
         for j in range(8) if octet&(1<<j)}
    added=set.union(*(q["markers"] for q in info.values()))
    check(len(old)==1068 and len(added)==77 and old.isdisjoint(added),"Overlapping marker pool")
    active=old|added
    wanted=bytes(49 if 0x530000+i-1 in active else 48 for i in range(65536))+b"0"*(65536+3*32769)
    check((folder/"markers53/routes.bin").read_bytes()==wanted,"Unexpected bank 53 dispatcher result")
    return dict(slots=len(expected),samples=len(wanted),added=len(added),earlier=len(old))


def pictures(folder,route):
    from PIL import Image
    from . import latin
    labels=layout()
    options=[labels[n][0] for n in (55976,55978,55980,55982)]
    panels={"orders":(labels[18759],96,79,None),"menu":(options,96,63,0)}
    if route=="prep":
        panels["prep"]=(options,96,63,1)
    else:
        panels.update(standby=(options,96,63,3),sitrep=(options,96,63,2),
                      report=(labels[18795][:1],16,63,None),second=(labels[18795][1:],16,63,None))
    for label,(rows,x0,y0,red) in panels.items():
        with Image.open(folder/(label+".png")) as src:
            check(src.size==(256,224),"Unexpected field size")
            pixels=list(src.convert("RGB").getdata())
        ink={(i%256,i//256):g<200 for i,(r,g,b) in enumerate(pixels)
             if r==255 and (g==b==255 or g<200 and abs(g-b)<=4)}
        want={(x+x0,y+y0+16*j):j==red for j,s in enumerate(rows) for x,y in latin.compose(s,batch.FONT)[0]}
        check(ink==want,"Wrong text or selection color on "+label)
    return len(panels)


def read(folder,route,trial,*,candidate=None):
    check(candidate is None or trial,"Cannot override the control")
    digest=(candidate if candidate is not None else SETTLED) if trial else PARENT
    check((folder/"sha256.txt").read_text()==digest,"Wrong replay")
    data=json.loads((folder/"core.json").read_text())
    _,shots=controls(route,trial)
    check(data["core"]=="Snes9x" and data["route"]=="khalid" and data["frames"]==max(shots)
          and data["captures"]=={str(t):s for t,s in shots.items()},"Changed recording schedule")
    rows=[line.split()for line in (folder/"trace.tsv").read_text().splitlines()]
    check([int(u[0]) for u in rows]==list(range(2500,max(shots))) and
          all(len(u)==13 for u in rows),"Incomplete trace")
    return rows


def verify_pair(root,route,info,*,candidate=None):
    from itertools import groupby
    parent=root/"parent"/route
    trial=root/"settled"/route
    before,after=read(parent,route,False),read(trial,route,True,candidate=candidate)
    end="85B" if route=="battle" else "AAD"
    stamps=[(28279,3),(28815,2),(29685,255),(30135,0)] if end=="85B" else [(28279,1)]
    check(before[:27897-2500]==after[:27897-2500],"Earlier field state changed")
    check(all(u[:5]==v[:5] and u[7:10]==v[7:10] and u[11:]==v[11:] for u,v in zip(before,after)),
          "Changed map, event, choice, depth, party or RNG")
    def visits(rows,pc):
        return [int(next(g)[0]) for k,g in groupby(rows,key=lambda u:u[5]) if k==pc]
    choices=visits(before,"FC7071")
    check(choices==visits(after,"532464")==[28139,28627,29593,30043][:len(stamps)]
          and visits(before,"FCA5A0")==visits(after,"532019")==[27905,28393,29359,29809][:len(stamps)],
          "Shifted menu or greeting input")
    changed=[(int(u[0]),int(u[10]),int(v[10])) for u,v in zip(before,after) if u[10]!=v[10]]
    check(changed==[(t-d,x,x-1) for t in choices for d,x in ((33,2),(32,2),(22,3),(21,3),(11,4))],
          "Changed intermediate option count")
    for rows,resume,limit in ((before,"FCA5D8","A624"),(after,"532051","2170")):
        returns=[(int(v[0]),int(v[9])) for u,v in zip(rows,rows[1:]) if u[1]=="95F" and
                 u[8]=="1" and v[8]=="0" and v[5:7]==[resume,limit] and v[10]=="4"]
        check(returns==stamps,"Wrong choice return")
    check(after[-1][1:6]==[end,"262","152","168","FC30E8" if end=="85B" else "FCA642"],
          "Missed command destination")
    final=next(i for i,row in enumerate(after) if row[1]==end)
    check(before[final:]==after[final:],"Changed post-selection state")
    for label in ("early","field",*(("army","idle") if end=="85B" else ("tactics",))):
        check((parent/(label+".png")).read_bytes()==(trial/(label+".png")).read_bytes(),
              "Changed endpoint image "+label)
    marks=info[0xaac]["markers"]
    greeting=sorted(pc for pc in marks if pc<0x532019)
    block=greeting+sorted(info[0x95f]["markers"])
    expected=block if end=="AAD" else block*2+sorted(marks-set(greeting))+block*2
    all_marks=marks|info[0x95f]["markers"]
    seen=[pc for pc,g in groupby(int(v[5],16) for v in after) if pc in all_marks]
    check(seen==expected and len(seen)==(137 if end=="85B" else 20),"Changed text dispatch")
    if end=="85B":
        check(visits(after,"53209E")==[28833] and visits(after,"532170")==[29061]
              and visits(after,"53205D")==[28281,29687],"Changed Sitrep, Standby or B cancel")
    return dict(samples=len(after),screen_checks=pictures(trial,route),markers=len(seen),
                ready=choices,choices=stamps,partial_rows=len(changed),event=end,entered=int(after[final][0]))


def verify(root,base,image):
    check(r.sha(image)==SETTLED and image==build(base),"Changed private trial")
    info=compile_events(base)
    return dict(parent=PARENT,trial=SETTLED,routing=routing(root/"settled",base,image,info),
                routes={route:verify_pair(root,route,info) for route in ("prep","battle")})


def gallery(root):
    from base64 import b64encode
    out=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Khalid’s orders</title>
<style>body{max-width:1080px;margin:auto;padding:1rem 3% 3rem;background:#101923;color:#fff8ed;font:17px/1.5 system-ui}
h1,h2,a{color:#ffda88}p{max-width:82ch}
h2{margin:2rem 0 .3rem;border-top:1px solid #455466;padding-top:1rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(355px,100%),1fr));gap:1rem}
figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption{color:#c5ddec}
nav{display:flex;flex-wrap:wrap;gap:1rem}</style>
<h1>Khalid’s orders</h1>
<p>From the title screen through the goblin report, the soldier on the right opens the first army menu.
The left frame shows the Japanese prompt on the earlier prototype. The right shows the trial with Steam’s English words.
All four choices keep their original positions in the list.</p>
<p><a href="results.json">View replay and dispatcher results</a></p>''']
    def frame(version,route,shot,title):
        data=b64encode((root/version/route/(shot+".png")).read_bytes()).decode()
        return f'<figure><figcaption>{title}</figcaption><img alt="{title}" loading="lazy" src="data:image/png;base64,{data}"></figure>'
    def pair(label,shot,route="battle"):
        out.append(f"<h2>{label}</h2><section>"+frame("parent",route,shot,"Earlier prototype")+
                   frame("settled",route,shot,"English trial")+"</section>")
    pair("Orders, sir! · 18759","orders")
    pair("Commence Battle · 55976","menu")
    pair("Battle Prep · 55978","prep","prep")
    pair("Sitrep · 55980","sitrep")
    pair("Standby · 55982","standby")
    out.append("<h2>Goblin report · 18795</h2><p>Steam adds one reading stop. The numbers are identical in both versions.</p><section>"+
               frame("parent","battle","report","Japanese · one page")+"<div>"+
               frame("settled","battle","report","English · first page")+
               frame("settled","battle","second","English · second page")+"</div></section>")
    out.append("<h2>After the choice</h2><p>The tactics and formation screens still use Japanese. The trial reached the same screens on the same frames as the earlier prototype.</p><section>"+
               frame("settled","prep","tactics","Battle Prep · tactics")+
               frame("settled","battle","army","Commence Battle · formation")+"</section>")
    return "".join(out)+"</html>"


def write(root,base,image):
    report=verify(root,base,image)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root))
    return report


if __name__=="__main__":
    import sys
    worker(*sys.argv[1:])
