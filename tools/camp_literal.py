"""Restore Steam cells to Ellen, Sarah and Monika on the expanded experiment."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile
from unittest.mock import patch

from . import batch, camp_rowan as rowan, cartridge, directory_trial, event_direct
from . import juniper_bank, regression as r, sfc, windows
from .remaster import check


PARENT = "34d07bcb2c80dfa50196be732a2903d269082e254abd1177023133d2b14c86f7"
SOURCE = "5047d2084ecd5331d446f35f2ddc61d3242b3199d93003c379c7fcc3b88c9bca"
START,STOP = 0x424900,0x425000
CODE = 0x451000
BREAKS = {61373:((),(6,),(2,)),61383:((3,),),
          61412:((4,),(4,),(5,4),(4,)),61425:((2,),),61436:((),),61458:((4,5),)}


def source_pages():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        cells = db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 61373 AND 61458 ORDER BY line").fetchall()
        check(r.sha(json.dumps(cells).encode())==SOURCE and [n for n,_,_ in cells]==list(BREAKS),
              "Unexpected Steam branch source")
        pages = {}
        for n,_,text in cells:
            parts = [""]
            for token in json.loads(text):
                if token=="*pause":
                    parts.append("")
                elif token=="*newline":
                    parts[-1]+=" "
                elif token.startswith("*NPCname"):
                    actor = rowan.survey.SPEECH[n][3]
                    check(token==f"*NPCname ${actor:02X}","Changed live slot")
                    parts[-1]+=db.execute("SELECT unity_en FROM slots WHERE category='characters' AND slot=?",
                                           (actor,)).fetchone()[0]
                else:
                    check(not token.startswith("*"),"Unexpected directive")
                    parts[-1]+=token
            if n!=61436:
                check(parts.pop()=="","Missing final pause")
            check(len(parts)==len(BREAKS[n]),"Changed Steam pauses")
            pages[n]=tuple(" ".join(p.split()) for p in parts)
    return pages


def layout():
    output = {}
    for line,pages in source_pages().items():
        output[line]=[]
        for text,breaks in zip(pages,BREAKS[line]):
            words = text.split()
            rows = []
            for length in breaks:
                rows.append(" ".join(words[:length]))
                words = words[length:]
            rows.append(" ".join(words))
            check(" ".join(rows)==text and all(0<batch.width(s)<=128 for s in rows),f"Wrong layout {rows}")
            output[line].append(tuple(rows))
    return output


def compile_events(rom):
    pages = layout()
    check(r.sha(rom)==sfc.SHA256,"Expected Japanese Rev 1")
    bounds = {n:(a,b) for n,_,a,b in sfc.event_ranges(rom)}
    dst = START
    compiled = {}
    for n in rowan.EVENTS:
        a,b = bounds[n]
        ops = windows.decode(rom,a,b)
        intervals = {pc:(line,pc+size,slot) for line,(event,pc,size,slot) in rowan.survey.SPEECH.items()
                     if event==n}
        data,bits,moved,waits = bytearray(),set(),{},[]
        lookup = None
        while a<b:
            moved[0xc00000+a]=dst+len(data)
            if a not in intervals:
                data.extend(rom[a:ops[a].end])
                a=ops[a].end
                continue
            line,stop,slot = intervals[a]
            check(stop in ops and all(op.glyph or op.code in (0x4A,0x24,0x2C)
                                      for pc,op in ops.items() if a<=pc<stop),"Split control")
            for page,rows in enumerate(pages[line]):
                for i,s in enumerate(rows):
                    if page or i:
                        data.append(0x24)
                    blocks = (batch.width(s)+15)//16
                    chunks = list(cartridge.encode_blocks(s,blocks,batch.FONT))
                    if slot is not None and i==len(rows)-1:
                        check(s=={61383:"Sarah.",61425:"Sarah!",61458:"Brother."}[line] and
                              lookup is None and blocks==3,"Wrong live text")
                        lookup = dst+len(data)
                        data.extend((0x4A,slot))
                        if slot==2:
                            # Only default Sarah uses this final punctuation block.
                            check(len(chunks[-1])==2,"Wrong final punctuation")
                            data.extend((0x4E,2))
                            chunks=chunks[-1:]
                        else:
                            chunks=[]
                    for block in chunks:
                        bits.add(dst+len(data)+1)
                        data.extend(block)
                if line!=61436:
                    waits.append(dst+len(data))
                    data.append(0x2C)
                else:
                    # Preserve the stock moving reply's five dispatches.
                    data.extend(rowan.prev.SKIP)
            a=stop
        end = dst+len(data)
        moved[0xc00000+b]=end
        check(end<=STOP and lookup,"Missing lookup or insufficient space")
        compiled[f"{n:03X}"]=dict(start=dst,end=end,data=bytes(data),lookup=lookup,
                                  bits=bits,moved=moved,waits=waits)
        dst=end
    return compiled


def assemble(compiled):
    args = []
    for name,info in zip(("Ellen","Sarah","Monika"),compiled.values()):
        args.extend(["-D",f'{name}Name={(info["lookup"]+2)&65535}',"-D",f'{name}End={info["end"]&65535}'])
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/camp_literal.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(len(code)==184,"Changed literal guard size")
    return code


def build(image):
    check(r.sha(image)==PARENT,"Expected Juniper experiment")
    events = compile_events(r.rom_bytes())
    cart = bytearray(image)
    code = assemble(events)
    for lo,hi in ((START,STOP),(CODE,CODE+len(code))):
        check(image[lo:hi]==image[lo-0x400000:hi-0x400000],"Occupied space")
    check(image[0x414920:0x414a00]==bytes(224),"Occupied bitmap")
    cart[CODE:CODE+len(code)]=code
    for pos,old,new in ((0x45000D,"5c415bfa","5c001045"),(rowan.KEYBOARD,"5cc087ef","5c801045")):
        check(image[pos:pos+4]==bytes.fromhex(old),"Changed branch fallback")
        cart[pos:pos+4]=bytes.fromhex(new)
    for key,old in rowan.compile_events(r.rom_bytes()).items():
        info = events[key]
        index = directory_trial.TABLE+event_direct.SLOT.size*int(key,16)
        check(event_direct.SLOT.unpack_from(image,index)==(old["start"]&65535,0xEF,old["end"]&65535),
              "Changed original branch directory")
        event_direct.SLOT.pack_into(cart,index,info["start"]&65535,0x42,info["end"]&65535)
        cart[info["start"]:info["end"]]=info["data"]
        for pc in info["bits"]:
            byte,bit = divmod((pc-1)&65535,8)
            cart[juniper_bank.BITMAP+byte]|=1<<bit
    checksum = sum(cart)&65535
    for offset in (0xFFDC,0x40FFDC):
        struct.pack_into("<HH",cart,offset,checksum^65535,checksum)
    check(sum(cart)&65535==checksum,"Wrong checksum")
    return bytes(cart)


def capture(root,image,keys=tuple(rowan.CASES)):
    root=Path(root).resolve()
    root.mkdir(parents=True,exist_ok=True)
    rom=r.rom_bytes()
    events=compile_events(rom)
    with patch.object(rowan,"compile_events",return_value=events), ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(rowan.replay,root,k+"-trial",(rom,image),True) for k in keys]
        for job in jobs:
            job.result()


def visible_rows(key):
    """Keep the existing title and name reader, including native rename behavior."""
    from . import font, opening_fit
    event,name = rowan.CASES[key]
    pages = layout()
    edited = {"latin":"Luna!","wide":"WWWWWWWW!"}
    rom = r.rom_bytes()
    for line,(n,_,_,_) in rowan.survey.SPEECH.items():
        if n!=int(event,16) or line==61436:
            continue
        history = []
        count = 0
        for rows in pages[line]:
            for text in rows:
                native = None
                if text=="Sarah!" and key in edited:
                    text = edited[key]
                if text=="Sarah!" and key in ("renamed","custom"):
                    text = opening_fit.SLOT
                    native = {(i*14+x,y) for i,g in enumerate(name) for x,y in font.glyph(rom,g)}
                    blocks = (len(name)*14+15)//16
                else:
                    blocks = (batch.width(text)+15)//16
                history.append((text,count,blocks,native))
                count+=blocks
            yield history[-3:]


def verify_panels(folder,key,ticks,old):
    from . import grant_check, latin, opening_english
    event,_ = rowan.CASES[key]
    letters = rowan.mc.combined.LetteredPage
    names = {"ellen":"Sarah.","sarah":"Sarah!","monika":"Brother.",
             "latin":"Luna!","wide":"WWWWWWWW!"}
    gap = None
    views = list(visible_rows(key))
    check(len(views)==len(ticks),"Unexpected page count")
    for i,lines in enumerate(views):
        page = folder/f"page{30+i}"
        texts,starts,blocks,inks = zip(*lines)
        data = page.with_suffix(".bin").read_bytes()
        stamp = opening_english.verify_tiles(data,letters(texts,(),glyphs=batch.FONT),blocks,
                                            starts=starts,name_ink=inks[-1])
        check(stamp==ticks[i]+12,"Wrong capture timing")
        actual = grant_check.foreground(page.with_suffix(".png"))
        ink = {(x,y+16*j) for j,(s,_,_,alt) in enumerate(lines)
               for x,y in (alt or latin.compose(s,batch.FONT)[0])}
        visible = {(x,y) for y in range(48) for x in range(144)
                   if (x<128 or y<32) and actual[256*(y+15)+96+x]}
        check(visible==ink,f"Unexpected screen at {page}")
        if key in names and i==len(views)-1:
            cols = sorted({x for x,y in visible if y>=16*(len(texts)-1)})
            gaps = [b-a-1 for a,b in zip(cols,cols[1:]) if b>a+1]
            check(texts[-1]==names[key] and cols[0]==1 and gaps==[1]*(len(names[key])-1),
                  "Uneven name or punctuation spacing")
            gap=cols[-1]
    if event=="856":
        data = (folder/"short.bin").read_bytes()
        before = (old/"short.bin").read_bytes()
        check(data[2:]==before[2:] and int.from_bytes(data[:2],"little")==15117,"Changed moving reply")
        pixels = grant_check.foreground(folder/"short.png")
        actual = {(x,y) for y in range(16) for x in range(96) if pixels[(23+y)*256+144+x]}
        check(actual==latin.compose(source_pages()[61436][0],batch.FONT)[0],"Moving reply invisible")
    return gap


def verify_room(old,new,key,info,digest):
    from .rowan_expansion import EXPANDED
    event,name = rowan.CASES[key]
    shift = 0 if event=="857" else 360
    trace,record = [],[]
    for folder,sha in ((old,EXPANDED),(new,digest)):
        check((folder/"image.sha256").read_text().strip()==sha and
              (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong fixture image or SRAM")
        trace.append(r.read_trace(folder))
        record.append([s.split() for s in (folder/"calls.tsv").read_text().splitlines()])
    check(trace[0][-1]==trace[1][-1]==(16500,"done","7"),"Incomplete replay")
    orig,current=trace
    cut = next(i for i,(_,tag,v) in enumerate(orig) if tag=="event" and v.startswith(event))
    check(orig[:cut]==current[:cut] and orig[cut-1][1]=="selected" and
          any(k=="after" for _,k,_ in orig[:cut]),"Different selection or supplies")
    check(current[cut]==(orig[cut][0],"event",f'{event} 42 {info["start"]&65535:04X} {info["end"]&65535:04X}'),
          "Wrong branch slot")
    check([(t+shift,k,v) for t,k,v in orig[cut+1:] if k=="event"]==
          [(t,k,v) for t,k,v in current[cut+1:] if k=="event"],"Different post-branch events")
    start = rowan.verify_name(current,key,info,True)
    before,after=record
    def split(lines):
        i = next(i for i,l in enumerate(lines) if l[2]==event)
        j = next(i for i,l in enumerate(lines) if l[3]=="446A83")
        return lines[:i],lines[i:j],lines[j:]
    a,b,d = split(before)
    e,f,g = split(after)
    for row in d:
        row[0]=str(int(row[0])+shift)
    check(a==e and d==g and f[-1][1]=="pop" and f[-1][3]==f'{info["end"]:06X}'
          and all(v[2]==event and v[6:8]==["446A83","6A92"] and
                  ((v[5]=="01" and v[4]==f'{info["end"]&65535:04X}') or
                   (v[5]=="02" and v[3].startswith("7ED5"))) for v in f),
          "Changed parent call, return or continuation")
    check(int(f[-1][0])==int(b[-1][0])+shift and int(g[0][0])==int(f[-1][0])+1,"Wrong return frame")
    waits = [(int(v[3],16),int(v[0])) for v in f if int(v[3],16) in info["waits"]]
    ticks=[t for _,t in waits]
    expected = {"855":[14244,14399,14577,14762],"856":[14257,14398,14591,14761,14936+len(name)],
                "857":[14329]}[event]
    check([pc for pc,_ in waits]==info["waits"] and ticks==expected,"Different Steam pauses")
    bits = info["bits"].copy()
    if event=="856" and name!=rowan.SARAH:
        bits.remove(info["lookup"]+5)
    rows = (s.split() for s in (new/"windows.tsv").read_text().splitlines())
    check([int(v[3],16) for v in rows if v[1:3]==[event,"glyph"] and v[3].startswith("42")]==sorted(bits),
          "Missing or extra glyph")
    expected_files = {f"page{i}.bin" for i in range(1,30+len(ticks))}
    if event=="856":
        expected_files.add("short.bin")
    check({p.name for p in new.glob("*.bin")}==expected_files and
          all((old/f"page{i}.bin").read_bytes()==(new/f"page{i}.bin").read_bytes() for i in range(1,30)),
          "Earlier window changed or incomplete recording")
    width = verify_panels(new,key,ticks,old)
    return dict(event=event,records=len(after),waits=ticks,name_width=width,lookup=start,
                returned=int(f[-1][0]),markers=len(bits),screens=len(ticks)+int(event=="856"))


def verify(root,control_path,image):
    root = Path(root)
    compiled = compile_events(r.rom_bytes())
    digest = r.sha(image)
    check(digest=="2e4154634940c1a918428e159c2b84871d021d8a37a9ef1ed6f35e5365200d7e" and
          all(image[v["start"]:v["end"]]==v["data"] for v in compiled.values()),"Wrong exact branch image")
    results = {}
    for key,(event,_) in rowan.CASES.items():
        folder = key+"-trial"
        results[key]=verify_room(Path(control_path)/folder,root/folder,key,compiled[event],digest)
    return dict(image=digest,bytes=compiled["857"]["end"]-START,
                bits=sum(len(v["bits"]) for v in compiled.values()),cases=results)


def gallery(root):
    from base64 import b64encode
    from html import escape
    out = ["""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Three departures · Exact Steam dialogue</title>
