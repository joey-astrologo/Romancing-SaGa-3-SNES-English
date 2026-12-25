"""The third encounter with Tatyana, including the live dessert alias."""
from contextlib import closing
import ctypes
import json
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import myules
from .remaster import check

second=myules.second
g,a,p,r=second.g,second.a,second.p,second.r
ROOT=r.WORK/"myules-third"
SOURCE=myules.ROOT/"test.sfc"
PARENT=myules.SHA
MAIN=0x535cc0
OTHER=0x531800
ALIAS=0x5d8180
FRIEND=0x5d81e0
MASKS=0x5d8280
JUMPS={0x537027:(0x54212a,0x5d8000),0x536fbf:(0xfa5b90,0x5d8090)}
ALIASES=("Sherbert","Mille Feuille","Candy","Crepe","Souffle","Bavarois","Eclair","Tarte")
# Vertical bars reflow the contiguous Steam text. A slash retains a pause.
WORDS={
    17854:"I caught you, so|no running away!",
    17868:"I don't have any.",
    17889:"I'm coming along!",
    17900:"Well.../My name is...",
    17927:"Do I look like I own|a candy store or|somethin'?",
    17935:"Bleah!",
    (18072,4):"Aren't you cute!|Now run along and|play with your friends.",
    (18072,7):"Little girl, surely|you must have some|friends your own age.",
    18086:"If you wish to play,|you should go find|your friends.",
    18093:"Go play with|your friends.",
    (18098,5):"Don't be a brat. Why|don't you go play|with your friends?",
    (18098,6):"Listen missy, I don't|have time for this.|Go find your friends.",
    (18120,0):"I got stuff to do. Go|play with your friends.",
    (18120,3):"Get lost, kid.|Go find your friends.",
    (18144,4):"Oh dear! You got me./I'll be your friend!",
    (18144,6):"I'm sorry to hear that./Could I be your friend?",
    18164:"That's tough luck|kid, but I got|stuff to do.",
    18171:"Wish I could help you,|but I have more pressing|things to attend to.",
    18177:"That is indeed a|grave matter.",
    18186:"Is that so?/Then let's be friends!",
    18199:"Poor dear. Well then.../I shall be your friend.",
    18223:"The things I|put up with./What do you go by?",
    18229:"What's your name?",
    18232:"What do I call you?",
    18235:"And what's your name?",
    18239:"Do I look like a teddy|bear to you?",
}
LINES=tuple(sorted({n[0]if isinstance(n,tuple)else n for n in WORDS}|{17911}))
NATIVE={n:(lo,hi)for n,_,lo,hi in a.sfc.event_ranges(r.rom_bytes())
        if n in (0x8cf,0x8d0,*range(0x8dc,0x8ed))and n!=0x8e7}


def aliases():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute("SELECT offset,raw,unity_en FROM slots WHERE category='characters'"
                        " AND (slot BETWEEN 33 AND 40 OR slot=255) ORDER BY slot").fetchall()
    check(tuple(e for _,_,e in rows)==ALIASES+("friends",)and rows[-1][1]==bytes.fromhex("238220b750505050"),
          "Changed alias")
    return rows


def assemble(info):
    with tempfile.TemporaryDirectory()as tmp:
        d=Path(tmp)
        (d/"link").write_text("[objects]\ncode.o\n")
        subprocess.run(["wla-65816","-D",f'AliasReturn={info["alias"]&65535}',
                        "-D",f'AliasLimit={info["events"][0x8cf][1]&65535}',
                        "-D",f'FriendBytes={len(info["friends"])}',"-o","code.o",
                        r.ROOT/"asm/myules_third.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","code.bin"],cwd=tmp,check=True)
        return (d/"code.bin").read_bytes()


