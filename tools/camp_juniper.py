"""Trace the Japanese 858 exchange and verify all Steam text on both field routes."""
from pathlib import Path
import json
import sqlite3
from contextlib import closing

from . import field_dialogue as field, regression as r
from .remaster import check


FIRST,END = 0xFC2B6E,0xFC2DF1
DEST = 0x424000
LIMIT = DEST+END-FIRST
HEROES = ("mikhail","khalid")
# Full intervals in the unmodified controller traces. The dialogue cursor
# stays on the wait byte. The timed line 61617 instead leaves it at close.
HOLDS = (
    ("61507",0x2BD2,7655,7680,24726,24750),
    ("61516",0x2BE3,7696,7710,24766,24780),
    ("61531",0x2C16,7842,7860,24912,24930),
    ("61543",0x2C34,7881,7890,24951,24960),
    ("61551a",0x2C61,7936,7950,25006,25020),
    ("61551b",0x2C86,7981,8010,25051,25080),
    ("61568a",0x2CA6,8035,8040,25105,25110),
    ("61568b",0x2CC0,8061,8070,25131,25140),
    ("61588a",0x2CFA,8121,8130,25191,25200),
    ("61588b",0x2D19,8161,8190,25231,25260),
    ("61608",0x2D38,8217,8220,25287,25290),
    ("61617",0x2D5F,8319,8386,25389,25456),
    ("61644",0x2DB1,9516,9540,None,None),
    ("61660",0x2DCE,9568,9600,None,None),
    ("61669",0x2DE9,9627,9630,None,None),
)
# Keep original hero, map and event identifiers to catch a transfer to
# 859 or a replay that stops before either of Mikhail's nested returns.
STOPS = {
    "mikhail":((7404,"858",0x2B6E),(7641,"858",0x2BC5),(7685,"858",0x2BDB),
               (7901,"858",0x2C3F),(8076,"858",0x2CC5),(8482,"858",0x2D85),
               (8484,"858",0x2D8C),(9481,"85A",0x2D8E),(9488,"85A",0x2D93),
               (9632,"85A",0x2DED),(9645,"B3B",0x2DEF),(9646,"B3B",0x2DF1)),
    "khalid":((24475,"858",0x2B6E),(24712,"858",0x2BC5),(24755,"858",0x2BDB),
              (24971,"858",0x2C3F),(25146,"858",0x2CC5),(25552,"858",0x2D85)),
}


def pauses(hero):
    check(hero in HEROES,"Wrong field route")
    for name,pc,a,b,c,d in HOLDS:
        first,last = (a,b) if hero=="mikhail" else (c,d)
        if first is not None:
            yield name,f"FC{pc:04X}",first,last


def shots(hero):
    # The response at 61539 stays open under the very short 61543.
    return {end-1:name for name,_,_,end in pauses(hero)}


def move(pc,end):
    # A name temporarily runs from WRAM. Returning from a nested event
    # restores PC and limit but leaves the last selected event number.
    address = int(pc,16)
    if FIRST<=address<=END:
        check(end=="2DF1","Unexpected original 858 end")
        return f"{DEST+address-FIRST:06X}",f"{LIMIT&65535:04X}"
    return pc,end


def validate(control,trial):
    check(len(control)==len(trial)==0x800000 and r.sha(control)!=r.sha(trial),"Expected two 8 MiB images")
    data = r.rom_bytes()[FIRST-0xC00000:END-0xC00000]
    check(control[FIRST-0xC00000:END-0xC00000]==trial[DEST:LIMIT]==data and len(data)==643,
          "Unexpected 858 script")


def capture(root,control,trial):
    validate(control,trial)
    root = Path(root).resolve()
    root.mkdir(parents=True,exist_ok=True)
    for hero in HEROES:
        for label,image in (("control",control),("trial",trial)):
            field.capture(root/(hero+"-"+label),hero,image,extra=shots(hero))


def read(folder,image,hero,extras=None):
    from unittest.mock import patch
    additional = shots(hero) if extras is None else extras
    captures = {**field.shots(hero),**additional}
    check((folder/"image.sha256").read_text().strip()==r.sha(image),"Wrong 858 image")
    core = json.loads((folder/"core.json").read_text())
    expected = {str(t):key for t,key in captures.items()}
    check(core["core"]=="Snes9x" and core["route"]==hero and core["frames"]==max(captures)
          and core["captures"]==expected and core["state"].keys()==expected.keys()
          and {f.stem for f in folder.glob("*.png")}==set(expected.values())
          and all(row["hero"]==field.HEROES[hero][1] for row in core["state"].values()),
          "Wrong 858 field route")
    with patch.dict(field.SHOTS,{hero:captures}):
        return core,field.parse(folder,hero)


