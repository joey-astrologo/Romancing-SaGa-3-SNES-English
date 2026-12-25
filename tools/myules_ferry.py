"""The Myules ferry, both destinations and the travelers on the way."""
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
import ctypes
import json
import sqlite3
import struct
import sys

from . import myules_third as third, hemlock_third as hemlock, name_entry
from .remaster import check

a,g,p,r=third.a,third.g,third.p,third.r
ROOT=r.WORK/"myules-ferry"
SOURCE=hemlock.ROOT/"test.sfc"
PARENT=hemlock.SHA
START=0x531c30
TABLE=0x5dc100
MASKS=0x5dc200
JUMPS={0x5d8026:(0x54212a,0x5dc000),0x5d80c8:(0xfa5b90,0x5dc010)}
LINES=(57944,57950,57954,57959,58010,58014,58025,58029,58350,58364,58378)
QUESTION="Gonna set sail with us?"
CHOICES=("To Zweig.","To Pidona.","Leave.")
PORT=("There are ships bound","for Pidona and Zweig","departing from the port.")
GIRL=("A girl wearing the","most peculiar clothing","has been roaming","around town lately.")
INN=("Inns will not charge you fees if you","rest while you are fully healed.")
NATIVE={n:(lo,hi)for n,_,lo,hi in a.sfc.event_ranges(r.rom_bytes())if n in(0x4c2,0x4c5,0x4c6,0x4d2,0x4d3,0x4d4)}


def source():
    org=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute(f"SELECT line,label,ja_cells,en_cells FROM messages WHERE line IN {LINES} ORDER BY line").fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        names={slot:(pos,raw,text)for slot,pos,raw,text in db.execute(
            "SELECT slot,offset,raw,unity_en FROM slots WHERE category='places' AND slot IN (0,20)")}
    check(tuple(n for n,_,_,_ in rows)==LINES and [label for _,label,_,_ in rows]==
          ["myport0"]*4+["myportt"]*2+["myporth"]*2+["myuman0","myuman1","myuman2"],"Wrong port labels")
    check(names=={0:(4005312,bytes.fromhex("e0d99650505050505050"),"Pidona"),
                  20:(4005512,bytes.fromhex("93e4af83895050505050"),"Zweig")},"Changed town name")
    rev.update({"*place $00":b"\x3b\x00","*place $14":b"\x3b\x14","へ":b"\x9e","港":b"\x22\xd8","泊":b"\x22\xb1"})
    jp={n:b"".join(a.sfc.control(c)or rev[c]for c in a.sfc.symbols(json.loads(j)))for n,_,j,_ in rows}
    refs=((57944,0x45fb),(57950,0x4607),(57954,0x460c),(57959,0x4611),(58010,0x4670),
          (58014,0x4675),(58025,0x4683),(58029,0x4688),(58350,0x49bf),(58364,0x49db),(58378,0x49fe))
    for n,lo in refs:
        text=jp[n][:-1]if n==58364 else jp[n]
        check(text==org[0x3b0000+lo:0x3b0000+lo+len(text)],f"Wrong Japanese {n}")
    en={n:"".join({"*place $00":"Pidona","*place $14":"Zweig","*newline":"|","*pause":"/"}.get(s,s)
                   for s in json.loads(e))for n,_,_,e in rows}
    check(list(en.values())==[QUESTION+"/",CHOICES[0]+"|",CHOICES[1]+"|"+CHOICES[2],"",
          CHOICES[1]+"|",CHOICES[2],CHOICES[0]+"|",CHOICES[2]," ".join(PORT),
          " ".join(GIRL[:2])+"/ "+" ".join(GIRL[2:])+"/"," ".join(INN)],"Changed Steam port wording")
    return names


