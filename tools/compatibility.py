"""Compare the combined dialogue trial and the playable pilot in isolated sessions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile

from . import batch, core_boot, core_opening, core_room, latest, multibank as mb, regression as r, return_check, savegame
from .remaster import check


def images(build):
    rom,trial,audit = build[:3]
    source,(pilot,*_) = latest.pilot()
    check(rom==source and r.sha(pilot)==audit["pilot"],"Changed pilot")
    return {"japanese":rom,"ending":pilot,"multibank":trial}


def core_cases():
    for core in core_room.CORES:
        for key in (*r.fills(),"wait","prepare","julian","renamed","ride","ending",*core_boot.NATURAL):
            yield core,key


def capture_cores(root,roms,jobs):
    def run(core,key,version):
        seeds = r.fills()
        folder = root/f"{core}-{version}-{key}"
        folder.mkdir()
        r.launch_core(folder,roms[version],core,seeds.get(key,seeds["FF"]),"" if key in seeds else key)
        print(folder.name,flush=True)
    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(run,core,key,version) for core,key in core_cases()
                 for version in ("ending","multibank")]
        for task in tasks:
            task.result()


def saves(root,roms,jobs):
    cases,errors = {},[]
    refs = json.loads((r.TEST/"savegame.json").read_text())
    summary = savegame.run(root,roms,refs,r.launch_core,jobs,cases,errors)
    (root/"saves.json").write_text(json.dumps(dict(sessions=summary,cases=cases),indent=2)+"\n")
    check(not errors,f"Save errors {errors}")


# Additional controller-only paths. The opening driver pins power-on RAM
# and SRAM before execution. No quest, event or inventory overrides.
ROUTES = {"julian":(0,14000),"thomas":(1,7600),"mikhail":(2,6400),"khalid":(3,11500),
          "sarah":(4,7600),"ellen":(5,13600),"monika":(6,7800),
          "wait":(7,10600),"prepare":(7,9460)}


def mesen(root,roms,name,version,*,inventory=False,tavern_hold=None):
    route,last = ROUTES[name]
    image = roms[version]
    folder = root/f"mesen-{version}-{name}"
    folder.mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Power-on fixture changed")
    with tempfile.TemporaryDirectory(dir=folder) as private:
        target = Path(private)/"test.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_ROUTE=str(route),
                   RS_DIALOGUE=name if route==7 else "compat",RS_LAST=str(last),
                   RS_WINDOWS=str(r.TEST/"compatibility.lua"),RS_COMPAT_WINDOWS=str(r.TEST/"windows.lua"),
                   RS_MOVED="1",RS_DIRECTORY="1",RS_BATTLE="1" if name=="ellen" else "0")
        if tavern_hold is not None:
            env["RS_TAVERN_HOLD"]=str(tavern_hold)
        if image[0x2D5FBF:0x2D6000]!=b"\xff"*65:
            env["RS_CAMP_EXTENSION"] = "1"
        if inventory:
            env["RS_INVENTORY_WATCH"] = "1"
        (folder/"window").mkdir()
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=180",target,r.TEST/"opening.lua"],
                           cwd=private,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=210,check=True)
        check(target.read_bytes()==image,"Changed Mesen image")
    print(folder.name,flush=True)


def capture_mesen(root,roms,jobs,*,inventory=False):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(mesen,root,roms,name,version,inventory=inventory) for name in ROUTES
                 for version in ("ending","multibank")]
        for task in tasks:
            task.result()


def directory_reads(rows,numbers):
    """Expected low/high byte reads, including the high byte discarded by AND."""
    ordered = sorted(n for n,a,b in rows)
    for n in numbers:
        base = mb.INDEX+n//8
        yield from (base,base+1)
        index = next((i for i,key in enumerate(ordered) if key>=(n&~7)),len(ordered)-1)
        for i in range(index,len(ordered)):
            pos = mb.TABLE+7*i
            yield from (pos,pos+1)
            if n==ordered[i]:
                yield from (pos+2,pos+3,pos+5,pos+6,pos+4)
            if n<=ordered[i]:
                break


def alder_award(lines,image):
    """Ellen's controller-only Axe/Club gain reads the high part of the Bold font."""
    from . import cartridge, gain_linden
    start=cartridge.TRIAL_MASKS
    expected=[]
    for c in gain_linden.LABELS[1]+" Up!":
        offset=64*batch.CODES[c]
        if offset<44*64:  # Below the ED:DB00 watchpoint
            continue
        check(image[start+offset:start+offset+64]==batch.MASKS[offset:offset+64],"Changed skill mask")
        for y in range(1,15):
            for i in (2,3):
                addr=mb.BUS+start+offset+4*y+i
                expected.append(f"12460 read {addr:06X} E169A2 69A2 0 0")
    frames=[i for i,line in enumerate(lines) if line.startswith("12460 ")]
    check(len(frames)==len(expected)==112 and lines[frames[0]:frames[-1]+1]==expected,
          "Unexpected Axe/Club growth trace")
    return lines[:frames[0]]+lines[frames[-1]+1:]


