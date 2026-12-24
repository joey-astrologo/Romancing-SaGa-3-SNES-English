"""Continue the 853 jump table with Ellen, Sarah and Monika in 855–857."""
from contextlib import closing
from copy import deepcopy
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from . import batch, camp_branches as survey, camp_hazel as hazel, camp_guard as guard
from . import camp_next as nxt, camp_continued as prev, cartridge, hazel_build, latest
from . import multibank as mb, multibank_check as mc, name_entry, name_window
from . import regression as r, relocation, return_check, selector, sfc, windows
from .remaster import check


START,STOP = 0x2F899E,0x2F8C40
CODE,MASKS = 0x2F86BC,0x2F8E00
KEYBOARD = 0x2F8D75
EVENTS = (0x855,0x856,0x857)
CHANCE = ("This chance meeting","changed my life for good!")
SARAH = bytes.fromhex("8CA8")
BROTHER = bytes.fromhex("552129ED")
DRAFT = dict(survey.DRAFT)
DRAFT[61412] = ((0x3C2AE6,0x3C2AFB,CHANCE),survey.DRAFT[61412][1])


def pack(start,stop,rows,ops):
    old = [pc for pc in ops if start<=pc<stop]
    check(old and old[0]==start and ops[old[-1]].end==stop,"Split text")
    if start in (0x3C2AB9,0x3C2B1B):
        # The stock dispatch after an edited name skips a separate ending.
        # Only the exact default uses the third block with overlapping ink.
        tile = list(cartridge.encode_blocks("Sarah"+rows[0],3,batch.FONT))[-1]
        check(len(tile)==2 and len(old)==1,"Wrong Sarah punctuation")
        return b"\x4e\x02"+tile,[2]
    data = bytearray()
    for n,line in enumerate(rows or ()):
        if n:
            # The final block before the first 61412 wait fills cell nine
            # and advances to row three. Keep one instruction at this PC.
            data.extend(prev.SKIP if start==0x3C2AFC and n==1 else b"\x24")
        if line:
            count = (batch.width(line)+15)//16
            data.extend(b"".join(cartridge.encode_blocks(line,count,batch.FONT)))
    draws = len(list(return_check.dispatches(data)))
    check(draws<=len(old),"Too many English commands")
    data.extend(prev.SKIP*(len(old)-draws))
    return bytes(data),list(return_check.dispatches(data))


def compile_events(rom):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        source = survey.survey(rom,db)
    bounds = {n:(a,b) for n,_,a,b in sfc.event_ranges(rom) if n in EVENTS}
    result = {}
    dst = START
    for n in EVENTS:
        key = f"{n:03X}"
        a,b = bounds[n]
        ops = windows.decode(rom,a,b)
        lines = [int(line) for line in source[key]["lines"]]
        edits = {x:(y,rows) for line in lines for x,y,rows in DRAFT[line]}
        lookup, = [pc for pc,op in ops.items() if op.code==0x4A]
        data = bytearray()
        moved,bits = {},set()
        while a<b:
            cursor = mb.BUS+dst+len(data)
            if a in edits:
                end,rows = edits[a]
                payload,positions = pack(a,end,rows,ops)
                for i in positions:
                    check(a<end,"Inserted extra instruction")
                    moved[mb.BUS+a] = cursor+i
                    if 0x50<=payload[i]<=0x5F:
                        bits.add(cursor+i+1)
                    a = ops[a].end
                check(a==end,"Missing draw")
                data.extend(payload)
            else:
                moved[mb.BUS+a] = cursor
                data.extend(rom[a:ops[a].end])
                a = ops[a].end
        end = dst+len(data)
        moved[mb.BUS+b] = mb.BUS+end
        check(end<=STOP and len(moved)==len(ops)+1 and len(bits)==source[key]["blocks"],"Wrong event layout")
        result[key] = dict(start=dst,end=end,data=bytes(data),moved=moved,bits=bits,lines=lines,
                           lookup=moved[mb.BUS+lookup],original=mb.BUS+lookup)
        dst = end
    return result


def assemble(actor,limit,*,expanded=False):
    """Route EF:855–857 alongside 854 on both 4 MiB and 8 MiB cartridges."""
    original,split = hazel.assemble(actor,limit,expanded=expanded)
    code = bytearray(original)
    offset = code.index(bytes.fromhex("c95408f0"))
    code[offset+3] = 0xB0
    target = offset+5+code[offset+4]
    check(code[target:target+16]==bytes.fromhex("ad25d5 c92c89 d050 ad22d5 5cff75e3 ea"),"Changed Julian guard")
    code[target:target+16] = bytes.fromhex("5cbc86ef")+b"\xea"*12
    return bytes(code),split


