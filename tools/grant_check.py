"""Replay the Tornado replies, cursor resets and inventory-dependent branches."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import batch, combined, latin, linked_check, opening_english, regression as r
from . import return_check, window_batch
from .remaster import check


class Tornado:
    EVENT = 0x852
    START,END = 0x3C251E,0x3C2870
    DIGEST = "914a4b46d93b4bd4696cf01601b69c0f8a1d442e378abc3dfa8d16f2a4dbc7e8"


ALTERNATE = {"jp-alt":"tornado","en-alt":"english"}
CASES = {"tornado":(0x852,13900),"english":(0x852,13900),"kit":(0x853,10100),
         "jp-alt":(0x852,13900),"en-alt":(0x852,13900),
         "packed":(0x853,7910),"capped":(0x853,7910),"plan":(0x858,10500),"newline":(0x859,10200)}


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        event = window_batch.scan(db,rom)["events"]["852"]
    items = [item for item in event["passages"] if "payload" in item]
    check([(p["line"],p["padding"]) for p in items]==[(61063,7),(61089,6)],"Changed Tornado edits")
    image,info = return_check.trial(rom,Tornado,event)
    return rom,image,info,items


def capture(root,rom,image,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(linked_check.replay,root,key,image if key in ("english","en-alt") else rom,
                             fixture="alternate" if key in ALTERNATE else key,return_event=n,grant_last=last) for key,(n,last) in CASES.items()]
        for task in tasks:
            task.result()


def inventory(key,trace):
    """Check all 32 item/amount pairs, including the unchanged failure cases."""
    def snapshot(tag):
        values = [bytes.fromhex(value) for _,kind,value in trace if kind==tag]
        check(len(values)==1 and len(values[0])==64,"Missing bag snapshot "+tag)
        return values[0]
    before,after = snapshot("before"),snapshot("after")
    if key=="newline":
        check(before[6:8]==bytes([1,99]) and before==after,"Wrong second capped stack")
        return
    initial = bytes.fromhex("90 01 C0 01 F1 00")+bytes(58)
    earned = bytes.fromhex("90 04 C0 01 00 05 50 03 09 01 05 01 06 02")+bytes(50)
    check(snapshot("initial")==initial and snapshot("earned")==earned,"Wrong first 15 grants")
    if key=="packed":
        want = bytes(x for i in range(32) for x in (0x40+i,1))
        check(before==after==want,"Changed full bag")
    elif key=="capped":
        check(before==after==earned[:13]+bytes([99])+earned[14:],"Changed full stack")
    else:
        check(before==earned and after==earned[:13]+b"\x03"+earned[14:],"Missing last item")


def clears(rows,expected):
    """Each 4F40 resets cursor and phase in place, retaining both open and closed states."""
    observed = []
    for i,row in enumerate(rows):
        if row[1]!="observe":
            continue
        prev,nxt = rows[i-1],rows[i+1]
        check(prev[1]=="step" and row[3]==prev[3]+1 and row[0]==prev[0],"Wrong clear handler")
        check(nxt[1]=="step" and nxt[3]==row[3]+1 and nxt[8:12]==row[8:12]
              and nxt[12:]==(0,0),"Clear changed window or left stale position")
        observed.append((row[0],row[10]))
    check(observed==expected,"Changed clear timing or open flag")


def foreground(path):
    """The lamps flicker independently. Compare the white lettering across the entire frame."""
    from PIL import Image
    with Image.open(path) as shot:
        check(shot.size==(256,224) and shot.format=="PNG","Wrong screen format")
        return bytes(pixel==(255,255,255) for pixel in shot.convert("RGB").getdata())


def check_reply(folder,page,item,start,tick,*,origin=(16,167)):
    lines = tuple(row["text"] for row in item["rows"])
    lettering = combined.LetteredPage(lines,(),glyphs=batch.FONT)
    blocks = tuple((latin.compose(line,batch.FONT)[1]+15)//16 for line in lines)
    # The first reply shares the pattern atlas with the previous speaker.
    starts = tuple(start+sum(blocks[:i]) for i in range(len(lines)))
    path = folder/f"page{page}"
    frame = opening_english.verify_tiles(path.with_suffix(".bin").read_bytes(),lettering,blocks,
                                         starts=starts,slots=9,height=3)
    check(frame==tick,"Changed reply timing")
    pixels = foreground(path.with_suffix(".png"))
    ink = {(x,y+16*i) for i,line in enumerate(lines) for x,y in lettering.ink(line)}
    left,top = origin
    shown = {(x,y) for x in range(144) for y in range(48)
             if pixels[(top+y)*256+left+x]}
    check(shown==ink,"Wrong visible Bold text")


def verify(root,rom,image,info,items):
    jp,en = root/"tornado",root/"english"
    old,markers,names,stock = return_check.compare_path(jp,en,rom,Tornado.EVENT,items,info,
                                                        Tornado.EVENT,(13883,"step"))
    check((len(old),len(markers),len(names),stock)==(808,24,71,553),"Changed drawing routes")
    alt,blocks,substitutions,draws = return_check.compare_path(
        root/"jp-alt",root/"en-alt",rom,Tornado.EVENT,items,info,Tornado.EVENT,(13849,"step"))
    check((len(alt),blocks,substitutions,draws)==(776,markers,names,527),"Wrong alternate draw path")
    check_reply(en,21,items[0],2,12253)
    check_reply(en,25,items[1],0,13162)
    pins = dict(image=r.sha(image),cases={})
    screens = {}
    for key,(number,last) in CASES.items():
        folder = root/key
        rows = list(linked_check.records(folder))
        trace = r.read_trace(folder)
        check(trace[-1][:2]==(last,"done"),"Incomplete "+key)
        if key in ALTERNATE:
            check((13684,"event","858 FC 2B6E 2DF1") in trace and rows[-1][5]==0,
                  "Missing transfer to 858")
            pages = [folder/f"page{i}.bin" for i in range(1,28)]
            check(set(folder.glob("page*.bin"))==set(pages) and
                  all(p.read_bytes()==(root/ALTERNATE[key]/p.name).read_bytes() for p in pages),
                  "Alternate route changed the conversation")
            pins["cases"][key] = dict(calls=r.sha(json.dumps(rows).encode()),
                                      trace=r.sha((folder/"trace.tsv").read_bytes()))
            continue
        if key!="plan":
            inventory(key,trace)
        if number==0x852:
            clears(rows,[(8265,0),(9166,0),(9522,1),(10605,0),(11326,0),(13305,0),(13482,1)])
            check((13809,"event","853 FC 2870 29F4") in trace,"Missing transfer to 853")
        elif key=="plan":
            clears(rows,[(9525,1)])
            check(any(row[2:4]==(0x85A,0xFC2F0A) and row[5:7]==(1,0xFC2D8E) for row in rows),
                  "Missing call to 85A")
        elif key=="newline":
            seen = [(row[3],row[9],row[10],row[12]) for row in rows if 7888<=row[0]<=7892]
            check(seen==[(0xFC2E06,0,0,256),(0xFC2E0C,0,0,256),(0xFC2E0D,0,0,512),
                         (0xFC2E0D,64,1,0)],"Changed newline or first-glyph retry")
        elif key=="kit":
            clears(rows,[(8032,1)])
        if number in (0x852,0x853):
            idx = next(i for i,row in enumerate(rows) if row[3]==0xFC28AC)
            target = {"packed":0xFA535D,"capped":0xFC28B2}.get(key,0xFC28AE)
            check(rows[idx+1][3]==target and rows[idx+1][5]==rows[idx][5],"Wrong grant branch")
        # End the two stress traces at the first dispatch after the grant.
        if key in ("packed","capped"):
            rows = rows[:idx+2]
        result = dict(calls=r.sha(json.dumps(rows).encode()),trace=r.sha((folder/"trace.tsv").read_bytes()))
        if number==0x852:
            pages = [folder/f"page{i}.bin" for i in range(1,29)]
            check(set(folder.glob("page*.bin"))==set(pages),"Incomplete Tornado pages")
            for i,path in enumerate(pages,1):
                if i not in (21,25):
                    check(path.read_bytes()==(jp/path.name).read_bytes(),"Changed Japanese tiles")
            result["tiles"] = r.sha(b"".join(p.read_bytes() for p in pages))
            screens[key] = [foreground(p.with_suffix(".png")) for p in pages]
            result["foreground"] = r.sha(b"".join(screens[key]))
        pins["cases"][key] = result
    changed = [i for i,(a,b) in enumerate(zip(screens["tornado"],screens["english"]),1) if a!=b]
    check(changed==[21,25],"Unexpected visible changes in the scene")
    return pins


def gallery(root,items):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Tornado · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#edf3ec;font:17px/1.55 system-ui;max-width:1044px;margin:3em auto;padding:0 1em}
h1,h2,summary{color:#ffdc97;line-height:1.25}h2{margin-bottom:.2em}p{max-width:74ch}
figcaption,small{color:#b9d6ca}section{display:grid;grid-template-columns:repeat(2,1fr);gap:1em}
figure{margin:.7em 0}img{width:100%;image-rendering:pixelated;display:block;margin-top:.4em}
details{border-top:1px solid #40524f;margin-top:1em;padding:.9em 0}summary{cursor:pointer}
@media(max-width:650px){section{grid-template-columns:1fr}body{margin:1em auto}}
</style><body><h1>A deal with the Tornado</h1>
<p>Two replies from the Steam translation, drawn in Bold by a temporary Super Famicom cartridge.
These Mesen captures use Katarina’s room to play the conversation on demand.
The game pauses on the same frame in both languages.</p>"""]

    def panel(key,i,label):
        path = root/key/f"page{i}"
        data = base64.b64encode(path.with_suffix(".png").read_bytes()).decode()
        tick = int.from_bytes(path.with_suffix(".bin").read_bytes()[:2],"little")
        parts.append(f'<figure><figcaption>{label} · frame {tick}</figcaption>'
                     f'<img alt="{label}, page {i}" src="data:image/png;base64,{data}"></figure>')

    for page,item in zip((21,25),items):
        reply = " ".join(row["text"] for row in item["rows"])
        widths = " and ".join(str(row["pixels"]) for row in item["rows"])
        parts.append(f'<h2>“{reply}”</h2><small>Page {page} of 28 · {widths} pixels in a 144-pixel window</small><section>')
        panel("tornado",page,"Japanese original")
        panel("english",page,"English trial")
        parts.append("</section>")
    parts.append("""<details><summary>See the preceding question and the next Japanese page</summary>
<p>The other 26 page captures retain the original Japanese tiles. These two frames
come from the English trial.</p><section>""")
    panel("english",20,"Before the first reply")
    panel("english",26,"After the second reply")
    parts.append("""</section></details><p>Both versions enter the supply scene on frame 13809
and add the same 16 items. The playable pilot is unchanged.</p></body></html>""")
    (r.WORK/"tornado-review.html").write_text("\n".join(parts),encoding="utf-8")


def finish(root,rom,image,info,items):
    pins = json.loads((r.TEST/"grants.json").read_text())
    actual = verify(root,rom,image,info,items)
    for key in CASES:
        check(actual["cases"][key]==pins["cases"][key],"Changed replay "+key)
    check(actual==pins,"Changed Tornado reference")
    (root/"results.json").write_text(json.dumps(dict(passed=True,**actual),indent=2)+"\n")
    gallery(root,items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="grants-"))
    print(root,flush=True)
    builds = build()
    capture(root,*builds[:2],args.jobs)
    finish(root,*builds)
    print("PASS nine inventory and window replays. Open work/tornado-review.html")


if __name__=="__main__":
    main()