def storage(folder,build,numbers):
    """Reject accesses outside the active script, selector, font and marker data."""
    from collections import Counter
    from . import cartridge, camp_next
    _,image,audit,_,rows,_ = build
    bounds = {(a>>16,b&65535):a for n,a,b in rows if n not in batch.PILOT}
    pools = {pos>>16:i for i,pos in enumerate(mb.POOLS)}
    directory = []
    counts = Counter()
    mask = 0
    lines = (folder/"storage.tsv").read_text().splitlines()
    if "relay_parent" in audit:
        # The fixed label reader runs exactly once on the profile, before
        # event selection. Match its full trace, including frame and cursor.
        prompt = ("\n".join(lines[:474])+"\n").encode()
        check(r.sha(prompt)=="024e269998ec1c11e112171088f3f2676bf8642a0937d8da8dcb550e086919f7",
              "Unexpected creation prompt trace in "+folder.name)
        counts["confirmation"] = 474
        lines = lines[474:]
    if audit.get("alder")==61327 and folder.name=="mesen-multibank-julian":
        lines=alder_award(lines,image)
        counts["skill_font"]=112
    if audit.get("tavern_steam") and 0x84a in numbers:
        # Pardon and Permit both use capital P in a watched extension of the font.
        start=3942 if folder.name.endswith("-khalid") else 5442
        observed=[line for line in lines if line.endswith(" E937 0 0")]
        expected=[f"{t} read {0xEDDE80+i:06X} {p:06X} E937 0 0"
                  for t,p in ((start,0xFCE64E),(start+6,0xFCE667)) for i in range(64)]
        check(observed==expected and image[0x3ce64d]==image[0x3ce666]==128+batch.CODES["P"] and
              image[0x2dde80:0x2ddec0]==batch.MASKS[58*64:59*64],"Unexpected kitchen glyph reads")
        counts["kitchen_font"]=len(observed)
        lines=[line for line in lines if not line.endswith(" E937 0 0")]
    for line in lines:
        frame,kind,address,cursor,end,selecting,routing = line.split()
        a,p = int(address,16)-mb.BUS,int(cursor,16)-mb.BUS
        limit = int(end,16)
        error = f"Unexpected {kind} at {address} in {folder.name} frame {frame}"
        extended = (audit.get("birch")==61003 and limit==0x6A92
                    and bounds.get((0x2D,limit),p)<p<=mb.POOLS[1])
        if kind=="exec":
            normal = mb.CODE<=a<mb.CODE+audit["dispatch"]-8
            check((normal or (extended and a==camp_next.STUB)) and routing=="1",error)
            if a==camp_next.STUB:
                counts["overflow_calls"] += 1
            counts["instructions"] += 1
            continue
        check(kind=="read",error)
        if selecting=="1":
            directory.append(a)
            counts["lookup"] += 1
            continue
        if routing=="1":
            if extended:
                # The greeting now uses the second overflow bitmap. A cursor
                # points one byte beyond the first byte of its encoded block.
                bit = p-1-camp_next.EXTRA[1][0]
                check(0<=bit<camp_next.EXTRA[1][1],error)
                index = camp_next.BITMAP+(camp_next.EXTRA[0][1]+bit)//8
                if a==index:
                    counts["overflow_reads"] += 1
            else:
                check(p>>16 in pools and 0x6000<=((p-1)&65535)<0x8000,error)
                bit = (p-1)&8191
                index = mb.BITMAP+1024*pools[p>>16]+bit//8
            check(a in (index, mb.CODE+audit["dispatch"]-8+bit%8),error)
            counts["routing"] += 1
            continue
        start = bounds.get((p>>16,limit))
        check(start is not None and start<=p<(p&~65535)+limit,error)
        if cartridge.TRIAL_MASKS+44*64<=a<cartridge.TRIAL_MASKS+len(batch.MASKS):
            # $78 has just advanced past the encoded glyph.
            check(a==cartridge.TRIAL_MASKS+64*(image[p-1]-128)+mask,error)
            mask = (mask+1)%64
            counts["font"] += 1
        else:
            check(a-p in (0,1,3) and a<(p&~65535)+limit,error)
            counts["script"] += 1
    check(directory==list(directory_reads(rows,numbers)),"Wrong directory reads in "+folder.name)
    check(mask==0 and counts["instructions"]>0,"Incomplete compositor trace")
    return dict(counts)


