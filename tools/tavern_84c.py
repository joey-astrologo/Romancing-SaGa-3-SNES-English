"""Trial of Monika’s arrival, party introductions and departure in 84C/84D."""
from contextlib import closing
from functools import lru_cache
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile

from . import elm_build
from . import batch,cartridge,directory_trial,event_direct,field_dialogue as field
from . import name_window,regression as r,sfc,tavern
from .remaster import check

PARENT="cb569a305a4e57d5fe2a56dfca6caec77718701e57be2adb4a0475e7ba81837b"
ALIGNED="591ee8526503c696807bc9ba9d018606ba5d05a8ee0dce3d5b339f7e136cdf6b"
ELM_ALIGNED="f6dd25cb302750c88369e741dafb0b901ed7d52c01cdb554021a32172c86aef1"
PAGER="05774d11bb358ae16cfaf9e4e4ba8cb6a37f5ffd506234bcc150b148dc418208"
PAGER_TRIAL="0cbff2ef2e083212819d7222866ee5f413839d041ed97fae386e6141802a4652"
KEYBOARD_BASES=(elm_build.SHA,PAGER)
SOURCE="d4e9bc8984de1e82e1b26722d96a95fda27600694c99a5c5ea7489cb671409ae"
HEROES=tuple(tavern.ROUTES)
ROOT=r.WORK/"tavern-84c"
START,STOP=0x530000,0x538000
BITMAP,CODE,NAMES=0x540000,0x542000,0x543000
ORIG={0x84C:(0x3C1C67,0x3C23E7),0x84D:(0x3C23E7,0x3C2411)}



# Group contiguous runs of Japanese dialogue. Keep movement, window and
# other script commands in place between the runs. A pause belongs to the
# following record in two places where an actor turns before the wait.
SPEECH={
  60052:(0x1c95,0x1cab),60064:(0x1cc1,0x1cdf),60073:(0x1ce3,0x1cf2),
  60084:(0x1d00,0x1d17),60089:(0x1d1f,0x1d36),60108:(0x1d3e,0x1d77),
  60124:(0x1d7c,0x1d83),60132:(0x1d8b,0x1da8),60146:(0x1db1,0x1dc4),
  60158:(0x1dca,0x1def),60177:(0x1dfc,0x1e0c),60185:(0x1e12,0x1e3e),
  60198:(0x1e42,0x1e5b),60206:(0x1e60,0x1e7f),60214:(0x1e85,0x1e8b),
  60223:(0x1e9b,0x1ebe),60238:(0x1ed6,0x1ef6),60248:(0x1efe,0x1f20),
  60257:(0x1f28,0x1f2a),60261:(0x1f32,0x1f57),60271:(0x1f5f,0x1fbe),
  60300:(0x1fc9,0x2002),60316:(0x2007,0x2053),60332:(0x2059,0x20a5),
  60352:(0x20aa,0x20d4),60362:(0x20dd,0x20e9),60379:(0x20ed,0x210d),
  60434:(0x2116,0x2125),60443:(0x2131,0x2147),60450:(0x214b,0x2160),
  60463:(0x216c,0x2192),60479:(0x219b,0x21af),60487:(0x21b8,0x21c3),
  60495:(0x21d1,0x21d5),60503:(0x21db,0x2212),60517:(0x221f,0x2246),
  60531:(0x2257,0x2275),60548:(0x2279,0x228d),60562:(0x2299,0x22ac),
  60577:(0x22b5,0x22be),60585:(0x22c7,0x22d9),60604:(0x22e5,0x22f0),
  60621:(0x2300,0x233a),60639:(0x233f,0x2355),60647:(0x235b,0x238f),
  60682:(0x23b8,0x23e2),60703:(0x23ef,0x240d)}
WIDE={60084,60089,60108,60158,60185,60198,60223,60238,60248,60257,60261,60271,60300,
      60332,60503,60621,60647,60682,60703}
CONT={60089,60108,60132,60248,60257,60261,60271}
GATES={60379:3,60548:0,60562:1,60585:3}
TOKENS={0:("Julian","a6a982ae"),1:("Ellen","85abae"),2:("Sarah","8ca8"),3:("Thomas","95e5a08e"),
        4:("Khalid","9ba9e5d9"),5:("Mikhail","a18785aa"),6:("Monika","a49787"),8:("Loanne","ac82e598")}


