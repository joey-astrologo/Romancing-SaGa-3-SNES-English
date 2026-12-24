"""Replay inherited menus and queued choices in temporary Japanese Rev 1 sessions."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace

from . import batch, font, latin, linked_check, regression as r, return_check, sfc, window_batch, windows
from .remaster import check

# The two four-row menus share the original final row. Pin the Japanese bytes
# individually because the general matching table still lacks some of their kanji.
MENUS = {
    "battle":(0x95F,55976,("f9215920b9212d","f92159213320fa","21bb21c3213d2111","6180816420ce63"),
              ("戦闘開始","戦闘準備","状況説明","ちょっと待て")),
    "train":(0xAAE,18821,("228c22b620b9212d","228c22b6213320fa","228c22b6213d2111","6180816420ce63"),
             ("演習開始","演習準備","演習説明","ちょっと待て")),
}


def compile_menu(db,program,key):
    number,first,japanese,labels = MENUS[key]
    rom = program.rom
    start,stop = program.bounds[number]
    ops = program.event(number)
    rows = [op.end for op in ops.values() if op.code==0x26]
    check(len(rows)==4,"Wrong menu size")
    edits = []
    for i,pos in enumerate(rows):
        line = first+2*i
        ja,en = db.execute("SELECT ja_cells,en_cells FROM messages WHERE line=?",(line,)).fetchone()
        ja,en = json.loads(ja),json.loads(en)
        check(ja==[labels[i]]+(["*newline"] if i<3 else []) and en[1:]==ja[1:],"Wrong menu match")
        source = b"\xe6"*5+bytes.fromhex(japanese[i])
        end = pos+len(source)
        check(rom[pos:end]==source and ops[end].code==(0x24 if i<3 else 0x27),"Changed menu row")
        # Keep all 26 row markers and the original budget of 9, 9, 9, 11 draws.
        row = batch.pack(" "*12+en[0],14)
        data = bytes.fromhex(row["encoded"])
        draws = sum(pos<=pc<end for pc in ops)
        padding = draws-batch.decode(data)[1]
        check(padding>=0,"Too many menu blocks")
        data += bytes.fromhex("4E 01 50")*padding
        edits.append(dict(line=line,text=en[0],offset=f"{pos:06X}",stop=f"{end:06X}",payload=data.hex()))
    blob = window_batch.assemble(rom,ops,edits)
    source = SimpleNamespace(EVENT=number,START=start,END=stop,DIGEST=r.sha(rom[start:stop]))
    image,info = return_check.trial(rom,source,dict(copy=blob.hex(),passages=edits),menu=True)
    return image,info,edits


def build():
    rom = r.rom_bytes()
    program = windows.Program(rom,{e:(a,b) for e,_,a,b in sfc.event_ranges(rom)})
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        trials = {key:compile_menu(db,program,key) for key in MENUS}
    return rom,trials


def cases():
    for i in range(4):
        yield f"battle{i}",0xAAC,8003+24*i
        yield f"train{i}",0xAAC,7996+24*i
    for i in range(3):
        yield f"pray{i}",0x032,8112+24*i
        yield f"answer{i}",0x447,8210
    for i in range(2):
        yield f"formal{i}1",0x478,8500
        yield f"story{i}",0x528,8490


def capture(root,rom,trials,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for case,n,last in cases():
            images = {"jp":rom}
            if n==0xAAC:
                images["en"] = trials[case[:-1]][0]
            for lang,image in images.items():
                tasks.append(pool.submit(linked_check.replay,root,lang+"-"+case,image,
                                         fixture=case,return_event=n,menu_last=last))
        for task in tasks:
            task.result()


def render(folder,items,selected,tick,*,size=(14,4),origin=(16,119),indent=12):
    """Check each visible Bold pixel, highlight and the underlying VRAM tiles."""
    from PIL import Image
    data = (folder/"menu.bin").read_bytes()
    width,height = size
    left,top = origin
    stride = width*4
    check(len(data)==2+height*stride*18 and int.from_bytes(data[:2],"little")==tick,"Missing menu tiles")
    with Image.open(folder/"menu1.png") as shot:
        photo = shot.convert("RGB")
    offset = 0
    for i,item in enumerate(items):
        text = " "*indent+item["text"]
        ink = latin.compose(text,batch.FONT)[0]
        blocks = (batch.width(text)+15)//16
        expected = font.tiles(ink,width,limit=width)
        for j in range(stride):
            pos = 2+(i*stride+j)*18
            check(data[pos+2:pos+18]==expected[j*16:j*16+16],"Changed menu tile")
            half,x = divmod(j,2*width)
            if x//2<blocks:
                base = 0x2C00 if selected==i else 0x2400
                tile = base+font.block_tile(offset+x//2)+x%2+16*half
                check(int.from_bytes(data[pos:pos+2],"little")==tile,"Changed tile index or palette")
        offset += blocks
        visible = set()
        for y in range(16):
            for x in range(width*16):
                red,g,b = photo.getpixel((left+x,top+16*i+y))
                if red==255 and g==b:
                    visible.add((x,y))
                    check((g<255)==(i==selected),"Wrong highlighted row")
        check(visible==ink,"Changed visible menu text")
    return r.sha(data)


def verify(root,rom,trials):
    pins = {"images":{key:r.sha(trial[0]) for key,trial in trials.items()},"cases":{}}
    for case,n,last in cases():
        jp = root/("jp-"+case)
        trace = r.read_trace(jp)
        pick = int(case[len("formal")] if n==0x478 else case[-1])
        count = 4 if n==0xAAC else 3 if n in (0x032,0x447) else 2
        choices = [f"{pick:02X} {count:02X}"]
        if n==0x478:
            choices.append("01 02")
        def values(tag):
            return [v for _,kind,v in trace if kind==tag]
        check(values("chosen")==choices and values("select")==([] if n==0x447 else choices),
              "Wrong menu selection in "+case)
        rows = list(linked_check.records(jp))
        result = pins["cases"][case] = dict(trace=r.sha((jp/"trace.tsv").read_bytes()))
        if n==0x447:
            check(any(row[3]==0xFB1D87 for row in rows) and rows[-1][:2]==(8081+24*pick,"done"),
                  "Missing common reply")
        else:
            decision = next(t for t,k,_ in trace if k=="select")
            step = next(row for row in rows if row[0]==decision+1 and row[1]=="step")
            if n==0xAAC:
                key = case[:-1]
                en = root/("en-"+case)
                _,info,items = trials[key]
                number = MENUS[key][0]
                battle = key=="battle"
                targets = ((0xFC30CA,0xFCA624,0xFCA5E2,0xFCA5E4) if battle else
                           (0xFCA700,0xFCA7DE,0xFCA684,0xFCA686))
                check(step[3]==targets[pick],"Changed menu destination")
                # Stop at the first dispatch after selection. The next scene
                # can already be running by the time Mesen stops the capture.
                end = (decision+1,"pop" if pick==3 else "step")
                rows,*_ = return_check.compare_path(jp,en,rom,number,items,info,number,end,
                                                    7916 if battle else 7910,through=decision+1)
                tick = next(t for t,k,_ in trace if k=="chosen")
                result.update(jp=r.sha((jp/"menu.bin").read_bytes()),en=render(en,items,pick,tick))
            elif n==0x032:
                check(step[3]==(0xFA14D2,0xFA14D4,0xFA14CA)[pick],"Changed prayer destination")
                rows = [row for row in rows if row[0]<=decision+1]
            else:
                action,resume = ((0x479+pick,0xFB297D) if n==0x478 else
                                 ((0x529,windows.QUEUE_NOP)[pick],0xFB6412))
                check(values("queue")==[f"{action:04X} {resume:06X}"],"Changed queued action")
                if action==windows.QUEUE_NOP:
                    check(step[3]==resume and step[5]==0,"Unexpected call")
                else:
                    check(step[2]==action and step[5:7]==(1,resume),"Wrong saved return address")
                if n==0x478:
                    check(any(row[3]==resume and row[5]==0 for row in rows),"Missing return")
        result["dispatch"] = r.sha(json.dumps(rows).encode())
        check(trace[-1][:2]==(last,"done"),"Incomplete replay")
    return pins


def gallery(root,trials):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Battle and training choices · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#ecf1ec;font:17px/1.5 system-ui;max-width:1050px;margin:3em auto;padding:0 1em}
h1,h2,summary{color:#ffdc97}h1{line-height:1.1}p{max-width:75ch}
details{border-top:1px solid #40524f;padding:.65em 0}
summary{cursor:pointer;font-weight:600}small,figcaption{color:#b9d6ca;font-weight:400}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
figure{margin:.8em 0}img{width:100%;image-rendering:pixelated;display:block;margin-top:.5em}
@media(max-width:650px){section{grid-template-columns:1fr}body{margin:1em auto}}
</style><body><h1>Battle and training choices</h1>
<p>Expand a row to see the same selection in Japanese and English. The selected
letters pulse red. Both screenshots come from Mesen on the same frame.</p>
<p>These tests open each menu in Katarina’s room so we can repeat every choice.
The English labels use the Steam wording and the pilot’s Bold spacing. Each line has
176 pixels available after the left margin.</p>"""]
    for key,title in (("battle","Battle"),("train","Training")):
        parts.append(f"<h2>{title}</h2>")
        for i,item in enumerate(trials[key][2]):
            text = item["text"]
            opened = " open" if i==0 else ""
            parts.append(f'<details{opened}><summary>{i+1}. {text} · <small>{batch.width(text)} px</small>'
                         '</summary><section>')
            for lang,caption in (("jp","Japanese original"),("en","English trial")):
                path = root/f"{lang}-{key}{i}"
                tick = int.from_bytes((path/"menu.bin").read_bytes()[:2],"little")
                data = base64.b64encode((path/"menu1.png").read_bytes()).decode()
                parts.append(f'<figure><figcaption>{caption} · frame {tick}</figcaption>'
                             f'<img alt="{caption}, {text} selected" src="data:image/png;base64,{data}"></figure>')
            parts.append("</section></details>")
    parts.append("""<p>Each comparison ends at the first command after the choice.
These temporary cartridges leave the playable pilot unchanged.</p></body></html>""")
    (r.WORK/"menu-review.html").write_text("\n".join(parts),encoding="utf-8")


def finish(root,rom,trials):
    actual = verify(root,rom,trials)
    expected = json.loads((r.TEST/"menus.json").read_text())
    check(actual["images"]==expected["images"],"Changed menu trial")
    for case in actual["cases"]:
        check(actual["cases"][case]==expected["cases"][case],"Changed reference for "+case)
    check(actual==expected,"Missing menu replay")
    (root/"results.json").write_text(json.dumps(dict(passed=True,**actual),indent=2)+"\n")
    gallery(root,trials)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="menus-"))
    print(root,flush=True)
    rom,trials = build()
    capture(root,rom,trials,args.jobs)
    finish(root,rom,trials)
    print("PASS 26 menu replays. Open work/menu-review.html")


if __name__=="__main__":
    main()