def check_greeting(before,after,seen,markers,start=0xED64DD):
    """Match Mikhail's first camp window, including the live actor and pause."""
    expected = {p for p in markers if start+9<p<start+99}
    check(len(expected)==11 and seen==expected,"Missing or unexpected greeting draws")
    for rows,first,wait in ((before,0xFC251E,0xFC253F),(after,start,start+99)):
        window = [s for s in rows if 6031<=s[0]<=6092]
        check([s[0] for s in window]==[6031,6032,*range(6034,6038),*range(6039,6066),6092],
              "Changed greeting frames")
        check(all(s[3]=="852" for s in window) and all(s[5:8]==("40","01","040E") for s in window[2:]),
              "Wrong greeting window")
        check([s[1:3] for s in window[:6]]==[(first,0x4F),(first+2,0x29),(first+3,0x4A),
              (0x7ED56D,0xA4),(0x7ED56E,0x97),(0x7ED56F,0x87)],"Changed live name")
        check([s[1:3] for s in window[-2:]]==[(wait,0x2C),(wait+1,0x28)],"Changed greeting wait or return")
    check([s[1]+1 for s in after if 6041<=s[0]<=6051]==sorted(expected),"Wrong greeting draw order")


def departure_prefix(steps,seen,shift=0):
    """Mikhail's opening capture stops seven blocks into the new Loanne speech."""
    offsets = (0,4,9,14,19,23,28)
    codes = (0x50,0x51,0x52,0x54,0x54,0x56,0x57)
    start = 0xED6450+shift
    rows = [s for s in steps if s[0]>=6393]
    expected = [(6393+i,start+off,codes[i],"852","00","40","01","040E",f"{i:04X}",
                 "0E" if i else "00") for i,off in enumerate(offsets)]
    draws = {start+off+1 for off in offsets}
    check(rows==expected and draws<=seen,"Changed departure prefix")
    return draws


def sinon_thanks(steps,seen,shift=0):
    """Check the full text, live location lookup, pause and close on Mikhail."""
    columns = ((0x8f,0x93,0x98,0x9d,0xa1,0xa6),(0xab,0xb0,0xb4,0xbb,0xc0,0xc5,0xca,0xcf),
               (0xd2,0xd6,0xdb,0xe0,0xe5))
    addresses = [0xed6300+x for x in (*columns[0],0xaa,*columns[1],0xd1,*columns[2],0xe9)]
    addresses += [0x7ed56d,0x7ed56e,0x7ed56f,0xed63eb,0xed63ee,0xed63f1,0xed63f4,0xed63f7,0xed63f8]
    codes = bytes.fromhex("50535151565624 505256515151535424 50545352533b 8d9aae 4e4e4e4e 2c2a")
    frames = [*range(6245,6270),*range(6271,6276),6302]
    rows = [s for s in steps if 6245<=s[0]<=6302]
    addresses = [a+shift if a>=0xed0000 else a for a in addresses]
    draws = {0xed6301+x+shift for line in columns for x in line}
    check([s[:3] for s in rows]==list(zip(frames,addresses,codes)) and draws<=seen
          and all(s[3:8]==("852","01","00","01","0309") for s in rows),
          "Changed Sinon speech or place")
    return draws