def handler(events):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"link").write_text("[objects]\nname.o\n")
        args = []
        for name,info in zip(("Ellen","Sarah","Monika"),events.values()):
            args.extend(["-D",f'{name}Name={(info["lookup"]+2)&65535}',"-D",f'{name}End={info["end"]&65535}'])
        subprocess.run(["wla-65816",*args,"-o","name.o",r.ROOT/"asm/camp_rowan.asm"],cwd=root,check=True)
        subprocess.run(["wlalink","-b","link","name.bin"],cwd=root,check=True)
        code = (root/"name.bin").read_bytes()
    check(len(code)==316 and CODE+len(code)<=0x2F8800,"Rowan name code overflow")
    masks = b"".join(name_window.default_masks(name,batch.FONT,3)[offset:offset+32]
                     for name,offset in (("Sarah.",96),("Sarah!",96),("Brother.",160)))
    return code,masks


def build(parent=None):
    rom,base,audit,original,rows,markers = parent or hazel_build.build()
    check(audit.get("hazel")==61239 and "hazel_lp_parent" in audit and r.sha(base)==audit["sha256"],"Expected Hazel")
    compiled = compile_events(rom)
    code,masks = handler(compiled)
    check((START,STOP) in hazel.free_ranges(base,rows) and
          all(base[pos:pos+len(data)]==b"\xff"*len(data) for pos,data in ((CODE,code),(MASKS,masks))),
          "Occupied Rowan space")
    check(base[0x3A5A00:0x3A5A80]==name_window.default_masks("Sarah",batch.FONT) and
          base[0x3A5B75:0x3A5B7F]==bytes.fromhex("a20000 a00000 bf005afa") and
          base[0x2D9E00:0x2D9EA0]==name_window.default_masks("Brother.",batch.FONT,3)[:160] and
          base[KEYBOARD:KEYBOARD+4]==bytes.fromhex("5c1ca3c6") and batch.CODES["!"]==1,"Changed name renderer")
    actor = original["854"]["alder"]["actor"]
    old,oldparts = hazel.assemble(actor,hazel.DEST)
    branch,parts = assemble(actor,hazel.DEST)
    check(oldparts==parts and base[guard.CODE:guard.CODE+len(old)]==old,"Changed dispatch guard")
    report,events = deepcopy(audit),dict(original)
    updated,bits = list(rows),set(markers)
    added = [(CODE,code),(MASKS,masks)]
    for key,event in compiled.items():
        a,b = event["start"],event["end"]
        added.append((a,event["data"]))
        updated.append((int(key,16),a,b))
        bits.update(event["bits"])
        report["events"][key] = dict(start=f"{mb.BUS+a:06X}",end=f"{mb.BUS+b:06X}",size=b-a)
        events[key] = dict(original.get(key,{}),pilot=False,copy=event["data"].hex(),
                           passages=[dict(line=n) for n in event["lines"]],
                           rowan=dict(lookup=event["lookup"],original=event["original"],lines=event["lines"]))
    normal,extra = nxt.bitmaps(bits)
    check(normal==base[mb.BITMAP:mb.TABLE] and len(bits)==len(markers)+69,"Changed Rowan markers")
    endtable = mb.TABLE+len(rows)*selector.ROW.size
    oldlookup = mb.assemble("indexed",len(rows))
    lookup = mb.assemble("indexed",len(updated))
    check(len(rows)==53 and base[mb.TABLE:endtable]==selector.encode(rows) and endtable+21<=mb.CODE and
          base[endtable:endtable+21]==b"\xff"*21 and len(lookup)==len(oldlookup) and
          base[selector.CODE:selector.CODE+len(oldlookup)]==oldlookup and base[mb.INDEX:mb.INDEX+384]==mb.index_rows(rows),
          "Changed directory or occupied extension")
    planned = [*added,(guard.CODE,branch),(KEYBOARD,bytes.fromhex("5cc087ef")),
               (mb.TABLE,selector.encode(updated)),(mb.INDEX,mb.index_rows(updated)),
               (selector.CODE,lookup),(nxt.BITMAP,extra)]
    pilot = int(audit["events"]["401"]["end"],16)-mb.BUS
    image,_ = relocation.apply(base,planned,pilot)
    spans = added.copy()
    for item in audit["spans"]:
        pos = int(item["offset"],16)
        if pos!=relocation.HEADER:
            size = item["size"]+21*(pos==mb.TABLE)
            spans.append((pos,image[pos:pos+size]))
    delta = relocation.audit_spans(rom,image,spans,pilot)
    for key in ("sha256","checksum","changed_bytes","spans"):
        report[key] = delta[key]
    report["directory"] = selector.verify(rom,image,updated,table=mb.TABLE)
    growth = compiled["857"]["end"]-START
    report["scripts"] += growth
    report["overflow_used"][2] += growth
    report["passages"] += len(DRAFT)
    report["by_bank"]["EF"] += len(bits-markers)
    report.update(rowan=61373,rowan_parent=r.sha(base),markers=len(bits),
                  script_gaps=[(f"{a:06X}",b-a) for a,b in hazel.free_ranges(image,updated)])
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Rowan IPS failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,events,updated,bits