def source():
    org=r.rom_bytes()
    check(r.sha(b"".join(org[lo:hi]for lo,hi in NATIVE.values()))==
          "a8f56cf9d1c40a258844a6e1ee9759bdf99b7c7b395b2c378975d96f577809de","Changed native scripts")
    offsets=(0x500a,0x5025,0x504c,0x5057,0x5079,0x5096,0x50aa,0x51db,0x51e6,0x51f7,0x5201,
             0x5224,0x5247,0x525b,0x5277,0x528f,0x529c,0x52b7,0x52f1,0x5301,0x530c,0x5312,0x531b)
    labels=["tatj002"]*2+["__0042"]*3+["__0043","tatj003"]+[
        f"tatjm{n}"for n in (20,21,22,23,24,30,35,31,32,33,34,40,41,42,43,50)]
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute(f"SELECT line,label,ja_cells,en_cells FROM messages WHERE line IN {LINES} ORDER BY line").fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    check(tuple(n for n,_,_,_ in rows)==LINES and [v for _,v,_,_ in rows]==labels,"Wrong chase labels")
    rev.update({"べ":b"\xdd","*indirectNPCname $00":bytes.fromhex("4f2f00")})
    speakers={0:"julian",3:"khalid",4:"sarah",5:"ellen",6:"catalina",7:"monica"}
    for (number,_,jp,en),address in zip(rows,offsets):
        variants=[key for key in WORDS if isinstance(key,tuple)and key[0]==number]or[number]
        for key in variants:
            def extract(cells):
                cells=json.loads(cells)
                if isinstance(key,tuple):
                    role=speakers[key[1]]
                    return cells[cells.index("*"+role)+1:cells.index("*end"+role)]
                return [s for s in cells if s]
            packed=b"".join(a.sfc.control(s)or rev[s]for s in a.sfc.symbols(extract(jp)))
            check(org[0x3c0000+address:0x3c0000+address+len(packed)]==packed,f"Wrong Japanese {key}")
            text=extract(en)
            if number==17911:
                check(text==["*indirectNPCname $00",".","*pause"],"Wrong alias line")
            else:
                literal="".join({"*pause":" ","*newline":" ","*NPCname $FF":"friends"}.get(s,s)for s in text)
                check(" ".join(literal.split())==WORDS[key].replace("/"," ").replace("|"," "),f"Wrong Steam {key}")
    return org


def references(base):
    import re
    long_op=rb"(?=([\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f][\x00-\xff](?:[\x80-\x8f]\x5d|[\x18-\x1f\x5c-\x5f]\x53)))"
    native=(0xafedc,0x213944,0x2139c8,0x2cee5c,0x2ceefc,0x2cfadc,0x38f369,0x3bef7a)
    def refs(raw):
        return {m.start() for m in re.finditer(long_op,raw)
                if not 0x535c00<=int.from_bytes(m[1][1:],"little")<MAIN}
    org=r.rom_bytes()
    check(refs(org)==set(native)and refs(base)==set(native)|{i+0x400000 for i in native}|{0x447920,0x6d7920},
          "Unexpected recruitment reference")
    for i in (*native,0x447920,0x6d7920):
        original=i if i<0x400000 else 0x3bef7a
        check(base[i-3:i+5]==org[original-3:original+5],"Different native reference")
        if i<0x400000:
            check(base[i+0x400000-3:i+0x400005]==base[i-3:i+5],"Different mirrored reference")


