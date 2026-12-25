"""Pidona's eight destinations and Tatyana's reaction to the Ryblov ticket."""
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
import ctypes
import json
import sqlite3
import struct
import sys

from . import myules_ferry as ferry, name_entry
from .remaster import check

a,g,p,r=ferry.a,ferry.g,ferry.p,ferry.r
ROOT=r.WORK/"pidona-port"
SOURCE=r.WORK/"redwood/trial/test.sfc"
PARENT="dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6"
START=0x531e28
MISSED=0x532178
FALLBACK=0x5dc042
CODE=0x5dd000
TABLE=0x5dd100
MASKS=0x5dd200
SLOTS=(3,9,24,25,1,20,26,32)
DEST=("Ryblov","Myules","Wilmington","Yarmouth","Faros","Zweig","Vanguard","Great Arch")
FARES=(100,200,200,300,300,500,500,1000)
QUESTION=("Here's a list of possible","destinations and their","accompanying fares.")
LEAVE="Leave."
OBJECTION="But I don't wanna go!"
VANGUARD=("Ship to Vanguard?","'Fraid you just missed it.")
LINES=(17815,63594,63605,63609,63615,63619,63624,63629,63634,63639,63644,64869)
NATIVE={0x4f6:(0x3b540c,0x3b54df),0x8cd:(0x3c4f86,0x3c4fdd),0x51e:(0x3b6150,0x3b616f)}


def source():
    org=r.rom_bytes()
    check(r.sha(b"".join(org[lo:hi]for lo,hi in NATIVE.values()))==
          "4c6269304b893191c646d03a40661dab56d648aeca2bc9df74e948c9b450a88b","Wrong Pidona scripts")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        rows=db.execute(f"SELECT line,label,ja_cells,en_cells FROM messages WHERE line IN {LINES} ORDER BY line").fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        slots={slot:(pos,raw,text)for slot,pos,raw,text in db.execute(
            f"SELECT slot,offset,raw,unity_en FROM slots WHERE category='places' AND slot IN {SLOTS}")}
    check(tuple(n for n,_,_,_ in rows)==LINES and [label for _,label,_,_ in rows]==
          ["__0041"]+["__2280"]*10+["__0944"],"Wrong ticket labels")
    check(tuple(slots[i][2]for i in SLOTS)==DEST,"Wrong destination")
    rev.update({"へ":b"\x9e","　":b"\xe6",**{f"*place ${slot:02x}":bytes([0x3b,slot])for slot in SLOTS}})
    jp={n:b"".join(a.sfc.control(s)or rev[s]for s in a.sfc.symbols(json.loads(j)))for n,_,j,_ in rows}
    en={n:json.loads(e)for n,_,_,e in rows}
    check(jp[17815]==org[0x3c4fb8:0x3c4fc1]and en[17815]==[OBJECTION,"*pause"],"Changed Tatyana")
    check(jp[63594]==org[0x3b5412:0x3b5426]and en[63594]==[" ".join(QUESTION),"*pause","",""],"Wrong question")
    check(jp[64869].replace(b"\x24",b"")[:-1]==org[0x3b615c:0x3b616e]and
          en[64869]==["Ship to Vangaurd? 'Fraid you just missed it.","*pause","",""]and
          en[64869][0].replace("Vangaurd","Vanguard")==" ".join(VANGUARD),"Recheck Steam typo")
    table=b"".join(b"\x26"+jp[n].rstrip(b"\x24")for n in LINES[2:-1])
    check(table==org[0x3b542f:0x3b54a6],"Wrong native fares")
    text="".join(s for n in LINES[2:-1]for s in en[n])
    for slot,name in zip(SLOTS,DEST):
        text=text.replace(f"*place ${slot:02x}",name)
    check(text=="".join(f"{town}: {price}*newline"for town,price in zip(DEST,FARES))+LEAVE,"Wrong Steam fare list")
    return slots