def compile_event(base):
    names=source()
    org=r.rom_bytes()
    for lo,hi,digest in ((START,0x532000,"de4f651776513454592adf6ba37a1e2354c7bcd9c3f0f6da87694f3bea9277dc"),
                         (0x5dc000,0x5dd000,"6a980ba5dd1f97eef210bf2d77d8e78efd5d487eb336dd3e9728ad7709b72e59")):
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==org[lo-0x400000:hi-0x400000]and
              r.sha(base[lo:hi])==digest,"Ferry space occupied")
    check(r.sha(base[0x3b45fa:0x3b46f1]+base[0x3b49be:0x3b4a2c])==
          "83a4a44635710c497ddb4a79d3868bd9dc440f2a5af4adac811426fe17bf1bc4","Wrong port flow")
    bits=p.x.markers(base)
    check(len(bits)==2352 and not any(base[0x540386:0x540400]),"Changed marker area")
    for addr,raw,_ in names.values():
        check(base[addr:addr+10]==raw,"Changed place")
    script=bytearray()
    masks=bytearray()
    marks=[]
    events={}
    records=[]
    def pc():
        return START+len(script)
    def native(lo,hi):
        script.extend(org[0x3b0000+lo:0x3b0000+hi])
    def line(text,first_only=False):
        n=(a.batch.width(text)+15)//16
        check(n<(14 if text in INN else 9),"Row too wide")
        blocks=a.cartridge.encode_blocks(text,n,a.batch.FONT,limit=14)
        for block in blocks:
            marks.append(pc())
            script.extend(block)
            if first_only:
                break
    def place(slot,bitmap):
        raw=names[slot][1]
        check(len(bitmap)==64*len(raw.rstrip(b"P")),"Changed live width")
        script.extend(bytes((0x3b,slot)))
        records.append((event,pc(),slot,len(masks)))
        masks.extend(bitmap)
    def option(slot):
        script.append(0x26)
        if slot is None:
            line(CHOICES[2])
        elif slot==0:
            line(CHOICES[1],True)
            place(0,a.name_window.default_masks(CHOICES[1],a.batch.FONT,4)[64:])
        else:
            place(20,a.name_window.default_masks(CHOICES[0],a.batch.FONT,5))
    for event,(lo,hi)in NATIVE.items():
        check(base[lo:hi]==org[lo:hi]and base[g.f.TABLE+5*event:g.f.TABLE+5*event+5]==bytes(5),
              "Changed ferry event")
        start=pc()
        if event in (0x4c2,0x4c5,0x4c6):
            if event==0x4c2:
                script.append(0x4d)
                line(QUESTION)
                native(0x4601,0x4606)
            for i,slot in enumerate({0x4c2:(20,0,None),0x4c5:(0,None),0x4c6:(20,None)}[event]):
                if i:
                    script.append(0x24)
                option(slot)
            script.extend(bytes.fromhex("4e0150")*(1 if event==0x4c5 else 2))
            native({0x4c2:0x4616,0x4c5:0x467a,0x4c6:0x468d}[event],hi&65535)
        elif event==0x4d2:
            script.append(0x4d)
            line(PORT[0])
            script.append(0x24)
            line(PORT[1],True)
            bitmap=a.name_window.default_masks(PORT[1],a.batch.FONT,9)
            place(0,bitmap[64:256])
            place(20,bitmap[256:])
            line(PORT[2])
        else:
            native(lo&65535,0x49db if event==0x4d3 else 0x49fe)
            for i,text in enumerate(GIRL if event==0x4d3 else INN):
                if i:
                    if i==2 and event==0x4d3:
                        script.append(0x2c)
                    script.append(0x24)
                line(text)
        events[event]=(start,pc())
        script.append(0)
    table=bytearray()
    for n,resume,slot,index in records:
        raw=names[slot][1]
        table.extend(struct.pack("<HHH",resume&65535,events[n][1]&65535,0xd56d+len(raw.rstrip(b"P")))+
                     raw[:2]+raw[1:3]+raw[3:5]+struct.pack("<H",0xc200+index))
    check(pc()<=0x532000 and len(table)==84 and MASKS+len(masks)<=0x5dd000,"Ferry overflow")
    return dict(script=bytes(script),events=events,marks=marks,bits=sorted(bits+marks),records=records,
                table=bytes(table),masks=bytes(masks))


def references(base):
    """All matching long operands predate this overlay, including re-encoded script banks."""
    import re
    pattern=rb"(?=([\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f][\x00-\xff](?:[\xc0-\xc7]\x5d|[\x1c-\x1e]\x53)))"
    def refs(raw):
        return {m.start()for m in re.finditer(pattern,raw)if not
                (0x531e21<=int.from_bytes(m[1][1:],"little")<0x540000 or
                 int.from_bytes(m[1][1:],"little")<START)}
    org=r.rom_bytes()
    native=refs(org)
    copies={0x436385,0x446af5,0x446b95,0x555929,0x6d6af5,0x6d6b95,0x6f6385}
    check(len(native)==26 and refs(base)==native|{i+0x400000 for i in native}|copies,
          "Changed ferry references")
    check(all(base[i-4:i+8]==base[i+0x400000-4:i+0x400008]==org[i-4:i+8]for i in native)and
          all(base[i-4:i+8]in org for i in copies),"Unexpected ferry reference")


