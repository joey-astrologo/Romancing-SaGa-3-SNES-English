"""Check room-dependent dialogue on the maps containing its original speakers."""
import base64
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
import os
from pathlib import Path
import subprocess
import tempfile

from . import after_call_check, after_call_routes, batch, combined, grant_check, linked_check
from . import multibank, opening_english, regression as r, sfc
from .remaster import check

CASES = {"54E":(0xF80D85,15800),"722":(0xF81E1E,9320),"859":(0xF8BA17,11930)}


def replay(folder,image,key):
    folder.mkdir()
    jump,last = CASES[key]
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Unexpected power-on fixture")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"test.sfc"
        path.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_DIALOGUE="linked",
                   RS_LINKED=str(r.TEST/"linked.lua"),RS_LINKED_CASE="follow",RS_ROUTE="7",
                   RS_RETURN=key,RS_EXTENDED=str(r.TEST/"map-windows.lua"),
                   RS_MAP_JUMP=f"{jump:06X}",RS_LAST=str(last))
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=240",path,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=270,check=True)
        check(path.read_bytes()==image,"Emulator changed trial ROM")


def capture(root,rom,image,keys):
    with ThreadPoolExecutor(4) as pool:
        tasks = [pool.submit(replay,root/(lang+key),data,key)
                 for key in keys for lang,data in (("jp",rom),("en",image))]
        for task in tasks:
            task.result()


# Entrance frame, local jump index, arrival frame, map, coordinates in tiles, resume offset.
ENTRANCES = {"54E":(7882,3,8008,0x301,21,32,6), "722":(7862,0,7956,0x21C,23,32,0),
             "859":(7890,1,8086,0x24E,31,21,25)}
ROUTES = {"54E":("54E","554"),"722":("722",),"859":("85A","859")}
RETAINED = {"54E":0x552,"554":0xBE5,"722":0x722,"85A":0x85A,"859":0x85A}
PRIORITY = (66873,63460,61751,61876)
# Event, first draw, Japanese pause, English pause, close, page, text origin.
PAGES = {
    66266:("54E",8448,8454,8454,8622,3,96,79),
    66272:("54E",8640,8653,8653,8802,4,96,79),
    66282:("54E",8821,8833,8833,8982,5,32,63),
    66431:("54E",11869,11880,11882,12042,21,16,15),
    66483:("54E",13314,13321,13321,13482,28,32,63),
    66490:("54E",13490,13499,13501,13662,29,16,31),
    66873:("554",15111,15124,15126,15282,38,80,111),
    66879:("554",15288,15300,15300,15462,39,96,111),
    63418:("722",7982,8005,8005,8032,1,96,63),
    63460:("722",8631,8640,8644,8802,6,32,63),
    63464:("722",8807,8821,8822,8982,7,48,135),
    61876:("85A",9888,9902,9906,10062,11,48,31),
    61709:("859",10789,10799,10805,10962,16,48,31),
    61751:("859",11688,11700,11701,11862,21,16,79),
}


def check_maps(rom):
    for number,address in ((0x003,0x0D1C),(0x301,0x1185),(0x217,0x1D8F),
                           (0x21C,0x1F7C),(0x24F,0xB9CA),(0x24E,0xB962)):
        pos = 0x380500+2*number
        check(int.from_bytes(rom[pos:pos+2],"little")==address,"Changed map pointer")
    for offset,data in ((0x380D82,"054e ff"),(0x381FB4,"0722 ff 05174e2125"),
                        (0x38B9BF,"ff 894f02461b"),(0x3B705B,"1003"),
                        (0x3BEF16,"3336cc 4e03 1000 2e 3380aa"),
                        (0x3C2D82,"368004 3334cc 0859"),(0x3C2E08,"1001 085a")):
        expected = bytes.fromhex(data)
        check(rom[offset:offset+len(expected)]==expected,"Changed route at "+hex(offset))
    for key,(_,index,_,number,x,y,_) in ENTRANCES.items():
        addr = CASES[key][0]+index*5-0xC00000
        dest = int.from_bytes(rom[addr+1:addr+3],"little")&1023
        check((dest,rom[addr+3],rom[addr+4])==(number,x,y),"Wrong map destination for "+key)


def check_trace(folder,key,start):
    rows = [line.split() for line in (folder/"trace.tsv").read_text().splitlines()]
    jump,index,arrival,number,x,y,resume = ENTRANCES[key]
    address,last = CASES[key]
    check(rows[-1]==[str(last),"done","7"],"Incomplete replay")
    expected = [[str(jump),"jump",f"{address+5*index:06X}","025F"],
                [str(arrival),"arrival",f"{number:04X}",f"{x*8:04X}",f"{y*8:04X}",f"{start+resume:06X}"]]
    check([row for row in rows if row[1] in ("jump","arrival")][:2]==expected,"Unexpected map load")
    expected = {"54E":[["flag","33","00","0C"]],"859":[["camp","80","04","34","0C"]],
                "722":[["flag","36","FC","CC"],["flag","80","02","A2"]]}
    check([row[1:] for row in rows if row[1] in ("camp","flag")]==expected[key],"Changed route flags")
    return {int(row[0]):(int(row[2],16),int(row[5],16)) for row in rows if row[1]=="map"}


