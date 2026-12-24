"""Win both reply battles in Mesen with a temporary solo loadout."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile

from . import batch, combined, grant_check, map_windows, opening_english, original_map
from . import plus, regression as r, return_check, windows
from .remaster import check

SCENES = {"A16":31616,"6E6":39447}


def passage(build,key,english):
    _,_,audit,events,*_ = build
    item, = [p for p in events[key]["passages"] if p["line"]==SCENES[key]]
    if english:
        start = int(audit["events"][key]["start"],16)+item["relative"]
        return item,start,start+len(bytes.fromhex(item["payload"]))
    return item,0xC00000+int(item["offset"],16),0xC00000+int(item["stop"],16)


def replay(root,build,key,lang,*,cedar=False,wrapper=None):
    english,trained = lang!="jp",lang!="loss"
    image = build[int(english)]
    _,_,stop = passage(build,key,english)
    folder = root/(lang+key)
    folder.mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Unexpected power-on fixture")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_LINKED=str(r.TEST/"post-combat.lua"),RS_ROUTE="7",RS_PAUSE=f"{stop:06X}",
                   RS_SCENE=key,RS_TRAINED=str(int(trained)),RS_LAST="15500" if trained else "10700")
        if cedar or wrapper:
            env.update(RS_TEST=str(r.TEST),RS_VICTORY=env["RS_LINKED"],
                       RS_LINKED=str(wrapper or r.TEST/"cedar-boss.lua"))
        with (folder/"run.log").open("w") as out:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=200",path,r.TEST/"opening.lua"],
                                    cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=240)
        check(path.read_bytes()==image,"Emulator changed trial ROM")
        check(result.returncode==0,"Replay failed in "+str(folder))


def capture(root,build,languages,*,cedar=False,wrapper=None):
    with ThreadPoolExecutor(2) as pool:
        tasks = [pool.submit(replay,root,build,key,lang,cedar=cedar,wrapper=wrapper) for lang in languages for key in SCENES]
        for task in tasks:
            task.result()


# Enemy, battle ID, map, original command offset, victory HP sequence, pause and close.
ENCOUNTERS = {
    "6E6":("Gwayne",0x1A,0x25F,0x3BE005,(16000,13619,6579,822,0),11541,11682),
    "A16":("Abyssal Naga",0x47,0x1C7,0x3C8C47,(16999,11754,6125,194,0),12727,12778),
}


def verify_setup(rows,key,trained):
    """Only selector, rooftop entrance and temporary player writes are permitted."""
    roof = key=="A16"
    expected = [(0x8D,0x14 if roof else 0xE6),(0x8E,10 if roof else 6)]
    if roof:
        expected.extend([(0x28,0xE0),(0x29,0x8F)])
    if trained:
        stat = 30 if roof else 25
        loadout = {0x14:231,0x15:3,0x16:231,0x17:3,0x1A:99,0x1B:99,0x1E:stat,
                   0x20:stat,0x25:50,0x37:0x1B,0x47:0x11,0x48:0x5E,0x4B:0x66 if roof else 0x6A,
                   0x4C:0xAF,0x4D:0xBB,0x4E:0xD8}
        expected.extend((0xF000+i,v) for i,v in loadout.items())
    battle, = [i for i,row in enumerate(rows) if row[1]=="battle"]
    actual = [(int(row[2],16),int(row[3],16)) for row in rows[:battle] if row[1]=="setup"]
    check(actual==expected and not any(row[1]=="flag" for row in rows)
          and not any(row[1]=="setup" for row in rows[battle:]),
          "Unexpected fixture write before or during battle")


def health(rows,key,trained):
    samples = [(int(t),int(enemy),int(player),int(wp)) for t,tag,enemy,player,wp in
               (row for row in rows if row[1]=="hp")]
    expected = ENCOUNTERS[key][4]
    check(samples and samples[0][1:]==(expected[0],999 if trained else 145,99 if trained else 26),
          "Wrong opening HP or WP")
    progression = []
    for tick,hp,player,wp in samples:
        if not progression or progression[-1]!=hp:
            progression.append(hp)
    if trained:
        check(tuple(progression)==expected and all(p>0 for _,_,p,_ in samples),"Wrong victory damage")
        check(samples[-1][-1]==(63 if key=="A16" else 75),"Wrong WP spent")
    else:
        check(len(progression)==2 and 0<progression[-1]<expected[0] and samples[-1][2]==0,
              "Expected a natural defeat")
    skill = "1B" if trained else "05"
    check(any(row[1:]==["action","153D",skill,"80"] for row in rows),"Expected player command")
    return progression


def verify_reply(folder,key,build,english,steps):
    item,start,stop = passage(build,key,english)
    data = build[int(english)][start-0xC00000:stop-0xC00000]
    pause,close = ENCOUNTERS[key][-2:]
    if english:
        check(data==bytes.fromhex(item["payload"]),"Wrong translated script")
        offsets = list(return_check.dispatches(data))
    else:
        offsets = list(windows.decode(data,0,len(data)))
    draws = [row for row in steps if pause-len(offsets)<=row[0]<pause]
    check([(r[0],r[1]) for r in draws]==[(pause-len(offsets)+i,start+p) for i,p in enumerate(offsets)],
          "Unexpected drawing path")
    check(draws[0][-2:]==(0,0) and all(r[3:7]==(0xB47,64,1,256*item["height"]+item["width"])
                                      for r in draws),"Unexpected reply window")
    expected = [(pause,stop,0x2C),(close,stop+1,0x2A)]
    if key=="A16":
        expected = [(pause,stop,0x2B),(close,stop+2,0x2A)]
        check(build[int(english)][stop-0xC00000+1]==24,"Changed timed pause")
    check([r[:3] for r in steps if pause<=r[0]<=close]==expected,"Changed close timing")
    tiles = (folder/"reply.bin").read_bytes()
    pixels = grant_check.foreground(folder/"reply.png")
    if english:
        lines = tuple(row["text"] for row in item["rows"])
        page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
        blocks = tuple((batch.width(line)+15)//16 for line in lines)
        opening_english.verify_tiles(tiles,page,blocks,slots=item["width"],height=item["height"],
                                     transparent=key=="6E6")
    point = (16,15)
    if key=="A16":
        # Locate the moving text using its captured white plane.
        ink = {(8*(i%18)+x,8*(i//18)+y) for i in range(108) for y in range(8)
               for p in [4+18*i+2*y] for x in range(8) if tiles[p]&tiles[p+1]&(128>>x)}
        point = original_map.origin(pixels,ink)
    count = map_windows.verify_text(tiles,pixels,item,pause+12,*point,False)
    check(count==({"A16":(74,236),"6E6":(740,1179)}[key][int(english)]),"Missing reply pixels")
    return dict(pause=pause,close=close,origin=point,pixels=count)


def verify_case(folder,key,lang,build):
    english,trained = lang!="jp",lang!="loss"
    rows = [row.split() for row in (folder/"trace.tsv").read_text().splitlines()]
    steps = [(int(t),*(int(v,16) for v in data))
             for t,*data in (line.split() for line in (folder/"script.tsv").read_text().splitlines())]
    verify_setup(rows,key,trained)
    progression = health(rows,key,trained)
    _,boss,number,offset,_,pause,close = ENCOUNTERS[key]
    item,first,stop = passage(build,key,english)
    battle = first-(int(item["offset"],16)-offset)
    check(build[int(english)][battle-0xC00000:battle-0xC00000+2]==bytes([0x19,boss]),"Wrong encounter")
    check([r[2:] for r in rows if r[1]=="battle"]==[[f"{battle:06X}",f"{boss:02X}",f"{number:04X}"]],
          "Unexpected encounter or map")
    result = "02" if trained else "10"
    check([r[2:4] for r in rows if r[1]=="result"]==[[f"{battle+2:06X}",result]]
          and [r[2] for r in rows if r[1]=="check"]==[result],"Wrong native combat outcome")
    gate = battle+0x16 if key=="A16" else 0xFCC892
    check([row[1] for row in steps if gate<=row[1]<gate+6]==[gate,gate+(5 if trained else 3)],
          "Unexpected result branch")
    report = dict(hp=progression,result=result)
    if trained:
        check(rows[-1]==[str(close+5),"finish",key] and (folder/"defeat.png").exists(),"Incomplete victory")
        report.update(verify_reply(folder,key,build,english,steps))
    else:
        check(rows[-1]==["10700","done","7"] and not any(first<=row[1]<=stop for row in steps)
              and not (folder/"reply.png").exists(),"Reply reached after defeat")
    return report,[row for row in rows if row[1] in ("hp","action")]


def verify(root,base,expanded):
    results = {}
    for key in SCENES:
        for lang in ("jp","en","expanded","loss"):
            case = lang+key
            result,trace = verify_case(root/case,key,lang,expanded if lang=="expanded" else base)
            results[case] = result
            if lang=="jp":
                stock = trace
            elif lang!="loss":
                check(trace==stock,"Changed action or HP timeline in "+case)
                check((root/case/"menu.png").read_bytes()==(root/("jp"+key)/"menu.png").read_bytes(),
                      "Changed pre-attack menu in "+case)
    (root/"results.json").write_text(json.dumps(dict(cases=results,plus=base[2]["sha256"],
        expanded=expanded[2]["sha256"]),indent=2)+"\n")
    return results


def verify_menus(root,build):
    """Repeat both victories on the cartridge with new command panels."""
    check((root/"rom.sha256").read_text().strip()==r.sha(build[1]),"Wrong victory cartridge")
    pauses = {}
    for key in SCENES:
        jp,en = root/("jp"+key),root/("menus"+key)
        _,original = verify_case(jp,key,"jp",build)
        report,translated = verify_case(en,key,"menus",build)
        check(original==translated,"Changed action or HP timeline in "+key)
        check((jp/"menu.png").read_bytes()==(en/"menu.png").read_bytes(),
              "Changed pre-attack menu in "+key)
        pauses[key] = report["pause"]
    return pauses


def gallery(root,results):
    chunks = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>After the fight · Romancing SaGa 3</title>
<style>
body{max-width:1230px;margin:auto;padding:2em 5vw;background:#151626;color:#f0eee5;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.1}h1{font-size:clamp(36px,5vw,62px)}
h2{margin-top:1.6em}p{max-width:74ch;color:#cdd1df}small,summary,figcaption{color:#ffcf86}
summary{cursor:pointer}details{margin:1em 0;border-top:1px solid #43455d;padding:.8em 0}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:1.3em}
figure{margin:0}figcaption{margin:1em 0 .5em}img{display:block;width:100%;image-rendering:pixelated}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM · MESEN</small>
<h1>After the fight</h1>
<p>These tests give Katarina a stronger loadout before combat. Controller presses select
Doppelslasher. Both bosses begin at full health and the game determines each result.
With starting gear and basic attacks, both fights end in defeat and skip the reply.</p>"""]
    versions = (("jp","Japanese Rev 1"),("en","Plus"),("expanded","Expanded preview"))
    for key in ("6E6","A16"):
        name,_,_,_,hp,pause,close = ENCOUNTERS[key]
        chunks.append(f'<h2>{name} · {key}</h2><small>Steam line {SCENES[key]} · '
                      f'Boss HP {" → ".join(f"{v:,}" for v in hp)}</small>')
        if key=="6E6":
            chunks.append("<p>The room interaction starts the dragon encounter, so the castle backdrop remains.</p>")
        else:
            chunks.append("<p>The original rooftop loads from a supplied entrance. The moving window follows "
                          "the falling actor and can be a few pixels ahead or behind between runs.</p>")
        for page in ("reply","menu"):
            if page=="menu":
                chunks.append("<details><summary>Battle command and equipment</summary>")
            chunks.append("<section>")
            for lang,label in versions:
                case = lang+key
                png = base64.b64encode((root/case/(page+".png")).read_bytes()).decode()
                title = label
                if page=="reply":
                    x,y = results[case]["origin"]
                    title += f" · ({x}, {y})"
                chunks.append(f'<figure><figcaption>{title}</figcaption><img alt="{name} {page}, {label}" '
                              f'src="data:image/png;base64,{png}"></figure>')
            chunks.append("</section>")
            if page=="menu":
                chunks.append("</details>")
            else:
                chunks.append(f"<small>Pause {pause} · Screenshot {pause+12} · Close {close}</small>")
    (r.WORK/"post-combat-review.html").write_text("\n".join(chunks)+"</body></html>",encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recheck",type=Path,help="Verify a completed capture folder without running Mesen")
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(prefix="post-combat-",dir=r.WORK))
    print(root,flush=True)
    base = plus.build()
    expanded = plus.build(expanded=True)
    if args.recheck:
        saved = json.loads((root/"results.json").read_text())
        check(saved["plus"]==base[2]["sha256"] and saved["expanded"]==expanded[2]["sha256"],
              "Preview changed since capture")
    else:
        capture(root,base,("jp","en","loss"))
        capture(root,expanded,("expanded",))
    results = verify(root,base,expanded)
    gallery(root,results)
    print("PASS 6 assisted victories and 2 defeat controls. Open work/post-combat-review.html")


if __name__=="__main__":
    main()