def build(base):
    references(base)
    check(r.sha(base)==PARENT,"Wrong Hemlock recruitment image")
    info=compile_event(base)
    code=name_entry.assemble("myules_ferry")
    check(len(code)<=256,"Ferry reader overflow")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(0x5dc000,code),(TABLE,info["table"]),(MASKS,info["masks"])):
        out[pos:pos+len(data)]=data
    for pos,(old,new)in JUMPS.items():
        check(base[pos:pos+4]==bytes([0x5c])+old.to_bytes(3,"little"),"Wrong name fallback")
        out[pos+1:pos+4]=new.to_bytes(3,"little")
    for n,(lo,hi)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,g.f.TABLE+n*5,lo&65535,0x53,hi&65535)
    for addr in info["marks"]:
        i,bit=divmod(addr-0x530000,8)
        out[0x540000+i]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="1b44f39148cf4df0d205c471064db4a222e3891cbcb8a15f41c8d1d6fcf876dd"
AREAS=tuple((g.f.TABLE+5*lo,g.f.TABLE+5*hi)for lo,hi in ((0x4c2,0x4c3),(0x4c5,0x4c7),(0x4d2,0x4d5)))+(
    (START,0x531e21),(0x540386,0x5403c5),(0x5dc000,0x5dc800),*((pc,pc+4)for pc in JUMPS))
ENTRY=21950
PORT_WALK=((21960,86,"d"),(22050,135,"l"))
JETTY=PORT_WALK+((22193,192,"d"),(22565,86,"d"),(22680,198,"d"),(22921,81,"l"),
                 (23014,17,"u"),(23044,8,"l"),(23067,22,"d"),(23100,3,"a"),(23260,3,"a"))
STREET={
    "traveler":((21960,121,"u"),(22090,78,"r"),(22171,9,"u"),(22188,3,"r"),
                (22194,3,"a"),(22370,3,"a")),
    "girl":PORT_WALK+((22190,316,"u"),(22510,4,"a"),(22810,3,"a")),
    "inn":PORT_WALK+((22190,152,"u"),(22352,155,"l"),(22530,296,"u"),(22830,18,"r"),(22850,3,"a"),(23000,3,"a"))}
GATES={"thomas":(23278,0xf483,0x0c),"khalid":(23279,0xf484,0xc0)}
MODES=("pidona","zweig","leave","cancel",*STREET,*GATES)
PAD={"u":a.CORE.UP,"l":a.CORE.LEFT,"d":a.CORE.DOWN,"r":a.CORE.RIGHT,"a":a.CORE.A,"b":0}


def keys(tick,old,mode,english):
    if tick<=ENTRY:
        return third.keys(tick,old)
    if mode=="girl"and english and 22660<=tick<22663:
        return a.CORE.A
    if mode in STREET:
        actions=STREET[mode]
    else:
        actions=JETTY+((23490,3,"b"if mode=="cancel"else"a"),)
        if mode in ("pidona","leave",*GATES):
            actions+=((23415,3,"d"),)
        if mode=="leave":
            actions+=((23445,3,"d"),)
    return next((PAD[key]for start,size,key in actions if start<=tick<start+size),None)


def shots(mode):
    if mode in STREET:
        return {"traveler":[22194,22350,22490],"girl":[22510,22635,22800,22920],
                "inn":[22849,22980,23120]}[mode]
    pictures=[23098,23250,23400]
    if mode in ("pidona","leave",*GATES):
        pictures+=[23475]
    if mode=="pidona":
        pictures=[21590,21950,22188,22565]+pictures
    if mode in ("pidona","zweig"):
        pictures.extend([23765,24480,25200])
    else:
        pictures.append(23625)
    return pictures