def verify_text(data,pixels,item,tick,left,top,english):
    """Compare every white pixel in the visible window against its captured tile planes."""
    w,h = item["width"]*2,item["height"]*2
    check(len(data)==2+w*h*18 and int.from_bytes(data[:2],"little")==tick,"Wrong page frame or size")
    check(0<=left<=256-8*w and 0<=top<=224-8*h,"Window crosses the screen edge")
    if english:
        lines = tuple(row["text"] for row in item["rows"])
        page = combined.LetteredPage(lines,(),glyphs=batch.FONT)
        blocks = tuple((batch.width(line)+15)//16 for line in lines)
        opening_english.verify_tiles(data,page,blocks,slots=w//2,height=h//2)
    ink = {(8*(t%w)+x,8*(t//w)+y) for t in range(w*h) for y in range(8)
           for p in [4+t*18+2*y] for x in range(8) if data[p]&data[p+1]&(128>>x)}
    shown = {(x,y) for y in range(h*8) for x in range(w*8) if pixels[(y+top)*256+x+left]}
    check(ink and shown==ink,"Incomplete or misplaced text on line "+str(item["line"]))
    return len(ink)


def verify_case(folder,key,src,events,bounds,english):
    calls = list(linked_check.records(folder))
    maps = check_trace(folder,key,bounds[key][0])
    if key=="859":
        start,end = bounds[key]
        after_call_routes.check_return(calls,10601,0x85A,start+27,end&65535)
    results = {}
    for line,(event,begin,jp,en,close,page,x,y) in PAGES.items():
        if event not in ROUTES[key]:
            continue
        item, = [p for p in events[event]["passages"] if p["line"]==line]
        if english:
            first = bounds[event][0]+item["relative"]
            stop = first+len(bytes.fromhex(item["payload"]))
        else:
            first,stop = (0xC00000+int(item[k],16) for k in ("offset","stop"))
        wait = en if english else jp
        check(maps.get(wait)==(ENTRANCES[key][3],stop),"Wrong map or pause address")
        retained = after_call_check.check_steps(calls,src,item,english,first,stop,list(range(begin,wait)))
        check(retained==RETAINED[event],"Wrong retained event")
        tick = after_call_check.check_exit(calls,src,stop,wait,close,event)
        path = folder/f"page{page}"
        count = verify_text(path.with_suffix(".bin").read_bytes(),grant_check.foreground(path.with_suffix(".png")),
                            item,tick,x,y,english)
        results[line] = dict(frame=tick,page=page,pixels=count,left=x,top=y,close=close)
    return results


def verify(root,rom,image,audit,events):
    check_maps(rom)
    check_maps(image)
    stock = {f"{n:03X}":(0xC00000+a,0xC00000+b) for n,_,a,b in sfc.event_ranges(rom)}
    patched = {k:(int(v["start"],16),int(v["end"],16)) for k,v in audit["events"].items()}
    results = {}
    for key in CASES:
        for lang,src,bounds in (("jp",rom,stock),("en",image,patched)):
            case = lang+key
            results[case] = verify_case(root/case,key,src,events,bounds,lang=="en")
    (root/"results.json").write_text(json.dumps(dict(sha256=r.sha(image),cases=results),indent=2)+"\n")
    return results


def gallery(root,events,results):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dialogue on the original maps</title>
<style>
body{max-width:1070px;margin:auto;padding:2rem 5vw;background:#111a23;color:#fff4e3;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15}h1{font-size:clamp(38px,5vw,62px)}
h2{margin-top:1.6em}p{max-width:72ch;color:#ccdae0}small,summary,figcaption{color:#f6cb8d}
summary{cursor:pointer}details{padding:1em 0;border-top:1px solid #475667}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:1em}
figure{margin:0}figcaption{margin:1em 0 .4em}img{display:block;width:100%;image-rendering:pixelated}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM · MESEN</small>
<h1>Dialogue on the original maps</h1>
<p>The four expanded lines ran across the edge of the earlier test room. On the original maps
all 14 Japanese and English windows fit, with every letter visible. These replays supply the
entrance and story flags from a room interaction. The party and player sprite may differ from normal play.</p>
<p>Each screenshot comes 12 frames after that language finishes drawing. Both versions
close on the same frame with the recorded inputs.</p>"""]
    for key,title in (("54E","Muse’s house"),("722","The house in Faros"),("859","The war council")):
        parts.append(f'<h2>{title} · Map {ENTRANCES[key][3]:03X}</h2>')
        for line,(event,_,_,_,close,page,x,y) in PAGES.items():
            if event not in ROUTES[key]:
                continue
            item, = [p for p in events[event]["passages"] if p["line"]==line]
            label = escape(" ".join(row["text"] for row in item["rows"]))
            state = " open" if line in PRIORITY else ""
            parts.append(f'<details{state}><summary>{event} · {line} · {label}</summary><section>')
            for lang,name in (("jp","Japanese"),("en","English trial")):
                case = lang+key
                tick = results[case][line]["frame"]
                data = base64.b64encode((root/case/f"page{page}.png").read_bytes()).decode()
                parts.append(f'<figure><figcaption>{name} · Frame {tick}</figcaption>'
                             f'<img alt="{name}, line {line}" src="data:image/png;base64,{data}"></figure>')
            parts.append(f'</section><small>Text origin ({x}, {y}) · Close on frame {close}</small></details>')
    (r.WORK/"map-windows-review.html").write_text("\n".join(parts)+"</body></html>",encoding="utf-8")


def main():
    root = Path(tempfile.mkdtemp(prefix="map-windows-",dir=r.WORK))
    print(root,flush=True)
    rom,image,audit,events,*_ = multibank.build()
    capture(root,rom,image,CASES)
    results = verify(root,rom,image,audit,events)
    gallery(root,events,results)
    print("PASS 14 paired dialogue windows on three original maps. Open work/map-windows-review.html")


if __name__=="__main__":
    main()