def compile_event(base):
    org=source()
    bits=p.x.markers(base)
    check(len(bits)==2023 and not any(base[0x540300:0x540400])and not any(base[0x540b98:0x540c00]),
          "Changed markers")
    for lo,hi,signature in ((0x535cc0,0x536000,"fd42f7c8de651f18f28387f1cf9fab3915b09a8dab16dc9a43bf8799b1443935"),
                            (0x531800,0x532000,"bac7c3e8e1d482fdd17f4255e23c17a2ee91f57192402457a3982b206ed041fd"),
                            (0x5d8000,0x5d9000,"3fb09fe8bd7b9139deeafe7a90a456c61a21722595ebebbd9a3dceb1ed632952")):
        check(r.sha(base[lo:hi])==signature and base[lo:hi]==base[lo-0x400000:hi-0x400000]==org[lo-0x400000:hi-0x400000],
              "Occupied recruitment space")
    masks=bytearray()
    table=bytearray()
    slotdata=aliases()
    for offset,raw,text in slotdata:
        check(base[offset:offset+8]==raw,"Changed NPC name")
        if text=="friends":
            break
        name=raw.rstrip(b"P")
        table.extend(struct.pack("<HH",0xd56d+len(name),(MASKS+len(masks))&65535)+
                     raw[:6]+name[-2:])
        masks.extend(a.name_window.default_masks(text+".",a.batch.FONT,len(name)))
    def native(lo,hi):
        return [org[0x3c0000+lo:0x3c0000+hi]]
    def line(key):
        parts=[]
        auto=False
        for j,row in enumerate(WORDS[key].replace("/","|/").split("|")):
            pause=row.startswith("/")
            if pause:
                row=row[1:]
            if pause:
                parts.append(b"\x2c")
            if j and not auto:
                parts.append(b"\x24")
            n=(a.batch.width(row)+15)//16
            check(n<=9,"Recruitment row too wide")
            auto=n==9
            blocks=list(a.cartridge.encode_blocks(row,n,a.batch.FONT,limit=14))
            if "friends" in row:
                start=row.index("friends")
                left=(a.batch.width(row[:start])-1)//16 if start else 0
                origin=(MASKS+len(masks))&65535
                masks.extend(a.name_window.default_masks(row,a.batch.FONT,n)[left*64:(left+2)*64])
                parts.extend(blocks[:left])
                parts.append(("friend",origin))
                parts.extend(blocks[left+2:])
            else:
                parts.extend(blocks)
        return parts
    def size(parts):
        return sum(2 if isinstance(v,tuple)else len(v)for v in parts)
    def variants(n,first,second):
        left,right=line((n,first)),line((n,second))
        return [bytes([0x33,0xa9,second*17,0x4e,size(left)+2]),*left,bytes([0x4e,size(right)]),*right]
    scripts={
        0x8cf:[*native(0x5004,0x500a),*line(17854),*native(0x501d,0x5025),*line(17868),
               *native(0x502d,0x504c),*line(17889),*native(0x5051,0x5057),*line(17900),
               *native(0x5064,0x5079),("alias",0),*native(0x507c,0x5096),*line(17927)],
        0x8d0:[*native(0x50a4,0x50aa),*line(17935),bytes.fromhex("4e0150"),*native(0x50ae,0x50c5)],
        0x8dc:[*native(0x51d1,0x51db),*variants(18072,4,7)],
        0x8dd:line(18086),0x8de:line(18093),0x8df:variants(18098,5,6),
        0x8e0:[*native(0x521a,0x5224),*variants(18120,0,3)],
        0x8e1:[*native(0x5233,0x5247),*variants(18144,4,6)],
        0x8e2:line(18164),
        0x8e3:[*native(0x5272,0x5277),*line(18171)],
        0x8e4:[*line(18177),*native(0x5297,0x529c)],
        0x8e5:line(18186),0x8e6:line(18199),
        0x8e8:[*native(0x52e2,0x52f1),*line(18223)],
        0x8e9:line(18229),0x8ea:line(18232),0x8eb:line(18235),
        0x8ec:[b"\x28",*line(18239)]}
    events={}
    marks=[]
    friends=bytearray()
    payloads={MAIN:bytearray(),OTHER:bytearray()}
    resumes={}
    for event,parts in scripts.items():
        lo,hi=NATIVE[event]
        slot=g.f.TABLE+event*5
        check(base[lo:hi]==org[lo:hi]and base[slot:slot+5]==bytes(5),"Changed chase slot")
        location=MAIN if event in (0x8cf,0x8d0,0x8df,0x8e1)else OTHER
        script=payloads[location]
        start=location+len(script)
        for part in parts:
            if isinstance(part,tuple):
                kind,offset=part
                if kind=="alias":
                    script.extend(bytes.fromhex("4f2f00"))
                    alias=location+len(script)
                else:
                    script.extend(bytes.fromhex("4aff"))
                    resumes[location+len(script)]=(event,offset)
            else:
                if 0x50<=part[0]<=0x5f:
                    marks.append(location+len(script))
                script.extend(part)
        events[event]=(start,location+len(script))
        script.append(0)
    for addr,(n,offset)in resumes.items():
        friends.extend(struct.pack("<HHH",addr&65535,events[n][1]&65535,offset))
    check(len(payloads[MAIN])<=0x340 and len(payloads[OTHER])<=0x800,"Script overflow")
    check(len(masks)<=0xd80 and len(friends)==54 and len(table)==96,"Table overflow")
    return dict(payloads=payloads,events=events,marks=marks,bits=sorted(bits+marks),friends=bytes(friends),
                masks=bytes(masks),table=bytes(table),alias=alias,resumes=resumes)


