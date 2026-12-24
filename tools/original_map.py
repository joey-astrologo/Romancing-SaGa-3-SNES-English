"""Exercise A16 on the rooftop map through both Rev 1 callers in Mesen."""
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile

from . import after_call_check, after_call_routes, grant_check, linked_check, multibank
from . import regression as r, sfc, windows
from .remaster import check


def replay(folder,image,boy):
    folder.mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Unexpected power-on fixture")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_LINKED=str(r.TEST/"linked.lua"),RS_LINKED_CASE="follow",RS_ROUTE="7",
                   RS_RETURN="A16",RS_EXTENDED=str(r.TEST/"original-map.lua"),
                   RS_BOY=str(boy),RS_LAST="10730")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=150",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=180,check=True)
        check(path.read_bytes()==image,"Emulator changed trial ROM")


def capture(root,rom,image):
    with ThreadPoolExecutor(4) as pool:
        tasks = [pool.submit(replay,root/(lang+key),data,boy)
                 for key,boy in (("A15",7),("A14",0)) for lang,data in (("jp",rom),("en",image))]
        for task in tasks:
            task.result()


def check_route(rom):
    """Pin the jump to its source map record and both callers in the stock script."""
    for number,address in ((0x1BF,0x8FA0),(0x1C7,0x8DC6)):
        ptr = 0x380500+number*2
        check(int.from_bytes(rom[ptr:ptr+2],"little")==address,"Changed map pointer")
    check(rom[0x388FD3:0x388FE5]==bytes.fromhex("0a14 0a12 2003 1002 2003 1003 ff 81 c701 2024"),
          "Changed map 1BF events or rooftop entrance")
    bounds = {n:(a,b) for n,_,a,b in sfc.event_ranges(rom)}
    a,b = bounds[0xA14]
    check(rom[a:a+4]==bytes.fromhex("4f0d 1000"),"Missing local jump zero")
    check(rom[a+12:a+22]==bytes.fromhex("333977 0a15 3339aa 0a15"),"Unexpected branch")
    for caller,pc in ((0xA14,0x3C8B9B),(0xA15,0x3C8C04)):
        ops = windows.decode(rom,*bounds[caller])
        check(ops.get(pc)==windows.Op(pc,windows.CALL,(0xA16,)),"Changed A16 caller")