def cursor_map(trial):
    rom,image,audit,events,*rest = trial
    compiled = compile_events(rom)
    prior = {key:v for key,v in events.items() if key not in compiled}
    result = hazel.cursor_map((rom,image,audit,prior,*rest))
    for key,info in compiled.items():
        check(image[info["start"]:info["end"]]==info["data"] and info["bits"]<=trial[5],"Changed Rowan exchange")
        result[key] = info["moved"]
    return result


GATES = {"855":(0xEF7576,0x31),"856":(0xEF757B,0x32),"857":(0xEF756C,0x36)}
CASES = {"ellen":("855",b""),"sarah":("856",SARAH),"monika":("857",b""),
         "latin":("856",name_entry.encode("Luna")),"wide":("856",name_entry.encode("WWWWWWWW")),
         "renamed":("856",bytes.fromhex("8CA9")),"custom":("856",SARAH+bytes.fromhex("A6A982AE8587"))}


def replay(root,key,cart,changed):
    folder = Path(root).resolve()/key
    folder.mkdir()
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    event,name = CASES[key.split("-")[0]]
    gate,flag = GATES[event]
    info = compile_events(cart[0])[event]
    lookup = info["lookup" if changed else "original"]
    short = info["moved"][0xFC2B2A] if changed and event=="856" else 0xFC2B2A
    if len(cart[1])==0x800000:
        gate = 0x430000+(gate&65535)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(cart[1])
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE="english",RS_ROUTE="7",RS_RETURN="852",RS_LAST="16500",
                   RS_GRANTS=str(r.TEST/"grants.lua"),RS_BANK=str(r.TEST/"camp_rowan.lua"),
                   RS_ROWAN_GATE=f"{gate:06X}",RS_ROWAN_FLAG=f"{flag:02X}",RS_ROWAN_EVENT=event,
                   RS_ROWAN_LOOKUP=f"{lookup:06X}",RS_ROWAN_SHORT=f"{short:06X}",
                   RS_ROWAN_NAME=name.ljust(8,b"P").hex() if name else "")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==cart[1],"Changed replay image")
    (folder/"image.sha256").write_text(r.sha(cart[1])+"\n")
    print(key,flush=True)


def run_variant(root,parent,trial,*,controls=None):
    """Run the seven assisted pairs, the unaffected field routes and CPU probes."""
    import shutil
    root = Path(root).resolve()
    root.mkdir(exist_ok=True,parents=True)
    if controls:
        for label in (*CASES,*hazel.alder.ROUTES):
            src = Path(controls)/(label+"-base")
            check((src/"image.sha256").read_text().strip()==r.sha(parent[1]),"Wrong Hazel control")
            shutil.copytree(src,root/src.name)
    for cart,changed in (((trial,True),) if controls else ((parent,False),(trial,True))):
        for key in CASES:
            replay(root,key+("-trial" if changed else "-base"),cart,changed)
        for label in hazel.alder.ROUTES:
            hazel.alder.capture(root,label,cart,not changed)
    nxt.probes(root,trial)
    return verify(root,parent,trial)


def verify_field(root,label,parent,trial):
    old,new = root/(label+"-base"),root/label
    before,after = (hazel.alder.field_trace(path,label,cart) for path,cart in ((old,parent),(new,trial)))
    check(before==after and not any(row[0] in GATES for row in before.values()),"Changed field route "+label)
    files = list(old.glob("*.png"))
    for path in files:
        check(path.read_bytes()==(new/path.name).read_bytes(),"Changed "+str(path))
    return dict(frames=len(after),screens=len(files))