def coup_news(steps,seen):
    """Monika's three live lookups and Mikhail's question in the short opening."""
    blocks = ((6099,0,3,[0xcd,0xd3,0xd7,0xdc,0xe1,0xe6,0xeb,0xf0,0xf5]),
              (6120,1,7,[0xfe,0x103,0x107,0x10c,0x111]),
              (6126,2,0,[0x114,0x118,0x11d,0x122,0x127,0x12c,0x131,0x136,0x13b]),
              (6213,3,0,[0x165,0x169,0x16e,0x173,0x178,0x17c,0x182,0x187]))
    expected = [(6094,0xed62cb,0x4a),(6095,0x7ed56d,0x55),(6096,0x7ed56e,0x21),(6097,0x7ed570,0xed),
                (6108,0xed62f9,0x24),(6109,0xed62fa,0x4a),
                *((6110+i,0x7ed56d+i,c) for i,c in enumerate(bytes.fromhex("cf d9 84 b0 ae"))),
                (6116,0xed62fc,0x4a),(6117,0x7ed56d,0x21),(6118,0x7ed56f,0x21),
                (6125,0xed6313,0x24),(6135,0xed633e,0x2c),(6152,0xed633f,0x2a),
                (6212,0xed6364,0x24),(6221,0xed638c,0x2c),(6242,0xed638d,0x4d)]
    rows = [s for s in steps if 6094<=s[0]<=6152 or 6212<=s[0]<=6242]
    draws = set()
    for first,line,column,offsets in blocks:
        for i,offset in enumerate(offsets):
            frame = first+i
            pos = 0xed6200+offset
            sample = [s for s in rows if s[0]==frame]
            check(len(sample)==1 and sample[0][1]==pos and 0x50<=sample[0][2]<=0x57
                  and sample[0][8]==f"{line:02X}{column+i:02X}","Wrong coup text position")
            draws.add(pos+1)
    codes = bytes.fromhex("54 51 53 53 52 53 54 52 52 51 52 56 56 55 50 54 54 54 55 55 54 55 54 50 52 53 51 51 55 52 51")
    check(draws<=seen and len(rows)==len(expected)+31
          and [s[0] for s in rows]==sorted(s[0] for s in rows)
          and bytes(s[2] for s in rows if s[1]+1 in draws)==codes
          and all(s[3:8]==("852","00","40" if s[0]>=6212 else "00","01","040E") for s in rows)
          and [s[:3] for s in rows if s[1]+1 not in draws]==expected,"Changed coup speech or question")
    return draws


def grove_exchange(steps,seen,shift=0,*,aspen=False):
    """Pin all three pauses, the live lookups and the two scrolls before the escort reply."""
    expected = []
    spacing = {6189:("ED62DD","54"),6190:("ED62E2","54"),6191:("ED62E8","52"),6192:("ED62EC","56")}
    for line in (r.TEST/"grove-reply.tsv").read_text().splitlines():
        frame,pc,code,*rest = line.split()
        if aspen and int(frame) in spacing:
            pc,code = spacing[int(frame)]
        pos = int(pc,16)
        expected.append((int(frame),pos+shift if pos>=0xed0000 else pos,int(code,16),*rest))
    rows = [s for s in steps if 6094<=s[0]<=6242]
    check(rows==expected,"Changed camp exchange on Mikhail's opening")
    draws = {pc+1 for _,pc,code,*_ in rows if 0x50<=code<=0x57 and pc>=0xed0000}
    check(len(draws)==77 and draws<=seen,"Missing translated news or response")
    return draws


def cedar_reward(steps,seen,shift=0):
    """The closing place name still comes from the original four-byte lookup."""
    expected = []
    for line in (r.TEST/"cedar-reward.tsv").read_text().splitlines():
        frame,pc,code,*rest = line.split()
        pos = int(pc,16)
        expected.append((int(frame),pos+shift if pos>=0xed0000 else pos,int(code,16),*rest))
    rows = [s for s in steps if 6303<=s[0]<=6392]
    check(rows==expected,"Changed reward dialogue, timing or place lookup")
    draws = {pc+1 for _,pc,code,*_ in rows if 0x50<=code<=0x57 and pc>=0xed0000}
    check(len(draws)==58 and draws<=seen,"Missing reward draws")
    return draws