def white_pixels(data):
    """Read color 3 from all 108 captured 2bpp tile patterns."""
    check(len(data)==2+108*18 and int.from_bytes(data[:2],"little")==10507,"Wrong rooftop snapshot")
    return {(8*(t%18)+x,8*(t//18)+y) for t in range(108) for y in range(8)
            for pos in [4+t*18+2*y] for x in range(8) if data[pos]&data[pos+1]&(128>>x)}


def origin(pixels,ink,*,moving=False):
    """Match the screenshot against all visible pixels of the captured text layer."""
    check(ink and len(pixels)==256*224,"Empty lettering or wrong viewport")
    # 4F33 follows the falling actor. The top-left position changes in
    # increments of two pixels along a diagonal, even across repeated runs.
    matches = []
    for left in range(-38 if moving else 0,81,2):
        top = 159-left
        if not all(pixels[(top+y)*256+left+x] for x,y in ink if x+left>=0 and y+top<224):
            continue
        visible = {(x,y) for y in range(min(48,224-top)) for x in range(max(0,-left),144)
                   if pixels[(top+y)*256+left+x]}
        if visible and visible=={(x,y) for x,y in ink if x+left>=0 and y+top<224}:
            matches.append((left,top))
    check(len(matches)==1,"Missing or ambiguous window")
    return matches[0]


def check_trace(folder,key):
    rows = [line.split() for line in (folder/"trace.tsv").read_text().splitlines()]
    events = [value for f,kind,value,*rest in rows if int(f)>=7861 and kind=="event"]
    check(events==["A14"]+(["A15"] if key=="A15" else [])+["A16","B41","B47"],"Wrong event route")
    expected = [["7861","caller","A14","07" if key=="A15" else "00"],
                ["7879","jump","F88FE0","025F"],["7994","map","01C7","0100","0120"],
                ["10329","flag","72","10","00"],["10495","map","01C7","00D8","00D0"]]
    check([row for row in rows if row[1] in ("caller","jump","map","flag")]==expected,
          "Wrong local jump, map, actor position or continuation flag")


def check_case(folder,key,src,item,base,english):
    check_trace(folder,key)
    calls = list(linked_check.records(folder))
    begin = base+item["relative"] if english else 0xC00000+int(item["offset"],16)
    stop = begin+len(bytes.fromhex(item["payload"])) if english else 0xC00000+int(item["stop"],16)
    retained = after_call_check.check_steps(calls,src,item,english,begin,stop,list(range(10490,10495)))
    check(retained==0xB47,"Wrong nested return")
    check(after_call_check.check_exit(calls,src,stop,10495,10546,"A16")==10507,"Wrong wait")
    resume,limit = (0xFC8B9D,0x8BD1) if key=="A14" else (0xFC8C06,0x8C0E)
    after_call_routes.check_return(calls,10682,retained,resume,limit)
    path = folder/"page3.bin"
    ink = white_pixels(path.read_bytes())
    position = origin(grant_check.foreground(path.with_suffix(".png")),ink)
    check(len(ink)==(236 if english else 74),"Unexpected pixel count")
    if english:
        after_call_routes.check_page(path,item,10507,*position)
    return ink,position


def check_motion(folder,ink,position):
    # The display can lag the script as the last tiles reach VRAM.
    # Require the full line by frame 10500 and track it through the exit.
    check((folder/"wait11.png").read_bytes()==(folder/"page3.png").read_bytes(),
          "Moving window capture out of sync")
    points = [origin(grant_check.foreground(folder/f"wait{i}.png"),ink,moving=True) for i in range(4,51)]
    check(points[7]==position,"Snapshot outside motion path")
    # Include any earlier full frames, stopping at the partial reveal.
    for i in range(3,-1,-1):
        pixels = grant_check.foreground(folder/f"wait{i}.png")
        try:
            point = origin(pixels,ink)
        except ValueError:
            break
        points.insert(0,point)
    check(all(0<=a[0]-b[0]<=10 for a,b in zip(points,points[1:])),"Unexpected fall direction or speed")
    check(58<=points[0][0]<=78 and -36<=points[-1][0]<=-24,"Changed start or end of fall")
    first = min(x for x,_ in ink)
    complete = sum(x+first>=0 for x,y in points)
    check(30<=complete<=41,"Unexpected time on screen")
    start = 10547-len(points)
    return dict(origin=position,full_frames=complete,first_full=start,first_clipped=start+complete,positions=points)


def verify(root,rom,image,audit,events):
    check_route(rom)
    check_route(image)
    item, = [p for p in events["A16"]["passages"] if p["line"]==31616]
    base = int(audit["events"]["A16"]["start"],16)
    results = {}
    for key in ("A14","A15"):
        for lang,src in (("jp",rom),("en",image)):
            folder = root/(lang+key)
            ink,position = check_case(folder,key,src,item,base,lang=="en")
            results[folder.name] = check_motion(folder,ink,position)
    (root/"results.json").write_text(json.dumps(dict(sha256=r.sha(image),cases=results),indent=2)+"\n")
    return results


def gallery(root,results):
    body = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rooftop dialogue · A16</title>
<style>
body{background:#141722;color:#ebe8dc;max-width:1060px;margin:3em auto;padding:0 1em;font:17px/1.45 system-ui}
h1,h2{font-family:Georgia,serif}h1{font-size:2.5em}p{max-width:72ch}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:1em}
figure{margin:0}img{width:100%;image-rendering:pixelated}figcaption,summary,small{color:#eccb87}
summary{cursor:pointer}details{margin:1em 0}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM · MESEN</small>
<h1>The rooftop fall</h1>
<p>Steam line 31616 appears on map 1C7 after the battle. The replay supplies the map entrance and
battle result. The game positions the actors and moves the window with the falling speaker.
Both versions show the full line before the window leaves the screen to the left.</p>"""]
    for key,title in (("A14","With the boy"),("A15","Without the boy")):
        body.append(f"<h2>{title} · {key}</h2>")
        for tick in (10507,10546):
            if tick==10546:
                body.append("<details><summary>See the last frame before the close command</summary>")
            body.append("<section>")
            for lang,label in (("jp","Japanese"),("en","English trial")):
                case = lang+key
                png = base64.b64encode((root/case/f"wait{tick-10496}.png").read_bytes()).decode()
                body.append(f'<figure><figcaption>{label} · Frame {tick}</figcaption>'
                            f'<img alt="{label} rooftop scene" src="data:image/png;base64,{png}"></figure>')
            body.append("</section>")
            if tick==10546:
                body.append("</details>")
        jp,en = (results[lang+key]["first_clipped"] for lang in ("jp","en"))
        body.append(f"<p>The first letter begins to leave the screen on frame {jp} in Japanese "
                    f"and frame {en} in English. Both close commands run on frame 10546.</p>")
    (r.WORK/"original-map-review.html").write_text("\n".join(body)+"</body></html>",encoding="utf-8")


def main():
    root = Path(tempfile.mkdtemp(prefix="original-map-",dir=r.WORK))
    print(root,flush=True)
    rom,image,audit,events,*_ = multibank.build()
    capture(root,rom,image)
    results = verify(root,rom,image,audit,events)
    gallery(root,results)
    print("PASS 2 rooftop routes, 4 Mesen sessions. Open work/original-map-review.html")


if __name__=="__main__":
    main()
