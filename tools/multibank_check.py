"""Exercise event selection, marker routing and multi-bank dialogue in Mesen."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile

from . import after_call_check, cartridge, linked_check, multibank as mb, regression as r, selector_probe
from . import batch, combined, longer_check, opening_english, return_check, windows
from .remaster import check


def marker_probe(folder,image,markers,*,expanded=False):
    folder.mkdir()
    # Native mode, DBR=7E, 16-bit indices, SP=1FFF. Enter the actual font hook.
    # Stop at the two compositor entries and repeat with another post-fetch PC.
    copy = bytearray(image)
    copy[0xFF00:0xFF04] = bytes.fromhex("5C 00 1C C0")
    if expanded:
        copy[0x40FF00:0x40FF04] = copy[0xFF00:0xFF04]
    init = bytes.fromhex("78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A A2 5A A5 A0 A5 5A 4C 20 1C")
    copy[0x1C00:0x1C00+len(init)] = init
    copy[0x1C20:0x1C26] = bytes.fromhex("E2 20 5C F7 1F FF")
    for pos in (mb.LATIN,cartridge.EXCHANGE_CODE):
        copy[pos:pos+4] = bytes.fromhex("5C 20 1C C0")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"markers.sfc"
        target.write_bytes(copy)
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=60",target,r.TEST/("event_bank.lua" if expanded else "markers.lua")],
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)),cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=75)
    if not expanded:
        return verify_marker_log(folder,markers)


def verify_marker_log(folder,markers):
    expected = bytes(49 if p+mb.BUS+1 in markers else 48
                     for base in mb.POOLS for p in range(base,base+mb.SIZE))
    actual = (folder/"routes.bin").read_bytes()
    check(actual==expected+b"0"*(2*mb.SIZE+6),"Wrong CPU marker routing")
    return dict(cursors=len(expected),english=actual.count(b"1"),negative_controls=len(actual)-len(expected))


def routes(report):
    """One recording per event, except the 636 to 637 handoff and two extra jumps."""
    longer = json.loads((r.TEST/"longer.json").read_text())["scenes"]
    special = {
        "4AB":dict(fixture="rescue"), "4AC":dict(fixture="trio",return_event=0x4AB),
        "40D":dict(fixture="arrest",extended_last=12100), "5C5":dict(fixture="missing",party_last=9700),
        "4E3":dict(fixture="0",last=8530), "AF3":dict(fixture="masquerade",last=9720),
    }
    deep = {"84C":18500,"49F":9400,"631":9500}
    for key in report["events"]:
        if int(key,16) in batch.PILOT or key=="637":
            continue
        opts = dict(return_event=int(key,16))
        if key in deep:
            tag = "deep"
            opts.update(fixture="passages",last=deep[key])
        elif key=="852":
            tag = "deep"
            opts.update(fixture="english",grant_last=16500)
        elif key in ("4B5","531"):
            tag = "later"
            opts.update(fixture="later",last=9260)
        elif key in after_call_check.LAST and key!="A22":
            tag = "follow"
            opts.update(fixture=tag,last=after_call_check.LAST[key])
        elif key in longer:
            tag = "passages"
            last = 3500 if key=="840" else max(v["close"] for v in longer[key].values())+12
            if key=="722" and report.get("alder")==61327:
                # The old 8994 cutoff can interrupt the last draw before the pause.
                last=9120
            opts.update(fixture=tag,last=last)
        else:
            tag = "extra"
            opts.update(special.get(key,dict(fixture="passages",last=11300)))
        yield tag+key,opts
    for name in ("fifth","sixth"):
        yield name,dict(fixture=name,return_event=0x859,grant_last=8100)


def observe(folder,image,markers,*,escort_scroll=False,escort_cursor=0xED65CB):
    """Match each actual English draw to the return cursor past its letter bytes."""
    rows = [line.split() for line in (folder/"windows.tsv").read_text().splitlines()]
    steps = []
    visits = set()
    for index,row in enumerate(rows):
        frame,event,kind,addr,code,*state = row
        pos = int(addr,16)
        if kind=="step":
            steps.append((int(frame),pos,int(code,16),event,*state))
        if kind!="glyph" or pos not in markers:
            continue
        end = pos
        while 128<=image[end-mb.BUS]<128+len(batch.FONT):
            end += 1
        returned = frame
        if escort_scroll and pos==escort_cursor:
            # The 14th block fills the row and the original game scrolls.
            check(pos not in visits and rows[index-1:index+2]==[
                f"9943 852 step {pos-1:06X} 55 00 40 01 040E 030D 0E".split(),
                f"9943 852 glyph {pos:06X} 8A 00 40 01 040E 030D 0E".split(),
                f"9945 852 return {pos+3:06X} 50 00 40 01 040E 0300 00".split()],
                "Changed escort scroll")
            returned = "9945"
        check(end>pos and rows[index-1][:4]==[frame,event,"step",f"{pos-1:06X}"]
              and rows[index+1][:4]==[returned,event,"return",f"{end:06X}"],
              f"Wrong English glyph return at {addr} in {folder.name}")
        visits.add(pos)
    check(not escort_scroll or escort_cursor in visits,"Missing escort scroll")
    return steps,visits


def passage(steps,item,start,data,english):
    end = start+len(data)
    positions = (return_check.dispatches(data) if english else windows.decode(data,0,len(data)))
    expected = [(start+i,data[i]) for i in positions]
    label = f"{item['line']} at {start:06X}"
    first = next((i for i,row in enumerate(steps) if row[1]==start and row[6]=="01"),None)
    check(first is not None,"No open window for "+label)
    pause = first+len(expected)
    check([row[1:3] for row in steps[first:pause]]==expected,"Wrong dispatches for "+label)
    check(steps[first][-2:]==("0000","00"),"Wrong initial cursor for "+label)
    dims = (f"{64*item['slot']:02X}","01",f"{item['height']:02X}{item['width']:02X}")
    check(all(row[5:8]==dims for row in steps[first:pause+1]),"Changed window for "+label)
    wait = steps[pause]
    check(wait[1]==end and wait[2] in (0x2B,0x2C),"Missing wait for "+label)
    close = pause+1
    if wait[2]==0x2B and steps[close][2]==0x2C:
        close += 1
    if item["line"]==61099:
        check(wait[2]==0x2C and steps[close][1:3]==(end+1,0x4F) and
              steps[close+1][1:3]==(end+3,0x3B),"Wrong clear or name after "+label)
    else:
        check(steps[close][1:3]==(end+close-pause+int(wait[2]==0x2B),0x2A),"Wrong close for "+label)
    return steps[first][0],wait[0],steps[close][0],steps[first][3]


def compare_item(item,base,jp,en,rom,image,*,guard=False):
    a,b = (int(item[k],16) for k in ("offset","stop"))
    start = base+item["relative"]
    payload = bytes.fromhex(item["payload"])
    check(image[start-mb.BUS:start-mb.BUS+len(payload)]==payload,"Bad installed payload")
    before = passage(jp,item,mb.BUS+a,rom[a:b],False)
    after = passage(en,item,start,payload,True)
    # The live Monika line adds two draws immediately before 61192.
    delay = 2 if guard and item["line"]==61192 else 0
    check(before[0]+delay==after[0] and before[2:]==after[2:],
          f"Changed timing or retained ID for {item['line']} {before} {after}")
    return dict(start=after[0],jp=before[1],en=after[1],close=after[2],retained=after[3])


def check_screen(folder,key,item,pin,*,guard=False):
    line = item["line"]
    path = folder/pin["en_page"]
    check(path.with_suffix(".png").is_file(),"Missing capture "+str(line))
    if "en_tiles" in pin:
        check(r.sha(path.with_suffix(".bin").read_bytes())==pin["en_tiles"],"Changed tiles "+str(line))
        return
    lines = tuple(row["text"] for row in item["rows"])
    page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
    if key!="840" and "wait" not in item:
        data = path.with_suffix(".bin").read_bytes()
        blocks = tuple((batch.width(text)+15)//16 for text in lines)
        starts = (11,15,23) if guard else (9,13,21)
        tick = opening_english.verify_tiles(data,page,blocks,slots=item["width"],height=item["height"],
                                           starts=starts if line==61192 else None,transparent=line==39513)
        check(tick==pin["en"]+12,"Stale screenshot")
    if line not in longer_check.OFFSCREEN:
        width = 6 if item["width"]==7 else item["width"]
        longer_check.verify_ink(path.with_suffix(".png"),item,page,*longer_check.ORIGINS[line],width)


# Source, destination, frame of selection, frame of the matching pop (or jump).
TRANSFERS = {
    "extra4AC":("4AB","4AC",9659,None), "follow54E":("54E","554",13485,None),
    "deep852":("852","853",13809,15288), "passages859":("859","85A",7993,10601),
    "fifth":("859","85A",7887,None), "sixth":("859","85A",7888,None),
}


def transfer(name,folder,locations):
    source,target,frame,returned = TRANSFERS[name]
    a,b = locations[source]
    start,end = locations[target]
    rows = list(linked_check.records(folder))
    index = next(i for i,row in enumerate(rows) if row[1:4]==("step",int(target,16),start))
    parent,child = rows[index-1:index+1]
    check(parent[:2]==(frame,"step") and a<=parent[3]<b and parent[4:6]==(b&65535,0)
          and child[4:6]==(end&65535,int(returned is not None)),"Wrong parent or depth in "+name)
    if returned is not None:
        from .after_call_routes import check_return
        saved = (parent[3]+2,b&65535)
        check(child[6:8]==saved,"Wrong saved cursor in "+name)
        check_return(rows,returned,int(target,16),*saved)
    else:
        check(child[6:8]==parent[6:8],"Jump overwrote return slot in "+name)


def references():
    result = {}
    for file in ("after-call","longer"):
        for key,lines in json.loads((r.TEST/(file+".json")).read_text())["scenes"].items():
            result.setdefault(key,{}).update(lines)
    return result


def verify(root,build):
    from . import sfc
    rom,image,audit,events,rows,markers = build
    locations = {f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,a,b in rows}
    original = {f"{n:03X}":(a+mb.BUS,b+mb.BUS) for n,_,a,b in sfc.event_ranges(rom)}
    pins = references()
    visits = set()
    times = {}
    screens = 0
    for name,options in routes(audit):
        jp,en = root/("jp-"+name),root/name
        before,after = (r.read_trace(folder) for folder in (jp,en))
        check(before[-1]==after[-1] and after[-1][1]=="done","Incomplete replay "+name)
        def history(trace):
            return [(frame,value.split()[0]) for frame,kind,value in trace if kind=="event"]
        check(history(before)==history(after),"Changed event order or timing in "+name)
        for frame,kind,value in after:
            if kind=="event":
                key,bank,low,high = value.split()
                start,limit = locations.get(key,original[key])
                check(int(bank+low,16)==start and int(high,16)==limit&65535,"Wrong destination "+key)
        if name in TRANSFERS:
            transfer(name,jp,original)
            transfer(name,en,locations)
        if name in ("fifth","sixth","deep852"):
            tags = {"capped","full","initial","earned","before","after"}
            bags = [[row for row in trace if row[1] in tags] for trace in (before,after)]
            check(bags[0] and bags[0]==bags[1],"Changed bag state in "+name)
        escort_cursor = 0xED659B if audit.get("maple")==60989 else 0xED65CB
        if audit.get("willow")==60972:
            escort_cursor -= events["852"]["willow"]["growth"]
        if audit.get("birch")==61003:
            escort_cursor -= events["852"]["birch"]["growth"]
        steps,seen = observe(en,image,markers,escort_scroll=name=="deep852" and audit.get("escort")==60937,
                             escort_cursor=escort_cursor)
        visits.update(seen)
        if name in ("fifth","sixth"):
            continue
        japanese,_ = observe(jp,rom,set())
        for key in (("636","637") if name=="follow636" else (name[-3:],)):
            for item in events[key]["passages"]:
                if "payload" not in item:
                    continue
                line = str(item["line"])
                check(line not in times,"Duplicate line "+line)
                guard = audit.get("guard")==61185 and key=="853" and line=="61192"
                timing = compare_item(item,locations[key][0],japanese,steps,rom,image,guard=guard)
                pin = pins.get(key,{}).get(line)
                if pin:
                    if guard:
                        pin = dict(pin,start=8050,en=8066)
                    check(timing.items()<=pin.items(),"Changed reference timing for "+line)
                    check_screen(en,key,item,pin,guard=guard)
                    screens += 1
                times[line] = dict(event=key,route=name,**timing)
    if audit.get("rowan")==61373:
        # Direct dispatch only reaches the first name depth. The final
        # punctuation is rendered by 852 → 853 → 855/856, one level deeper.
        from . import rowan_expansion
        visits.update(rowan_expansion.punctuation(root.parent/"camp",build,visits,r.sha(image)))
    expected = 99 if audit.get("camp")==61099 else 98
    check(visits==markers and len(times)==expected and screens==45,"Incomplete combined coverage")
    return dict(scenes=times,screen_checks=screens,visited=len(visits))


def capture(root,build,jobs):
    rom,image,report,events,rows,markers = build
    selection = selector_probe.sweep(root/"selector",r.MESEN,rom,image,rows,mb.TABLE)
    routing = marker_probe(root/"markers",image,markers)
    print(selection,routing,flush=True)
    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(linked_check.replay,root,tag+name,data,**opts)
                 for name,opts in routes(report) for tag,data in (("jp-",rom),("",image))]
        for task in tasks:
            task.result()


def gallery(root,build,times):
    from base64 import b64encode
    from html import escape
    pins = references()
    body = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Combined dialogue · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#edf3ec;font:17px/1.5 system-ui;max-width:1024px;margin:3em auto;padding:0 1em}
h1,summary span,em{color:#ffdc97}h1{font:2.3em Georgia,serif;margin:.3em 0}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}figure{margin:.5em 0}
img,svg{display:block;width:100%;image-rendering:pixelated;margin-top:.5em}svg{background:#242424}
p{max-width:76ch}small,figcaption{color:#b9d6ca}summary{cursor:pointer}
details{border-top:1px solid #40524f;padding:.8em 0}em{font-size:.85em;font-style:normal}
label{display:inline-block;margin:0 1em 1em 0}input{accent-color:#ffdc97}
@media(max-width:680px){section{grid-template-columns:1fr}body{margin:1em auto}}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM · MESEN</small>
<h1>98 passages on one cartridge</h1>
<p>Each window opened and closed on the same frames as the Japanese original with these inputs.
The highlighted lines spent more time drawing text before the wait. Review their reading time,
especially in scenes that advance automatically.</p>
<p>The castle runs at startup. Other events start from a test room with controlled flags.
Backgrounds and actors can differ from the original locations. Some windows extend beyond this camera.
Frames below come from the paired replays. A line without a matched capture shows timing only.</p>
<label><input type="checkbox" id="delay"> Show slower draws only</label>
<label><input type="checkbox" id="shots"> Show screenshot pairs only</label>"""]
    count = 0
    for line,info in sorted(times.items(),key=lambda row:(row[1]["event"],int(row[0]))):
        key = info["event"]
        event = build[3][key]
        item, = [item for item in event["passages"] if "payload" in item and str(item["line"])==line]
        label = escape(" ".join(row["text"] for row in item["rows"]))
        pin = pins.get(key,{}).get(line)
        pair = []
        for lang,title in (("jp","Japanese"),("en","Combined trial")):
            folder = root/(("jp-" if lang=="jp" else "")+info["route"])
            if pin:
                path = folder/(pin[lang+"_page"]+".png")
            else:
                tick = info[lang]+12
                paths = [p for p in folder.glob("page*.bin")
                         if int.from_bytes(p.read_bytes()[:2],"little")==tick and tick<info["close"]]
                if len(paths)!=1:
                    break
                path = paths[0].with_suffix(".png")
            png = b64encode(path.read_bytes()).decode()
            layer = return_check.tile_view(path.with_suffix(".bin")) if key=="A16" else ""
            pair.append(f'<figure><figcaption>{title} · wait on frame {info[lang]}</figcaption>'
                        f'<img src="data:image/png;base64,{png}" alt="{title}, line {line}">{layer}</figure>')
        delay = info["en"]-info["jp"]
        note = f" · <em>+{delay} frame{'s' if delay!=1 else ''}</em>" if delay else ""
        expanded = " open" if line=="42461" else ""
        body.append(f'<details data-delay="{int(bool(delay))}" data-shots="{int(len(pair)==2)}"{expanded}>'
                    f'<summary><span>{key} · {line}</span> · {label}{note}</summary>')
        if len(pair)==2:
            count += 1
            if key=="A16":
                body.append("<p>The first row lies above the camera. The lower panels show the complete text layer.</p>")
            body.append("<section>"+"".join(pair)+"</section>")
        body.append(f'<small>First draw {info["start"]} · Wait {info["jp"]} (JP) / {info["en"]} (EN) · '
                    f'Both close {info["close"]} · Script bank {build[2]["events"][key]["start"][:2]}</small></details>')
    body.append("""<script>
const filters = [...document.querySelectorAll('input')];
function update(){for(const row of document.querySelectorAll('details')){
 row.hidden=filters.some(box=>box.checked && row.dataset[box.id]==='0');
}}
filters.forEach(box=>box.addEventListener('change',update));update();
</script></body></html>""")
    (r.WORK/"multibank-review.html").write_text("\n".join(body),encoding="utf-8")
    return count


def finish(root,build):
    rom,image,audit,events,rows,markers = build
    selection = selector_probe.verify(rom,rows,(root/"selector/lookups.tsv").read_text())
    routing = verify_marker_log(root/"markers",markers)
    results = dict(image=r.sha(image),**verify(root,build))
    check(results==json.loads((r.TEST/"multibank.json").read_text()),"Changed combined replay")
    pairs = gallery(root,build,results["scenes"])
    (root/"results.json").write_text(json.dumps(dict(passed=True,selection=selection,routing=routing,
                                                      screenshot_pairs=pairs,**results),indent=2)+"\n")
    print(f"PASS 98 lines, 49 paired routes, {pairs} screenshot pairs. Open work/multibank-review.html")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    check(args.jobs>0,"Expected positive job count")
    build = mb.build()
    root = args.recheck or Path(tempfile.mkdtemp(dir=r.WORK,prefix="multi-"))
    print(root,flush=True)
    if not args.recheck:
        capture(root,build,args.jobs)
    finish(root,build)


if __name__=="__main__":
    main()
