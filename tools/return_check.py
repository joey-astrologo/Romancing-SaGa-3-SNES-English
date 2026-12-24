"""Check address-selected English after returning from a different event."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace

from . import alphabet_check, batch, cartridge, linked_check, opening_relocation as move
from . import regression as r, relocation, sfc, window_batch, window_check, windows
from .remaster import check


def trial(rom,source,event,*,menu=False):
    """Relocate one event with a table covering only its compiled text."""
    edits = [dict(item) for item in event["passages"] if "payload" in item]
    ops = windows.decode(rom,source.START,source.END,inherited=source.EVENT in windows.MENU_PARENTS,
                         returns_menu=source.EVENT==0x95F)
    blob = window_batch.assemble(rom,ops,edits)
    check(blob==bytes.fromhex(event["copy"]),"Changed event copy")
    start = relocation.BUS+move.START
    spans = []
    terminators = (0x24,0x27,0x2C) if menu else (0x2A,0x2B,0x2C)
    if source.EVENT==0xB1B:
        terminators = (0x2B,0x39)
    for item in edits:
        pos = item["relative"]
        payload = bytes.fromhex(item["payload"])
        end = pos+len(payload)
        check(0x50<=payload[0]<0x60 and end<len(blob) and blob[end] in terminators,
              "Missing text marker or terminator")
        spans.append((start+pos,start+end))
    args = (start,start+len(blob),spans)
    table = cartridge.span_table(*args)
    code = cartridge.assemble(script_ranges=args)
    image,info = window_check.install_trial(rom,source,blob,code,batch.FONT,table)
    info["ranges"] = spans
    moved,markers = mapping(rom,source.EVENT,edits,info)
    for item,(first,stop) in zip(edits,spans):
        original = (relocation.BUS+int(item[k],16) for k in ("offset","stop"))
        check(tuple(moved[p] for p in original)==(first,stop) and first+1 in markers,
              "Invalid marker range")
    return image,info


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = window_batch.scan(db,rom,exact_timing=True)
    bounds = {e:(a,b) for e,_,a,b in sfc.event_ranges(rom)}
    images = {}
    trials = {}
    for key,event in report["events"].items():
        if key!="AF3" and not any(item.get("after_call") for item in event["passages"]):
            continue
        number = int(key,16)
        a,b = bounds[number]
        source = SimpleNamespace(EVENT=number,START=a,END=b,DIGEST=r.sha(rom[a:b]))
        image,info = trial(rom,source,event)
        trials[number] = info
        if number in (0x4E3,0x631,0xAF3):
            images[number] = image
    return rom,images,trials,report


CASES = {"direct":(0x4E3,"0"),"redirect":(0x4E3,"3"),"robin":(0x631,"crew"),
         "names":(0xAF3,"masquerade")}


def capture(root,rom,images,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for case,(number,variant) in CASES.items():
            for lang,image in (("jp",rom),("en",images[number])):
                tasks.append(pool.submit(linked_check.replay,root,lang+"-"+case,image,fixture=variant,
                                         return_event=None if case=="names" else number))
        for task in tasks:
            task.result()


# Expected retained ID, changed pages and last interpreter observation.
EXPECTED = {
    "direct":(0x4E5,(4,),(8458,"done")),
    "redirect":(0x4E4,(4,),(8458,"done")),
    "robin":(0xB4C,(3,7),(9398,"done")),
    "names":(0xAF3,(2,),(9545,"pop")),
}


def dispatches(data):
    """Walk executable blocks, excluding the marker skipped by each padding command."""
    pos = 0
    while pos<len(data):
        yield pos
        if data[pos]==0x24:
            pos += 1
        elif data[pos:pos+3]==b"\x4e\x01\x50":
            pos += 3
        else:
            check(0x50<=data[pos]<=0x5F,"Invalid block marker")
            pos += 1
            first = pos
            while pos<len(data) and 128<=data[pos]<128+len(batch.FONT):
                pos += 1
            check(pos>first,"Empty block")


def mapping(rom,number,items,info):
    """Pair original dispatch addresses with translated ones, including the end pointer."""
    bus = relocation.BUS
    a,b = next((a,b) for e,_,a,b in sfc.event_ranges(rom) if e==number)
    ops = windows.decode(rom,a,b,inherited=number in windows.MENU_PARENTS,returns_menu=number==0x95F)
    start,limit = (int(info[k],16) for k in ("start","end"))
    moved = {}
    markers = set()
    cursor = start
    changes = {int(p["offset"],16):p for p in items}
    pc = a
    while pc<b:
        if pc not in changes:
            moved[bus+pc] = cursor
            cursor += ops[pc].end-pc
            pc = ops[pc].end
            continue
        item = changes[pc]
        data = bytes.fromhex(item["payload"])
        # Keep all extra marker addresses, but only map actual Japanese PCs.
        stop = int(item["stop"],16)
        additional = 0
        for offset in dispatches(data):
            if 0x50<=data[offset]<=0x5F:
                markers.add(cursor+offset+1)
            if pc<stop:
                moved[bus+pc] = cursor+offset
                pc = ops[pc].end
            else:
                additional += 1
        expected = item["extra"]+item["padding"] if "extra" in item else 0
        check(pc==stop and additional==expected,"Changed speech dispatch count")
        cursor += len(data)
    check(cursor==limit,"Changed event length")
    moved[bus+b] = limit
    return moved,markers


def routes(folder,markers,retained):
    """Match every glyph hook against actual visits to the stock renderer."""
    stock = []
    names = []
    seen = []
    for row in (folder/"windows.tsv").read_text().splitlines():
        frame,event,kind,address,*_ = row.split()
        if int(frame)<7861 or kind!="glyph":
            continue
        addr = int(address,16)
        if addr in markers:
            expected = retained[addr] if isinstance(retained,dict) else retained
            check(int(event,16)==expected,"Unexpected event ID at English block")
            seen.append(addr)
        else:
            stock.append(f"{frame} {address}")
            if addr>>16==0x7E:
                names.append(row)
    check(seen==sorted(markers),"Missing or repeated English block")
    check(stock==(folder/"stock.tsv").read_text().splitlines(),"Wrong Japanese glyph path")
    return names,len(stock)


def compare_path(jp,en,rom,number,items,info,retained,last,trigger=7861,*,expect_text=True,through=None,name_origin=None):
    """Compare both interpreter traces after moving one script in a longer scene."""
    moved,markers = mapping(rom,number,items,info)
    first,stop = min(moved),max(moved)
    old,new = ([row for row in linked_check.records(folder) if through is None or row[0]<=through]
               for folder in (jp,en))
    check(len(old)==len(new) and old[-1][:2]==last,"Incomplete "+jp.name)
    for a,b in zip(old,new):
        check(a[:3]==b[:3] and a[5]==b[5] and a[8:12]==b[8:12],"Changed dispatch or window")
        for k in (3,6):
            # FB:511F is both the end of 4E3 and the first command of 4E4.
            parent = first<=a[k]<=stop and a[k+1]==stop&65535
            pc = a[k]
            if parent:
                # An extended handler sees the second byte of the opcode.
                inside = int(k==3 and a[1]=="observe")
                pc = moved[pc-inside]+inside
            check(b[k]==pc,"Changed command or return address")
            limit = moved[stop]&65535 if parent else a[k+1]
            check(b[k+1]==limit,"Changed script limit")
    before = r.read_trace(jp)
    def entry(pc,end):
        return trigger,"event",f"{number:03X} {pc>>16:02X} {pc&65535:04X} {end&65535:04X}"
    check(before.count(entry(first,stop))==1,"Missing trigger")
    before[before.index(entry(first,stop))] = entry(moved[first],moved[stop])
    check(before==r.read_trace(en),"Changed event transfers")
    if not expect_text:
        # A branch can bypass every replacement in the relocated script.
        check(not any(row[1]=="step" and row[3]+1 in markers for row in new),"Unexpected English passage")
        markers = set()
    names,_ = routes(jp,set(),retained)
    # A nested call between passages can change the retained event number.
    if isinstance(retained,tuple):
        check(len(retained)==len(info["ranges"]),"Missing retained ID for a passage")
        retained = {m:event for (a,b),event in zip(info["ranges"],retained) for m in markers if a<m<=b}
        check(set(retained)==markers,"Unassigned English block")
    actual,stock = routes(en,markers,retained)
    if name_origin is not None:
        # A translated lead-in can move a single live name. Account for each
        # position explicitly, keeping the original glyph addresses and timing.
        check(names and len(names)==len(actual),"Missing shifted name")
        cursor = name_origin
        expected = []
        for line in names:
            prefix = line.rsplit(" ",2)[0]
            expected.append(f"{prefix} {cursor.row:02X}{cursor.col:02X} {cursor.phase:02X}")
            cursor = cursor.draw()
        check(expected==actual,"Changed shifted name")
    else:
        check(names==actual,"Changed RAM glyphs")
    return old,markers,names,stock


def compare(root,case,rom,info,event):
    number = CASES[case][0]
    retained,pages,last = EXPECTED[case]
    jp,en = (root/(lang+"-"+case) for lang in ("jp","en"))
    items = [p for p in event["passages"] if "payload" in p]
    old,markers,names,stock = compare_path(jp,en,rom,number,items,info,retained,last)
    check(len(names)==(8 if case=="names" else 0),"Changed RAM name")
    check(len(items)==len(pages),"Changed page count")
    for i,item in zip(pages,items):
        lines = tuple(row["text"] for row in item["rows"])
        tick = alphabet_check.check_page(en/f"page{i}.bin",lines,wide=item["width"]==14,
                                         transparent=number==0x4E3)
        check(tick==int.from_bytes((jp/f"page{i}.bin").read_bytes()[:2],"little"),"Changed pause")
    for path in jp.glob("page*.bin"):
        if int(path.stem[4:]) not in pages:
            check(path.read_bytes()==(en/path.name).read_bytes(),"Changed Japanese page")
    if case=="names":
        pins = json.loads((r.TEST/"alphabet.json").read_text())
        for folder,key in ((jp,"japanese"),(en,"english")):
            check(linked_check.observations(folder)==pins[key]["replay"],"Changed Masquerade replay")
    return dict(dispatches=len(old),blocks=len(markers),stock=stock,name_glyphs=len(names),last=last)


def fingerprints(root,trials):
    captures = {}
    for case in CASES:
        for lang in ("jp","en"):
            key = lang+"-"+case
            folder = root/key
            # Only the 6 by 7 room light animates independently of the script.
            boxes = ((0,0,256,84),(0,84,85,91),(91,84,256,91),(0,91,256,224))
            screens = [[r.screenshot(path,box) for box in boxes]
                       for path in sorted(folder.glob("page*.png"))]
            files = sorted(folder.glob("page*.bin"))
            check(len(screens)==len(files)>0,"Missing pages")
            captures[key] = dict(screens=r.sha(json.dumps(screens).encode()),
                                 tiles=r.sha(b"".join(p.read_bytes() for p in files)),
                                 calls=r.sha((folder/"calls.tsv").read_bytes()))
    return dict(images={f"{n:03X}":info["sha256"] for n,info in trials.items()},captures=captures)


def finish(root,rom,images,trials,report):
    pins = json.loads((r.TEST/"returns.json").read_text())
    results = {}
    for case,(n,_) in CASES.items():
        check(r.sha(images[n])==trials[n]["sha256"],"Changed trial image")
        results[case] = compare(root,case,rom,trials[n],report["events"][f"{n:03X}"])
    actual = fingerprints(root,trials)
    check(actual["images"]==pins["images"],"Changed trial cartridges")
    for key,values in actual["captures"].items():
        for label,value in values.items():
            check(value==pins["captures"][key][label],f"Changed {key} {label}")
    result = dict(passed=True,cases=results,trials={f"{n:03X}":v for n,v in trials.items()},
                  batch=report["stats"])
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    opts = parser.parse_args()
    check(opts.jobs>0,"Expected a positive job count")
    builds = build()
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="returns-"))
    print(root,flush=True)
    capture(root,*builds[:2],opts.jobs)
    result = finish(root,*builds)
    gallery(root)
    print("PASS",result["batch"]["after_call"],"passages after calls. Open work/return-review.html")


def tile_view(path):
    """Show a full 9x3 text layer, including rows outside the room camera."""
    data = path.read_bytes()[2:]
    check(len(data)==108*18,"Expected a narrow window")
    layers = [[],[],[],[]]
    for t in range(108):
        raw = data[t*18+2:t*18+18]
        for y in range(8):
            for x in range(8):
                mask = 128>>x
                color = bool(raw[2*y]&mask)+2*bool(raw[2*y+1]&mask)
                if color:
                    layers[color].append(f"M{8*(t%18)+x} {8*(t//18)+y}h1v1h-1Z")
    paths = "".join(f'<path fill="{ink}" d="{"".join(points)}"/>'
                    for ink,points in zip(("#111","#454545","white"),layers[1:]))
    return ('<svg viewBox="0 0 144 48" role="img" aria-label="Complete video memory text layer" '
            'shape-rendering="crispEdges">'+paths+'</svg>')


def gallery(root):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>After the call · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#f5ecdd;margin:auto;max-width:1048px;padding:4vw;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15}h1{font-size:clamp(38px,6vw,62px);margin:.3em 0}
h2{margin-top:1.5em}p{color:#c9d5d2;max-width:74ch}small,figcaption,summary{color:#efca83}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:24px}
figure{margin:0}img,svg{display:block;width:100%;max-width:512px;image-rendering:pixelated}
svg{background:#282828;max-width:432px;margin:12px auto}figcaption{margin:8px 0}summary{cursor:pointer}
</style><small>ROMANCING SAGA 3 &nbsp; / &nbsp; SCRIPT TESTS</small>
<h1>After the call</h1>
<p>These Mesen captures use Katarina’s room to start three events on temporary cartridges.
The original game handles each conversation from there. The playable pilot is unchanged.</p>"""]

    def panel(case,page,caption,tiles=False):
        folder = root/case
        encoded = base64.b64encode((folder/f"page{page}.png").read_bytes()).decode()
        parts.append(f'<figure><figcaption>{caption}</figcaption>'
                     f'<img alt="{caption}" src="data:image/png;base64,{encoded}">')
        if tiles:
            parts.append(tile_view(folder/f"page{page}.bin"))
        parts.append("</figure>")

    parts.append("""<h2>Two ways to ask about the Grail</h2>
<p>The first question changes with the story flag. Both paths return to the same script.
The engine still remembers the last speaker’s event number when the laugh appears.</p><section>""")
    panel("en-direct",1,"Direct question · event 4E5")
    panel("en-redirect",1,"Alternate question · event 4E4")
    panel("jp-direct",4,"Japanese original · frame 8436")
    panel("en-direct",4,"English on both paths · Bwa-ha-ha-ha!")
    parts.append("""</section><h2>Robin returns to Japanese mid-conversation</h2>
<p>Both versions place the lower window partly off screen in the borrowed room.
Under each of those captures, the complete text layer comes from the game’s video memory.
The gray background makes the tile patterns visible.</p><section>""")
    for i,title in ((3,"R-Robin!"),(5,"Japanese between the two passages"),(7,"How can we ever repay you?")):
        panel("jp-robin",i,f"Japanese original · page {i}",i!=5)
        panel("en-robin",i,title,i!=5)
    parts.append("""</section><h2>The Masquerade and a live name</h2>
<p>The game reads the name twice from working memory. All eight glyphs follow the original
Japanese rendering path. The English speech uses the wider 14-column window.</p><section>""")
    panel("en-names",1,"First name substitution")
    panel("en-names",2,"English trial · frame 8302")
    parts.append("</section></html>")
    (r.WORK/"return-review.html").write_text("\n".join(parts))


if __name__=="__main__":
    main()