def compare_mesen(root,name,build,*,candidate=None):
    from . import multibank_check as mc, sfc
    rom,image,audit,events,rows,markers = build
    old,new = (root/f"mesen-{version}-{name}" for version in ("ending","multibank"))
    if candidate is not None:
        new=candidate/f"mesen-multibank-{name}"
    check((old/"storage.tsv").read_bytes()==b"","Pilot accessed new storage in "+name)
    original = {n:(a,b) for n,_,a,b in sfc.event_ranges(rom)}
    moved = {n:(a,b) for n,a,b in rows}
    def trace(folder):
        log = r.read_trace(folder)
        route,last = ROUTES[name]
        check(log[-1]==(last,"done",str(route)),"Truncated trace "+name)
        selections = []
        for frame,kind,value in log:
            if kind=="event":
                key,bank,lo,hi = value.split()
                n = int(key,16)
                a,b = moved.get(n,original[n]) if folder==new or n in batch.PILOT else original[n]
                if folder==old and n==0x84A and audit.get("tavern_steam"):
                    check((a,b)==(0x3ce400,0x3ce937),"Unexpected revised tavern span")
                    b=0x3ce93d
                check(int(bank+lo,16)==mb.BUS+a and int(hi,16)==b&65535,"Wrong event in "+name)
                selections.append((frame,n))
        return selections,[row for row in log if row[1] in ("choice","outcome","menu","step","fetch")]
    selections,controls = trace(new)
    expected,inputs=trace(old)
    if audit.get("tavern_steam") and name in ("thomas","sarah"):
        # The walking kitchen speech has four additional text dispatches.
        # Only this event may shift. The following 84C starts on time.
        start={"thomas":5530,"sarah":5529}[name]
        check((start,0x84b) in expected,"Wrong original kitchen exit")
        expected=[(t+4,n) if (t,n)==(start,0x84b) else (t,n) for t,n in expected]
    check((selections,controls)==(expected,inputs),"Changed event or pilot controls in "+name)
    check(selections[1][1]==r.FIRST[ROUTES[name][0]],"Wrong protagonist "+name)
    counts = storage(new,build,[n for frame,n in selections])
    before,_ = mc.observe(old,rom,set())
    after,seen = mc.observe(new,image,markers)
    active = {s[1] for s in after}
    times = {}
    for key,event in events.items():
        if "copy" not in event:
            continue
        base = int(audit["events"][key]["start"],16)
        for item in event["passages"]:
            if "payload" in item and base+item["relative"] in active:
                times[str(item["line"])] = mc.compare_item(item,base,before,after,rom,image)
    if audit.get("greeting")==60854 and name=="mikhail":
        # New camp scripts move the earlier windows in event 852.
        shift = -48 if audit.get("maple")==60989 else 0
        if audit.get("willow")==60972:
            shift -= events["852"]["willow"]["growth"]
        if audit.get("birch")==61003:
            shift -= events["852"]["birch"]["growth"]
        prefix = departure_prefix(after,seen,shift) if audit.get("north")==60918 else set()
        reward = cedar_reward(after,seen,shift) if audit.get("cedar")==60902 else set()
        if reward:
            shift -= 210
        thanks = sinon_thanks(after,seen,shift) if audit.get("vale")==60888 else set()
        if audit.get("grove")==60876:
            news = grove_exchange(after,seen,shift,aspen=60876 in audit.get("aspen",()))
        else:
            news = coup_news(after,seen) if audit.get("brook")==60863 else set()
        greeting = seen-prefix-thanks-news-reward
        check_greeting(before,after,greeting,markers,mb.BUS+moved[0x852][0])
        counts["greeting_draws"] = len(greeting)
        if audit.get("birch")==61003:
            check(counts.get("overflow_calls")==counts.get("overflow_reads")==len(greeting),
                  "Missing camp greeting overflow reads")
        if reward:
            counts["reward_draws"] = len(reward)
        if news:
            counts["news_draws"] = len(news)
        if thanks:
            counts["sinon_draws"] = len(thanks)
        if prefix:
            counts["departure_draws"] = len(prefix)
    else:
        check(bool(times)==bool(seen),"Marker coverage disagrees with dialogue in "+name)
    return dict(storage=counts,events=len(selections),markers=len(seen),timing=times)