def verify_trace(hero,before,after):
    check(before.keys()==after.keys(),"Different field duration")
    relocated = 0
    for tick,state in before.items():
        pc,end = move(state[4],state[5])
        check(after[tick]==(*state[:4],pc,end,state[6]),f"Changed {hero} at frame {tick}")
        relocated += pc!=state[4]
    for tick,event,pc in STOPS[hero]:
        row = before[tick]
        check((row[0],*row[4:6])==(event,f"FC{pc:04X}","2DF1"),"Changed 858 control point")
    for name,pc,first,last in pauses(hero):
        check([t for t,row in before.items() if row[4]==pc]==list(range(first,last+1)),
              "Wrong 858 hold at "+name)
    if hero=="khalid":
        check(before[25553][0]=="859" and not any(FIRST+(0x2D8A-0x2B6E)<=int(row[4],16)<=END
                                              for row in before.values()),"Wrong Khalid exit")
    else:
        check(before[8674][0]=="85A","Missing Mikhail call")
    return relocated


def verify(root,control,trial):
    root = Path(root)
    validate(control,trial)
    result = dict(control=r.sha(control),trial=r.sha(trial),heroes={})
    for hero in HEROES:
        old,new = (root/(hero+"-"+key) for key in ("control","trial"))
        source,before = read(old,control,hero)
        moved,after = read(new,trial,hero)
        count = verify_trace(hero,before,after)
        for entry in source["state"].values():
            entry["pc"],entry["end"] = move(entry["pc"],entry["end"])
        check(source==moved,"Changed captured state")
        for key in source["captures"].values():
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed screenshot "+key)
        result["heroes"][hero]=dict(samples=len(before),relocated=count,screens=len(source["captures"]),
                                    holds=len(shots(hero)))
    return result


# Half-open intervals in the original FC bank, including waits.
SPEECH = {
    61507:(0x2BC5,0x2BD3),61516:(0x2BDB,0x2BE4),61531:(0x2C00,0x2C17),
    61539:(0x2C20,0x2C2A),61543:(0x2C32,0x2C35),61551:(0x2C3F,0x2C87),
    61568:(0x2C8F,0x2CC1),61588:(0x2CC5,0x2D1A),61608:(0x2D23,0x2D39),
    61617:(0x2D44,0x2D5D),61644:(0x2D93,0x2DB2),61660:(0x2DB6,0x2DCF),
    61669:(0x2DD3,0x2DEA),
}
# Line breaks only. A tuple is a Steam page and each number is the count
# of words on a nonfinal row. An empty tuple keeps the page on one row.
BREAKS = {
    61507:((4,3),),61516:((4,4),),61531:((3,3),),61539:((4,),),61543:((),),
    61551:((3,4),(7,5),(6,6)),61568:((3,),(),(7,)),61588:((8,),(3,6),(6,)),
    61608:((3,3),),61617:((5,4),(2,)),61644:((),(),(3,),(),(3,4)),
    61660:((),(5,4)),61669:((4,5),),
}
# Label, command, page, row, exact name bytes and each native draw offset.
LIVE = {
    61507:("Brother","4afc",0,2,"552129ed",(1,3,4)),
    61516:("Loanne","3b08",0,2,"ac82e598",(1,2,3,4)),
    61551:("Godwin","4a30",0,1,"cfd984b0ae",(1,2,3,4,5)),
    61588:("Godwin","4a30",1,1,"cfd984b0ae",(1,2,3,4,5)),
    61644:("Khalid","4a04",0,0,"9ba9e5d9",(1,2,3,4)),
}
SOURCE_SHA = "b679cf23b703abdaa3128365baf9430dc19c5920cf01ce6c160abaea07086bea"