<style>
body{background:#152129;color:#f7f1dc;font:17px/1.5 system-ui;margin:auto;padding:1rem;max-width:1050px}
section{display:grid;gap:1em;grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr))}
figure{margin:0}figcaption{margin:.3em 0}h2{color:#ffdc87}img{width:100%;image-rendering:pixelated}
</style><body><h1>Three departures</h1>
<p>All six messages use the Steam wording. Mesen runs the camp script in Katarina’s room.
A temporary flag selects the speaker. The map and actors in the background belong to the fixture.
Read the stops in order as the lines scroll.</p>"""]

    def shot(label,key,page):
        path = Path(root)/(key+"-trial")/(page+".png")
        data = b64encode(path.read_bytes()).decode()
        out.append(f'<figure><img alt="{escape(label)}" loading="lazy" src="data:image/png;base64,{data}">'
                   f'<figcaption>{escape(label)}</figcaption></figure>')
    for key,event in (("ellen","855"),("sarah","856"),("monika","857")):
        out.append(f"<h2>{key.title()} · {event}</h2><section>")
        page = 30
        for line,texts in source_pages().items():
            if rowan.survey.SPEECH[line][0]!=int(event,16):
                continue
            for text in texts:
                shot(f"{line} · {text}",key,"short" if line==61436 else f"page{page}")
                page+=1
        out.append("</section>")
    out.append("<h2>Edited Sarah names</h2><p>The fixture substitutes a player name during lookup. "
               "Latin edits use keyboard punctuation. Native edits retain their original glyphs.</p><section>")
    for key,label in (("latin","Luna"),("wide","Eight wide letters"),
                      ("renamed","Two native characters"),("custom","Eight native characters")):
        shot(label,key,"page34")
    return "\n".join(out+["</section></body></html>"])