def verify_saves(root,roms):
    """Re-read every slot, frame and screenshot, including every transferred seed."""
    report = json.loads((root/"saves.json").read_text())
    refs = json.loads((r.TEST/"savegame.json").read_text())
    writes = {f"{core}-save-{version}" for core in core_room.CORES for version in roms}
    loads = {f"{reader}-load-{writer}-{src}-{dst}":f"{writer}-save-{src}"
             for reader,writer,src,dst in savegame.combined_loads("multibank","ending")}
    check(set(report["sessions"]["writes"])==writes and set(report["sessions"]["reads"])==loads.keys()
          and report["cases"].keys()==writes|loads.keys(),"Incomplete save matrix")
    screens = 0
    for key,case in report["cases"].items():
        core,route,*_,version = key.split("-")
        source = loads.get(key)
        folder = root/key
        worker = json.loads((folder/"core.json").read_text())
        initial,final = ((folder/f"{name}.srm").read_bytes() for name in ("initial","final"))
        check("error" not in case and case["rom"]==r.sha(roms[version])
              and (case["sram"],case["final_sram"])==(r.sha(initial),r.sha(final)),"Wrong save identity")
        if source:
            check(case["source"]==source and initial==(root/source/"final.srm").read_bytes(),"Wrong reload seed")
        writer = source.split("-")[0] if source else core
        jp = version=="japanese"
        savegame.verify_state(worker,core,"japanese" if jp else "english",route)
        savegame.verify_bytes(initial,final,route,refs[writer]["save"]["sram"],
                              worker["sram"] if not source and core!="bsnes" else None)
        screens += savegame.verify_screens(folder,worker["captures"],refs[core][route],"japanese" if jp else "bold")
    return dict(writes=len(writes),reloads=len(loads),screens=screens)


def cursor_map(build):
    rom,image,report,events,*_ = build
    moved = {}
    for key,event in events.items():
        if "copy" in event:
            edits = [item for item in event["passages"] if "payload" in item]
            moved[key],_ = return_check.mapping(rom,int(key,16),edits,report["events"][key])
    return moved


def compare_state(a,b,report,moved):
    """Normalize only known original instruction boundaries in relocated scripts."""
    check(a.keys()==b.keys(),"Different sample frames")
    for tick,old in a.items():
        expected = dict(old)
        key = old["event"]
        pc = int(old["pc"],16)
        if key in moved and pc in moved[key]:
            expected["pc"] = f"{moved[key][pc]:06X}"
            if "end" in old:
                expected["end"] = report["events"][key]["end"][2:]
        check(b[tick]==expected,f"Changed core state at {tick}, expected {expected}, observed {b[tick]}")