def source():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells=db.execute("SELECT line,label,ja_cells,en_cells FROM messages WHERE line BETWEEN 60052 AND 60703 ORDER BY line").fetchall()
        check(r.sha(json.dumps(cells).encode())==SOURCE,"Changed tavern messages")
        for k,(name,raw) in TOKENS.items():
            row=db.execute("SELECT unity_en,raw FROM slots WHERE category=? AND slot=?",
                           ("places" if k==8 else "characters",k)).fetchone()
            check(row[0]==name and row[1].rstrip(b"P").hex()==raw,"Changed actor")
    return {n:[s for s in json.loads(en) if s]for n,label,ja,en in cells}


def pages(db,line,player=False):
    group=db[line]
    if line==60379:
        who="thomas" if player else "julian"
        parts=group[group.index("*"+who)+1:group.index("*end"+who)]
        group=parts+["*pause"]
    elif line==60548:
        group=db[60548 if player else 60552]+db[60555]
    elif line in (60562,60585):
        group=group+([] if player else db[line+6])+db[line+(10 if line==60562 else 11)]
    out=[]
    text=""
    key=[]
    for s in group:
        if s=="*pause":
            out.append((" ".join(text.split()),key,True))
            text,key="",[]
        elif s=="*newline":
            text+=" "
        elif s.startswith("*"):
            check(s.startswith(("*place ","*NPCname ")),"Unexpected message instruction")
            key.append(int(s[-2:],16))
            text+=TOKENS[key[-1]][0]
        else:
            text+=s
    if text.strip():
        out.append((" ".join(text.split()),key,False))
    return out


def wrap(text,maximum):
    """Choose a minimum-row wrap and balance the ink between rows."""
    words=text.split()
    @lru_cache(None)
    def split(i):
        if i==len(words):
            return 0,0,()
        choices=[]
        for j in range(i+1,len(words)+1):
            s=" ".join(words[i:j])
            w=batch.width(s)
            if w>maximum:
                break
            n,cost,rows=split(j)
            penalty=0 if s.endswith((".","?","!",",","...")) else 190
            choices.append((1+n,(maximum-w)**2+cost+penalty,(s,*rows)))
        check(choices,"Unwrappable line "+text)
        return min(choices)
    return split(0)[2]


def layout(db,line,player=False):
    maximum=208 if line in WIDE else 128
    rows=[]
    for text,key,wait in pages(db,line,player):
        group=wrap(text,maximum)
        if line==60562 and not player:
            group=("Ellen.","Ellen Carson.")
        check(" ".join(group)==text,"Changed Steam line")
        rows.append((group,key,wait))
    return rows


def alternate(line,player,rows,key):
    # No player can be Mikhail here. Monika takes 84D instead of 60682.
    if (not key or key[0] in (5,8) or line==60682 or
            (line in GATES and not player)):
        return None
    check(len(key)==1,"More than one editable name")
    name=TOKENS[key[0]][0]
    prefix,found,suffix=" ".join(rows).partition(name)
    check(found and suffix[:1] in (".",",","!","?"," "),"Changed punctuation")
    width=208 if line in WIDE else 128
    lines=(*wrap(prefix,width),name+suffix[0].strip(),*wrap(suffix[1:],width))
    check(" ".join(lines)==" ".join(rows) and len(lines)<=(4 if line in WIDE else 3),"Changed source")
    return lines


def inline(line,variant):
    return {
        60089:("Isn't that right, Lady Monika?",),
        60124:("L-Lady Monika!",),
        60146:("Lady Monika,","what happened?"),
        60531:("But the","name is Khalid."),
        60548:("I'm Julian.",),
        60577:("And I'm her","sister, Sarah."),
        60585:("I'm Thomas.",),
        60604:("I am Monika.",),
        60621:("That's all well and good, but first,","Lady Monika,","you should rest."),
        60703:("Leave the fighting to me.","Keep Lady Monika","safe in the back."),
    }.get(line,variant)


def stock_guard(image):
    """Reject any stock use of the chosen 4F subcommand, including data bytes."""
    rom=r.rom_bytes()
    for cart in (rom,image):
        check(cart[0x1c8c:0x1c8f]==bytes.fromhex("4c7a1c") and cart[0x3bee:0x3bf0]==bytes.fromhex("8c1c")
              and cart[0xfee0:0xff00]==b"\xff"*32,"Changed stock no-op or padding")
    check(image[0x40fee0:0x40ff00]==b"\xff"*32 and image[0x403bee:0x403bf0]==bytes.fromhex("8c1c")
          and image[0x3c1c67:0x3c2411]==rom[0x3c1c67:0x3c2411],"Changed mirror or original scripts")
    token=bytes.fromhex("4f5c")
    ranges=list(sfc.event_ranges(rom))
    check(len(ranges)==3072 and not any(token in source[a:b] for _,_,a,b in ranges for source in (rom,image)),
          "Native subcommand collision")
    directory=image[directory_trial.TABLE:directory_trial.TABLE+event_direct.SIZE]
    for a,bank,b in event_direct.SLOT.iter_unpack(directory):
        if bank:
            base=(bank-0xc0 if bank>=0xc0 else bank)<<16
            check(0<a+1<=b and base+b<=len(image) and token not in image[base+a:base+b],
                  "Relocated subcommand collision")