def build(base):
    check(r.sha(base)==PARENT,"Expected Myules")
    references(base)
    info=compile_event(base)
    code=assemble(info)
    check(len(code)<=0x180,"Code overflow")
    out=bytearray(base)
    for pos,data in ((*info["payloads"].items(),(0x5d8000,code),(ALIAS,info["table"]),
                     (FRIEND,info["friends"]),(MASKS,info["masks"]))):
        out[pos:pos+len(data)]=data
    for pos,(old,new)in JUMPS.items():
        check(base[pos:pos+4]==bytes([0x5c])+old.to_bytes(3,"little"),"Wrong fallback")
        out[pos+1:pos+4]=new.to_bytes(3,"little")
    for n,(lo,hi)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,g.f.TABLE+n*5,lo&65535,0x53,hi&65535)
    for pc in info["marks"]:
        i,bit=divmod(pc-0x530000,8)
        out[0x540000+i]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="0c3cbca3f7efab17b29037782696e65991a47461e23c39ef11bc4dca9a2adad9"
AREAS=tuple((g.f.TABLE+5*lo,g.f.TABLE+5*hi)for lo,hi in ((0x8cf,0x8d1),(0x8dc,0x8e7),(0x8e8,0x8ed)))+(
    (MAIN,MAIN+728),(OTHER,OTHER+1072),(0x540300,0x540386),(0x540b98,0x540bf3),
    (0x5d8000,0x5d9000),*((pc,pc+4)for pc in JUMPS))
ENTRY=20134
END=21950
MODES=("cold",*map(str,range(8)),*("roll"+str(i)for i in range(8)))


def keys(tick,old):
    if tick<=ENTRY:
        return second.keys(tick,old)
    if 20250<=tick<21900 and (tick-20250)%150<3:
        return a.CORE.A
    return None


def actor(mode):
    return int(mode)if mode.isdecimal()else 6


def shots(mode):
    role=actor(mode)
    turns=list(range(20240,20700 if role==2 else 21750 if role==6 else 21600,150))
    if role==2:
        turns.append(20736)
    if mode=="cold":
        turns=[19100,19776,19994]+turns
    return turns+[END]


def worker(digest,mode="cold",checkpoint=None):
    lib=a.library()
    run=a.CORE.run
    shift=ENTRY if checkpoint else 0
    role=actor(mode)
    def record(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            tick=frame+shift
            if tick==ENTRY+1:
                if checkpoint:
                    data=Path(checkpoint).read_bytes()
                    check(lib.retro_unserialize(data,len(data)),"Wrong recruitment checkpoint")
                else:
                    data=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(data,len(data)),"Missing checkpoint")
                    Path("entry.bin").write_bytes(data.raw)
            if tick in (20140,21900):
                ram=lib.retro_get_memory_data(2)
                val=ctypes.string_at(ram+0xf4be,1)[0]
                check(val&15==(6 if tick==20140 else role),"Wrong speaker")
                if mode.isdecimal():
                    ctypes.memmove(ram+0xf4be,bytes([(val&240)|(role if tick==20140 else 6)]),1)
            if tick==21457 and mode.startswith("roll"):
                ram=lib.retro_get_memory_data(2)
                check(ctypes.string_at(ram+0xef10,2)==b"\x9c\x08","Wrong pre-multiply state")
                ctypes.memmove(ram+0xef10,bytes([0x1c+32*int(mode[4:])]),1)
            if tick in (ENTRY+1,21461,END):
                Path(f"w{tick}.bin").write_bytes(ctypes.string_at(lib.retro_get_memory_data(2),0x20000))
            return button(tick,hero)
        with patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
    with patch.object(p,"keys",keys),patch.object(p,"KATARINA",{t-shift:"t"+str(t)for t in shots(mode)}),\
         patch.object(a.CORE,"run",record):
        p.cold(digest)