def verify(root,parent,trial):
    root = Path(root)
    check(parent[0]==trial[0] and all(r.sha(c[1])==c[2]["sha256"] for c in (parent,trial)),"Wrong images")
    cursor_map(trial)
    markers = mc.verify_marker_log(root/"markers",trial[5])
    extra = nxt.verify_probe(root/"overflow",trial[5])
    check(markers["english"]+extra==len(trial[5]),"Missing marker coverage")
    if trial[2].get("rowan_tables_parent"):
        from . import rowan_tables
        gaps = rowan_tables.free_ranges(trial[1],trial[4])
    elif trial[2].get("rowan_rescue"):
        from . import rowan_rescue
        gaps = rowan_rescue.free_ranges(trial[1],trial[4])
    else:
        gaps = hazel.free_ranges(trial[1],trial[4])
    check([(f"{a:06X}",b-a) for a,b in gaps]==trial[2]["script_gaps"],"Changed gap ledger")
    result = dict(parent=r.sha(parent[1]),trial=r.sha(trial[1]),
                  mesen={key:verify_room(root,key,parent,trial) for key in CASES},
                  routes={label:verify_field(root,label,parent,trial) for label in hazel.alder.ROUTES},
                  selector=mc.selector_probe.verify(trial[0],trial[4],(root/"selector/lookups.tsv").read_text()),
                  markers=markers,overflow=extra,pattern=nxt.verify_probe(root/"pattern",nxt.test_bits()))
    (root/"rowan.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def verify_calls(old,new,key,info):
    event,name = CASES[key]
    rom = r.rom_bytes()
    first,last = min(info["moved"]),max(info["moved"])
    data = [[line.split() for line in (folder/"calls.tsv").read_text().splitlines()] for folder in (old,new)]
    check(len(data[0])==len(data[1]),"Changed interpreter dispatch count")
    waits = []
    returned = None
    for before,after in zip(*data):
        pc = int(before[3],16)
        if before[2]==event and first<=pc<=last:
            check(before[4]==f"{last&65535:04X}" and before[5:8]==["01","ED6A83","6A92"],"Lost camp caller")
            if event=="856" and pc in (0xFC2B04,0xFC2B05):
                # The English scroll starts two commands earlier, immediately
                # after “I'll show Sis that”. Its cost is unchanged.
                check(int(before[0])==14390+pc-0xFC2B04,"Different scroll timing")
                before[0] = str(int(before[0])+2)
            mapped = info["moved"][pc]
            if event=="856" and name!=SARAH and pc==info["original"]+2:
                mapped -= 2
            before[3:5] = [f"{mapped:06X}",f'{info["end"]&65535:04X}']
            if pc==last:
                check(before[1]=="pop","Missing return")
                returned = int(before[0])
            elif rom[pc-mb.BUS]==0x2C:
                waits.append(int(before[0]))
        check(before[:12]==after[:12] and (int(before[0])>=14226 or before==after),
              "Changed command at "+before[0])
    check(returned is not None and len(waits)=={"855":2,"856":3,"857":1}[event],"Changed pause count")
    return dict(records=len(data[0]),waits=waits,returned=returned)


def verify_name(trace,key,info,changed):
    event,user = CASES[key]
    default = event=="855" or user==SARAH
    payload = BROTHER if event=="857" else SARAH if event=="855" else user
    source = "07 8791A99650505050"
    caller = "02 "+user.ljust(8,b"P").hex().upper() if user else source
    start = next(t for t,k,v in trace if k=="rowan")
    tag = "bold" if changed and (default or event=="857") else ("keyboard" if key in ("wide","latin") else "kana")
    expected = [(start,"rowan",caller)]
    resume = (info["lookup"] if changed else info["original"])+2
    limit = (info["end"] if changed else max(info["moved"]))&65535
    saved = f"{resume:06X} {limit:04X}"
    name = payload.hex().upper()
    end = f"{0xD56D+len(payload):04X}"
    expected.append((start+1,"live",f"7ED56D {end} 02 {saved} {name}"))
    reads = (1,3,4) if event=="857" else range(1,len(payload)+1)
    for i,index in enumerate(reads,1):
        if default and changed and i==2:
            saved = f"{resume+2:06X} {limit:04X}"
        expected.extend([(start+i,tag,f"{0x7ED56D+index:06X} {end} 02 {saved} {name}")]*
                        (15 if tag=="kana" else 1))
    tick = start+len(reads)+2
    expected.extend([(tick,"returned",f"{saved} 01 {saved} {name}"),(tick,"revert",source)])
    actual = [(t,k,v) for t,k,v in trace if k in ("rowan","live","bold","keyboard","kana","returned","revert")]
    check(len(actual)==len(expected) and [(t,k,v[:len(out)]) for (t,k,v),(_,_,out) in zip(actual,expected)]==expected,
          "Changed live name on "+key)
    return start


def verify_short(old,new):
    from . import grant_check,latin
    data = (new/"short.bin").read_bytes()
    before = (old/"short.bin").read_bytes()
    check(len(data)==len(before)==506 and data[:2]==before[:2] and data[218:254]==before[218:254] and
          data[470:]==before[470:],"Changed short window border")
    # The arrow covers the final cell of the seven-cell balloon.
    page = mc.combined.LetteredPage(("Okay, Sis!",),(),glyphs=batch.FONT)
    stamp = mc.opening_english.verify_tiles(data[:218]+data[254:470],page,(4,),slots=6,height=1)
    pixels = grant_check.foreground(new/"short.png")
    actual = {(x,y) for y in range(16) for x in range(96) if pixels[(23+y)*256+144+x]}
    check(stamp==14757 and actual==latin.compose("Okay, Sis!",batch.FONT)[0],"Short reply not visible")


def verify_spacing(folder,key):
    """Check the actual post-composite row including the final period or bang."""
    from . import grant_check,latin
    names = {"ellen":(31,"Sarah."),"sarah":(32,"Sarah!"),"monika":(30,"Brother."),
             "latin":(32,"Luna!"),"wide":(32,"WWWWWWWW!")}
    if key not in names:
        return
    page,name = names[key]
    pixels = grant_check.foreground(folder/f"page{page}.png")
    top = 47 if page==30 else 31
    actual = {(x,y) for x in range(144) for y in range(16) if pixels[(top+y)*256+96+x]}
    check(actual==latin.compose(name,batch.FONT)[0],"Changed visible name "+key)
    cols = sorted({x for x,y in actual})
    gaps = [b-a-1 for a,b in zip(cols,cols[1:]) if b>a+1]
    check(cols[0]==1 and gaps==[1]*(len(name)-1),"Uneven name spacing "+key)


def verify_tiles(old,new,key,rom):
    from . import font,opening_fit
    event,name = CASES[key]
    def page(n,rows,blocks,*,starts=None,ink=None):
        data = (new/f"page{n}.bin").read_bytes()
        letters = mc.combined.LetteredPage(rows,(),glyphs=batch.FONT)
        return mc.opening_english.verify_tiles(data,letters,blocks,starts=starts,name_ink=ink)
    if event=="855":
        page(30,DRAFT[61373][0][2],(7,7))
        page(31,("Come on,","Sarah."),(3,3))
    elif event=="856":
        check(page(30,CHANCE,(7,9))==14272,"Changed Sarah reflection")
        check(page(31,(CHANCE[1],*DRAFT[61412][1][2][1:]),(9,6,8),starts=(7,16,22))==14412,
              "Changed scroll or timing")
        actual = {"sarah":"Sarah!","latin":"Luna!","wide":"WWWWWWWW!"}
        ink = None if key in actual else {(i*14+x,y) for i,g in enumerate(name) for x,y in font.glyph(rom,g)}
        count = {"sarah":3,"wide":5,"latin":2,"renamed":2,"custom":7}[key]
        stamp = page(32,("Let's go,",actual.get(key,opening_fit.SLOT)),(3,count),ink=ink)
        check(stamp==14590+len(name),"Stale Sarah name panel")
        verify_short(old,new)
    else:
        check(page(30,("I pray fortune smiles","on you in battle,","Brother."),(7,6,3))==14340,
              "Changed prayer timing")


def verify_room(root,key,parent,trial):
    old,new = root/(key+"-base"),root/(key+"-trial")
    event,name = CASES[key]
    info = compile_events(parent[0])[event]
    gate,flag = GATES[event]
    tick,prior,active = {"855":(14228,"00","0C"),"856":(14229,"00","C0"),"857":(14226,"FC","CC")}[event]
    history,stamps = [],[]
    pages = {"855":31,"856":32,"857":30}[event]
    wanted = {f"page{i}.bin" for i in range(1,pages+1)}
    if event=="856":
        wanted.add("short.bin")
    for changed,(folder,cart) in enumerate(((old,parent),(new,trial))):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart[1]),"Wrong room image")
        check({f.name for f in folder.glob("*.bin")}==wanted,"Missing or extra room captures")
        trace = r.read_trace(folder)
        check(trace[-1]==(16500,"done","7") and any(k=="after" for _,k,_ in trace),"Incomplete room")
        history.append([(i,k,v.split()[0] if k=="event" else v) for i,k,v in trace
                        if k in ("event","initial","earned","before","after")])
        stamps.append(verify_name(trace,key,info,changed))
        a,b = ((info["start"]+mb.BUS,info["end"]+mb.BUS) if changed else
               (min(info["moved"]),max(info["moved"])))
        check([(t,k,v) for t,k,v in trace if k in ("gate","selected") or k=="event" and 13809<=t<=tick]==[
              (13809,"event","853 EF 7414 7724"),(tick,"gate",f"{gate:06X} {flag:02X} {prior} {active}"),
              (tick,"selected",event+" "+prior),(tick,"event",f"{event} {a>>16:02X} {a&65535:04X} {b&65535:04X}")],
              "Changed 853 branch")
        _,seen = mc.observe(folder,cart[1],cart[5],escort_scroll=True,escort_cursor=0xED64BF)
        if changed:
            expected = info["bits"].copy()
            if event=="856" and name!=SARAH:
                expected.remove(info["lookup"]+5)
            check((trial[5]-parent[5])&seen==expected,"Changed branch draws")
    check(history[0]==history[1] and stamps[0]==stamps[1],"Changed grants, name timing or events")
    result = verify_calls(old,new,key,info)
    verify_tiles(old,new,key,trial[0])
    verify_spacing(new,key)
    for n in range(1,pages+1):
        check(((old/f"page{n}.bin").read_bytes()==(new/f"page{n}.bin").read_bytes())==(n<=29),
              "Unexpected change on page "+str(n))
    return dict(result,event=event,lookup=stamps[0],draws=len(expected),pages=list(range(30,pages+1)))