def compile_events(image):
    check(r.sha(image) in (PARENT,ALIGNED,ELM_ALIGNED,*KEYBOARD_BASES),"Expected Juniper parent")
    stock_guard(image)
    db=source()
    data,masks,names=bytearray(),bytearray(),bytearray()
    segments=[]
    offsets=bytearray()
    punct,choices,edits=bytearray(),{},{}
    bits,waits,events,live,records=set(),[],{},[],[]
    def pc():
        return START+len(data)
    def emit(text,key):
        count=(batch.width(text)+15)//16
        blocks=list(cartridge.encode_blocks(text,count,batch.FONT,limit=14))
        if key:
            actor=key.pop(0)
            name,hexdata=TOKENS[actor]
            raw=bytes.fromhex(hexdata)
            offset=min(max(0,(batch.width(text.split(name)[0])-1)//16),max(0,count-len(raw)))
            end=offset+len(raw)
            check(name in text and 2<=len(raw)<=4,"Name not found")
            face=name_window.default_masks(text,batch.FONT,max(count,end))[64*offset:64*end]
            blocks[offset:end]=[bytes((0x3b if actor==8 else 0x4a,actor))]
        for block in blocks:
            if block[0] in (0x3b,0x4a):
                live.append((line,player,pc(),actor))
                names.extend(struct.pack("<HHH",pc()+2-START,(NAMES&65535)+len(masks),0xd56d+len(raw)))
                names.extend(raw[:2]+raw[-2:])
                masks.extend(face)
            else:
                bits.add(pc())
            data.extend(block)

    for event,(a,b) in ORIG.items():
        pos=a
        start=pc()
        for line,(u,v) in SPEECH.items():
            lo,hi=0x3c0000+u,0x3c0000+v
            if not a<=lo<b:
                continue
            check(pos<=lo<hi<=b,"Changed dialogue order")
            records.append((pos,lo,pc()))
            data.extend(image[pos:lo])
            pos=hi
            if line in GATES:
                data.extend((0x33,0x30+GATES[line],0xcc,0x4e,2,0x4e,0))
                gate=len(data)-1
            for player in ((True,False) if line in GATES else (False,)):
                for page,(rows,actors,wait) in enumerate(layout(db,line,player)):
                    segment_start=pc()
                    variant=alternate(line,player,rows,actors)
                    if variant:
                        slot=actors[0]
                        start_alt=pc()
                        data.extend((0x4f,0x5c,slot,0,0))
                    for j,text in enumerate(rows):
                        if j or page or line in CONT:
                            data.append(0x24)
                        emit(text,actors if actors and TOKENS[actors[0]][0] in text else [])
                    check(not actors,"Lost live token")
                    if variant:
                        data.extend((0x4e,0))
                        boundary=pc()
                        inline_rows=inline(line,variant)
                        check(" ".join(inline_rows)==" ".join(rows),"Changed inline wording")
                        anchor=pc()
                        for style in range(2):
                            words=inline_rows
                            if style and variant==inline_rows:
                                data[start_alt+4-START]=data[start_alt+3-START]
                                break
                            anchor=pc()
                            data[start_alt+3+style-START]=anchor-start_alt-5
                            for j,text in enumerate(words):
                                if j or page or line in CONT:
                                    data.append(0x24)
                                name=TOKENS[slot][0]
                                if name not in text:
                                    emit(text,[])
                                    continue
                                prefix,_,tail=text.partition(name)
                                if prefix:
                                    check(batch.width(prefix+"WWWWWWWW"+tail)<=(208 if line in WIDE else 128),
                                          "Long name does not fit")
                                    width=batch.width(prefix+"W")-batch.width("W")
                                    count,delta=divmod(width,16)
                                    part=prefix.rstrip()
                                    blocks=list(cartridge.encode_blocks(part,(batch.width(part)+15)//16,
                                                                        batch.FONT,limit=14))
                                    for block in blocks[:count]:
                                        bits.add(pc())
                                        data.extend(block)
                                    mask=name_window.default_masks(part,batch.FONT,count+1)[-64:]
                                    offsets.extend(struct.pack("<HHH",pc()+2-START,delta,
                                                               (NAMES&65535)+len(masks)))
                                    masks.extend(mask)
                                edits[pc()]=(line,slot,words)
                                data.extend((0x4a,slot))
                                if tail:
                                    punct.extend(struct.pack("<HH",pc()-START,tuple(batch.FONT).index(tail)))
                                if prefix and style:
                                    # The first pass can use up to 13 px of the first cell
                                    # before the name. One or two letters may need a final cell.
                                    offsets.extend(struct.pack("<HhH",pc()+2-START,delta-16,0))
                                    edits[pc()]=(line,slot,words)
                                    data.extend((0x4a,slot))
                                    if tail:
                                        punct.extend(struct.pack("<HH",pc()-START,tuple(batch.FONT).index(tail)))
                            if not style and variant!=inline_rows:
                                data.extend((0x4e,0))
                        if anchor!=boundary:
                            data[anchor-START-1]=pc()-anchor
                        data[boundary-START-1]=pc()-boundary
                        choices[line]=(slot,start_alt,boundary,anchor,pc())
                    segments.append((line,player,segment_start,pc(),bool(variant)))
                    if wait:
                        waits.append((line,player,page,pc(),rows))
                        data.append(0x2c)
                if line in GATES:
                    if player:
                        data.extend((0x4e,0))
                    data[gate]=len(data)-gate-1
                    gate=len(data)-1
        records.append((pos,b,pc()))
        data.extend(image[pos:b])
        events[event]=(start,pc())
    check(pc()<STOP and len(names)<=1024 and len(punct)<=512 and len(offsets)<=512 and len(masks)<=0x5000,"Exceeded allocation")
    return dict(data=bytes(data),masks=bytes(masks),names=bytes(names),events=events,
                records=records,segments=segments,bits=bits,live=live,waits=waits,punct=bytes(punct),choices=choices,edits=edits,offsets=bytes(offsets))


def assemble(info,*,elm=False,forest=True):
    args=["-D",f"Length={len(info['names'])}"]
    args.extend(["-D",f"Punctuation={len(info['punct'])}"])
    args.extend(["-D",f"Offsets={len(info['offsets'])}"])
    if elm:
        args.extend(["-D","Elm=1"])
        if forest:
            args.extend(["-D","Forest=1"])
    for event,(_,end) in info["events"].items():
        args.extend(["-D",f"Limit{event:03X}={end-START}"])
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/tavern_84c.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code=(root/"name.bin").read_bytes()
    check(code[256:258]==bytes.fromhex("c953") and len(code)<=2048,"Changed assembly")
    return code


def build(image,*,forest=True):
    info=compile_events(image)
    cart=bytearray(image)
    for base in (START,BITMAP):
        check(image[base:base+32768]==image[base-0x400000:base-0x400000+32768],"Used allocation")
    keyboard=0x4510b4 if r.sha(image)==PARENT else 0x455047
    for at,old,new in ((0x415841,"c9efd0f8c220a58d","8901f0f85c002054"),
                       (0x2d97c4,"5c905bfa","5c002154"),
                       (0x3bee,"8c1c","e0fe"),
                       (0xfee0,"ffffffff","5c002254"),
                       (0x6a26f,"9e3fd3caca10f9","22002454eaeaea"),
                       (keyboard,"5cc087ef","5c002354")):
        length=len(bytes.fromhex(old))
        check(image[at:at+length]==bytes.fromhex(old),"Changed hook")
        cart[at:at+length]=bytes.fromhex(new)
    for at,blob in ((START,info["data"]),(BITMAP,bytes(8192)),(CODE,assemble(info,elm=r.sha(image) in KEYBOARD_BASES,forest=forest)),
                    (0x542800,info["names"]),(0x542c00,info["punct"]),(0x542e00,info["offsets"]),
                    (NAMES,info["masks"])):
        cart[at:at+len(blob)]=blob
    for p in info["bits"]:
        i,b=divmod(p-START,8)
        check(0x50<=cart[p]<=0x5f,"Changed marker")
        cart[BITMAP+i]|=1<<b
    for event,(start,end) in info["events"].items():
        pos=directory_trial.TABLE+event_direct.SLOT.size*event
        old=(0x6000,0x42,0x69a2) if event==0x84c else (0,0,0)
        check(event_direct.SLOT.unpack_from(image,pos)==old,"Changed slot")
        event_direct.SLOT.pack_into(cart,pos,start&65535,start>>16,end&65535)
    total=sum(cart)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",cart,pos,total^65535,total)
    check(sum(cart)&65535==total,"Bad checksum")
    if r.sha(image)==PAGER:
        check(forest and r.sha(cart)==PAGER_TRIAL,"Unexpected pager sibling")
    return bytes(cart)


# Top-left pixel of the lettering on the 256 by 224 original maps. The
# speaker walks twice during the long explanation, taking the box along.
ORIGIN={
 (96,107):(60052,), (96,87):(60064,60124,60132,60146,60177,60316,60379,60450,60548),
 (16,119):(60073,), (16,111):(60089,60108,60703), (16,87):(60158,),
 (16,23):(60185,60332,60362,60487,60585), (16,71):(60198,60352,60682),
 (56,31):(60206,), (56,119):(60214,), (16,127):(60223,60434,60577),
 (16,31):(60238,60517), (16,39):(60257,), (16,47):(60261,),
 (16,55):(60271,60300,60503,60621,60647), (64,127):(60443,), (48,31):(60463,),
 (16,159):(60479,60531), (58,127):(60495,), (40,31):(60562,), (96,103):(60604,60639),
}


def build_pager(image):
    """Only accept the exact named Elm with the restored HDMA height."""
    check(r.sha(image)==PAGER,"Wrong pager control")
    return build(image)


def views(info,hero,text=""):
    db=source()
    actor=tavern.ROUTES[hero][1]
    stack=[]
    waits={(n,b,i):pc for n,b,i,pc,_ in info["waits"]}
    for line in SPEECH:
        if (line==60682 and actor==6) or (line==60703 and actor!=6):
            continue
        if line not in CONT:
            stack=[]
        player=GATES.get(line)==actor
        for page,(rows,key,wait) in enumerate(layout(db,line,player)):
            if text and actor in key:
                variant=alternate(line,player,rows,key)
                check(variant,"Missing player branch")
                words=inline(line,variant)
                rows=tuple(row.replace(TOKENS[actor][0],text) for row in words)
            stack.extend(rows)
            if wait:
                yield line,page,waits[line,player,page],tuple(stack[-(4 if line in WIDE else 3):])


def pixels(folder,line,pc,rows,hero):
    from . import grant_check,latin
    x,y=next(pos for pos,group in ORIGIN.items() if line in group)
    if line==60682 and hero=="khalid":
        y=87
    w,h=(208,4) if line in WIDE else (128,3)
    if line==60214:
        w,h=96,1
    name=f"{pc:06x}.png"
    raw=grant_check.foreground(folder/name)
    found={(i,j) for j in range(16*h) for i in range(w) if raw[256*(j+y)+x+i]}
    want={(i,j+16*k)for k,row in enumerate(rows)for i,j in latin.compose(row,batch.FONT)[0]}
    check(want==found,f"Wrong pixels in {name} at {line} for {hero} {len(want-found)} missing {len(found-want)} extra")


def route(rows):
    from itertools import groupby
    changes=[]
    for state,group in groupby(rows,key=lambda row:row[1:5]+row[7:8]):
        changes.append((int(next(group)[0]),state))
        if state[0]=="B49" and state[-1]=="0":
            break
    check(changes[-1][1]==["B49","250","96","464","0"],"Wrong forest exit")
    return changes


def read(folder,image,hero,text):
    from . import name_entry
    check((folder/"image.sha256").read_text().strip()==r.sha(image),"Wrong image")
    data=json.loads((folder/"core.json").read_text())
    samples=[v.split() for v in (folder/"trace.tsv").read_text().splitlines()]
    actor=tavern.ROUTES[hero][1]
    name=(name_entry.encode(text) if text else bytes.fromhex(TOKENS[actor][1])).ljust(8,b"P").hex()
    check(data["route"]==hero and data["state"]["2500"]["hero"]==actor and
          [int(v[0])for v in samples]==list(range(2500,data["frames"])) and
          all(v[10]==name for v in samples),"Wrong controller route or name")
    shots={int(k):int(v,16)for k,v in data["captures"].items() if v not in ("early","end")}
    for t,pc in shots.items():
        check(all(int(samples[j-2500][5],16)==pc for j in range(t-12,t+2)),"Unsettled screenshot")
    return samples,shots


def expected(info,hero,text):
    actor=tavern.ROUTES[hero][1]
    valid=set()
    for line,player,start,stop,choice in info["segments"]:
        if (line==60682 and actor==6) or (line==60703 and actor!=6):
            continue
        if (GATES.get(line)==actor)!=player:
            continue
        if choice:
            slot,head,long,short,tail=info["choices"][line]
            check((start,stop)==(head,tail),"Selector bounds")
            if not text or actor!=slot:
                start,stop=head+5,long
            elif len(text)>2 and long!=short:
                start,stop=long,short
            else:
                start,stop=short,tail
        valid.update(range(start,stop))
    return valid


def verify_route(folder,control,info,hero,text,parent,image):
    from . import name_entry
    old,baseline=read(control,parent,hero,text)
    trial,shots=read(folder,image,hero,text)
    a,b=route(old),route(trial)
    first=next(t for t,state in a if state[0]=="84C")
    check([s for t,s in a]==[s for t,s in b] and
          old[:first-2500]==trial[:first-2500] and
          (folder/"early.png").read_bytes()==(control/"early.png").read_bytes(),"Changed field route")
    pages=list(views(info,hero,text))
    check(len(baseline)==58 and len(pages)==61 and list(shots.values())==[pc for n,i,pc,rows in pages],
          "Unexpected pauses")
    for line,i,pc,rows in pages:
        pixels(folder,line,pc,rows,hero)
    active=expected(info,hero,text)
    pcs=[int(row[5],16)for row in trial]
    markers=info["bits"]
    from itertools import groupby
    check([pc for pc,g in groupby(pcs) if pc in markers]==sorted(markers&active),"Wrong marker order")
    calls={pc:bytes.fromhex(TOKENS[key][1]) for n,b,pc,key in info["live"]}
    calls.update({pc:name_entry.encode(text) for pc in info["edits"]})
    check([pc for pc in pcs if pc in calls]==sorted(calls.keys()&active),"Wrong name branch")
    for pc in sorted(calls.keys()&active):
        pos=pcs.index(pc)+1
        raw=calls[pc]
        end=pos+len(raw)
        check(pcs[pos:end+1]==list(range(0x7ed56d,0x7ed56e+len(raw))) and pcs[end+1]==pc+2 and
              all(v[6]==f"{0xd56d+len(raw):04X}" and v[8]=="1" and v[9].startswith(raw.hex())
                  for v in trial[pos:end+1]),"Wrong live substitution at "+hex(pc))
    return dict(entry=first,control=a[-1][0],trial=b[-1][0],screens=len(pages),
                markers=len(markers&active),names=len(calls.keys()&active),edited=len(info["edits"].keys()&active))


TEXTS=("","Luna","WWWWWWWW","W","WW")
TRIAL="b66779c14fb96b6a582cab57e6c3c3e9238e34875380b51269b6cb3b710d8593"


def cases(heroes=HEROES):
    for text in TEXTS:
        for hero in heroes:
            yield hero,text


def capture(root,parent,image,jobs=2,*,heroes=HEROES):
    from concurrent.futures import ThreadPoolExecutor
    check(image==build(parent),"Changed trial")
    def one(job):
        base,rom,hero,text=job
        end=(15500 if hero=="monika" else 11000)+(1400 if text else 0)
        record(base/(text or "default")/hero,rom,hero,dict(end=end,name=text,creation_delete=r.sha(parent) in KEYBOARD_BASES))
    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(one,((base,rom,h,t) for h,t in cases(heroes)
                           for base,rom in ((root/"control",parent),(root,image)))))


def verify(root,parent,image,*,heroes=HEROES):
    check(build(parent)==image and (r.sha(parent)!=PARENT or r.sha(image)==TRIAL),"Unexpected cartridge")
    info=compile_events(parent)
    report=dict(parent=r.sha(parent),trial=r.sha(image),routes={})
    for hero,text in cases(heroes):
        path=Path(text or "default")/hero
        report["routes"][str(path)]=verify_route(root/path,root/"control"/path,info,hero,text,parent,image)
    return report


# The parent script has several pauses at different sentence boundaries.
# Group adjacent frames where Steam and SFC roll the same window differently.
OLD={
    60052:(0,),60064:(1,),60073:(2,),60089:(3,4),60108:(5,6),60124:(7,),60132:(8,9),
    60146:(10,),60158:(11,),60177:(12,),60185:(13,),60198:(14,),60206:(15,),60214:(16,),
    60223:(17,),60238:(18,),60257:(19,),60261:(20,21),60271:(22,23),60300:(24,25),60316:(26,27,28),
    60332:(29,30),60352:(31,32),60362:(33,),60379:(34,),60434:(35,),60443:(36,),60450:(37,),
    60463:(38,39),60479:(40,),60487:(41,),60495:(42,),60503:(43,),60517:(44,45),60531:(46,47),
    60548:(48,),60562:(49,),60577:(50,),60585:(51,),60604:(52,),60621:(53,54),60639:(55,),
    60647:(56,),60682:(57,),60703:(57,),
}


def gallery(root,parent,*,heroes=HEROES):
    from base64 import b64encode
    from html import escape
    from itertools import groupby
    info=compile_events(parent)
    result=["""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Monika arrives in Sinon · Steam dialogue trial</title>
<style>body{margin:auto;padding:1rem;max-width:1080px;background:#14222c;color:#fff9ee;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:14px}
h1,h2,h3,a,summary{color:#f8d386}figure{margin:0}img{width:100%;image-rendering:pixelated}
summary{cursor:pointer}details{margin:1rem auto}small{color:#bdcfda}</style>
<h1>Monika arrives in Sinon</h1>
<p>Six opening routes recorded in Snes9x from the title screen. All dialogue follows the Steam text.
The parent cartridge mixes Japanese with ten previously translated passages. Steam has 61 stops and the
parent has 58, so the comparison groups related pages together.</p>
<a href=#story>Full scene</a> · <a href=#names>Introductions and edited names</a><h2 id=story>Julian’s route</h2>"""]
    def frame(path,label):
        data=b64encode(path.read_bytes()).decode()
        return (f'<figure><figcaption>{escape(label)}</figcaption>'
                f'<img loading="lazy" alt="{escape(label)}" src="data:image/png;base64,{data}"></figure>')
    def shots(folder):
        return [v for v in json.loads((folder/"core.json").read_text())["captures"].values() if len(v)==6]
    for hero in ("julian","monika"):
        before=root/"control"/"default"/hero
        old=shots(before)
        for line,g in groupby(views(info,hero),key=lambda v:v[0]):
            if hero=="monika" and line!=60703:
                continue
            title="Monika’s alternate forest exit" if line==60703 else "Steam"
            label={60089:"60084–60089",60257:"60248–60257"}.get(line,str(line))
            result.append(f"<h3>{title} · {label}</h3><section><div>")
            for index in OLD[line]:
                result.append(frame(before/(old[index]+".png"),"Parent · "+str(index+1)))
            result.append("</div><div>")
            for _,page,pc,rows in g:
                result.append(frame(root/"default"/hero/f"{pc:06x}.png","Steam · "+" / ".join(rows)))
            result.append("</div></section>")
    result.append("""<h2 id=names>Introductions and edited names</h2>
<p>Names entered on the keyboard. The first panel in each group shows the unedited choice.
Luna and eight W’s use the same proportional spacing as the surrounding words.
The one- and two-letter names use the same inline placement, including punctuation.</p>""")
    for hero in heroes:
        result.append(f"<details><summary>{hero.title()}</summary>")
        for n,(_,_,_,_,stop) in info["choices"].items():
            if not any(x==n and slot==tavern.ROUTES[hero][1] for x,slot,_ in info["edits"].values()):
                continue
            result.append(f"<h3>Steam {n}</h3><section>")
            for text in TEXTS:
                result.append(frame(root/(text or "default")/hero/f"{stop:06x}.png",text or hero.title()))
            result.append("</section>")
        result.append("</details>")
    html="".join(result)+"</html>"
    if tuple(heroes)==("julian","monika"):
        html=html.replace("Six opening routes","Julian and Monika’s openings")
    return html


def watch_cases(parent,image):
    check(r.sha(parent)==PARENT and r.sha(image)==TRIAL,"Unexpected watch images")
    return (("stock",r.rom_bytes(),1000),("parent",parent,11400),("trial",image,11400))


def regions():
    from . import storage
    return sorted([(0x3bee,0x3bf0),(0xfee0,0xfee4),(0xff00,0xff04),*storage.STARTUP])


def watch(root,parent,image):
    """Mesen read and execution probes on all bus mirrors, starting at reset."""
    from . import spell_menu
    for name,cart,last in watch_cases(parent,image):
        spell_menu.capture(root/name,cart,script="forest_watch.lua",last=last,watch_ranges=regions())


def verify_watch(root,parent,image):
    boot=([(0,p) for p in range(0xff00,0xff04)]+
          [(30 if p<0xc666fd else 31,p) for p in range(0xc666c0,0xc668ef)]+
          [(771,p)for p in range(0xfdf060,0xfdf080)])
    hits=(6182,6309,6427,7449,7751,7952,7990,8049,8162,8220)
    events={"parent":[(5858,"84C 42 6000 69A2"),(8919,"B4B FC C93B C999"),(9095,"B49 FC C8CC C905")],
            "trial":[(5858,"84C 53 0000 161F"),(8618,"B4B FC C93B C999"),(8795,"B49 FC C8CC C905")]}
    for name,cart,last in watch_cases(parent,image):
        folder=root/name
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart)
              and (folder/"initial.srm").read_bytes()==r.fills()["FF"]
              and (folder/"ranges.tsv").read_text()=="".join(f"{a:06X} {b:06X}\n" for a,b in regions()),
              "Changed watch inputs")
        trace=r.read_trace(folder)
        check(trace[-1]==(last,"done","0"),"Incomplete watch")
        if name in events:
            check([(t,c)for t,k,c in trace if k=="event"][-3:]==events[name],"Wrong forest route")
        accesses=[(int(t),int(p,16)) for t,p in
                  (line.split() for line in (folder/"access.tsv").read_text().splitlines())]
        extra=[(t,p)for t in hits for p in (0xc03bee,0xc03bef,0xc0fee0)] if name=="trial" else []
        check(accesses==boot+extra,"Missing reset or unexpected opcode access")
    return dict(boot=len(boot),selectors=len(hits),idle_reads=0)


