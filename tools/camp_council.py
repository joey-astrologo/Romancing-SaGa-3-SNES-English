"""Replace the five outstanding word changes in the expanded 852 camp scene."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile

from . import batch, cartridge, directory_trial, event_direct, field_dialogue as field
from . import juniper_bank, name_window, regression as r
from .remaster import check


PARENT="59fd49e1a5f7987d7db692d19048808793158ea3a767d58966552090f8b5b237"
SOURCE="cdee19d996d461b7afe18079a9ebb07fa58d921e9b2c38f8d310dbb8a3dc6250"
ORIGINAL,END=0x445FBF,0x446A92
START,STOP=0x420000,0x423000
CODE,MASKS=0x453000,0x453800
SPAN={60876:(0x44609C,0x4461AF),60902:(0x446220,0x446342),60972:(0x446596,0x446615),
      60989:(0x446617,0x44665B),61003:(0x446661,0x446720)}
BREAKS={60876:((7,),(7,),(5,3)),60902:((6,),(7,6),(6,6)),
        60972:((7,3,7),(5,),(4,)),60989:((5,4),),61003:((4,6),(7,6,5),(4,))}
CALLERS={0x445FC2:"Greet",0x446024:"Brother1",0x446053:"Godwin1",0x446055:"Title",
         0x44620B:"Sinon",0x446385:"Loanne1",0x44638F:"Godwin2",0x4463D7:"North",
         0x4464FF:"Escort",0x446530:"Podorui1",0x44653B:"Podorui2",0x446879:"Loanne3",
         0x4468D3:"Request",0x4469F6:"Loanne4"}
NEW={"Warning":(60876,1,0),"Doubt":(60972,2,0),"Sunlight":(61003,1,1),
     "Count":(60972,0,2),"Loanne2":(60972,0,3),"Brother2":(60989,0,1)}
TOKENS={"*NPCname $06":"Monika","*NPCname $FE":"Count","*NPCname $08":"Leonid",
        "*place $08":"Loanne","*NPCname $FC":"Brother"}


def source_pages():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells=db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 60854 AND 61108 ORDER BY line").fetchall()
        check(r.sha(json.dumps(cells).encode())==SOURCE,"Changed 852 Steam source")
        for token,name in TOKENS.items():
            group="places" if token.startswith("*place") else "characters"
            slot=int(token[-2:],16)
            check(db.execute("SELECT unity_en FROM slots WHERE category=? AND slot=?",(group,slot)).fetchone()==(name,),
                  "Changed Steam slot")
    result={}
    for line,_,text in cells:
        if line not in SPAN:
            continue
        parts=[""]
        for token in json.loads(text):
            if token=="*pause":
                parts.append("")
            elif token=="*newline":
                parts[-1]+=" "
            elif token.startswith("*"):
                parts[-1]+=TOKENS[token]
            else:
                parts[-1]+=token
        check(parts.pop()=="" and len(parts)==len(BREAKS[line]),"Changed Steam pauses")
        result[line]=tuple(" ".join(s.split()) for s in parts)
    return result


def layout():
    result={}
    for n,pages in source_pages().items():
        result[n]=[]
        for text,breaks in zip(pages,BREAKS[n]):
            rows,words=[],text.split()
            for k in breaks:
                rows.append(" ".join(words[:k]))
                words=words[k:]
            rows.append(" ".join(words))
            check(" ".join(rows)==text and all(0<batch.width(s)<=(128 if n==60989 else 208) for s in rows),
                  "Changed text or arrow collision")
            result[n].append(tuple(rows))
    return result


def old_bits(image):
    bits=set()
    for pc in range(ORIGINAL,END):
        bank,base=(0x215AC0,0x445C00) if pc<0x446000 else (0x2DF400,0x446000)
        byte,bit=divmod(pc-base,8)
        if image[bank+byte]&(1<<bit):
            check(0x50<=image[pc]<=0x5F,"Invalid old marker")
            bits.add(pc+1)
    check(len(bits)==486,"Missing old markers")
    return bits


def chunks(text):
    return list(cartridge.encode_blocks(text,(batch.width(text)+15)//16,batch.FONT,limit=14))


def suffix(key,rows,j,normal):
    alt=chunks(rows[j].split(" ",1)[1])
    if key=="Sunlight":
        for s in rows[j+1:]:
            normal.extend([b"\x24",*chunks(s)])
        words=" ".join(rows[j:]).split()[1:]
        alt=[*chunks(" ".join(words[:7])),b"\x24",*chunks(" ".join(words[7:]))]
    return normal,alt


def compile_event(image):
    check(r.sha(image[ORIGINAL:END])=="082ee9158c135f6abd26b37e38eb9580524c935ba2b54fca59aa20c94eef9da0",
          "Changed 852 body")
    old=old_bits(image)
    data,bits,calls,masks,waits,moved=bytearray(),set(),{},{},{},{}
    alternates,defaults=set(),set()
    keys={v:k for k,v in NEW.items()}
    cursor=ORIGINAL
    def pc():
        return START+len(data)
    def copy(stop):
        nonlocal cursor
        delta=pc()-cursor
        for p in range(cursor,stop):
            moved[p]=p+delta
            if p+1 in old:
                bits.add(p+delta+1)
            if p in CALLERS:
                calls[CALLERS[p]]=p+delta+2
        data.extend(image[cursor:stop])
        cursor=stop
    def emit(blocks):
        for b in blocks:
            if b!=b"\x24":
                bits.add(pc()+1)
            data.extend(b)
    def lookup(key,slot):
        data.extend(bytes.fromhex(slot))
        calls[key]=pc()
    for line,pages in layout().items():
        start,stop=SPAN[line]
        copy(start)
        waits[line]=[]
        for i,rows in enumerate(pages):
            for j,text in enumerate(rows):
                if i or j:
                    data.append(0x24)
                key=keys.get((line,i,j))
                parts=chunks(text)
                if not key:
                    emit(parts)
                    continue
                if key=="Count":
                    check(text.startswith("Count Leonid "),"Expected two names")
                    lookup("Count","4afe")
                    lookup("Leonid","4a08")
                    n=7
                elif key=="Loanne2":
                    check(text.startswith("Loanne "),"Expected Loanne")
                    lookup(key,"3b08")
                    n=4
                elif key=="Brother2":
                    check(text.startswith("Brother, "),"Expected Brother")
                    lookup(key,"4afc")
                    n=3
                else:
                    check(text.startswith("Monika " if key=="Sunlight" else "Monika, "),"Expected Monika")
                    lookup(key,"4a06")
                    n=3
                masks[key]=name_window.default_masks(text,batch.FONT,len(parts))[:64*n]
                check(len(masks[key])==64*n,"Short name mask")
                if key not in ("Warning","Doubt","Sunlight"):
                    emit(parts[n:])
                    continue
                # The default name shares a block with the following word.
                # For edited names, start that word on a fresh row.
                normal,alt=suffix(key,rows,j,parts[n:])
                lead=b"\x24" if key=="Sunlight" else b"\xe8\x24"
                data.extend((0x4E,2+sum(map(len,normal))))
                prev=bits.copy()
                emit(normal)
                defaults.update(bits-prev)
                data.extend((0x4E,len(lead)+sum(map(len,alt))))
                data.extend(lead)
                prev=bits.copy()
                emit(alt)
                alternates.update(bits-prev)
                if key=="Sunlight":
                    break
            waits[line].append(pc())
            data.append(0x2C)
        cursor=stop
    copy(END)
    moved[END]=pc()
    packed=b"".join(masks[k] for k in NEW)
    check(pc()<=STOP and len(calls)==21 and len(packed)==1472,"Wrong name count or size")
    return dict(data=bytes(data),bits=bits,default=defaults,edited=alternates,calls=calls,
                masks=packed,end=pc(),waits=waits,moved=moved)


def assemble(info):
    args=["-D",f'Limit={info["end"]&65535}']
    for key,resume in info["calls"].items():
        args.extend(["-D",f"{key}={resume&65535}"])
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/camp_council.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code=(root/"name.bin").read_bytes()
    check(0<len(code)<=MASKS-CODE,"Guard overflow")
    return code


def build(image):
    check(r.sha(image)==PARENT,"Expected literal Julian")
    info=compile_event(image)
    cart=bytearray(image)
    for a,b in ((START,STOP),(CODE,MASKS+len(info["masks"]))):
        check(image[a:b]==image[a-0x400000:b-0x400000],"Reserved region in use")
    check(image[0x45024E:0x450254]==bytes.fromhex("e2205c905bfa") and image[0x414000:0x414600]==bytes(1536),
          "Changed bank-42 fallback or occupied bitmap")
    code=assemble(info)
    cart[0x45024E:0x450254]=bytes.fromhex("5c003045eaea")
    cart[CODE:CODE+len(code)]=code
    cart[MASKS:MASKS+len(info["masks"])]=info["masks"]
    cart[START:info["end"]]=info["data"]
    table=directory_trial.TABLE+0x852*event_direct.SLOT.size
    check(event_direct.SLOT.unpack_from(cart,table)==(0x5FBF,0x44,0x6A92),"Wrong branch slot")
    event_direct.SLOT.pack_into(cart,table,START&65535,0x42,info["end"]&65535)
    for p in info["bits"]:
        byte,bit=divmod((p-1)&65535,8)
        cart[juniper_bank.BITMAP+byte]|=1<<bit
    checksum=sum(cart)&65535
    for off in (0xFFDC,0x40FFDC):
        struct.pack_into("<HH",cart,off,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Wrong checksum")
    return bytes(cart)


END_TICK={"mikhail":10480,"julian":28070,"khalid":28200}
OFFSET={"mikhail":0,"julian":19320,"khalid":17070}
FRAME=(6239,6299,6359,6449,6509,6569,6959,6989,7019,7079,7139,7199,7229)


def shots(hero):
    labels=[f"{line}{chr(97+i)}" for line,pages in BREAKS.items() for i in range(len(pages))]
    return {**{t+OFFSET[hero]:label for t,label in zip(FRAME,labels)},END_TICK[hero]:"late"}


# Only the 4A 06 calls in the replacement speech receive a changed party slot.
EDIT={"renamed":"a49788","custom":"a49787a6a982ae8c"}
LOOKUPS=("42014E","420796","4208FF")


def edited_worker(key,library,extra):
    import ctypes
    from unittest.mock import patch
    original=field.core.opening_state
    press=field.press
    name=bytes.fromhex(EDIT[key]).ljust(8,b"P")
    ptr=None
    old=None
    probe=[]
    def observe(addr):
        nonlocal ptr
        ptr=addr
        return original(addr)
    def current():
        return ctypes.string_at(ptr+0xF000,1)+ctypes.string_at(ptr+0xF300,8)
    def replace(data):
        ctypes.memmove(ptr+0xF000,data[:1],1)
        ctypes.memmove(ptr+0xF300,data[1:],8)
    def run(frame,hero):
        nonlocal old
        if ptr and 6200<frame<7600:
            pc=ctypes.string_at(ptr+0x78,3)[::-1].hex().upper()
            if pc in LOOKUPS:
                check(old is None and pc==LOOKUPS[len(probe)],"Wrong lookup order")
                old=current()
                replace(b"\x06"+name)
                probe.append([frame,pc,old.hex(),current().hex()])
            elif old:
                check(pc=="7ED56D","Wrong live name source")
                probe[-1].append(original(ptr)["name"])
                replace(old)
                probe[-1].append(current().hex())
                old=None
        return press(frame,hero)
    with patch.object(field.core,"opening_state",observe),patch.object(field,"press",run):
        field.worker("mikhail",Path(library),extra)
    check(len(probe)==3 and old is None,"Missing substitutions")
    (Path.cwd()/"probe.json").write_text(json.dumps(probe))


def assisted(folder,key,image,extra):
    import os
    import sys
    folder.mkdir()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        rom=Path(tmp)/"test.sfc"
        rom.write_bytes(image)
        with (folder/"run.log").open("w") as out:
            subprocess.run([sys.executable,"-B","-m","tools.camp_council","--worker",key,
                            str(r.CORES/"snes9x_libretro.dylib"),json.dumps(extra)],cwd=tmp,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])),stdout=out,
                           stderr=subprocess.STDOUT,check=True,timeout=160)
        check(rom.read_bytes()==image,"Changed image")
        for f in [*rom.parent.glob("*.png"),rom.parent/"core.json",rom.parent/"trace.tsv",rom.parent/"probe.json"]:
            f.rename(folder/f.name)
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


LEGACY=(6119,6179,6329,6449,6509,6599,6659,6749,7019,7079,7109,7139,7169,7199,7259,7319,7379)
SHIFT=(0,0,90,150,150,150,150,150,*([270]*9))
EDIT_SHOTS={6299:"warning",7049:"doubt",7229:"sunlight",10540:"late"}


def targets(hero,after):
    extra=shots(hero) if after else {}
    if hero=="mikhail":
        if not after:
            extra[10210]="late"
        for i,(tick,delta) in enumerate(zip(LEGACY,SHIFT)):
            if not after and tick in (7109,7259):
                continue  # stock frames 7108 and 7250 already capture these stops
            extra[tick+delta*after]=f"retained{i}"
    if hero=="khalid":
        extra[23003]="map"
    return extra


RESULT="43eb2ad75e97d43b33c083d3c35c7d7633e98c5d762b189cc0d6e091b98f0738"
STOP_SHIFT={"mikhail":(6060,7674,268,270),"julian":(25393,27100,270,271),"khalid":(23143,24745,269,270)}


def capture(root,parent,image):
    root=Path(root).resolve()
    for after,label,cart in ((False,"controls",parent),(True,"captures",image)):
        folder=root/"full"/label
        folder.mkdir(parents=True)
        for hero in END_TICK:
            field.capture(folder/hero,hero,cart,extra=targets(hero,after))
    for key in EDIT:
        assisted(root/("map-"+key),key,image,EDIT_SHOTS)


def pixels(file,rows,*,small=False,rename=None):
    from . import font, grant_check, latin
    raw=grant_check.foreground(file)
    x0,y0,width=(96,135,128) if small else (16,15,208)
    wanted=set()
    actual={(x,y) for y in range(16*len(rows)) for x in range(width) if raw[256*(y0+y)+x0+x]}
    for i,s in enumerate(rows):
        if s is None:
            rom=r.rom_bytes()
            ink={(x+14*j,y) for j,g in enumerate(rename) for x,y in font.glyph(rom,g)}
        else:
            ink=latin.compose(s,batch.FONT)[0]
            if any(name in s for name in TOKENS.values()):
                cols=sorted({x for x,y in actual if y//16==i})
                gaps=[b-a-1 for a,b in zip(cols,cols[1:]) if b-a>=4]
                check(gaps==[5]*s.count(" "),"Uneven gap "+s)
        wanted.update((x,y+16*i) for x,y in ink)
    check(actual==wanted,"Missing or stray ink "+str(file))


def verify_dialogue(folder,states,info,key=None):
    renamed=bytes.fromhex(EDIT[key]) if key else b""
    seen={int(u[4],16)+1 for u in states.values()}&info["bits"]
    check(seen==info["bits"]-info["default" if key else "edited"],"Wrong letter branch")
    names=[]
    for t,u in states.items():
        if u[0]!="852" or u[4]!="7ED56D":
            continue
        address=int(states[t-1][4],16)+2
        name=next(k for k,v in info["calls"].items() if v==address)
        names.append(name)
        change=name in ("Warning","Doubt","Sunlight")
        sequence=[0,1,2,3]
        if change and key:
            sequence=list(range(len(renamed)+1))
        elif name in ("Count","Title"):
            sequence=[0,2,4]
        elif name.startswith("Brother"):
            sequence=[0,1,3,4]
        elif name.startswith(("Godwin","Podorui","Leonid")):
            sequence=[0,1,2,3,4,5]
        elif name.startswith("Loanne"):
            sequence=[0,1,2,3,4]
        check([states[t+i][4:6] for i in range(len(sequence))]==[
              (f"{0x7ED56D+p:06X}",f"{0xD56D+sequence[-1]:04X}") for p in sequence],"Wrong name "+name)
        skip=2 if change and not key else int(name=="Request")
        check(int(states[t+len(sequence)][4],16)==address+skip,"Wrong name resume")
    check(names==list(info["calls"]),"Wrong name sequence")
    holds=[]
    for line,items in layout().items():
        shown=[]
        for i,page in enumerate(items):
            shown.extend(page)
            pc=info["waits"][line][i]
            ticks=[t for t,u in states.items() if int(u[4],16)==pc]
            check(len(ticks)>=4 and ticks==list(range(ticks[0],ticks[-1]+1)),"Missing or broken pause")
            holds.append((ticks[0],ticks[-1]))
            if not key:
                file=folder/f"{line}{chr(97+i)}.png"
                pixels(file,shown[-(3 if line==60989 else 4):],small=line==60989)
    return dict(samples=len(states),markers=len(seen),lookups=len(names),holds=holds)


def verify_names(root,key,image,info):
    from . import camp_juniper as jun
    folder=root/("map-"+key)
    _,states=jun.read(folder,image,"mikhail",EDIT_SHOTS)
    report=verify_dialogue(folder,states,info,key)
    raw=bytes.fromhex(EDIT[key])
    name="06"+raw.ljust(8,b"P").hex()
    old="05a18785aa50505050"
    probes=json.loads((folder/"probe.json").read_text())
    check(len(probes)==3,"Missing name buffers")
    for row,pc,t in zip(probes,LOOKUPS,(6243,6995,7188)):
        check(row[:4]==[t,pc,old,name] and row[4].startswith(EDIT[key].upper()) and row[5]==old,
              "Failed name injection or restore")
    checks=[
        ("warning",["gotten the better of him at last.",None,"you put yourself at grave risk",
                    "to inform me of this treachery."]),
        ("doubt",["More so than most humans.",None,"I trust you","have no objections?"]),
        ("sunlight",["You will need to make certain that",None,"does not return with an aversion to",
                     "sunlight and a thirst for blood."])]
    for (label,rows),i,t in zip(checks,(1,8,11),(6299,7049,7229)):
        a,b=report["holds"][i]
        check(a<=t<b,"Name outside pause")
        pixels(folder/(label+".png"),rows,rename=raw+(b"" if label=="sunlight" else b"\xe8"))
    check(states[10539]==("B3B","262",128,128,"424850","4850",0),"Changed assisted destination")
    return dict(report,frames=3)


def retained(old,fresh):
    from . import grant_check
    for i in range(len(LEGACY)):
        name=f"retained{i}"
        control={10:"61063",14:"61089"}.get(i,name)
        a=grant_check.foreground(old/(control+".png"))
        b=grant_check.foreground(fresh/(name+".png"))
        if i==2:
            # The changed last paragraph of 60876 remains above the Sinon answer.
            a,b=a[256*100:],b[256*100:]
        check(a==b and any(a),"Changed earlier lines "+name)


def verify_route(root,hero,parent,image,info):
    from itertools import groupby
    from . import camp_juniper as jun
    old,fresh=root/"full/controls"/hero,root/"full/captures"/hero
    _,before=jun.read(old,parent,hero,targets(hero,False))
    _,after=jun.read(fresh,image,hero,targets(hero,True))
    first,exit_frame,lo,hi=STOP_SHIFT[hero]
    pre=[t for t in before if t<first and before[t]!=after[t]]
    check(pre==([23003] if hero=="khalid" else []),"Changed early field")
    if pre:
        check(before[23003]==("850","24E",248,168,"FC2472","24B3",1)
              and after[23003]==before[23002] and before[23004]==before[23003]
              and (old/"map.png").read_bytes()==(fresh/"map.png").read_bytes(),"Changed map entry")
    for t,label in field.shots(hero).items():
        if t<first:
            check((old/(label+".png")).read_bytes()==(fresh/(label+".png")).read_bytes(),"Changed early shot")
    if hero=="mikhail":
        retained(old,fresh)
    def route(states):
        return [k for k,g in groupby(states.values(),key=lambda u:u[:4]+u[6:])]
    check(route(before)==route(after),"Changed map, movement or activity")
    def kept(states,mapping):
        calls=((mapping[p],*u[:4],u[6]) for u in states.values() for p in [int(u[4],16)] if p in mapping)
        return [k for k,g in groupby(calls)]
    moved=info["moved"]
    saved=kept(before,moved)
    check(saved==kept(after,{v:v for v in moved.values()}),"Changed earlier camp dispatches")
    def continuation(states,original):
        limit=f'{info["end"]&65535:04X}'
        start=next(t for t,u in states.items() if t>first and u[0]!="852")
        check(start==exit_frame-270*original,"Changed 852 end")
        def align(u):
            p=int(u[4],16)
            if original and p in moved:
                return (*u[:4],f"{moved[p]:06X}",limit,u[6])
            return u
        samples=((t,align(u)) for t,u in states.items() if t>=start)
        return [(next(g)[0],s) for s,g in groupby(samples,key=lambda row:row[1])]
    a,b=continuation(before,True),continuation(after,False)
    deltas=[j-i for (i,u),(j,v) in zip(a,b)]
    check([u for i,u in a]==[v for j,v in b] and b[-1][1][-1]==0 and
          (min(deltas),max(deltas))==(lo,hi),"Different continuation after camp")
    report=verify_dialogue(fresh,after,info)
    check([e for a,e in report["holds"]]==[t+OFFSET[hero]+1 for t in FRAME],"Changed pause frames")
    return dict(report,frames=13,retained=len(saved),continuation=len(a),drift=[lo,hi],idle=b[-1][0])


def verify(root,parent,image):
    root=Path(root)
    check(r.sha(parent)==PARENT and r.sha(image)==RESULT,"Wrong experiment")
    info=compile_event(parent)
    fields={h:verify_route(root,h,parent,image,info) for h in END_TICK}
    edits={k:verify_names(root,k,image,info) for k in EDIT}
    return dict(parent=PARENT,sha256=RESULT,field=fields,assisted=edits,retained_frames=len(LEGACY))


def gallery(root):
    from base64 import b64encode
    from html import escape
    out=["""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>War council · Steam dialogue</title>