def gallery(root):
    from base64 import b64encode
    from html import escape
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Three ways out of camp</title>',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<style>body{max-width:1050px;background:#0e1d25;color:#f9f4e5;margin:auto;padding:1rem;font:17px system-ui}'
           'section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1rem}'
           'figure{margin:0}figcaption,a{color:#9bdfcf;margin-bottom:.5rem}img{width:100%;image-rendering:pixelated}'
           'h1,h2{font-family:Georgia,serif;color:#ffdda5}p{line-height:1.55;max-width:77ch}</style>',
           '<h1>Three ways out of camp</h1><p>Ellen, Sarah and Monika react to the journey ahead. '
           'These paired Mesen screenshots show the assisted room fixture. A temporary flag selects '
           'each conversation in turn. The scenery and window positions belong to the test room.</p>',
           '<p><a href="#edited">See the four edited names</a></p>']
    def pair(title,key,shot):
        out.append(f"<h2>{escape(title)}</h2><section>")
        for version,suffix in (("Hazel","-base"),("Rowan","-trial")):
            data = (Path(root)/(key+suffix)/(shot+".png")).read_bytes()
            out.append(f'<figure><figcaption>{version}</figcaption><img loading="lazy" '
                       f'src="data:image/png;base64,{b64encode(data).decode()}" alt="{version} · {escape(title)}"></figure>')
        out.append("</section>")
    pair("Ellen · The price of meddling","ellen","page30")
    pair("Ellen · Calling her sister","ellen","page31")
    pair("Sarah · A chance meeting","sarah","page30")
    pair("Sarah · Standing on her own","sarah","page31")
    pair("Sarah · Ellen calls out","sarah","page32")
    pair("Sarah · Her reply before the party moves","sarah","short")
    pair("Monika · A prayer for her brother","monika","page30")
    out.append('<h2 id="edited">Sarah’s name</h2><p>The fixture temporarily supplies player 02 and the chosen '
               'name during lookup. The two Latin edits use the keyboard renderer. Native edits use their original '
               'glyphs. The eight-character example shares the default Sarah prefix.</p>')
    for key,title in (("latin","Luna"),("wide","Eight wide Latin letters"),
                      ("renamed","Two native characters"),("custom","Eight native characters")):
        pair(title,key,"page32")
    (r.WORK/"camp-rowan-review.html").write_text("\n".join(out)+"\n</html>\n")


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="camp-rowan-",dir=r.WORK))
    parent = hazel_build.build()
    trial = build(parent)
    result = (verify if args.recheck else run_variant)(root,parent,trial)
    gallery(root)
    print(root,result)


if __name__=="__main__":
    main()