def record(folder,image,hero,schedule):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        src=Path(tmp)/"test.sfc"
        src.write_bytes(image)
        with (folder/"run.log").open("w") as stream:
            subprocess.run([sys.executable,"-B","-m","tools.tavern_84c",hero,
                            r.CORES/"snes9x_libretro.dylib",json.dumps(schedule)],cwd=tmp,stdout=stream,
                           stderr=subprocess.STDOUT,timeout=160,check=True,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(src.read_bytes()==image,"Changed cartridge")
        for f in (src.parent/"core.json",src.parent/"trace.tsv",*src.parent.glob("*.png")):
            f.rename(folder/f.name)
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def worker(hero,library,extra):
    import ctypes
    from unittest.mock import patch
    from . import juniper_names as names
    core=field.core
    original=core.opening_state
    normal=core.button
    slot,actor,_=tavern.ROUTES[hero]
    shots={2500:"early",int(extra["end"]):"end"}
    text=extra.get("name")
    if text:
        with patch.dict(names.HEROES,{"khalid":(3,4,4)}):
            schedule,at=names.keys(hero,text,creation_delete=extra.get("creation_delete",False))
    image=Path("test.sfc").read_bytes()
    ram=None
    def sample(ptr):
        nonlocal ram
        ram=ptr
        return dict(original(ptr),player=ctypes.string_at(ptr+0xf300,8).hex())
    def read(addr,n=2):
        return int.from_bytes(ctypes.string_at(ram+addr,n),"little")
    seen={}
    def buttons(frame,route):
        if ram:
            event,pc=read(0xd51b),read(0x78,3)
            trace.write(f"{frame-1} {event:03X} {read(0xd0a7):03X} {read(0xd9aa)} {read(0xd9ac)} "
                        f"{pc:06X} {read(0x7b):04X} {read(0x76,1)} {read(0x77,1)} "
                        f"{ctypes.string_at(ram+0xd56d,8).hex()} {ctypes.string_at(ram+0xf300,8).hex()}\n")
            if (START<=pc<STOP or 0x426000<=pc<0x4269a2 or 0xfc23e7<=pc<0xfc2411) and image[pc if pc<0x800000 else pc-0xc00000]==0x2c:
                if pc not in seen:
                    seen[pc]=frame-1
                    shots[frame+11]=f"{pc:06x}"
                if frame-1-seen[pc]<14:
                    return None
        if text:
            if frame<300:
                return core.START if frame>=120 and frame%30<4 else None
            if frame<at:
                return next((key for tick,key in schedule.items() if tick<=frame<tick+4),None)
            if frame%30<4:
                return core.START if frame<at+90 else core.A
        else:
            if slot>=4 and 300<=frame<304:
                return core.DOWN
            if 375<=frame<375+(slot%4)*30 and (frame-375)%30<4:
                return core.DOWN
            return normal(frame,"field-julian")
    with open("trace.tsv","w") as trace,patch.dict(core.NATURAL,{hero:shots}), \
         patch.object(core,"natural_shots",return_value=shots),patch.object(core,"opening_state",sample), \
         patch.object(core,"button",buttons):
        core.run(Path(library),Path.cwd()/"test.sfc",r.fills()["FF"],hero)


if __name__=="__main__":
    worker(sys.argv[1],sys.argv[2],json.loads(sys.argv[3]))