def find_ink(path,core,item):
    """Find the complete expected white text at one and only one screen position."""
    from PIL import Image
    from . import latin
    with Image.open(path) as shot:
        rgb = core_room.pixels(shot,core)
    white = {i for i in range(256*224) if rgb[3*i:3*i+3]==b"\x1f"*3}
    ink = {(y+16*i)*256+x for i,row in enumerate(item["rows"])
           for x,y in latin.compose(row["text"],batch.FONT)[0]}
    first = min(ink)
    width = (6 if item["width"]==7 else item["width"])*16
    height = item["height"]*16
    hits = []
    for pixel in white:
        origin = pixel-first
        y,x = divmod(origin,256)
        if x+width>256 or y<0 or y+height>224 or not all(origin+i in white for i in ink):
            continue
        found = {i-origin for i in white if x<=i%256<x+width and y<=i//256<y+height}
        if found==ink:
            hits.append((x,y,len(ink)))
    check(len(hits)==1,f"Expected one exact Bold rendering on {core} line {item['line']}, found {hits}")
    return hits[0]


def core_pair(root,core,key,build,moved,*,candidate=None):
    old,new = [root/f"{core}-{version}-{key}" for version in ("ending","multibank")]
    if candidate is not None:
        new=candidate/f"{core}-multibank-{key}"
    a,b = [json.loads((f/"core.json").read_text()) for f in (old,new)]
    check(a["route"]==("" if key in r.fills() else key),"Wrong core route")
    if key in core_room.ROUTES:
        core_room.verify(a,core,key)
    if key in core_opening.ROUTES:
        core_opening.verify(a,core,key)
    states = a.pop("state"),b.pop("state")
    check(a==b,"Core replay metadata changed")
    frames = a["captures"]
    shots = set(frames.values())
    check(all({p.stem for p in folder.glob("*.png")}==shots for folder in (old,new)),
          "Incorrect screenshot inventory")
    result = dict(core=a["core"],version=a["version"],frames=a["frames"],screens=len(shots))
    if build[2].get("tavern_steam") and core!="bsnes":
        # After Steam's invitation omits Julian, the idle scratch name holds
        # Myules until the next lookup. The saved player name remains intact.
        if key=="field-julian":
            for tick in (("6148","6296") if core=="snes9x" else ("6118","6266")):
                state=states[0][tick]
                check(state["event"]=="84C" and state["name"]=="A6A982AE00000000",
                      "Unexpected original pilot buffer")
                state["name"]="A1B5AA8E00000000"
        elif key=="ride":
            for tick in ("5192","5200"):
                state=states[0][tick]
                check(state["event"]=="84A" and state["end"]=="E93D","Unexpected ride ending")
                state["end"]="E937"
    compare_state(*states,build[2],moved)
    if key not in core_boot.NATURAL:
        for name in shots:
            check((old/(name+".png")).read_bytes()==(new/(name+".png")).read_bytes(),
                  f"Pilot pixels changed in {core} {key} {name}")
        return result
    check(frames=={str(k):v for k,v in core_boot.natural_shots(key,core).items()},"Changed field schedule")
    passages = {str(item["line"]):(event_id,item) for event_id,event in build[3].items() if "copy" in event
                for item in event["passages"] if "payload" in item}
    check(set(states[0])==(set() if core=="bsnes" else set(frames)),"Missing field samples")
    result["lines"] = {}
    for tick,line in frames.items():
        number,item = passages[line]
        if core!="bsnes":
            state = states[0][tick]
            stop = mb.BUS+int(item["stop"],16)
            check(state["event"]==number and stop<=int(state["pc"],16)<=stop+3,
                  "Wrong speech or pause on line "+line)
        shot = new/(line+".png")
        check(shot.read_bytes()!=(old/shot.name).read_bytes(),"Missing translation "+line)
        result["lines"][line] = find_ink(shot,core,item)
    return result


def gallery(root,cases,events):
    from base64 import b64encode
    from html import escape
    rows = {str(item["line"]):item["rows"] for event in events.values() if "copy" in event
            for item in event["passages"] if "payload" in item}
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>On the original maps · Romancing SaGa 3</title><style>
body{background:#101819;color:#edf3ec;font:17px/1.5 system-ui;margin:3em auto;padding:0 1em;max-width:1056px}
h1,h2,summary span{color:#ffdc97}h1{font:2.4em Georgia,serif;margin:.3em 0}
small,figcaption{color:#b9d6ca}p{max-width:76ch}summary,button{cursor:pointer}
button{color:inherit;font:inherit;background:#253c3b;border:1px solid #4c6965;border-radius:6px;padding:.3em .7em}
button[aria-pressed=true]{background:#ffdc97;color:#101819}
details{border-top:1px solid #40524f;padding:.9em 0}
section{display:grid;grid-template-columns:1fr 1fr;gap:1.2em}
figure{margin:.8em 0}img{display:block;width:100%;aspect-ratio:8/7;image-rendering:pixelated;margin-top:.5em}
@media(max-width:640px){section{grid-template-columns:1fr}body{margin:1em auto}}
</style><body><small>ROMANCING SaGa 3 · ORIGINAL MAPS · CONTROLLER REPLAYS</small>
<h1>Beyond the pilot</h1>
<p>These 19 lines play on their original maps after starting a new game. Both versions
use the same inputs. The four-event pilot shows these lines in Japanese. The 52-event preview
uses the official English text. The captures contain opening spoilers.</p>
<p>Choose a core to compare its own two recordings. The checker matched every white letter
against the Bold font on all three cores. Moving backgrounds can vary.</p>"""]
    for i,title in enumerate(("bsnes","bsnes2014 Accuracy","Snes9x")):
        html.append(f'<button aria-pressed="{str(i==0).lower()}" onclick="choose({i})">{title}</button> ')
    for key,shots in core_boot.NATURAL.items():
        hero = key.split("-")[1].title()
        html.append(f"<h2>{hero}</h2>")
        for i,line in enumerate(shots.values()):
            text = escape(" ".join(row["text"] for row in rows[line]))
            html.append(f'<details{" open" if i==0 else ""}><summary><span>{line}</span> · {text}</summary>')
            for j,core in enumerate(core_room.CORES):
                x,y,n = cases[core+"-"+key]["lines"][line]
                frame = next(f for f,label in core_boot.natural_shots(key,core).items() if label==line)
                html.append(f'<div data-core="{j}"{"" if not j else " hidden"}><section>')
                for version,title in (("ending","Four-event pilot"),("multibank","52-event preview")):
                    path = root/f"{core}-{version}-{key}"/(line+".png")
                    image = b64encode(path.read_bytes()).decode()
                    html.append(f'<figure><figcaption>{title}</figcaption><img alt="{hero} · {title} · {line}" '
                                f'src="data:image/png;base64,{image}"></figure>')
                html.append(f'</section><small>Frame {frame} · Text origin ({x}, {y}) · {n} verified foreground pixels</small></div>')
            html.append("</details>")
    html.append("""<script>function choose(index){
document.querySelectorAll('[data-core]').forEach(d=>d.hidden=Number(d.dataset.core)!==index);
document.querySelectorAll('button').forEach((button,i)=>button.setAttribute('aria-pressed',i===index));
}</script></body></html>""")
    (r.WORK/"compatibility.html").write_text("\n".join(html),encoding="utf-8")


def compare(root,build,roms):
    saves_report = verify_saves(root,roms)
    moved = cursor_map(build)
    cores = {core+"-"+key:core_pair(root,core,key,build,moved) for core,key in core_cases()}
    scenes = {key:compare_mesen(root,key,build) for key in ROUTES}
    unique = {line for case in scenes.values() for line in case["timing"]}
    check(unique=={line for shots in core_boot.NATURAL.values() for line in shots.values()},
          "Mesen and libretro dialogue coverage differ")
    check(len(cores)==39 and len(unique)==19 and len(scenes)==9,"Missing replay pairs")
    return dict(images={k:r.sha(v) for k,v in roms.items()},saves=saves_report,cores=cores,
                mesen=scenes,lines=len(unique),passed=True)


def verify(root,build,roms):
    report = compare(root,build,roms)
    gallery(root,report["cores"],build[3])
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    print("PASS 9 Mesen pairs, 39 libretro pairs and 36 save sessions. Open work/compatibility.html")
    return report


def preview(build,verified_routes):
    """Export an explicitly separate preview after both sets of replay checks."""
    rom,image,audit = build[:3]
    pins = json.loads((r.TEST/"multibank.json").read_text())
    check(verified_routes.get("passed") and verified_routes.get("image")==r.sha(image)
          and all(verified_routes.get(k)==v for k,v in pins.items()),"Missing dialogue replay evidence")
    dest = latest.DEST.parent/"preview-52"
    dest.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        latest.export(rom,image,audit,tmp)
        for src,name in ((latest.PATCH,"RS3-JP-v1.1-to-English-52.ips"),(latest.ROM,"RS3-English-52.sfc")):
            os.replace(Path(tmp)/src,dest/name)
    print(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",type=Path,metavar="DIALOGUE_RUN",
                        help="Export a separate private ROM/IPS using a verified multibank_check run")
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive job count")
    build = mb.build()
    roms = images(build)
    root = args.recheck or Path(tempfile.mkdtemp(dir=r.WORK,prefix="compat-"))
    print(root,flush=True)
    if not args.recheck:
        saves(root,roms,args.jobs)
        capture_cores(root,roms,args.jobs)
        capture_mesen(root,roms,args.jobs)
    verify(root,build,roms)
    if args.preview:
        preview(build,json.loads((args.preview/"results.json").read_text()))


if __name__=="__main__":
    main()