def ticket_masks(text,count):
    # FF:1FD6 rolls each native character by 14 pixels in the wide option list.
    from . import latin
    ink,width=latin.compose(text,a.batch.FONT)
    check(width<=14*count,"Wide ticket label")
    pixels={(i+2*(i//14),j)for i,j in ink}
    data=bytearray(a.name_window.font.tiles(pixels,count,limit=14))
    for i in range(1,len(data),2):
        data[i]&=data[i-1]
    return b"".join(data[16*i:16*i+16]for col in range(2*count)for i in(col,col+2*count))


def compile_event(base):
    names=source()
    org=r.rom_bytes()
    for lo,hi,digest in ((START,0x532000,"5bc54a6aa184d357d27944998fc20677f7d6ecdfd00018cc22afe5f3904d530d"),
                         (0x532170,0x532200,"97ab0ff813158811a661021524a36a87e9222d79ec3201597ec858865b2960a1"),
                         (CODE,0x5de000,"ebfe7649b379f8ba800a21246803fc8ef13873b3bacef1569c323ae5b9fba9eb")):
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==org[lo-0x400000:hi-0x400000]and
              r.sha(base[lo:hi])==digest,"Pidona space occupied")
    for n,(lo,hi)in NATIVE.items():
        check(base[lo:hi]==org[lo:hi]and not any(base[g.f.TABLE+n*5:g.f.TABLE+n*5+5]),"Changed Pidona slot")
    check(a.event_direct.SLOT.unpack_from(base,g.f.TABLE+0xaac*5)==(0x2000,0x53,0x2170)
          and base[FALLBACK:FALLBACK+4]==bytes.fromhex("5c2a2154"),"Wrong camp limit or name fallback")
    check(base[0x3f1fd3:0x3f1fe7]==bytes.fromhex("20f71faca5d5b9b1d5c220290e00aae2207ce71f")
          and base[0x3f2066]==0x60,"Changed native column path")
    bits=p.x.markers(base)
    check(len(bits)==2438 and not any(base[0x5403c5:0x540400])and not any(base[0x54042f:0x54043c]),
          "Changed markers")
    events={}
    marks=[]
    script=bytearray()
    start=START
    def pc():
        return start+len(script)
    def add(lines):
        for i,text in enumerate(lines):
            width=(a.batch.width(text)+15)//16
            check(width<=9,"Ticket overflow")
            if i:
                script.append(0x24)
            for block in a.cartridge.encode_blocks(text,width,a.batch.FONT,limit=14):
                marks.append(pc())
                script.extend(block)
    script.extend(org[0x3b540c:0x3b5412])
    add(QUESTION)
    welcome=pc()
    script.extend(org[0x3b5425:0x3b54a1])
    add([LEAVE])
    script.extend(bytes.fromhex("4e0150"))
    menu=pc()
    script.extend(org[0x3b54a6:0x3b54df])
    events[0x4f6]=(START,pc())
    script.append(0)
    objection=pc()
    script.extend(org[0x3c4f86:0x3c4fb8])
    add([OBJECTION])
    script.extend(org[0x3c4fc0:0x3c4fdd])
    events[0x8cd]=(objection,pc())
    script.append(0)
    check(pc()<=0x532000,"Ferry script overflow")
    primary=bytes(script)
    start=MISSED
    script=bytearray(org[0x3b6150:0x3b615c])
    add(VANGUARD)
    script.extend(bytes.fromhex("4e015043"))
    events[0x51e]=(MISSED,pc())
    script.append(0)
    check(pc()<=0x5321e0,"Lost ship overflow")
    table=bytearray()
    masks=bytearray()
    for slot in SLOTS:
        offset,raw,text=names[slot]
        check(base[offset:offset+10]==raw,"Wrong town spelling")
        name=raw.rstrip(b"P")
        resume=welcome+org[0x3b5425:0x3b54a1].index(bytes([0x3b,slot]))+2
        table.extend(struct.pack("<HHH",resume&65535,events[0x4f6][1]&65535,0xd56d+len(name))+
                     raw[:6]+name[-2:]+struct.pack("<H",0xd200+len(masks)))
        masks.extend(ticket_masks(text,len(name)))
    check(len(table)==128 and len(masks)==2560,"Wrong ferry masks")
    return dict(events=events,marks=marks,bits=sorted(bits+marks),script=primary,vanguard=bytes(script),
                table=bytes(table),masks=bytes(masks),welcome=welcome,menu=menu)


def references(base):
    import re
    pattern=rb"(?=([\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f][\x00-\xff](?:[\xd0-\xdb]\x5d|[\x1e\x1f\x21]\x53)))"
    def refs(raw):
        return {m.start()for m in re.finditer(pattern,raw)if any(
            lo<=int.from_bytes(m[1][1:],"little")<hi for lo,hi in AREAS if lo>>16 in (0x53,0x5d))}
    org=r.rom_bytes()
    native={0xafedc,0x14892e,0x25c44c,0x28a99e,0x355a74,0x35dacb}
    check(refs(org)==native and refs(base)==native|{i+0x400000 for i in native}and
          all(org[i-4:i+8]==base[i-4:i+8]==base[i+0x400000-4:i+0x400008]for i in native),
          "Changed port references")


def build(base):
    references(base)
    check(r.sha(base)==PARENT,"Wrong Redwood image")
    info=compile_event(base)
    code=name_entry.assemble("pidona_port")
    check(len(code)<=256,"Ticket reader overflow")
    out=bytearray(base)
    for pos,data in ((START,info["script"]),(MISSED,info["vanguard"]),(TABLE,info["table"]),(MASKS,info["masks"]),
                     (CODE,code),(FALLBACK,bytes.fromhex("5c00d05d"))):
        out[pos:pos+len(data)]=data
    for n,(lo,hi)in info["events"].items():
        a.event_direct.SLOT.pack_into(out,g.f.TABLE+n*5,lo&65535,0x53,hi&65535)
    for addr in info["marks"]:
        i,bit=divmod(addr-0x530000,8)
        out[0x540000+i]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="1f120addc2d8dfc09d53209421d2baf44e1f3b870d33f6957e599762f5dee21f"
AREAS=tuple((g.f.TABLE+n*5,g.f.TABLE+n*5+5)for n in NATIVE)+(
    (START,0x531fd5),(MISSED,0x5321d3),(0x5403c5,0x5403fb),(0x54042f,0x54043b),
    (CODE,0x5ddc00),(FALLBACK,FALLBACK+4))
ENTRY=25200
MODES=(*map(str,range(8)),"leave","cancel","lost","poor")


def choice(mode):
    return int(mode)if mode.isdecimal()else {"leave":8,"cancel":0,"lost":6,"poor":6}[mode]


TAPS=(25297,25298,25306,25307)


def keys(tick,old,mode):
    if tick<=ENTRY:
        return ferry.keys(tick,old,"pidona",True)
    if mode.startswith("tap")and tick>=25278:
        return a.CORE.A if tick==int(mode[3:])else None
    if 25210<=tick<25265 or 25612<=tick<25612+18*choice(mode)and (tick-25612)%18<3:
        return a.CORE.DOWN
    if 25800<=tick<25803 and mode=="cancel":
        return 0
    if any(t<=tick<t+3 for t in (25275,25460,25800))or mode in ("0","poor","lost")and 25960<=tick<25963:
        return a.CORE.A
    return None


def shots(mode):
    if mode.startswith("tap"):
        return [25270,25480]
    frames=[25270,25430,25785]
    if mode=="0":
        frames=[21590,23475,ENTRY]+frames
    if mode in ("0","poor","lost"):
        frames.append(25935)
    if mode.isdecimal():
        frames.extend([26260,27800])
    else:
        frames.append(26120)
    return frames


def worker(digest,mode,checkpoint=None):
    lib=a.library()
    run=a.CORE.run
    origin=ENTRY if checkpoint else 0
    photos=shots(mode)
    def record(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            tick=frame+origin
            if tick==ENTRY+1:
                if checkpoint:
                    data=Path(checkpoint).read_bytes()
                    check(lib.retro_unserialize(data,len(data)),"Wrong port checkpoint")
                else:
                    data=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(data,len(data)),"Cannot save checkpoint")
                    Path("entry.bin").write_bytes(data.raw)
            if mode=="lost"and tick in (25809,25810):
                flag=lib.retro_get_memory_data(2)+0xf4b5
                check(ctypes.string_at(flag,1)==bytes([0 if tick==25809 else 10]),"Changed Vanguard flag")
                ctypes.memmove(flag,bytes([10 if tick==25809 else 0]),1)
            if mode=="poor"and tick==25790:
                money=lib.retro_get_memory_data(2)+0xf31a
                check(ctypes.string_at(money,2)==bytes.fromhex("3408"),"Wrong starting fare")
                ctypes.memmove(money,b"\x63\0",2)
            if tick in (ENTRY+1,25800,25935,photos[-1]):
                Path(f"w{tick}.bin").write_bytes(ctypes.string_at(lib.retro_get_memory_data(2),0x20000))
            return button(tick,hero)
        with patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
    with patch.object(p,"keys",lambda tick,old:keys(tick,old,mode)),\
         patch.object(p,"KATARINA",{t-origin:"t"+str(t)for t in photos}),patch.object(a.CORE,"run",record):
        p.cold(digest)


def capture(folder,image,mode,checkpoint=None):
    g.h._capture(folder,image,r.sha(image),mode,*([str(checkpoint.resolve())]if checkpoint else []),
                 module="tools.pidona_port")


def record(root,base,image,*,parent=PARENT,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==parent and r.sha(image)==candidate,"Wrong Pidona trial")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    def side(path,data):
        for mode in (*MODES,*(f"tap{i}"for i in TAPS)):
            capture(path/mode,data,mode,None if mode=="0"else path/"0/entry.bin")
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,root/"base",base),pool.submit(side,root/"edit",image),pool.submit(p.probes,root,image)]
        for job in jobs:
            job.result()