def source_pages():
    """Read every English cell, including apostrophes and title commands."""
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        entries = db.execute("SELECT line,ja_cells,en_cells FROM messages WHERE label='openg20' ORDER BY line").fetchall()
        check(r.sha(json.dumps(entries).encode())==SOURCE_SHA and
              [n for n,_,_ in entries]==list(SPEECH),"Changed Steam 858 archive")
        output = {}
        for line,_,encoded in entries:
            pages = [""]
            hits = []
            for s in json.loads(encoded):
                if s=="*pause":
                    pages.append("")
                elif s=="*newline":
                    pages[-1]+=" "
                elif s.startswith("*"):
                    command,key = s.split()
                    slot = int(key[1:],16)
                    group,opcode = {"*NPCname":("characters","4a"),"*place":("places","3b")}[command]
                    raw,title = db.execute("SELECT raw,unity_en FROM slots WHERE category=? AND slot=?",
                                           (group,slot)).fetchone()
                    hits.append((title,opcode+f"{slot:02x}",len(pages)-1,raw.rstrip(b"P").hex()))
                    pages[-1]+=title
                else:
                    pages[-1]+=s
            if line in LIVE:
                name,code,part,_,raw,_ = LIVE[line]
                check(hits==[(name,code,part,raw)],"Changed Steam name")
            else:
                check(not hits,"Unexpected live substitution")
            final_wait = not pages[-1].strip()
            if final_wait:
                pages.pop()
            check(final_wait==(line not in (61539,61617)) and len(pages)==len(BREAKS[line]),"Changed Steam pauses")
            output[line]=tuple(" ".join(text.split()) for text in pages)
    return output


def layout():
    result = {}
    for line,pages in source_pages().items():
        result[line]=[]
        for text,lengths in zip(pages,BREAKS[line]):
            words,rows = text.split(),[]
            for n in lengths:
                rows.append(" ".join(words[:n]))
                words = words[n:]
            rows.append(" ".join(words))
            check(all(rows) and " ".join(rows)==text,"Reflow changed Steam text")
            result[line].append(tuple(rows))
    return result


def render_page(line,page,rows):
    from . import batch, cartridge, name_window
    limit = 14 if line in (61551,61568,61588) else 9
    draws = []
    name = LIVE.get(line)
    info = None
    for i,row in enumerate(rows):
        if i or page:
            draws.append(b"\x24")
        n = (batch.width(row)+15)//16
        check(n<limit,"Reached arrow cell")
        packed = list(cartridge.encode_blocks(row,n,batch.FONT,limit=limit))
        if name and (page,i)==name[2:4]:
            title,lookup,_,_,raw,ends = name
            check(row.startswith(title),"Wrong live name position")
            count = len(ends)
            masks = name_window.default_masks(row,batch.FONT,max(n,count))[:64*count]
            info = dict(title=title,line=line,raw=raw,ends=ends,masks=masks)
            draws.append(bytes.fromhex(lookup))
            packed = packed[count:]
        draws.extend(packed)
    return draws,info


def compile_event(rom):
    from . import juniper_bank, windows
    check(r.sha(rom[0x3C2B6E:0x3C2DF1])==juniper_bank.BODY,"Changed 858 source")
    ops = {pc&65535:op for pc,op in windows.decode(rom,0x3C2B6E,0x3C2DF1).items()}
    replacements = {a:(line,b) for line,(a,b) in SPEECH.items()}
    pages = layout()
    blob,markers,moved,live = bytearray(),set(),{},{}
    pc = FIRST&65535
    while pc<(END&65535):
        moved[0xFC0000+pc]=DEST+len(blob)
        if pc in replacements:
            line,stop = replacements[pc]
            check(stop in ops and all(op.glyph or op.code in (0x24,0x4A,0x3B,0x2C)
                                      for addr,op in ops.items() if pc<=addr<stop),"Control in message")
            for page,rows in enumerate(pages[line]):
                data,info = render_page(line,page,rows)
                for chunk in data:
                    if chunk[0] in (0x4A,0x3B):
                        live[DEST+len(blob)+2]=info
                    elif 0x50<=chunk[0]<=0x5F:
                        markers.add(DEST+len(blob)+1)
                    blob.extend(chunk)
                if line not in (61539,61617) or page+1<len(pages[line]):
                    blob.append(0x2C)
            pc=stop
        else:
            op = ops[pc]
            blob.extend(rom[op.pc:op.end])
            pc=op.end&65535
    moved[END]=DEST+len(blob)
    check(len(live)==5 and len(blob)<=8192,"Unexpected name calls or script growth")
    return bytes(blob),markers,moved,live