def worker(digest,mode,language,checkpoint=None):
    lib=a.library()
    run=a.CORE.run
    shift=ENTRY if checkpoint else 0
    photos=shots(mode)
    def record(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            tick=frame+shift
            if tick==ENTRY+1:
                if checkpoint:
                    data=Path(checkpoint).read_bytes()
                    check(lib.retro_unserialize(data,len(data)),"Missing ferry checkpoint")
                else:
                    data=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(data,len(data)),"Checkpoint unavailable")
                    Path("entry.bin").write_bytes(data.raw)
            if mode in GATES:
                start,addr,value=GATES[mode]
                if start<=tick<=start+1:
                    ram=lib.retro_get_memory_data(2)
                    check(ctypes.string_at(ram+addr,1)==bytes([value if tick>start else 0]),"Wrong ferry branch")
                    ctypes.memmove(ram+addr,bytes([0 if tick>start else value]),1)
            if tick in (ENTRY+1,23100,23475,photos[-1]):
                Path(f"w{tick}.bin").write_bytes(ctypes.string_at(lib.retro_get_memory_data(2),0x20000))
            return button(tick,hero)
        with patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
    with patch.object(p,"keys",lambda tick,old:keys(tick,old,mode,language=="edit")),\
         patch.object(p,"KATARINA",{t-shift:"t"+str(t)for t in photos}),patch.object(a.CORE,"run",record):
        p.cold(digest)


def capture(folder,image,mode,language,checkpoint=None):
    g.h._capture(folder,image,r.sha(image),mode,language,*([str(checkpoint.resolve())]if checkpoint else []),
                 module="tools.myules_ferry")


def record(root,base,image,*,parent=PARENT,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==parent and r.sha(image)==candidate,"Unexpected port pair")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    def side(key,data):
        folder=root/key
        for mode in MODES:
            capture(folder/mode,data,mode,key,None if mode=="pidona"else folder/"pidona/entry.bin")
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,"base",base),pool.submit(side,"edit",image),pool.submit(p.probes,root,image)]
        for job in jobs:
            job.result()


CHECKPOINT="847b7b1b0028e2461832dae97ce3d635c16aba2af52d817c8d635c2c2f89644f"
STARTS={"traveler":22195,"girl":22511,"inn":22851}
RETURNS={"traveler":22375,"girl":22815,"inn":23005,"pidona":25163,"zweig":25132}
MAPS={"pidona":((23517,"294"),(24246,"2AA"),(24941,"004")),
      "zweig":((23518,"294"),(24248,"2B6"),(24935,"0C3"))}
OTHER_PORTS=(0x5a0,0x610,0x611,0x612,0x62b,0x684,0x708,0x71f,0x724)