<style>
body{background:#152328;color:#f7f3e7;max-width:1080px;margin:auto;padding:1rem;font:17px/1.5 system-ui}
section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr))}
img{width:100%;image-rendering:pixelated}figure{margin:0}h2{color:#f8d186}
summary{cursor:pointer;margin:1rem 0;font-weight:bold}figcaption{font-size:.9rem}
</style><body><h1>The war council</h1>
<p>Five restored Steam speeches, captured from cold boot in Snes9x. Mikhail, Julian and Khalid
reach the exchange with controller input alone. The words match across all three routes.</p>"""]
    def add(folder,title,key):
        data=b64encode((Path(root)/folder/(key+".png")).read_bytes()).decode()
        out.append(f'<figure><img loading="lazy" src="data:image/png;base64,{data}" alt="{escape(title)}">'
                   f'<figcaption>{escape(title)}</figcaption></figure>')
    for hero in END_TICK:
        if hero!="mikhail":
            out.append(f"<details><summary>See {hero.title()}’s route</summary>")
        out.append(f"<h2>{hero.title()}</h2><section>")
        for t in FRAME:
            tick=t+OFFSET[hero]
            key=shots(hero)[tick]
            add("full/captures/"+hero,f"Steam {key[:5]} · page {ord(key[5])-96} · frame {tick}",key)
        out.append("</section>")
        if hero!="mikhail":
            out.append("</details>")
    out.append("<h2>Assisted name checks</h2><p>On Mikhail’s route, the test temporarily supplies "
               "a three-character or eight-character Japanese name when Monika is mentioned. "
               "Each name gets its own row. Both tests keep all thirteen pauses.</p><section>")
    for label,line in zip(("warning","doubt","sunlight"),(60876,60972,61003)):
        for key,raw in EDIT.items():
            add("map-"+key,f"Steam {line} · {len(raw)//2} characters",label)
    return "\n".join(out+["</section></body></html>"])


if __name__=="__main__":
    import sys
    if sys.argv[1]=="--worker":
        edited_worker(sys.argv[2],sys.argv[3],json.loads(sys.argv[4]))