def fare_ink(path):
    from PIL import Image
    with Image.open(path)as im:
        check(im.size==(256,224)and im.format=="PNG","Wrong fare image")
        return {(i%256,i//256):green!=255 for i,(red,green,blue)in enumerate(im.convert("RGB").getdata())
                if red==255 and abs(green-blue)<=2}


def gaps(root):
    fare=[]
    result=[]
    for side in ("base","edit"):
        ink=fare_ink(root/side/"0/t25785.png")
        fare.append({k:v for k,v in ink.items()if k[0]>=140})
        widths=[]
        for k in range(8):
            xs={x for x,y in ink if 15+16*k<=y<31+16*k}
            check({x for x in xs if 140<=x<150}=={145,146,147},"Wrong colon")
            widths.append(144-max(x for x in xs if x<140))
        result.append(widths)
    check(fare[0]==fare[1]and len(fare[0])==1116,"Fares moved")
    return result


def comparison(root=ROOT/"paired"):
    from base64 import b64encode
    jp,en=gaps(root)
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pidona · Fare spacing</title>
<style>body{margin:auto;padding:2.5vw;max-width:1100px;color:#f9f5ed;background:#101f2b;font:17px/1.45 system-ui}
h1{color:#ffe4ac;font:normal clamp(2rem,4vw,3rem) Georgia;margin:.2em 0}section{display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}img{width:100%;display:block;image-rendering:pixelated}figcaption,small{color:#a2e6df;margin:.4rem 0}
p{max-width:86ch}table{font-variant-numeric:tabular-nums;width:100%;border-collapse:collapse}td,th{border-bottom:1px solid #385160;text-align:right;padding:.5em}td:first-child,th:first-child{text-align:left}th{color:#ffe4ac}</style>
<small>PIDONA · TICKETS · LIVE SNES9X CAPTURES</small>
<h1>How much space separates the name and fare?</h1>
<p>The English labels use proportional Bold. The colons and prices stay at their Japanese positions. All 1,116 pixels of punctuation and numbers match between the two screens.</p>
<section>''']
    for side,label in (("base","Japanese · Original fare list"),("edit","English · Proportional Bold")):
        src=b64encode((root/side/"0/t25785.png").read_bytes()).decode()
        parts.append(f'<figure><figcaption>{label}</figcaption><img alt="{label}" src="data:image/png;base64,{src}"></figure>')
    parts.append('''</section><p>Both captures show frame 25,785 with Ryblov selected. The table counts blank columns from the last visible pixel of each name to the first pixel of its colon at x = 145. These are native 256 × 224 screen pixels.</p>
<table><thead><tr><th>Town</th><th>Fare</th><th>Japanese gap</th><th>English gap</th></tr></thead><tbody>''')
    for name,fare,left,right in zip(DEST,FARES,jp,en):
        parts.append(f"<tr><td>{name}</td><td>{fare:,}</td><td>{left} px</td><td>{right} px</td></tr>")
    return "".join(parts)+"</tbody></table></html>"


CHECKPOINT="83d380ef465dd6a5ce2ddf939724b11aec5a0a9cca95d5d10bb708ffae374e85"
# First transfer, second transfer and map, final dock and map, end of activity and coordinates.
ROUTES=((26023,26749,"2AC",27425,"0DC",27646,416,232),
        (25857,26583,"2A8",27269,"061",27466,600,288),
        (25854,26581,"2A7",27257,"216",27473,416,232),
        (25851,26577,"2AE",27269,"0E4",27472,600,288),
        (25848,26575,"2A5",27261,"219",27457,408,288),
        (25845,26570,"2B6",27257,"0C3",27455,600,288),
        (25842,26569,"31A",27255,"319",27369,168,104),
        (25839,26567,"31A",27253,"28A",27441,432,456))


def read(folder,digest,mode):
    origin=0 if mode=="0"else ENTRY
    core=json.loads((folder/"core.json").read_text())
    frames=shots(mode)
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x"and
          core["route"]=="field-katarina"and core["frames"]==frames[-1]-origin and
          core["captures"]=={str(t-origin):"t"+str(t)for t in frames},"Wrong Pidona replay")
    rows=[s.split()for s in(folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==frames[-1]-origin and all(len(v)==15 and int(v[0])==i and
          v[14]==str(keys(i+1,a.CORE.button,mode))for i,v in enumerate(rows,origin)),
          "Changed Pidona inputs")
    for tick in (ENTRY+1,25800,25935,frames[-1]):
        if tick>frames[-1]:
            continue
        raw=(folder/f"w{tick}.bin").read_bytes()
        paid=FARES[int(mode)]if mode.isdecimal()and tick>=25935 else 0
        balance=99 if mode=="poor"and tick>=25800 else 2100-paid
        departed=mode=="0"and tick==frames[-1]
        check(len(raw)==0x20000 and r.sha(raw)==rows[tick-1-origin][12]and
              raw[0xf319]==(1 if departed else 2)and
              raw[0xf080:0xf082]==(bytes(2)if departed else bytes.fromhex("2512"))and
              int.from_bytes(raw[0xf31a:0xf31c],"little")==balance,"Changed payment or companion")
        if tick==frames[-1]:
            check(raw[0xf30e]==(SLOTS[int(mode)]if mode.isdecimal()else 0),"Wrong destination flag")
    return rows


def compare(left,right,mode,info):
    start=int(left[0][0])
    check(len(left)==len(right)and left[:25276-start]==right[:25276-start]and
          all(v[:5]+v[7:12]+v[13:]==w[:5]+w[7:12]+w[13:]for v,w in zip(left,right)),
          "Changed Pidona actor, movement, menu depth, input, flags or RNG")
    transfers=[]
    if mode.isdecimal():
        index=int(mode)
        first,second,crossing,third,area,end,x,y=ROUTES[index]
        transfers=[(first,"2A9"),(second,crossing),(third,area)]
        check(right[-1][3:5]==[str(x),str(y)],"Wrong arrival location")
    else:
        end=25965 if mode in ("poor","lost")else 25806
    for rows,trial in ((left,False),(right,True)):
        def at(t):
            return rows[t-start]
        def hold(pc,lo,hi):
            check(all(int(at(t)[5],16)==pc for t in range(lo,hi+1))and int(at(lo-1)[5],16)!=pc
                  and (hi==end-1 or int(at(hi+1)[5],16)!=pc),"Unexpected ticket timing")
        lo=START+5 if trial else 0xfb5411
        check(at(25276)[1:6]==["4F6","004","600","296",f"{lo:06X}"]and
              all(v[7]==str(int(int(v[0])<end))for v in rows[25276-start:]),"Unexpected ticket gate")
        check([(int(v[0]),v[2])for i,v in enumerate(rows)if i and int(v[0])>ENTRY and
               v[2]!=rows[i-1][2]]==transfers,"Changed Pidona transfer")
        hold(info["welcome"]if trial else 0xfb5425,25304 if trial else 25295,25460)
        hold(info["menu"]if trial else 0xfb54a6,25594,25800)
        check([int(v[0])for v in rows[25276-start:]if v[5]=="7ED56D"]==list(range(25471,25577,15)),
              "Wrong number or order of town reads")
        for i,slot in enumerate(SLOTS):
            resume=struct.unpack_from("<H",info["table"],16*i)[0]
            t=25471+i*15
            pos=4005312+10*slot
            raw=r.rom_bytes()[pos:pos+10].rstrip(b"P")
            check(at(t)[9].startswith(raw.hex())and at(t)[6]==f"{0xd56d+len(raw):04X}"and
                  at(t)[8]=="1"and (not trial or int(at(t+len(raw)+1)[5],16)==0x530000+resume),
                  "Unexpected live destination")
        if mode.isdecimal():
            check(at(25814-index)[1]=="51E"and at(25817-index)[1]=="51F"and
                  at(25833-3*index)[1]=="520"and at(25839-3*index)[1]=="8CD","Wrong fare handler")
        if mode=="0":
            hold(0x531fb7 if trial else 0xfc4fc0,25880,25960)
            check(at(25991)[1]=="B36"and at(25994)[1]=="B3A","Missing departure")
        if mode=="lost":
            check(at(25808)[1]=="51E","Wrong missed ship")
            hold(0x5321d1 if trial else 0xfb616e,25831,25964)
        if mode=="poor":
            check(at(25816)[1]=="884"and at(25935)[5]=="FC4289","Lost insufficient-funds response")
    marks=info["marks"]
    expected=marks[:1]*2+marks[:26]
    if mode=="0":
        expected+=marks[26:34]
    if mode=="lost":
        expected+=marks[34:35]*2+marks[34:]
    check([int(v[5],16)for v in right[25276-start:]if int(v[5],16)in marks]==expected,
          "Changed English ticket blocks")
    return dict(field=len(right),arrival=right[-1][2],exit=end)


def ink(before,after,mode):
    from . import latin
    def text(lines,x,y,selected=None):
        return {(x+i,y+j+16*k):k==selected for k,line in enumerate(lines)
                for i,j in latin.compose(line,a.batch.FONT)[0]}
    original=fare_ink(before/"t25785.png")
    price={k:v for k,v in original.items()if k[0]>=140}
    check(len(price)==1116,"Wrong price table")
    wanted={25430:text(QUESTION,64,143),25785:price|text((*DEST,LEAVE),40,15,choice(mode))}
    if mode=="lost":
        wanted[25935]=text(VANGUARD,64,143)
    if mode=="0":
        sprite={k:v for k,v in fare_ink(before/"t25935.png").items()if k[1]>=90}
        check(len(sprite)==10,"Changed Tatyana sprite")
        wanted[25935]=text([OBJECTION],56,39)|sprite
    for t in shots(mode):
        name=f"t{t}.png"
        if t in wanted:
            check(fare_ink(after/name)==wanted[t],f"Wrong ticket ink {after/name}")
        else:
            check((before/name).read_bytes()==(after/name).read_bytes(),f"Changed trip {after/name}")
    return sum(wanted[25785].values())


def verify(root=ROOT/"paired"):
    base=SOURCE.read_bytes()
    info=compile_event(base)
    image=build(base)
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong Pidona image")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    records={}
    for mode in MODES:
        before,after=root/"base"/mode,root/"edit"/mode
        left,right=read(before,PARENT,mode),read(after,SHA,mode)
        if mode=="0":
            entry=left[ENTRY]
            check(r.sha((before/"entry.bin").read_bytes())==r.sha((after/"entry.bin").read_bytes())==CHECKPOINT and
                  (after/"field.tsv").read_text().splitlines()[:ENTRY]==
                  (SOURCE.parent/"ferry/edit/pidona/field.tsv").read_text().splitlines(),"Changed Pidona arrival")
        else:
            check(left[0]==right[0]==entry,"Wrong port checkpoint")
        data=compare(left,right,mode,info)
        data["selected"]=ink(before,after,mode)
        raw=(after/f"w{shots(mode)[-1]}.bin").read_bytes()
        data["funds"]=int.from_bytes(raw[0xf31a:0xf31c],"little")
        data["party"]=raw[0xf319]
        records[mode]=data
    taps={}
    for tick in TAPS:
        mode=f"tap{tick}"
        flags=[]
        for path,digest,question,menu,first in (("base",PARENT,0xfb5425,0xfb54a6,25298),
                                               ("edit",SHA,info["welcome"],info["menu"],25307)):
            rows=read(root/path/mode,digest,mode)
            check(rows[0]==entry and int(rows[-1][5],16)==(menu if tick>=first else question),"Wrong early A")
            flags.append(int(rows[-1][5],16)==menu)
        taps[str(tick)]=flags
    return dict(parent=PARENT,sha256=SHA,lines=list(LINES),routing=routing,records=records,taps=taps,gaps=gaps(root))


def gallery(root,result):
    from base64 import b64encode
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Eight voyages</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#10232e;color:#faf3e8;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,6vw,3.5em) Georgia;margin:.4em 0}h2{margin-top:1.5em}
p{max-width:76ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}nav{display:flex;gap:1.2em;flex-wrap:wrap}</style>
<small>PIDONA · PORT STUDY · SNES9X</small>
<h1>Eight voyages from Pidona</h1>
<p>Katarina arrives from Myules with Souffle and 2,100 aurums. One destination makes her new companion leave. These recordings compare each voyage and its fare to the original game logic.</p>
<nav><a href="spacing.html">Menu spacing</a><a href="#trips">All voyages</a><a href="#other">Other outcomes</a><a href="results.json">Measurements</a></nav>
<h2>Ryblov · Controller only</h2>
<p>These two runs start at power-on. Both reach the dock, offer the same nine choices and accept the same presses. The prices and punctuation are identical, down to their positions and selection colors.</p>''']
    def shot(side,mode,t,label):
        data=b64encode((root/side/mode/f"t{t}.png").read_bytes()).decode()
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{label}"><figcaption>{label}</figcaption></figure>')
    def pair(mode,t,label):
        page.append("<section>")
        shot("base",mode,t,f"Japanese · {t:,}")
        shot("edit",mode,t,label)
        page.append("</section>")
    pair("0",25430,"The ferryman’s greeting")
    pair("0",25785,"The eight fares and Leave")
    pair("0",25935,"Souffle protests")
    page.append('''<p>The game deducts 100 aurums, then removes Souffle before departure. Katarina reaches Ryblov with 2,000 aurums. The other seven trips keep both party members.</p>
<h2 id="trips">Tickets and arrivals</h2>
<p>The additional routes resume from the shared Pidona checkpoint. Both cartridges agree on every map change, final position, party record and wallet balance.</p>''')
    for i,(name,fare)in enumerate(zip(DEST,FARES)):
        mode=str(i)
        data=result["records"][mode]
        page.append("<section>")
        shot("edit",mode,25785,f"{name} · {fare:,} aurums")
        shot("edit",mode,27800,f"Arrival · {data['funds']:,} aurums left · Party of {data['party']}")
        page.append("</section>")
    page.append('''<h2 id="other">Other outcomes</h2><p>The Leave option and the B button both return control on frame 25,806 without a fare.</p>''')
    pair("leave",25785,"Leave")
    page.append('''<h2>Two assisted checks</h2>
<p>One replay temporarily sets the missing-ship flag before selecting Vanguard. The English reply corrects Steam’s “Vangaurd” spelling to match the destination table. The other replay reduces the wallet to 99 before the fare check. The shared insufficient-funds message stays in Japanese in this isolated image.</p>''')
    pair("lost",25935,"Vanguard has moved")
    pair("poor",25935,"Insufficient funds")
    return "".join(page)+"<p>Trial SHA-256</p><code>"+result["sha256"]+"</code></html>"


def write(root=ROOT/"paired"):
    result=verify(root)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,result))
    (root/"spacing.html").write_text(comparison(root))
    return result


if __name__=="__main__":
    worker(*sys.argv[1:])