def capture(folder,image,mode="cold",checkpoint=None):
    g.h._capture(folder,image,r.sha(image),mode,*([str(checkpoint.resolve())]if checkpoint else []),
                 module="tools.myules_third")


def record(root,base,image,*,parent=PARENT,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==parent and r.sha(image)==candidate,"Unexpected third encounter trial")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    def side(path,data):
        capture(path/"cold",data)
        for mode in MODES[1:]:
            capture(path/mode,data,mode,path/"cold/entry.bin")
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,root/"base",base),pool.submit(side,root/"edit",image),
              pool.submit(p.probes,root,image)]
        for job in jobs:
            job.result()


CHECKPOINT="117c2936b642cf6aa46fffebc887467dcacb5c4e5c7cc1fc8c4db3bf4842c1e1"
FIRST=((18120,0),18086,18093,(18120,3),(18072,4),(18098,5),(18098,6),(18072,7))
SECOND=(18186,18171,18177,18171,(18144,4),18164,(18144,6),18199)
ASK=(18229,18223,None,18223,18235,18223,18223,18232)
EXIT=(21475,21605,20757,21605,21475,21605,21625,21475)


def pages(role,slot):
    def part(n,after=False):
        return WORDS[n].split("/")[int(after)].split("|")
    top=part(FIRST[role])
    lower=part(17868)
    response=SECOND[role]
    prev=(top+part(response))[-3:]
    frames={20240:([],part(17854)),20390:(top,part(17854)),20540:(top,lower),20690:(prev,lower)}
    if role==2:
        frames[20736]=([],lower+part(17935))
        return frames
    tick=20840
    if "/"in WORDS[response]:
        frames[tick]=((prev+part(response,True))[-3:],lower)
        tick+=150
    lower=part(17889)
    frames[tick]=([],lower)
    tick+=150
    question=ASK[role]
    top=part(question)
    if "/"in WORDS[question]:
        frames[tick]=(top,lower)
        tick+=150
        top=top+part(question,True)
    for reply in (part(17900),part(17900,True),[ALIASES[slot]+"."]):
        lower=(lower+reply)[-3:]
        frames[tick]=(top,lower)
        tick+=150
    if role in (1,3,5):
        frames[tick]=(part(17927 if role==5 else 18239),[])
    return frames