def edits(blob,live):
    import subprocess
    import tempfile
    masks = bytearray()
    args = ["-D",f"Limit={(DEST+len(blob))&65535}"]
    for resume,info in sorted(live.items()):
        label = "GodwinAgain" if info["line"]==61588 else info["title"]
        args.extend(("-D",f"{label}={resume&65535}"))
        masks.extend(info["masks"])
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/camp_juniper.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(0<len(code)<=512 and len(masks)==1344,"Changed Juniper guard size")
    return [(0x3A5B00,bytes.fromhex("5c000245")),(0x450200,code),(0x450400,bytes(masks))]


def english(control):
    from . import juniper_bank
    blob,markers,_,live = compile_event(r.rom_bytes())
    return juniper_bank.insert(control,blob,markers,edits=edits(blob,live))


ORIGINS = {
    61507:(96,143),61516:(16,31),61531:(96,151),61539:(16,31),61543:(96,151),
    61551:(16,15),61568:(16,143),61588:(16,15),61608:(96,151),61617:(16,31),
    61644:(48,31),61660:(24,47),61669:(48,31),
}


def verify_literal(compiled):
    """Read every row back from cartridge data, using Steam as the reference."""
    from . import batch, cartridge, latin, name_window
    blob,bits,moved,live = compiled
    pages = layout()
    markers,lookups,waits = set(),set(),{}
    for line,original in source_pages().items():
        start,stop = SPEECH[line]
        cursor = moved[0xFC0000+start]-DEST
        for i,text in enumerate(original):
            rows = pages[line][i]
            check(" ".join(rows)==text and len(rows)<=3,"Changed Steam page")
            for j,row in enumerate(rows):
                if i or j:
                    check(blob[cursor]==0x24,"Missing line break")
                    cursor+=1
                offset = 0
                if line in LIVE and (i,j)==LIVE[line][2:4]:
                    name,code,_,_,raw,ends = LIVE[line]
                    check(blob[cursor:cursor+2]==bytes.fromhex(code) and row.startswith(name),
                          "Wrong live token")
                    cursor+=2
                    key = DEST+cursor
                    lookups.add(key)
                    blocks = max(len(ends),(batch.width(row)+15)//16)
                    masks = name_window.default_masks(row,batch.FONT,blocks)[:64*len(ends)]
                    check(live.get(key)==dict(title=name,line=line,raw=raw,ends=ends,masks=masks),
                          "Wrong name ink or caller")
                    offset = len(ends)*16
                begin = cursor
                while cursor<len(blob) and (0x50<=blob[cursor]<=0x5F or blob[cursor]>=128):
                    if blob[cursor]<128:
                        markers.add(DEST+cursor+1)
                    cursor+=1
                blocks = (batch.width(row)+15)//16
                encoded = tuple(cartridge.encode_blocks(row,blocks,batch.FONT,limit=14))
                check(blob[begin:cursor]==b"".join(encoded[offset//16:]),"Changed packed text")
                ink,n = batch.decode(blob[begin:cursor])
                expected = {(x-offset,y) for x,y in latin.compose(row,batch.FONT)[0] if x>=offset}
                check(ink==expected and n==max(0,blocks-offset//16),
                      f"Changed encoded Steam row at {line}")
            label = str(line)+(chr(97+i) if len(original)>1 else "")
            if i+1<len(original) or line not in (61539,61617):
                check(blob[cursor]==0x2C,"Missing pause")
                waits[DEST+cursor]=label
                cursor+=1
            elif line==61617:
                check(blob[cursor:cursor+2]==b"\x2B\x20","Missing timed close")
                waits[DEST+cursor+2]=label
        check(DEST+cursor==moved[0xFC0000+stop],"Unexpected trailing text")
    check(markers==bits and lookups==set(live) and len(waits)==24,"Missing or extra Steam data")
    return waits


# Inclusive Snes9x hold intervals, in the same order as the source pauses.
# The 16th is the timed close. Khalid leaves this script immediately after it.
RANGES = {
    "mikhail":((7660,7680),(7706,7710),(7847,7860),(7890,7920),(7959,7980),(8025,8040),
               (8078,8100),(8122,8130),(8137,8160),(8187,8190),(8223,8250),(8286,8310),
               (8340,8370),(8403,8430),(8525,8550),(8573,8640),(9734,9750),(9760,9780),
               (9798,9810),(9821,9840),(9868,9900),(9914,9930),(9955,9960),(9989,10020)),
    "khalid":((24731,24750),(24775,24780),(24917,24930),(24960,24990),(25029,25050),
              (25095,25110),(25148,25170),(25192,25200),(25207,25230),(25257,25260),
              (25293,25320),(25356,25380),(25410,25440),(25473,25500),(25595,25620),(25643,25710)),
}
# Align the original later screenshots to the corresponding English scenes.
# Frame 26909 already shows 61709, the same image as at 26910.
LATER = {"mikhail":{9540:"next61876",10210:"nextafter"},
         "khalid":{26670:"next61876",27179:"next61751",27870:"nextafter"}}


def extra_shots(hero,waits):
    return {**{end-1:label for (_,end),label in zip(RANGES[hero],waits.values())},**LATER[hero]}


def capture_english(root,image):
    root = Path(root).resolve()
    root.mkdir(parents=True,exist_ok=True)
    waits = verify_literal(compile_event(r.rom_bytes()))
    for hero in HEROES:
        field.capture(root/hero,hero,image,extra=extra_shots(hero,waits))


def check_screen(path,shot,pages):
    from . import batch, grant_check, latin
    screen = grant_check.foreground(path)
    n = int(shot[:5])
    page = ord(shot[5:6] or "a")-97
    layers = [(n,page)]
    if n==61516:
        layers.append((61507,0))
    elif n==61543:
        layers.append((61539,0))
    elif n==61568:
        layers.append((61551,2))
    for line,index in layers:
        x0,y0 = ORIGINS[line]
        w,h = (224,64) if line in (61551,61568,61588) else (144,48)
        shown = [s for p in pages[line][:index+1] for s in p][-(h//16):]
        pixels = {(x,y+i*16) for i,s in enumerate(shown) for x,y in latin.compose(s,batch.FONT)[0]}
        # The triangle that signals input occupies the final cell on the last row.
        actual = {(x,y) for y in range(h) for x in range(w) if (x<w-16 or y<h-16)
                  and screen[256*(y0+y)+x0+x]}
        check(actual==pixels,f"Changed lettering on {path}, line {line}")


def check_english_trace(hero,before,after,compiled,waits):
    from itertools import groupby
    blob,bits,moved,names = compiled
    end = DEST+len(blob)
    first = STOPS[hero][0][0]
    check(all(before[t]==after[t] for t in range(5500,first)),"Changed earlier field play")
    # Compare every event, map, movement and activity transition. Additional
    # waits change the times but no actions should be lost or added.
    def shifts(key,expected,ignore=lambda k:False):
        def runs(states):
            return [(k,next(group)[0]) for k,group in groupby(states.items(),lambda x:key(x[1]))
                    if not ignore(k)]
        base,new = runs(before),runs(after)
        check([k for k,_ in base]==[k for k,_ in new],"Different field transitions")
        delays = [(b-a,a) for (_,a),(_,b) in zip(base,new)]
        check([next(g) for _,g in groupby(delays,lambda x:x[0])]==expected,
              "Unexpected field timing")
        return len(base)
    mikhail = hero=="mikhail"
    steps = shifts(lambda s:s[:4]+s[6:],[(0,5500),(254,8502),(390,9633)] if mikhail else
                   [(0,5500),(254,25553),(255,25680),(254,25787),(270,26960)])
    def local(key):
        pc = int(key[0],16)
        return FIRST<=pc<=END or DEST<=pc<=end or 0x7ED56D<=pc<=0x7ED572
    cursors = shifts(lambda s:s[4:6],[(0,5500),(254,8674),(240,8731),(390,9633)] if mikhail else
                     [(0,5500),(254,25553),(270,25831)],local)
    def order(states,keys):
        return [pc for pc,_ in groupby(int(s[4],16) for s in states.values() if int(s[4],16) in keys)]
    old = order(before,moved)
    new = order(after,set(moved.values()))
    check([moved[p] for p in old]==new and len(new)==(106 if mikhail else 87),
          "Wrong control flow through 858")
    calls,ink,holds = {},[],{}
    for tick,row in after.items():
        target = int(row[4],16)
        if not DEST<=target<=end:
            continue
        check(row[5]==f"{end&65535:04X}","Wrong 858 limit")
        if target+1 in bits:
            ink.append(target+1)
        if target in waits:
            holds.setdefault(waits[target],[]).append(tick)
        if target+2 in names and after[tick+1][4]=="7ED56D":
            name = names[target+2]
            offsets = [0,*name["ends"]]
            wanted = [(f"{0x7ED56D+i:06X}",f"{0xD56D+offsets[-1]:04X}") for i in offsets]
            check([after[tick+i+1][4:6] for i in range(len(offsets))]==wanted and
                  after[tick+len(offsets)+1][4]==f"{target+2:06X}","Wrong live name read")
            calls[name["line"]]=tick+1
    frames = [7656,7701,7938,8259,9729] if mikhail else [24727,24770,25008,25329]
    check(calls==dict(zip(LIVE,frames)),"Missing live token")
    ink = [p for p,_ in groupby(ink)]
    check(ink==sorted(bits if mikhail else {p for p in bits if p<moved[0xFC2D85]}),
          "Changed glyph dispatch")
    expected = {label:list(range(a,b+1)) for label,(a,b) in zip(waits.values(),RANGES[hero])}
    check(holds==expected,"Wrong pause or timed close")
    check(after[max(after)][:2]==field.FINISH[hero] and after[max(after)][-1]==0,"Incomplete route")
    return dict(samples=len(after),commands=len(new),transitions=steps,external=cursors,
                markers=len(ink),names=calls,holds=len(holds),screens=len(holds)+len(field.shots(hero)))


def verify_english(root,control_path,control,trial):
    """Verify literal English on the two natural routes against expanded Japanese."""
    compiled = compile_event(r.rom_bytes())
    blob,bits,_,live = compiled
    waits = verify_literal(compiled)
    pages = layout()
    check(trial[DEST:DEST+len(blob)]==blob and
          all(trial[p:p+len(data)]==data for p,data in edits(blob,live)),"Different 858 image")
    report = dict(control=r.sha(control),trial=r.sha(trial),passages=len(pages),
                  pauses=len(waits)-1,bytes=len(blob),markers=len(bits),heroes={})
    for hero in HEROES:
        base = Path(control_path)/(hero+"-control")
        new = Path(root)/hero
        old,before = read(base,control,hero)
        fresh,after = read(new,trial,hero,extra_shots(hero,waits))
        check(old["version"]==fresh["version"],"Different Snes9x versions")
        report["heroes"][hero]=check_english_trace(hero,before,after,compiled,waits)
        for label in field.shots(hero).values():
            target = "61751" if label=="61709" else "next"+label if "next"+label in LATER[hero].values() else label
            check((base/(label+".png")).read_bytes()==(new/(target+".png")).read_bytes(),"Changed "+label)
        for label in list(waits.values())[:len(RANGES[hero])]:
            check_screen(new/(label+".png"),label,pages)
    return report


def gallery(root):
    """Return a self-contained page with the actual natural field captures."""
    from base64 import b64encode
    from html import escape
    waits = verify_literal(compile_event(r.rom_bytes()))
    steam = source_pages()
    out = ["""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>War council · Juniper</title><style>
body{max-width:1100px;margin:auto;padding:1rem;color:#f6f4ec;background:#171b20;font:17px/1.5 system-ui}
h1,h2{margin:.5rem 0} a,small{color:#ebce94} a{padding-right:1em} article{padding:1rem 0;border-top:1px solid #47515d}
section{display:flex;flex-wrap:wrap;gap:1rem} figure{flex:1 1 340px;max-width:512px;margin:0}
img{width:100%;height:auto;image-rendering:pixelated}p{max-width:48em}
</style><body><h1>War council</h1><p>Juniper · Expanded cartridge experiment · Event 858</p>
<p>These are full Snes9x frames from the two opening routes. Each caption gives the new Steam
text since the last stop. Earlier lines remain visible as the dialogue scrolls.
Khalid leaves the conversation before the final three speeches.</p><nav>"""]
    labels = list(waits.values())
    for key in labels:
        out.append(f'<a href="#s{key}">{key}</a>')
    out.append("</nav>")
    for i,key in enumerate(labels):
        line = int(key[:5])
        index = ord(key[5:] or "a")-97
        text = steam[line][index]
        if line==61543:
            text = steam[61539][0]+" / "+text
        note = "Timed close" if key=="61617b" else "Advance"
        title = "61539 + 61543" if line==61543 else key
        out.append(f'<article id="s{key}"><h2>{title} · {note}</h2><p>{escape(text)}</p><section>')
        for hero in HEROES:
            if i>=len(RANGES[hero]):
                continue
            frame = RANGES[hero][i][1]-1
            data = b64encode((Path(root)/hero/(key+".png")).read_bytes()).decode()
            out.append(f'<figure><small>{hero.title()} · frame {frame}</small>'
                       f'<img loading="lazy" src="data:image/png;base64,{data}" alt="{hero} {key}"></figure>')
        out.append("</section></article>")
    return "\n".join(out+["</body></html>"])