def read(folder,digest,mode,language):
    origin=0 if mode=="pidona"else ENTRY
    core=json.loads((folder/"core.json").read_text())
    frames=shots(mode)
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x"and
          core["route"]=="field-katarina"and core["frames"]==frames[-1]-origin and
          core["captures"]=={str(t-origin):"t"+str(t)for t in frames},"Wrong ferry movie")
    rows=[s.split()for s in(folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==frames[-1]-origin and all(len(v)==15 and int(v[0])==i and
          v[14]==str(keys(i+1,a.CORE.button,mode,language=="edit"))for i,v in enumerate(rows,origin)),
          "Changed ferry input")
    for tick in (ENTRY+1,23100,23475,frames[-1]):
        if tick>frames[-1]:
            continue
        data=(folder/f"w{tick}.bin").read_bytes()
        check(len(data)==0x20000 and r.sha(data)==rows[tick-1-origin][12]and
              data[0xf319]==2 and data[0xf080:0xf082]==bytes.fromhex("2512")and
              int.from_bytes(data[0xf31a:0xf31c],"little")==2100,"Changed roll, party or funds")
    return rows


def ink(folder,mode):
    from PIL import Image
    from . import latin
    def lines(text,x,y,index=None):
        return {(x+i,y+j+16*k):k==index for k,line in enumerate(text)for i,j in latin.compose(line,a.batch.FONT)[0]}
    if mode=="traveler":
        pages={22350:lines(PORT,96,135)}
    elif mode=="girl":
        pages={22635:lines(GIRL[:2],48,31),22800:lines(GIRL[1:],48,31)}
    elif mode=="inn":
        pages={22980:lines(INN,16,135)}
    else:
        rows=CHOICES[1:]if mode=="thomas"else CHOICES[::2]if mode=="khalid"else CHOICES
        question=lines([QUESTION],64,143)
        pages={23250:question,23400:{**question,**lines(rows,48,39,0 if mode in GATES else None)}}
        if 23475 in shots(mode):
            pages[23475]={**question,**lines(rows,48,39,2 if mode=="leave"else 1)}
    counts={}
    for tick,wanted in pages.items():
        with Image.open(folder/f"t{tick}.png")as im:
            check(im.size==(256,224)and im.format=="PNG","Wrong ticket image")
            actual={(i%256,i//256):green!=255 for i,(red,green,blue)in enumerate(im.convert("RGB").getdata())
                    if red==255 and abs(green-blue)<=2}
        check(wanted==actual,f"Wrong ferry ink {mode} at {tick}")
        counts[str(tick)]=[len(actual),sum(actual.values())]
    return counts


def compare(left,right,mode,info):
    start=int(left[0][0])
    begin=STARTS.get(mode,23101)
    end=RETURNS.get(mode,23499)
    check(len(left)==len(right)and left[:begin-start]==right[:begin-start]and
          all(v[:5]+v[7:8]+v[10:12]+v[13:14]==w[:5]+w[7:8]+w[10:12]+w[13:14]for v,w in zip(left,right)),
          "Changed ferry activity, travel, flags or RNG")
    check([int(v[0])for v,w in zip(left,right)if v[14]!=w[14]]==([22659,22660,22661]if mode=="girl"else []),
          "Changed ferry controls")
    results=[]
    event={"traveler":0x4d2,"girl":0x4d3,"inn":0x4d4}.get(mode,0x4c2)
    for rows,trial in ((left,False),(right,True)):
        def at(t):
            return rows[t-start]
        def bounds(n):
            return info["events"][n]if trial else tuple(x+0xc00000 for x in NATIVE[n])
        def hold(pc,lo,hi):
            check(all(int(at(t)[5],16)==pc for t in range(lo,hi+1))and int(at(lo-1)[5],16)!=pc and
                  (hi==end-1 or int(at(hi+1)[5],16)!=pc),"Wrong ticket timing")
        lo,hi=bounds(event)
        check(at(begin)[1]==f"{event:03X}"and int(at(begin)[5],16)==lo+(5 if event==0x4d4 else 1)and
              all(v[7]==str(int(int(v[0])<end))for v in rows[begin-start:]),"Missing ferry branch or exit")
        changes=[(int(v[0]),v[2])for i,v in enumerate(rows)if i and int(v[0])>ENTRY and v[2]!=rows[i-1][2]]
        check(changes==([]if mode in STREET else [(22299,"061"),*MAPS.get(mode,())]),"Wrong destination")
        if mode in STREET:
            if mode=="girl"and trial:
                hold(0x531d6b,22528,22660)
            ready={"traveler":(22229,22227),"girl":(22536,22678),"inn":(22888,22877)}[mode][trial]
            hold(hi,ready,end-1)
            if mode=="traveler":
                live=[(22208 if trial else 22203,"e0d996"),(22213 if trial else 22210,"93e4af8389")]
            else:
                live=[]
        else:
            hold(0x531c57 if trial else 0xfb4601,23111 if trial else 23108,23260)
            check(at(23265)[1]=="4C4"and at(23265)[5]=="FB4633","Lost native ticket check")
            ready={"thomas":23291,"khalid":23294}.get(mode,23303)
            menu={"thomas":0x4c5,"khalid":0x4c6}.get(mode,0x4c2)
            hold(bounds(menu)[1]-(23 if menu==0x4c2 else 8),ready,23490)
            if mode in GATES:
                check(int(at(GATES[mode][0])[5],16)==bounds(menu)[0],"Lost single-ticket script")
                live=[(23280+trial,"e0d996")]if mode=="thomas"else [(23281,"93e4af8389")]
            else:
                live=[(23282,"93e4af8389"),(23292,"e0d996")]
            if mode=="pidona":
                check(at(23498)[1]=="739"and at(24242)[1]=="73C"and at(end)[2:5]==["004","600","256"],
                      "Changed Pidona")
            if mode=="zweig":
                check(at(24244)[1]=="737"and at(end)[2:5]==["0C3","600","288"],"Changed Zweig")
        check([int(v[0])for v in rows[begin-start:]if v[5]=="7ED56D"]==[t for t,_ in live]and
              all(at(t)[9].startswith(name)and at(t)[8]==("2"if mode in GATES else"1")for t,name in live),
              "Changed live place")
        results.append(ready)
    first,last={0x4c2:(0,12),0x4d2:(19,36),0x4d3:(36,63),0x4d4:(63,86)}[event]
    indexes=list(range(first,last))
    if mode in GATES:
        indexes=indexes[:8]+list(range(12,16)if mode=="thomas"else range(16,19))
    observed=[int(v[5],16)for v in right[begin-start:]if int(v[5],16)in info["marks"]]
    check(observed==[info["marks"][i]for i in [first,first,*indexes]],"Wrong ferry dispatch")
    return dict(field=len(left),ready=results,exit=end,markers=len(indexes),arrival=right[-1][2])


def verify(root=ROOT/"paired",*,base=None,candidate=SHA,parent=PARENT):
    control=SOURCE.read_bytes()
    base=control if base is None else base
    check(r.sha(base)==parent,"Wrong ferry control")
    references(base)
    info=compile_event(base)
    image=third.myules.catalpa.add_scene(base,control,sys.modules[__name__])[0]
    check(r.sha(image)==candidate and (root/"test.sfc").read_bytes()==image,"Wrong matched ferry trial")
    native=r.rom_bytes()
    check(tuple(n for n,_,lo,hi in a.sfc.event_ranges(native)if native[0x3b45fa:0x3b4602]in native[lo:hi])==
          (0x4c2,*OTHER_PORTS),"Changed port duplicates")
    for n,_,lo,hi in a.sfc.event_ranges(native):
        if n in OTHER_PORTS:
            pos=g.f.TABLE+5*n
            check(base[pos:pos+5]==image[pos:pos+5]and base[lo:hi]==image[lo:hi],"Changed other port")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    records={}
    for mode in MODES:
        before,after=root/"base"/mode,root/"edit"/mode
        left,right=read(before,parent,mode,"base"),read(after,candidate,mode,"edit")
        if mode=="pidona":
            entry=left[ENTRY]
            digest=r.sha((before/"entry.bin").read_bytes())
            check(r.sha((after/"entry.bin").read_bytes())==digest and
                  (parent!=PARENT or digest==CHECKPOINT),"Changed town checkpoint")
        else:
            check(left[0]==right[0]==entry,"Wrong checkpoint replay")
        data=compare(left,right,mode,info)
        data["ink"]=ink(after,mode)
        for tick in shots(mode):
            if str(tick)not in data["ink"]:
                check((before/f"t{tick}.png").read_bytes()==(after/f"t{tick}.png").read_bytes(),"Changed map")
        final=(after/f"w{shots(mode)[-1]}.bin").read_bytes()
        check((final[0xf30e],final[0xf472],final[0xf474])==
              {"pidona":(0,0x10,0),"zweig":(0x14,0,0x80)}.get(mode,(9,0,0)),"Wrong travel state")
        data["funds"]=int.from_bytes(final[0xf31a:0xf31c],"little")
        records[mode]=data
    return dict(parent=parent,sha256=candidate,checkpoint=digest,steam=list(LINES),routing=routing,records=records)


def record_third(root,image,*,candidate):
    check(r.sha(image)==candidate,"Wrong Redwood recruitment image")
    for mode in third.MODES:
        third.capture(root/mode,image,mode,None if mode=="cold"else root/"cold/entry.bin")


def verify_third(root,*,candidate):
    """Compare all earlier scene displays and checkpoint replays with the frozen Hemlock study."""
    records={}
    for mode in third.MODES:
        reference=hemlock.ROOT/mode
        folder=root/mode
        old=third.read(reference,PARENT,mode)
        new=third.read(folder,candidate,mode)
        check(old==new,
              f"Changed recruitment in {mode}")
        if mode=="cold":
            prior=old[third.ENTRY]
            entry=new[third.ENTRY]
        else:
            check(old[0]==prior and new[0]==entry,"Changed recruitment checkpoint")
        for t in third.shots(mode):
            check((folder/f"t{t}.png").read_bytes()==(reference/f"t{t}.png").read_bytes(),"Changed third contact")
        role=third.actor(mode)
        roll=int(mode[4:])if mode.startswith("roll")else 4
        pixels=third.ink(folder,role,roll)
        for tick in (third.ENTRY+1,21461,third.END):
            raw=(folder/f"w{tick}.bin").read_bytes()
            check(raw[0xef00:0xf500]==(reference/f"w{tick}.bin").read_bytes()[0xef00:0xf500],
                  "Changed recruitment outcome")
        records[mode]=dict(frames=len(new),ink=len(pixels),screens=len(third.shots(mode)),
                           different_wram=sum(v[12]!=w[12]for v,w in zip(old,new)))
    return records


def record_join(root,base,image,*,parent,candidate):
    record(root,base,image,parent=parent,candidate=candidate)
    record_third(root/"third",image,candidate=candidate)


def verify_join(root,base,*,parent,candidate):
    result=verify(root,base=base,parent=parent,candidate=candidate)
    result["third"]=verify_third(root/"third",candidate=candidate)
    check((root/"edit/pidona/field.tsv").read_text().splitlines()[:ENTRY]==
          (root/"third/cold/field.tsv").read_text().splitlines(),"Different recruitment lead-in")
    return result


def gallery(root,result):
    from base64 import b64encode
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>From Myules to Pidona</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#10232e;color:#faf3e8;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,6vw,3.5em) Georgia;margin:.4em 0}h2{margin-top:1.5em}
p{max-width:76ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}nav{display:flex;gap:1.2em;flex-wrap:wrap}</style>
<small>MYULES · FERRY STUDY · SNES9X</small>
<h1>From Myules to Pidona</h1>
<p>Katarina boards a ship with her new companion Souffle. The game reads each destination from its town table. Both voyages leave the two travelers with 2,100 aurums.</p>
<nav><a href="#tickets">Tickets</a><a href="#town">Around town</a><a href="#branches">Other tickets</a><a href="results.json">Measurements</a></nav>
<h2 id="tickets">A ticket to Pidona</h2>
<p>The first paired route starts at power-on. The other controller routes resume from the same place after recruitment. The comparisons use the actual game screens.</p>''']
    def shot(side,mode,tick,label):
        data=b64encode((root/side/mode/f"t{tick}.png").read_bytes()).decode()
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{label}"><figcaption>{label}</figcaption></figure>')
    def pair(mode,tick,label):
        page.append("<section>")
        shot("base",mode,tick,f"Japanese · {tick:,}")
        shot("edit",mode,tick,label)
        page.append("</section>")
    page.append("<section>")
    shot("edit","pidona",21590,"Souffle gives her name")
    shot("edit","pidona",23098,"At the Myules pier")
    page.append("</section>")
    pair("pidona",23250,"Gonna set sail with us?")
    pair("pidona",23475,"To Pidona.")
    pair("leave",23475,"Leave.")
    page.append('''<p>All three options become available at 23,303 on both images. The player can leave with the third option or B. The same buttons on both images reach the same destinations and return control on the same frames.</p><section>''')
    shot("edit","pidona",23765,"Leaving Myules")
    shot("edit","pidona",24480,"Arriving at the docks")
    shot("edit","pidona",25200,"Pidona · control returns at 25,163")
    shot("edit","zweig",25200,"Zweig · control returns at 25,132")
    page.append('''</section><h2 id="town">Around town</h2>
<p>Three separate controller visits use the same checkpoint. The first speaker names the two destinations. The second speaks about a girl in unusual clothes. The English version keeps the Steam pause and takes one more A press.</p>''')
    pair("traveler",22350,"58350 · Pidona and Zweig")
    pair("girl",22635,"58364 · Before the Steam pause")
    pair("girl",22800,"58364 · After the Steam pause")
    pair("inn",22980,"58378 · Inn fees")
    page.append('''<h2 id="branches">Single destinations · Assisted</h2>
<p>A one-frame flag change exercises each special ticket list with Katarina still on screen. These checks choose Leave. They do not play the separate Thomas and Khalid voyages.</p>''')
    pair("thomas",23400,"Thomas branch · Pidona only")
    pair("khalid",23400,"Khalid branch · Zweig only")
    if "third"in result:
        page.append('''<h2>Recruitment on the combined image</h2>
<p>The original route, all eight speaker checks and all eight name checks match the earlier recruitment captures. The first frame below is controller only. The seven additional names and the refusal use assisted checkpoints.</p><section>''')
        shot("third","cold",21590,"Katarina · Souffle")
        shot("third","2",20736,"Mikhail · Refusal")
        for i,name in enumerate(third.ALIASES):
            if i!=4:
                shot("third",f"roll{i}",21590,name)
        page.append("</section>")
    return "".join(page)+"<p>Trial SHA-256</p><code>"+result["sha256"]+"</code></html>"


def write(root=ROOT/"paired",*,base=None,parent=PARENT,candidate=SHA):
    result=verify(root)if base is None else verify_join(root,base,parent=parent,candidate=candidate)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,result))
    return result


if __name__=="__main__":
    worker(*sys.argv[1:])