def ink(folder,role,slot):
    from . import grant_check,latin
    counts={}
    for t,(upper,lower)in pages(role,slot).items():
        wanted={(x+i,y+j+16*k)for x,y,lines in ((48,39,upper),(64,143,lower))
                for k,line in enumerate(lines)for i,j in latin.compose(line,a.batch.FONT)[0]}
        actual={(i%256,i//256)for i,v in enumerate(grant_check.foreground(folder/f"t{t}.png"))if v}
        check(wanted==actual,f"Wrong third encounter ink {folder} at {t}")
        counts[str(t)]=len(actual)
    return counts


def read(folder,digest,mode):
    origin=0 if mode=="cold"else ENTRY
    core=json.loads((folder/"core.json").read_text())
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x"and
          core["route"]=="field-katarina"and core["frames"]==END-origin and
          core["captures"]=={str(t-origin):"t"+str(t)for t in shots(mode)},"Wrong recruitment replay")
    rows=[line.split()for line in (folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==END-origin and all(len(v)==15 and int(v[0])==i and v[14]==str(keys(i+1,a.CORE.button))
          for i,v in enumerate(rows,origin)),"Changed input")
    for tick in (ENTRY+1,21461,END):
        data=(folder/f"w{tick}.bin").read_bytes()
        check(len(data)==0x20000 and r.sha(data)==rows[tick-1-origin][12],"Changed state capture")
    return rows


def compare(left,right,role,slot,info):
    from itertools import groupby
    start=int(left[0][0])
    check(len(left)==len(right)and left[:20139-start]==right[:20139-start]and
          all(v[:1]+v[2:5]+v[7:8]+v[10:12]+v[13:]==w[:1]+w[2:5]+w[7:8]+w[10:12]+w[13:]
              for v,w in zip(left,right)),"Changed movement, input, RNG, party or activity")
    # Extra lines scroll the upper window on three routes before the next speaker starts.
    delta={1:[20553,20554,20555],4:[20553,20554],7:[20553,20554,20556,20557]}
    check([int(v[0])for v,w in zip(left,right)if v[1]!=w[1]]==delta.get(role,[]),"Changed event order")
    pauses=[]
    for rows,trial in ((left,False),(right,True)):
        def at(t):
            return rows[t-start]
        def entry(n):
            return info["events"][n][0]if trial else NATIVE[n][0]+0xc00000
        check(at(20139)[1:6]==["8CF","05F","328","328",f"{entry(0x8cf):06X}"]and
              int(at(20254)[5],16)==entry(0x8dc)and
              all(v[7]==str(int(int(v[0])<EXIT[role]))for v in rows[20139-start:]),"Wrong chase branch")
        expected=[20250,20400,20550,20700]
        if role==2:
            expected.append(20749)
            check(int(at(20705)[5],16)==entry(0x8d0)and not any(v[1]=="B39"for v in rows[20139-start:]),
                  "Missing refusal")
        else:
            expected.extend(range(20850,21601 if role in (1,3,5,6)else 21451,150))
            t=21460 if role==6 else 21310
            name=aliases()[slot][1].rstrip(b"P").hex()
            check(at(t)[5]=="7ED56D"and at(t)[9].startswith(name)and
                  [v[1]for v in rows[t+148-start:t+158-start]if v[1].startswith("B")]==
                  ["B39"]*2+["B3A"]*7+["B3B"],"Changed live alias or join")
        holds=[]
        for pc,items in groupby(rows[20139-start:],key=lambda row:row[5]):
            group=[v for v in items if v[7]=="1"]
            if len(group)>24:
                holds.append([int(group[0][0]),int(group[-1][0])])
        # The two final remarks wait implicitly at their script limits through the close animation.
        if role in (1,3,5):
            expected[-1]+=4
        check([hi for _,hi in holds]==expected and (role!=2 or holds[-1]==[20714,20749]),"Changed waits")
        pauses.append([lo for lo,_ in holds])
    return dict(actor=second.ACTORS[role],field=len(left),stops=pauses,exit=EXIT[role],
                alias=None if role==2 else ALIASES[slot])


def verify(root=ROOT/"paired"):
    base=SOURCE.read_bytes()
    info=compile_event(base)
    image=build(base)
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong recruitment trial")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    records={}
    marks=set(info["marks"])
    seen=set()
    for mode in MODES:
        before,after=root/"base"/mode,root/"edit"/mode
        left,right=read(before,PARENT,mode),read(after,SHA,mode)
        if mode=="cold":
            entry=left[ENTRY]
            check(r.sha((before/"entry.bin").read_bytes())==r.sha((after/"entry.bin").read_bytes())==CHECKPOINT,
                  "Changed cold route")
        else:
            check(left[0]==right[0]==entry,"Changed checkpoint")
        role=actor(mode)
        slot=int(mode[4:])if mode.startswith("roll")else 4
        data=compare(left,right,role,slot,info)
        seen.update(int(v[5],16)for v in right if int(v[5],16)in marks)
        data["ink"]=ink(after,role,slot)
        for folder in (before,after):
            initial=(folder/f"w{ENTRY+1}.bin").read_bytes()
            final=(folder/f"w{END}.bin").read_bytes()
            check(initial[0xf319]==1 and final[0xf319]==(1 if role==2 else 2)and final[0xf4be]==6 and
                  final[0xf080:0xf082]==(bytes(2)if role==2 else bytes([33+slot,18])),"Wrong party")
            if role==6:
                mid=(folder/"w21461.bin").read_bytes()
                check(mid[0xef00:0xef02]==bytes([33+slot,0])and
                      mid[0xef10:0xef15]==bytes([28+32*slot,8,224,slot,33]),"Wrong native roll")
        for t in shots(mode):
            if str(t)not in data["ink"]:
                check((before/f"t{t}.png").read_bytes()==(after/f"t{t}.png").read_bytes(),"Changed street")
        records[mode]=data
    check(marks==seen,"Unreached recruitment text")
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),routing=routing,
                events=len(info["events"]),markers=len(seen),records=records)


