"""Mesen probes for inherited dialogue state and two compiled crew speeches."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

from . import batch, combined, opening_english, regression as r, sfc, window_batch, window_check, windows as w
from .remaster import check


class Crew:
    EVENT = 0x4B3
    START,END = 0x3B40D0,0x3B40F1
    DIGEST = "15d283fc97b6bb98bf1e9c7eb3c95dda4501b9ca92393245ed0ca027fff22c9f"


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = window_batch.scan(db,rom)
    event = report["events"]["4B3"]
    check([p["line"] for p in event["passages"]]==[48149,48156],"Wrong crew passages")
    a,b = event["passages"]
    first,second = (bytes.fromhex(i["payload"]) for i in (a,b))
    blob = bytes.fromhex(event["copy"])
    check(blob==b"\x4d"+first+bytes.fromhex("2C 2A 17 4D 3C 00 13 23")+second+bytes.fromhex("2C 2A 17 4E"),
          "Unexpected text or controls in crew copy")
    image,info = window_check.single_trial(rom,Crew,blob,1,len(blob)-4,glyphs=batch.PILOT_FONT)
    return rom,image,info,event


def replay(root,case,image,*,branch=None,fixture=None,return_event=None,party_last=None,menu_last=None,grant_last=None,extended_last=None,bank_last=None,last=None,watch_ranges=None):
    folder = root/case
    folder.mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Power-on fixture changed")
    variant = fixture or branch or {"japanese":"crew","english":"crew","direct":"0","redirect":"3"}[case]
    with tempfile.TemporaryDirectory(dir=folder) as private:
        target = Path(private)/"test.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_LINKED_CASE=variant,RS_ROUTE="7",RS_LAST="8200" if variant=="crew" else "7990")
        if watch_ranges:
            (folder/"ranges.tsv").write_text("".join(f"{a:06X} {b:06X}\n" for a,b in watch_ranges))
            env.update(RS_WATCH_WINDOWS=env["RS_WINDOWS"],RS_WINDOWS=str(r.TEST/"menu_watch.lua"))
        if return_event is not None:
            env.update(RS_RETURN=f"{return_event:03X}",RS_LAST="8530" if return_event==0x4E3 else "9500")
        if fixture in ("rescue","trio","memory","double","zero","blank"):
            env.update(RS_LAST={"rescue":"12688","trio":"13964"}.get(fixture,"7890"))
        if fixture=="longer":
            env.update(RS_LAST="12500")
        if fixture=="masquerade":
            env.update(RS_LAST="9720")
        if bank_last is not None:
            env.update(RS_BANK=str(r.TEST/"bank.lua"),RS_LAST=str(bank_last))
            if return_event==0x8A7:
                env["RS_MENUS"] = str(r.TEST/"menus.lua")
        if extended_last is not None:
            env.update(RS_EXTENDED=str(r.TEST/"extended.lua"),RS_LAST=str(extended_last))
        if grant_last is not None:
            env.update(RS_GRANTS=str(r.TEST/"grants.lua"),RS_LAST=str(grant_last))
        if menu_last is not None:
            env.update(RS_MENUS=str(r.TEST/"menus.lua"),RS_LAST=str(menu_last))
        if party_last is not None:
            env.update(RS_PARTY=str(r.TEST/"party.lua"),RS_LAST=str(party_last))
        if branch:
            branch_last = {"raise":"8640","accept":"8300","5":"8240","6":"8240"}
            env.update(RS_BRANCH=branch,RS_LAST=branch_last[branch])
        if last is not None:
            env.update(RS_LAST=str(last))
        (folder/"window").mkdir()
        with (folder/"run.log").open("w") as out:
            # Scale the wall timeout with replay length. Bus callbacks add
            # more overhead on storage sweeps. Keep the frame targets fixed.
            limit = 480 if watch_ranges else max(150,int(env['RS_LAST'])//60)
            result = subprocess.run([r.MESEN,"--testrunner",f"--timeout={limit}",target,r.TEST/"opening.lua"],
                                    cwd=private,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=limit+30)
        check(result.returncode==0 and target.read_bytes()==image,f"Replay failed in {folder}")
    print(case,flush=True)


def capture(root,builds,jobs):
    rom,image,_,_ = builds
    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(replay,root,case,image if case=="english" else rom)
                 for case in ("japanese","english","direct","redirect")]
        for task in tasks:
            task.result()


def slot_matches(win,values):
    if win is None:
        return values[0]==0  # Closed windows retain old coordinates.
    return values==(1,win.width+256*win.height,win.col+256*win.row,win.phase)


def inherited(folder,program):
    """Replay both slots through the normal room route, including RAM name glyphs."""
    program.analyze(0x842,initial={w.State()},follow_exits=True)
    rows = (folder/"slots.tsv").read_text().splitlines()
    states = {w.State()}
    jumps = []
    for line in rows:
        tick,*fields = line.split()
        event,addr,preset,slot,*data = (int(x,16) for x in fields)
        matches = [s for s in states if (preset,slot)==(s.preset,64*s.active)
                   and all(slot_matches(win,tuple(data[4*i:4*i+4])) for i,win in enumerate(s.windows))]
        check(len(matches)==1,"Unexpected slot state at "+line)
        state, = matches
        if 0x7ED56D<=addr<0x7ED577:
            # Each dispatch in these substitution buffers draws one name glyph.
            op = w.Op(addr,0x50)
        else:
            pc = addr-0xC00000
            ops = program.event(event)
            check(pc in ops,"Wrong room script at "+line)
            op = ops[pc]
            if addr==0xFC1146 or event!=0x842 and pc==min(ops):
                check((state.active,state.current) in program.starts[pc],"Missing inherited window")
                check(state==w.State(3,1,(None,w.Window(7,1,3,0,10))),"Wrong jump cursor")
                if event!=0x842:
                    check(state in program.entries[event],"Missing entry state")
                jumps.append((int(tick),event))
        states = set(state.outcomes(program.rom,op))
    check(jumps==[(7659,0x842),(7660,0xB48),(7661,0xB3A)] and len(rows)==528,
          "Incomplete room transfer")
    return len(rows)


def records(folder):
    for line in (folder/"calls.tsv").read_text().splitlines():
        frame,kind,*values = line.split()
        yield (int(frame),kind,*(int(v,16) for v in values))


def nested(folder,program,redirect):
    """Check each dispatch through the first pause back in 4E3."""
    starts = program.analyze(0x4E3,initial={w.State()})
    root = program.event(0x4E3)
    gate,dest,*direct = program.event(0x4E5).values()
    child = 0x4E4 if redirect else 0x4E5
    check(root[0x3B50AE].code==w.CALL and gate.code==0x33 and dest.code==w.DEST
          and dest.args==(0x4E4,),"Wrong nested script")
    path = [(0x4E3,op) for pc,op in root.items() if pc<0x3B50B0]
    path.append((0x4E5,gate))
    path.extend((child,op) for op in (program.event(child).values() if redirect else direct))
    path.extend([(child,None),(0x4E3,root[0x3B50B0])])
    rows = list(records(folder))
    check(len(rows)==len(path),"Wrong nested path length")
    state = w.State()
    for i,((script,op),row) in enumerate(zip(path,rows)):
        frame,kind,event,addr,limit,depth,saved,end,mode,slot,*data = row
        pc = op.pc if op else program.bounds[script][1]
        want_id = child if i==len(path)-1 else script
        check(frame==7861+i+int(i>=3) and kind==("step" if op else "pop")
              and (event,addr,limit,depth)==(want_id,pc+0xC00000,program.bounds[script][1]&65535,
                                            int(script!=0x4E3)),f"Incorrect call or return at {frame}")
        if i>=4:
            check((saved,end)==(0xFB50B0,0x511F),"Incorrect saved script bounds")
        check((mode,slot)==(state.preset,state.active*64) and slot_matches(state.current,tuple(data)),
              f"Wrong nested window at {frame}")
        if op:
            state = state.step(program.rom,op)
    check((state.active,state.current) in starts[0x3B50B0] and root[0x3B50B0].code==0x2C,
          "Missing return at pause")
    return rows[-1][0]


def crew_positions(event):
    """Expected interpreter offsets, including the implicit open and every skip."""
    blob = bytes.fromhex(event["copy"])
    offsets = [0,1]  # 4D and the implicit retry
    for item in event["passages"]:
        pos = item["relative"]
        end = pos+len(bytes.fromhex(item["payload"]))
        while pos<end:
            offsets.append(pos)
            if blob[pos]==0x4E:
                check(blob[pos:pos+3]==b"\x4e\x01\x50","Unexpected crew padding")
                pos += 3
            else:
                check(0x50<=blob[pos]<=0x5F,"Expected crew block")
                pos += 1
                while pos<end and blob[pos]>=128:
                    pos += 1
        check(pos==end,"Unexpected crew block boundary")
        offsets.extend([pos,pos+1,pos+2])
        if item["implicit"]:
            offsets.append(pos+4)  # 3C after the timed wait
    return offsets+[len(blob)]*2


def compare_crew(root,program,event,info):
    before,after = root/"japanese",root/"english"
    counts = window_check.verify_log(before/"windows.tsv",program.rom,{Crew.EVENT:program.event(Crew.EVENT)})
    a,b = r.read_trace(before),r.read_trace(after)
    check(a[:-2]==b[:-2] and a[-1]==b[-1] and a[-2]==(7861,"event","4B3 FB 40D0 40F1")
          and b[-2]==(7861,"event","4B3 FC E060 E0B6"),"Changed crew route")
    original,trial = list(records(before)),list(records(after))
    offsets = crew_positions(event)
    check(len(original)==len(trial)==len(offsets)==counts["steps"]+2==30,"Incomplete crew script")
    for jp,en,pos in zip(original,trial,offsets):
        check(jp[:3]==en[:3] and jp[5:11]==en[5:11] and (not jp[10] or jp[11]==en[11]),
              f"Crew timing or window changed at {jp[0]}")
        check(en[3]==int(info["start"],16)+pos and en[4]==int(info["end"],16)&65535,
              f"Unexpected crew address at {en[0]}")
    check([(row[0],row[1]) for row in trial[-2:]]==[(8156,"pop"),(8157,"done")],"Wrong crew exit")
    waits = [row[0] for row in original if row[3] in (0xFB40DE,0xFB40ED)]
    check(waits==[7876,8055],"Wrong crew pauses")
    for i,line in enumerate(("You done yet?","Just a bit more!"),1):
        page = combined.LetteredPage((line,),(),glyphs=batch.FONT)
        tick = opening_english.verify_tiles((after/f"page{i}.bin").read_bytes(),page,(4+i,),transparent=i==2)
        check(tick==waits[i-1]+12,"Wrong crew capture")
    return counts


def observations(folder):
    # The room light at (85,84) animates independently above all three windows.
    return dict(screens=[r.screenshot(p,(0,96,256,224)) for p in sorted(folder.glob("page*.png"))],
                tiles=[r.sha(p.read_bytes()) for p in sorted(folder.glob("page*.bin"))],
                trace=r.sha((folder/"trace.tsv").read_bytes()),calls=r.sha((folder/"calls.tsv").read_bytes()))


def finish(root,rom,image,info,event):
    pins = json.loads((r.TEST/"linked.json").read_text())
    program = w.Program(rom,{e:(s,t) for e,_,s,t in sfc.event_ranges(rom)})
    check(r.sha(image)==info["sha256"]==pins["image"],"Wrong crew cartridge")
    steps = inherited(root/"japanese",program)
    pauses = {}
    for case in ("direct","redirect"):
        folder = root/case
        tick = nested(folder,program,case=="redirect")
        check(int.from_bytes((folder/"page1.bin").read_bytes()[:2],"little")==tick+12,"Wrong nested capture")
        pauses[case] = tick
    crew = compare_crew(root,program,event,info)
    for case in ("direct","redirect","japanese","english"):
        folder = root/case
        check((folder/"slots.tsv").read_bytes()==(root/"japanese/slots.tsv").read_bytes(),
              "Changed route to fixture")
        check(observations(folder)==pins[case],"Changed linked dialogue reference for "+case)
    result = dict(passed=True,room_steps=steps,pauses=pauses,crew=crew,trial=info)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Two voices · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#f5ecdd;margin:auto;max-width:1048px;padding:4vw;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15;margin:.5em 0}h1{font-size:clamp(32px,6vw,60px)}
h2{margin-top:1.4em}p{color:#c9d5d2;max-width:74ch}small,figcaption{color:#efca83}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:24px}
figure{margin:0}img{width:100%;max-width:512px;image-rendering:pixelated}figcaption{margin-bottom:6px}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; MESEN &nbsp; / &nbsp; EVENT 4B3</small>
<h1>Two voices</h1>
<p>The crew conversation plays in Katarina’s room for this test. The room lets us trigger
the same scripts on demand. The English trial uses the Steam lines and the pilot’s Bold font.
Both versions return control on frame 8157. The playable build is unchanged.</p>"""]
    for i,(title,note,shots) in enumerate((
        ("You done yet?", "The question opens a framed window. Its 76 pixels occupy five blocks.",
         (("japanese","Japanese · frame 7888"),("english","English · frame 7888"))),
        ("Just a bit more!", "The answer appears directly over the scenery. All six blocks preserve the transparent background.",
         (("japanese","Japanese · frame 8067"),("english","English · frame 8067"))),
        ("Two ways back to the same pause", "Both Japanese lines ask if it’s true that you have the Grail. "
         "The first wording is polite and the second more casual. Both return to event 4E3 with the window still open.",
         (("direct","4E5 · frame 7902"),("redirect","4E5 → 4E4 · frame 7900")))),1):
        parts.append(f"<h2>{title}</h2><p>{note}</p><section>")
        for case,label in shots:
            data = (root/case/f"page{2 if i==2 else 1}.png").read_bytes()
            parts.append(f'<figure><figcaption>{label}</figcaption><img alt="{title} · {label}" '
                         f'src="data:image/png;base64,{base64.b64encode(data).decode()}"></figure>')
        parts.append("</section>")
    parts.append("</body></html>")
    (r.WORK/"linked-review.html").write_text("\n".join(parts),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    opts = parser.parse_args()
    check(opts.jobs>0,"Expected a positive job count")
    builds = build()
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="linked-"))
    print(root,flush=True)
    capture(root,builds,opts.jobs)
    result = finish(root,*builds)
    gallery(root)
    print("PASS",result["room_steps"],"room steps",result["pauses"],"Open work/linked-review.html")


if __name__=="__main__":
    main()
