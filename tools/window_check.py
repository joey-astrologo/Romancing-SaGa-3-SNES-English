"""Compare the window decoder with Japanese Rev 1 text dispatches in Mesen."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import batch, regression as r, sfc, tavern, window_batch, windows
from .remaster import check

CASES = (*tavern.CASES,"prepare","town","victory","defeat")


TRIALS = ("town","tavern-monika")


def capture(root,jobs,image,info):
    rom,layout,room = r.verify_db(r.rom_bytes())
    (root/"english").mkdir()
    def run(case):
        label,trial = case
        route = r.dialogue.CASES[label][0]
        r.run_case(root/"english" if trial else root,image if trial else rom,"mesen",label,
                   r.fills()["FF"],route,layout,room,windows=True,window_trial=info if trial else None)
        print("English" if trial else "Japanese",label,flush=True)
    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(run,[(label,False) for label in CASES]+[(label,True) for label in TRIALS]))


def verify_log(path,rom,programs,*,overlaps=()):
    cases = Counter()
    state = None
    previous = None
    pending = []
    for raw in path.read_text().splitlines():
        frame,event,kind,*values = raw.split()
        event = int(event,16)
        if event not in programs:
            previous = None
            continue
        ops = programs[event]
        addr,byte,mode,slot,opened,size,cursor,phase = (int(v,16) for v in values)
        pc = addr-0xC00000
        if kind=="step" and pc==min(ops) and previous!=(event,pc):
            state = windows.State(preset=mode)
            cases["entries"] += 1
            previous = None
        where = f"{path.parent.name} {event:03X} {kind} at {addr:06X} frame {frame}"
        check(state is not None,"Missing event entry "+where)
        win = state.current
        if win:
            want = (state.preset,state.active*64,1,win.width+256*win.height,win.col+256*win.row,win.phase)
            seen = (mode,slot,opened,size,cursor,phase)
            check(seen==want,f"Window mismatch {where} expected {want}, saw {seen}")
        else:
            check(opened==0 and state.preset==mode,"Unexpected open window "+where)
        if kind!="step":
            check(pending and pending.pop(0)==(kind,addr),"Wrong glyph return "+where)
            if kind=="glyph":
                drawn = win.draw()
                if drawn.col==0:
                    cases["wraps"] += 1
                if drawn.scrolls>win.scrolls:
                    cases["scrolls"] += 1
                state = state.write(drawn)
                cases["draws"] += 1
            continue
        check(not pending,"Incomplete glyph "+where)
        cases["steps"] += 1
        if addr>>16==0x7E:
            check(0x7ED56D<=addr<0x7ED577 and (byte>=0x50 or 0x20<=byte<=0x23),"Unknown substitution "+where)
            op = windows.Op(pc,byte if byte>=0x50 else byte<<8)
        else:
            check(pc in ops and rom[pc]==byte,"Instruction mismatch "+where)
            op = ops[pc]
            if previous:
                last_event,last = previous
                check(last_event==event and (pc in ops[last].successors() or
                      (pc==last and op.glyph and win and win.auto)),"Unexpected branch "+where)
            previous = event,pc
        if op.glyph and win:
            pending = [("glyph",addr+len(op.encode())),("return",addr+len(op.encode()))]
        else:
            if op.code==0x2C:
                cases["pauses"] += 1
            if op.glyph:
                cases["retries"] += 1
            if pc in overlaps:
                # The second window covers the first at this placement.
                options = list(state.outcomes(rom,op))
                check(len(options)==2,"Expected overlapping windows "+where)
                after = options[1]
            else:
                after = state.step(rom,op)
            if op.code==0x24 and win and after.current.scrolls>win.scrolls:
                cases["scrolls"] += 1
            state = after
    check(not pending and cases["draws"],"Incomplete window log")
    return cases


def verify(root):
    rom = r.rom_bytes()
    programs = {e:windows.decode(rom,s,t) for e,_,s,t in sfc.event_ranges(rom)
                if e in batch.PILOT|{0x716,0x71B,0x71C,0x840}}
    cases = {}
    for label in CASES:
        cases[label] = verify_log(root/("mesen-"+label)/"windows.tsv",rom,programs)
    return cases


class Castle:
    EVENT = 0x840
    START,END = 0x3C0CE1,0x3C0E99
    DIGEST = "5b804e734cb681ad05a3c37689105760f802fd2094ce4325014e17a28c99b6f3"


def trial_image(rom,report):
    event = report["events"]["840"]
    edits = [i for i in event["passages"] if "payload" in i]
    check([i["line"] for i in edits]==[58427],"Review changed castle batch")
    item, = edits
    blob = bytes.fromhex(event["copy"])
    payload = bytes.fromhex(item["payload"])
    check(item["offset"]=="3C0D24" and item["stop"]=="3C0D3F" and item["relative"]==0x43
          and blob==rom[Castle.START:0x3C0D24]+payload+rom[0x3C0D3F:Castle.END],"Wrong castle copy")
    return single_trial(rom,Castle,blob,item["relative"],item["relative"]+len(payload),glyphs=batch.PILOT_FONT)


def single_trial(rom,source,blob,begin,end,*,glyphs=batch.FONT):
    from . import cartridge, opening_relocation as move
    check(0<=begin<end<=len(blob),"Invalid Latin span")
    code = cartridge.assemble(((move.START+begin)&65535,(move.START+end)&65535),batch_event=source.EVENT)
    return install_trial(rom,source,blob,code,glyphs)


def install_trial(rom,source,blob,code,glyphs,table=b""):
    from . import cartridge, opening_relocation as move, relocation
    plan = relocation.event_edits(rom,source,move.CODE,move.START,blob)
    if table:
        pos = move.START+len(blob)
        pool = relocation.banks(rom)["3C"]
        check(pos+len(table)<=pool["end"]+pool["ff_bytes"],"Range table outside free space")
        plan.append((pos,table))
    check(cartridge.CODE+len(code)<=cartridge.WIDTHS and
          rom[cartridge.HOOK:cartridge.HOOK+5]==bytes.fromhex("C2 20 9C 3F D3"),"Wrong font hook or size")
    widths,masks = cartridge.alphabet(glyphs)
    check(0<len(widths)<=cartridge.FONT_SLOTS,"Invalid trial alphabet")
    for pos,data in ((cartridge.CODE,code),(cartridge.WIDTHS,widths),(cartridge.TRIAL_MASKS,masks)):
        check(rom[pos:pos+len(data)]==b"\xff"*len(data),"Occupied font test space")
        plan.append((pos,data))
    plan.append((cartridge.HOOK,b"\x5c"+(relocation.BUS+cartridge.CODE).to_bytes(3,"little")+b"\xea"))
    return relocation.apply(rom,plan,move.START+len(blob),event=source.EVENT,start=move.START)


def original_trace(rows,info):
    want = f"840 FC {info['start'][2:]} {info['end'][2:]}"
    check([v for _,k,v in rows if k=="event" and v.startswith("840 ")]==[want],"Wrong trial bounds")
    return [(t,k,"840 FC 0CE1 0E99" if k=="event" and v==want else v) for t,k,v in rows]


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = window_batch.scan(db,rom,exact_timing=True)
    image,info = trial_image(rom,report)
    return report,image,info


def compare_castle(before,after,image,item):
    """All frames and outer commands must match through the final 840 action."""
    from . import combined,opening_english
    old,new = [[row.split() for row in (folder/"windows.tsv").read_text().splitlines()
                if " 840 step " in row] for folder in (before,after)]
    check(len(old)==len(new)==359,"Wrong castle dispatch count")
    first = 0xFCE060+item["relative"]
    end = first+len(bytes.fromhex(item["payload"]))
    pc = first
    for a,b in zip(old,new):
        orig,actual = int(a[3],16),int(b[3],16)
        check(a[0]==b[0] and a[5:9]==b[5:9],"Changed castle timing or window")
        if 0xFC0D24<=orig<0xFC0D3F:
            check(actual==pc and int(b[4],16)==image[pc-0xC00000],"Wrong castle dispatch")
            code = int(b[4],16)
            if code==0x4E:
                check(image[pc-0xC00000:pc-0xC00000+3]==b"\x4e\x01\x50","Wrong padding")
                pc += 3
            elif code==0x24:
                pc += 1
            else:
                check(0x50<=code<=0x5F,"Expected block marker")
                pc += 1
                while pc<end and image[pc-0xC00000]>=128:
                    pc += 1
            continue
        expected = orig
        if orig>>16==0xFC:
            expected += first-0xFC0D24 if orig<0xFC0D24 else end-0xFC0D3F
        check(actual==expected and a[4]==b[4] and a[9]==b[9],"Changed surrounding castle script")
        # The final glyph ends at a different sub-tile phase until the next window opens.
        if 0xFC0D3F<=orig<=0xFC0D53:
            check((a[10],b[10])==("02","0E"),"Wrong final glyph phases")
        else:
            check(a[10]==b[10],"Changed surrounding glyph phase")
    check(pc==end,"Missing English blocks")
    page = combined.LetteredPage(tuple(row["text"] for row in item["rows"]),(),glyphs=batch.FONT)
    tick = opening_english.verify_tiles((after/"window/castle.bin").read_bytes(),page,(9,6,7))
    wait, = [int(a[0]) for a in old if a[3]=="FC0D3F"]
    check(tick==wait+12==int.from_bytes((before/"window/castle.bin").read_bytes()[:2],"little"),
          "Wrong castle capture frame")
    return tick


def finish(root,report,image,info):
    pins = json.loads((r.TEST/"windows.json").read_text())
    cases = verify(root)
    check(cases==pins["cases"],"Incomplete Japanese window traces")
    frames = {}
    item, = [p for p in report["events"]["840"]["passages"] if p["line"]==58427]
    for label in TRIALS:
        before,after = [folder/("mesen-"+label) for folder in (root,root/"english")]
        check((before/"initial.srm").read_bytes()==(after/"initial.srm").read_bytes(),"Wrong SRAM")
        check((3474,"event","841 FC 0E99 0EA1") in r.read_trace(before),"Changed castle exit")
        check(r.read_trace(before)==original_trace(r.read_trace(after),info),"Changed castle route")
        check((before/"observed.json").read_bytes()==(after/"observed.json").read_bytes(),"Changed later screens")
        # The two routes capture the same dialogue. The torches beside the
        # doorway animate independently, so allow either pinned full frame.
        for index,folder in enumerate((before,after)):
            check(r.screenshot(folder/"window/castle.png") in
                  {pins["screens"][route][index] for route in TRIALS},"Changed castle screenshot")
        frames[label] = compare_castle(before,after,image,item)
    result = dict(passed=True,cases=cases,totals=sum(cases.values(),Counter()),frames=frames,
                  trial=info,batch=report["stats"])
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root,report):
    import base64
    from html import escape
    stats = report["stats"]
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A noise in the castle · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#f5ecdd;margin:auto;max-width:1060px;padding:4vw;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15;margin:.5em 0}h1{font-size:clamp(32px,6vw,60px)}
p{color:#c9d5d2;max-width:74ch}small,caption,figcaption,summary{color:#efca83}summary{cursor:pointer}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:24px}
figure{margin:0}img{width:100%;max-width:512px;image-rendering:pixelated}figcaption{margin-bottom:6px}
details{margin:1.5em 0}td,th{text-align:left;vertical-align:top;padding:.5em;border-bottom:1px solid #456}
table{border-collapse:collapse;width:100%;font-size:.95em}th{color:#efca83}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; WINDOW TEST &nbsp; / &nbsp; 840</small>
<h1>A noise in the castle</h1>
<p>These Mesen captures show a temporary cartridge test. The first English row fills all nine
blocks, so the game moves to the second row on its own. The script adds one line break before
the question on the third row. Both versions enter the next event at frame 3474.</p>"""]
    for label,hero in zip(TRIALS,("Katarina","Monika")):
        if label!=TRIALS[0]:
            parts.append("<details><summary>Compare Monika’s route</summary>")
        parts.append("<section>")
        for path,version in ((root,"Japanese Rev 1"),(root/"english","English trial")):
            data = (path/("mesen-"+label)/"window/castle.png").read_bytes()
            caption = hero+" · "+version
            parts.append(f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" '
                         f'src="data:image/png;base64,{base64.b64encode(data).decode()}"></figure>')
        parts.append("</section>")
        if label!=TRIALS[0]:
            parts.append("</details>")
    parts.append(f"""<h2>Batch review</h2><p>The compiler prepared {stats['outside_pilot']} passages
in {stats['copies']} events outside the pilot. The castle replay above checks the highlighted passage.
These are proposed line breaks. The playable build remains unchanged.</p>
<table><thead><tr><th>Event</th><th>Steam line</th><th>Window</th><th>English rows</th></tr></thead><tbody>""")
    for event,group in report["events"].items():
        if "copy" not in group:
            continue
        for item in group["passages"]:
            if "payload" not in item:
                continue
            rows = "<br>".join(escape(row["text"]) for row in item["rows"])
            if item["line"]==58427:
                rows = f'<strong style="color:#efca83">{rows}</strong>'
            parts.append(f'<tr><td>{event}</td><td>{item["line"]}</td><td>{item["width"]} × {item["height"]}</td><td>{rows}</td></tr>')
    parts.append("</tbody></table></body></html>")
    (r.WORK/"window-review.html").write_text("\n".join(parts),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    opts = parser.parse_args()
    check(opts.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="window-check-"))
    print(root,flush=True)
    report,image,info = build()
    capture(root,opts.jobs,image,info)
    results = finish(root,report,image,info)
    gallery(root,report)
    print("PASS",dict(results["totals"]),"Open work/window-review.html")


if __name__=="__main__":
    main()
