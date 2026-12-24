"""Replay the item check, equipment transfer and one translated reward scene."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile

from . import alphabet_check, linked_check, regression as r, return_check, window_batch
from .remaster import check


class Reward:
    EVENT = 0x5C5
    START,END = 0x3B95A0,0x3B9665
    DIGEST = "9c210e7cb3adfbbda91962685fff6212894e9ac6121bea2964bb08c816e32c6d"


# Event, game state and final capture frame. Only the two reward paths use English.
CASES = {"reward":(0x5C5,"missing",9700), "owned":(0x5C5,"bag",8060),
         "crystal":(0x0A4,"equipped",8180), "empty":(0x0A4,"missing",8080),
         "transfer":(0x756,"stow",9210), "full":(0x756,"full",9210),
         "absent":(0xA20,"absent",10760)}


def build():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        event = window_batch.scan(db,rom)["events"]["5C5"]
    image,info = return_check.trial(rom,Reward,event)
    return rom,image,info,event


def capture(root,rom,image,jobs):
    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for key,(n,variant,last) in CASES.items():
            for lang,data in (("jp",rom),("en",image)):
                if lang=="en" and n!=Reward.EVENT:
                    continue
                tasks.append(pool.submit(linked_check.replay,root,lang+"-"+key,data,
                                         fixture=variant,return_event=n,party_last=last))
        for task in tasks:
            task.result()


# Original command addresses, execution frames and amount to advance the script.
COMMANDS = {"reward":(0xFB95B2,7877,5), "owned":(0xFB95B2,7877,3),
            "crystal":(0xFA3237,8032,3), "empty":(0xFA3237,8032,5),
            "transfer":(0xFBF9C9,9179,3), "full":(0xFBF9C9,9179,3),
            "absent":(0xFC9131,10610,3)}


def check_items(key,before,after,final):
    """Compare the entire observed party header, equipment, bag and storage."""
    # One member in each fixture. Byte offsets follow the fields in party.lua.
    check(len(before)==330 and before[0]==1,"Wrong party snapshot")
    equipment,bag,store = 2,10,74
    want = bytearray(before)
    if key in ("transfer","full"):
        check(before[1]==9 and before[bag:bag+2]==b"\x07\x02","Wrong transfer fixture")
        slots = bytes.fromhex("07 14 14 FF FF FF FF 07" if key=="full" else "07 14 FF FF FF FF FF 07")
        check(before[equipment:bag]==slots,"Wrong equipped items")
        want[equipment:bag] = b"\xff"*8
        want[bag+1] = 4
        if key=="transfer":
            check(before[bag+4:bag+6]==b"\xff\x00","Expected free slot")
            want[bag+4:bag+6] = b"\x14\x01"
        else:
            check(0xFF not in before[bag:store:2] and before[store+20]==98,"Wrong full bag")
            want[store+20] = 99
    elif key=="absent":
        check(before[1]!=9,"Expected member 09 to be absent")
    else:
        item = 7 if key in ("crystal","empty") else 0xF0
        if key=="owned":
            check(before[bag+4:bag+6]==b"\xf0\x01","Expected one Eraticator")
        check((item in before[equipment:bag])==(key=="crystal") and
              (item in before[bag:store:2])==(key=="owned"),"Wrong item location")
    check(after==want,"Unexpected change during item command")
    if key=="reward":
        check(before[bag+5]==0,"Reward slot occupied")
        want[bag+4:bag+6] = b"\xf0\x01"
    if key in ("reward","owned","empty","absent"):
        check(final==want,"Incorrect final inventory")


def verify_command(folder,key,relocated=False):
    address,tick,advance = COMMANDS[key]
    if relocated:
        address = 0xFCE060+address-0xFB95A0  # Before the only replacement.
    rows = list(linked_check.records(folder))
    index, = [i for i,row in enumerate(rows) if row[1]=="observe"]
    start,handler,end = rows[index-1:index+2]
    check(start[:2]==(tick,"step") and end[:2]==(tick+1,"step") and
          (start[3],handler[3],end[3])==(address,address+1,address+advance),
          "Wrong item command or branch")
    check(start[4:]==handler[4:]==end[4:],"Changed window or return stack")
    trace = r.read_trace(folder)
    records = [(t,k,bytes.fromhex(v)) for t,k,v in trace if k in ("before","after","final")]
    check([(t,k) for t,k,_ in records[:2]]==[(tick,"before"),(tick+1,"after")],
          "Missing item snapshots")
    states = {k:data for _,k,data in records}
    check(len(records)==len(states),"Repeated item snapshot")
    check_items(key,states["before"],states["after"],states.get("final"))
    return dict(frame=tick,advance=advance,records=len(rows))


def verify_reward(root,rom,info,event):
    item, = [p for p in event["passages"] if "payload" in p]
    check(item["line"]==82273 and item["padding"]==1 and item["after_call"],"Changed reward line")
    for key,last in (("reward",9526),("owned",8036)):
        jp,en = (root/(lang+"-"+key) for lang in ("jp","en"))
        _,markers,_,_ = return_check.compare_path(jp,en,rom,Reward.EVENT,[item],info,
                                                  0xBC7,(last,"done"),expect_text=key=="reward")
        check(len(markers)==(9 if key=="reward" else 0),"Wrong English draw count")
        for path in jp.glob("page*.bin"):
            if path.name=="page4.bin":
                tick = alphabet_check.check_page(en/path.name,("This should do the trick.",))
                check(tick==8468==int.from_bytes(path.read_bytes()[:2],"little"),"Wrong reward frame")
            else:
                check(path.read_bytes()==(en/path.name).read_bytes(),"Changed Japanese tiles")


def fingerprints(root,image):
    result = dict(image=r.sha(image))
    for key,(number,_,_) in CASES.items():
        for lang in (("jp","en") if number==Reward.EVENT else ("jp",)):
            folder = root/(lang+"-"+key)
            result[folder.name] = dict(calls=r.sha((folder/"calls.tsv").read_bytes()),
                                       trace=r.sha((folder/"trace.tsv").read_bytes()))
    # Only the room light at (85,84) blinks independently of the script.
    for lang in ("jp","en"):
        folder = root/(lang+"-reward")
        check(len(list(folder.glob("page*.bin")))==7,"Incomplete reward pages")
        pages = [folder/f"page{i}" for i in range(1,8)]
        boxes = ((0,0,256,84),(0,84,85,91),(91,84,256,91),(0,91,256,224))
        result[folder.name].update(
            screens=r.sha("".join(r.screenshot(p.with_suffix(".png"),box) for p in pages for box in boxes).encode()),
            tiles=r.sha(b"".join(p.with_suffix(".bin").read_bytes() for p in pages)))
    return result


def finish(root,rom,image,info,event):
    check(r.sha(image)==info["sha256"],"Wrong reward cartridge")
    cases = {}
    for key,(number,_,_) in CASES.items():
        cases[key] = verify_command(root/("jp-"+key),key)
        if number==Reward.EVENT:
            check(verify_command(root/("en-"+key),key,True)==cases[key],"Changed reward path")
    verify_reward(root,rom,info,event)
    pins = json.loads((r.TEST/"party.json").read_text())
    for key,value in fingerprints(root,image).items():
        check(value==pins[key],"Changed item reference "+key)
    (root/"results.json").write_text(json.dumps(dict(passed=True,cases=cases,trial=info),indent=2)+"\n")


def gallery(root):
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Eraticator · Romancing SaGa 3</title>
<style>
body{background:#101819;color:#f5ecdd;margin:auto;max-width:1048px;padding:4vw;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia,serif;line-height:1.15;margin:.5em 0}h1{font-size:clamp(38px,6vw,62px)}
h2{margin-top:1.4em}p{color:#c9d5d2;max-width:75ch}small,figcaption,th{color:#efca83}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:24px}
figure{margin:0}img{width:100%;max-width:512px;image-rendering:pixelated}figcaption{margin-bottom:6px}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:.6em;border-bottom:1px solid #456}
</style><body><small>ROMANCING SAGA 3 &nbsp; / &nbsp; EVENT 5C5</small>
<h1>The Eraticator</h1>
<p>These Mesen captures trigger the conversation from Katarina’s room. The temporary English
cartridge changes one reply. Both games return from the same nested script before drawing it.</p>
<h2>“This should do the trick.”</h2>
<p>Steam line 82273 uses 130 of 144 pixels on a single row in Bold.
Both versions pause on frame 8456. These frames show the completed line.</p><section>"""]

    def panel(lang,i,caption):
        path = root/(lang+"-reward")/f"page{i}"
        tick = int.from_bytes(path.with_suffix(".bin").read_bytes()[:2],"little")
        data = base64.b64encode(path.with_suffix(".png").read_bytes()).decode()
        parts.append(f'<figure><figcaption>{caption} · frame {tick}</figcaption>'
                     f'<img alt="{caption}" src="data:image/png;base64,{data}"></figure>')

    panel("jp",4,"Japanese original")
    panel("en",4,"English trial")
    parts.append("""</section><h2>The surrounding conversation</h2>
<p>Both of these screens come from the English trial. All six surrounding pages keep the
original Japanese tile patterns and timing.</p><section>""")
    panel("en",3,"Before the reply")
    panel("en",5,"After the reply")
    parts.append("""</section><h2>Did the reward change?</h2>
<p>The tests read inventory directly from game memory.</p>
<table><thead><tr><th>Eraticators at start</th><th>Japanese at end</th><th>English at end</th>
<th>Finish frame</th></tr></thead><tbody>
<tr><td>0</td><td>1</td><td>1</td><td>9526</td></tr>
<tr><td>1</td><td>1</td><td>1</td><td>8036</td></tr>
</tbody></table><p>The route with the item already in the bag ends before the reply.</p></body></html>""")
    (r.WORK/"party-review.html").write_text("\n".join(parts),encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive job count")
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="items-"))
    print(root,flush=True)
    builds = build()
    capture(root,*builds[:2],args.jobs)
    finish(root,*builds)
    gallery(root)
    print("PASS nine item and equipment replays. Open work/party-review.html")


if __name__=="__main__":
    main()
