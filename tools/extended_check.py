"""Check the arrest, the nested B60 addition and the live name in 8CF."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import grant_check, linked_check, regression as r, return_check, sfc, window_batch, windows
from .remaster import check


class Arrest:
    EVENT = 0x40D
    START,END = 0x3B0A35,0x3B0C4B
    DIGEST = "3b684934cebbd45217fb37272461213a31ae4db1d6ea46f53be1b1500ff6cb2c"


class Name:
    EVENT = 0x8CF
    START,END = 0x3C5004,0x3C50A4
    DIGEST = "9b86b5f56e0d4f633fbabc93de2b3c8472d4d7dc3730baebc8dd7fe2b023176d"


def name_trial(db,rom,event):
    """Test two shared windows in this route only, preserving both pauses."""
    ops = windows.decode(rom,Name.START,Name.END)
    edits = []
    for item,line in zip(event["passages"],(17854,17868)):
        check(item["line"]==line and item["issue"]=="shared window or exit" and
              item["cursor"]==[0,0] and (item["width"],item["height"])==(9,3),"Changed conversation")
        start = int(item["offset"],16)
        end = start+item["size"]-1
        check(ops[end].code==0x2C and ops[end+1].code==0x28,"Changed speaker switch")
        tokens = json.loads(db.execute("SELECT en_cells FROM messages WHERE line=?",(line,)).fetchone()[0])
        check(tokens[1]=="*pause" and not any(tokens[2:]),"Changed pause")
        text = tokens[0]
        if line==17854:
            # Avoid leaving the final word on its own line.
            check(text=="I caught you, so no running away!","Changed opening")
            text = ["I caught you, so","*newline","no running away!"]
        else:
            text = [text]
        draws = sum(start<=pc<end for pc in ops)
        row = window_batch.compile_line(sfc.symbols(text),windows.Window(9,3),draws)
        check("payload" in row,"Shared window no longer fits")
        edits.append(dict(row,line=line,offset=item["offset"],stop=f"{end:06X}"))
    check(len(edits)==2,"Missing shared speech")
    blob = window_batch.assemble(rom,ops,edits)
    return dict(copy=blob.hex(),passages=edits)


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        events = window_batch.scan(db,rom)["events"]
        name = name_trial(db,rom,events["8CF"])
    trials = {}
    for source,event in ((Arrest,events["40D"]),(Name,name)):
        image,info = return_check.trial(rom,source,event)
        items = [i for i in event["passages"] if "payload" in i]
        trials[source.EVENT] = (image,info,items)
    return rom,trials


CASES = {"arrest":(0x40D,12100),"protected":(0x40D,12100),"wait":(0x412,18800),
         "carry":(0xB60,13900),"name":(0x8CF,10500),"custom":(0x8CF,10500),"empty":(0x8CF,10500)}


def capture(root,rom,trials,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for key,(n,last) in CASES.items():
            images = {"jp":rom}
            if n in trials:
                images["en"] = trials[n][0]
            for lang,image in images.items():
                tasks.append(pool.submit(linked_check.replay,root,lang+"-"+key,image,fixture=key,
                                         return_event=n,extended_last=last))
        for task in tasks:
            task.result()


def sample(trace,tag):
    values = [(tick,bytes.fromhex(value)) for tick,kind,value in trace if kind==tag]
    check(len(values)==1,"Missing or repeated "+tag)
    return values[0]


def check_storage(before,after,protected):
    """Compare the party count, all worn slots, bag pairs and storage counts."""
    check(len(before)==329 and before[0]==1,"Wrong arrest party")
    gear,bag,store = 1,9,73
    equipment = "70 14 00 05 A9 FF 71 14" if protected else "34 14 00 05 A9 FF FF FF"
    contents = "70 03 14 02 F1 00" if protected else "90 01 C0 01 F1 00"
    check(before[gear:bag]==bytes.fromhex(equipment) and
          before[bag:store]==bytes.fromhex(contents)+bytes(58),"Unexpected arrest fixture")
    want = bytearray(before)
    want[gear:bag] = bytes.fromhex("70 FF FF FF FF FF 71 FF") if protected else b"\xff"*8
    want[bag:bag+4] = bytes.fromhex("FF 00 FF 00")
    additions = {0:1,5:1,0x14:1,0xA9:1}
    if protected:
        check(before[store+0x14]==98,"Missing near-full stack")
        additions.update({0x14:4,0x70:3})
    else:
        additions.update({0x34:1,0x90:1,0xC0:1})
    for item,count in additions.items():
        want[store+item] = min(99,want[store+item]+count)
    check(want==after,"Wrong seizure or storage change")


def check_sum(key,trace,rows):
    nested = key=="wait"
    tick = 18251 if nested else 13391
    initial = 0 if nested else 65535
    frame,data = sample(trace,"sum")
    check(frame==tick and data==initial.to_bytes(4,"little")+(1000000).to_bytes(4,"little"),
          "Changed addition inputs")
    check(sample(trace,"total")==(tick+1,(initial+1000000).to_bytes(4,"little")),"Wrong 32-bit sum")
    if nested:
        check((10064,"event","B59 FC CA7B D01B") in trace and
              (12677,"event","B60 FC D324 D48B") in trace,"Missing B59 transfer")
    observed = [row for row in rows if tick<=row[0]<=tick+1]
    check([(row[1],row[3],row[5]) for row in observed]==
          [("step",0xFCD41D,int(nested)),("observe",0xFCD41E,int(nested)),
           ("step",0xFCD41F,int(nested))],"Wrong B60 continuation")
    if nested:
        check(all(row[6:8]==(0xFB0E28,0x0E28) for row in observed),"Lost return to 412")


def check_name(rom,key,trace,rows):
    tick,source = sample(trace,"name")
    index,leader = source[:2]
    check(tick==10248 and leader==7 and len(source)==10,"Wrong name fixture")
    if key=="name":
        check(index==0x21,"Unexpected table name")
        start = 0x3D1480+index*8
        expected = rom[start:start+6]
        offsets = (0,1,2,3,4,5)
    else:
        check(index==leader,"Missing custom name")
        expected = bytes.fromhex("87 91 A9 96 20 E0 54 55") if key=="custom" else b""
        check(source[2:]==expected if expected else source[2]==0x50,"Changed name input")
        offsets = (0,1,2,3,4,6,7) if expected else ()
    # A zero-length buffer pops before the next dispatch. Bytes outside the
    # saved limit can still contain a previous substitution.
    frame,buffer = sample(trace,"buffer")
    check(frame==tick+(1 if expected else 2) and buffer[:len(expected)]==expected,"Wrong name buffer")
    calls = [row for row in rows if tick<row[0]<=tick+len(offsets)+2]
    pcs = [0x7ED56D+i for i in offsets]
    limit = 0xD56D+len(expected)
    check([(row[1],row[3]) for row in calls]==
          [("step",pc) for pc in pcs]+[("pop",0x7E0000+limit),("step",0xFC507C)],"Bad name dispatches")
    check(all(row[4:8]==(limit,1,0xFC507C,0x50A4) for row in calls[:-1]) and
          calls[-1][5]==0 and calls[-1][12]==0x200+len(offsets),"Wrong name return or cursor")


def check_pages(jp,en,items,arrest):
    # Page, first tile block, capture frame and inner top left.
    selected = [(16,9,11164,(40,143))] if arrest else [(1,0,7896,(64,111)),(3,0,8467,(64,111))]
    check(len(selected)==len(items),"Wrong replacement count")
    for (number,start,tick,origin),item in zip(selected,items):
        grant_check.check_reply(en,number,item,start,tick,origin=origin)
    pages = range(1,18 if arrest else 11)
    masks = {}
    hashes = {}
    for folder in (jp,en):
        paths = [folder/f"page{i}.bin" for i in pages]
        check(set(paths)==set(folder.glob("page*.bin")),"Missing dialogue page")
        masks[folder] = [grant_check.foreground(p.with_suffix(".png")) for p in paths]
        hashes[folder.name] = dict(tiles=r.sha(b"".join(p.read_bytes() for p in paths)),
                                   foreground=r.sha(b"".join(masks[folder])))
    changed = {page for page,*_ in selected}
    for i in pages:
        path = f"page{i}.bin"
        check(((jp/path).read_bytes()!=(en/path).read_bytes())==(i in changed),"Unexpected tile change")
        check((masks[jp][i-1]!=masks[en][i-1])==(i in changed),"Unexpected visible change")
    return hashes


def verify(root,rom,trials):
    pins = dict(images={f"{n:03X}":r.sha(image) for n,(image,_,_) in trials.items()},cases={})
    for key,(n,last) in CASES.items():
        jp,en = (root/(lang+"-"+key) for lang in ("jp","en"))
        trace = r.read_trace(jp)
        rows = list(linked_check.records(jp))
        check(trace[-1][:2]==(last,"done") and rows[-1][1]=="done","Incomplete "+key)
        case = pins["cases"][key] = dict(calls=r.sha((jp/"calls.tsv").read_bytes()),
                                        trace=r.sha((jp/"trace.tsv").read_bytes()))
        if n not in trials:
            check_sum(key,trace,rows)
            continue
        arrest = n==Arrest.EVENT
        if arrest:
            start,before = sample(trace,"seize")
            stop,after = sample(trace,"stored")
            check((start,stop)==(11679,11680) and
                  [row[3] for row in rows if start<=row[0]<=stop]==[0xFB0C3D,0xFB0C3E,0xFB0C3F],
                  "Changed storage command")
            check_storage(before,after,key=="protected")
        else:
            check_name(rom,key,trace,rows)
        _,info,items = trials[n]
        retained = n if arrest else (0x8CF,0x8DF)
        _,markers,_,_ = return_check.compare_path(jp,en,rom,n,items,info,retained,
                                                  (11862 if arrest else 10444,"done"))
        check(len(markers)==(6 if arrest else 18),"Wrong English draw count")
        case["pages"] = check_pages(jp,en,items,arrest)
    return pins


def gallery(root):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The arrest and a changing name · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#edf3ec;font:17px/1.55 system-ui;max-width:1044px;margin:3em auto;padding:0 1em}
h1,h2,summary{color:#ffdc97;line-height:1.25}h2{margin-bottom:.2em}p{max-width:74ch}
figcaption,small{color:#b9d6ca}section{display:grid;grid-template-columns:repeat(2,1fr);gap:1em}
figure{margin:.7em 0}img{width:100%;image-rendering:pixelated;display:block;margin-top:.4em}
details{border-top:1px solid #40524f;margin-top:1em;padding:.9em 0}summary{cursor:pointer}
@media(max-width:650px){section{grid-template-columns:1fr}body{margin:1em auto}}
</style><body><h1>The arrest and a changing name</h1>
<p>Three replies from the Steam script in the original game. Each pair shows the
same moment on two Mesen runs. The English trials use Bold in a 144-pixel window.</p>
<h2>“Apologies, Milady.”</h2>
<p>Look at the lower window. The reply takes 94 pixels. The question above stays
in Japanese. Later, the game moves the same items into storage on both runs.</p>"""]

    def panel(key,page,label):
        path = root/key/f"page{page}"
        data = base64.b64encode(path.with_suffix(".png").read_bytes()).decode()
        tick = int.from_bytes(path.with_suffix(".bin").read_bytes()[:2],"little")
        parts.append(f'<figure><figcaption>{label} · frame {tick}</figcaption>'
                     f'<img alt="{label}, page {page}" src="data:image/png;base64,{data}"></figure>')

    def pair(key,page):
        parts.append("<section>")
        panel("jp-"+key,page,"Japanese original")
        panel("en-"+key,page,"English trial")
        parts.append("</section>")

    pair("arrest",16)
    parts.append("""<h2>“I caught you, so no running away!”</h2>
<p>This conversation runs in Katarina’s room for repeatable testing.
The break after “so” balances the two rows at 86 and 88 pixels.</p>""")
    pair("name",1)
    parts.append("""<h2>“I don’t have any.”</h2>
<p>One Japanese page comes between these lines. The game clears the first window
and reuses it for this 89-pixel reply.</p>""")
    pair("name",3)
    parts.append("""<h2>How the name appears</h2>
<p>Watch the third row of the last window. The original game chooses a name at
runtime. The trial keeps this page in Japanese.</p>""")
    pair("name",10)
    parts.append("""<details><summary>Compare a full name with an empty one</summary>
<p>These English trials supply test data in emulator memory. The full name uses
eight bytes for seven glyphs. The empty name leaves the third row blank.</p><section>""")
    panel("en-custom",10,"Eight-byte test name")
    panel("en-empty",10,"Empty name")
    parts.append("</section></details><p>These temporary cartridges leave the playable pilot unchanged.</p></body></html>")
    (r.WORK/"extended-review.html").write_text("\n".join(parts),encoding="utf-8")


def finish(root,rom,trials):
    actual = verify(root,rom,trials)
    refs = json.loads((r.TEST/"extended.json").read_text())
    check(actual["images"]==refs["images"],"Changed trial image")
    for key in CASES:
        check(actual["cases"][key]==refs["cases"][key],"Changed replay "+key)
    check(refs==actual,"Changed replay set")
    (root/"results.json").write_text(json.dumps(dict(passed=True,**actual),indent=2)+"\n")
    gallery(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="extended-"))
    print(root,flush=True)
    rom,trials = build()
    capture(root,rom,trials,args.jobs)
    finish(root,rom,trials)
    print("PASS 12 storage, addition and name replays. Open work/extended-review.html")


if __name__=="__main__":
    main()