def gallery(root,result):
    from base64 import b64encode
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Myules · Tatyana joins</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#101c24;color:#f3efe6;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,6vw,3.5em) Georgia;margin:.4em 0}h2{margin-top:1.5em}
p{max-width:74ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}nav{display:flex;gap:1.2em;flex-wrap:wrap}</style>
<small>MYULES · THIRD ENCOUNTER · ISOLATED TRIAL</small>
<h1>Tatyana joins</h1><p>After catching Katarina a third time, Tatyana confesses she has no friends. Katarina offers to be her friend. When asked her name, Tatyana gives the name of a dessert.</p>
<nav><a href="#cast">Speaker branches</a><a href="#names">Eight names</a><a href="results.json">Measurements</a></nav>
<h2>Controller only · Katarina</h2>
<p>Both Snes9x runs start at power-on and use the same buttons. The game chooses Souffle in both. Tatyana joins in party slot two and the street returns on the same frame.</p>''']
    def pair(mode,tick,label):
        page.append("<section>")
        for side,caption in (("base",f"Myules · {tick:,}"),("edit",label)):
            data=b64encode((root/side/mode/f"t{tick}.png").read_bytes()).decode()
            page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
        page.append("</section>")
    for tick,label in zip(range(20240,21750,150),
                          ("17854","18098","17868","18144","18144","17889","18223","18223 · 17900",
                           "17900","17911 · Souffle","Two party members")):
        pair("cold",tick,"Trial · "+label)
    page.append('''<h2 id="cast">Speaker branches · Assisted</h2>
<p>These paired replays resume at frame 20,134 and temporarily change the speaker flag. The visible character remains Katarina. Mikhail declines, so the girl calls out “Bleah!” and leaves. Ellen’s final comment differs from Thomas’s and Khalid’s.</p>''')
    for role,name in enumerate(second.ACTORS):
        page.append(f"<h3>{name}</h3>")
        for tick in pages(role,4):
            if tick in (20390,20690,20736)or tick==20840 and "/"in WORDS[SECOND[role]]or \
                    tick==21140 and role in (0,4,7)or tick==21590 and role in (1,3,5):
                pair(str(role),tick,"Trial · "+name)
    page.append('''<h2 id="names">Eight names · Assisted</h2>
<p>Each pair changes one random byte before the game calculates a name. The original script still assigns the slot, reads its Japanese spelling and adds that same party member. These are the Steam spellings, including Sherbert and Souffle.</p>''')
    for i,name in enumerate(ALIASES):
        pair(f"roll{i}",21590,f"Slot {i+33} · {name}")
    return "".join(page)+"<p>Trial SHA-256</p><code>"+result["sha256"]+"</code></html>"


def write(root=ROOT/"paired"):
    result=verify(root)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,result))
    return result


if __name__=="__main__":
    worker(*sys.argv[1:])
