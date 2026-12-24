"""Translate two shop-local glyph lists and check purchase and sale behavior in Mesen."""
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile

from PIL import Image

from . import batch, item_fields, latin, latest, plus, regression as r, relocation, storage
from .remaster import check

CODE, TABLE = 0x5F960, 0x16A400
CALLS = (0x5A69E,0x5A6C0)
SCENES = {
    "buy": ((7950,"shop"),(8100,"list"),(8250,"quote"),(8430,"two"),
            (8610,"cancel"),(8790,"repeat"),(8970,"bought")),
    "sell": ((7950,"shop"),(8100,"list"),(8640,"sell"),(8820,"bag"),(9000,"offer"),(9180,"sold")),
    "poor": ((7950,"shop"),(8100,"list"),(8250,"refused")),
}


def assemble():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/"link").write_text("[objects]\nshop.o\n")
        subprocess.run(["wla-65816","-o","shop.o",r.ROOT/"asm/shop.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","shop.bin"],cwd=tmp,check=True)
        code = (path/"shop.bin").read_bytes()
    check(code.startswith(bytes.fromhex("08 da a2 00 00 80 05 08 da a2 10 00"))
          and len(code)<=0xA0,"Shop entry points moved or too large")
    return code


def cell_data(text,count,offset):
    """Split the same Bold run across several 16px source glyphs."""
    data = bytearray(count*32)
    for x,y in latin.compose(text,batch.FONT)[0]:
        x += offset-1
        check(0<=x<count*16 and 0<=y<16,"Shop label clipped")
        data[(x//16)*32+(y//8)*16+((x//8)%2)*8+y%8] |= 128>>(x%8)
    return data


def pack():
    # 8 heading cells followed by 21 action cells. A null pointer delegates
    # to the Japanese reader, preserving spaces, symbols and other messages.
    table = bytearray(64)
    for start,text,count,offset in ((0,"Shop",3,12),(5,"Items",3,9),(8,"Buy",2,8),
                                    (10,"Sell",2,9),(12,"items",3,0),(15,"x",1,4),
                                    (23,"In use",3,7)):
        for i in range(count):
            struct.pack_into("<H",table,2*(start+i),0xA400+len(table)+32*i)
        table.extend(cell_data(text,count,offset))
    # 買う and 売る have different endings from 買いに来た and 売りに来た.
    table[40:42],table[42:44] = table[18:20],table[22:24]
    return bytes(table)


def edits(rom):
    check(r.sha(rom)==r.HASHES["japanese"],"Expected Japanese Rev 1")
    chunks = [(CODE,assemble()),(TABLE,pack())]
    for pos,data in chunks:
        check(rom[pos:pos+len(data)]==b"\xff"*len(data),"Occupied shop storage")
    for i,pos in enumerate(CALLS):
        check(rom[pos:pos+3]==bytes.fromhex("20 03 de"),"Changed shop character reader")
        chunks.append((pos,struct.pack("<BH",0x20,0xF960+i*7)))
    return sorted(chunks)


def build(*,weapons=False):
    rom,expanded,audit,*rest = plus.build(expanded=True)
    plan = edits(rom)
    if weapons:
        from . import battle_weapons
        plan.extend(battle_weapons.edits(expanded))
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        free = storage.runs(rom,storage.reserved(db,rom,audit),minimum=16)
    for pos,data in plan:
        if len(data)>4:
            check(any(a<=pos and pos+len(data)<=b for a,b in free),f"Reserved storage at {pos:06X}")
    for span in audit["spans"]:
        start = int(span["offset"],16)
        if start!=relocation.HEADER:
            plan.append((start,expanded[start:start+span["size"]]))
    end = int(audit["events"]["401"]["end"],16)-relocation.BUS
    image,delta = relocation.apply(rom,plan,end)
    report = dict(audit,shop=True,weapons=weapons,parent=audit["sha256"])
    for key in ("sha256","checksum","spans","changed_bytes"):
        report[key] = delta[key]
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Shop patch round trip failed")
    report["ips"] = r.sha(patch)
    return rom,image,report,*rest


def capture(root,build,jobs):
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    def run(case):
        side,mode = case
        rom = build[side]
        folder = root/(("jp-" if side==0 else "en-")+mode)
        folder.mkdir()
        (folder/"initial.srm").write_bytes(r.fills()["FF"])
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            target = Path(tmp)/"shop.sfc"
            target.write_bytes(rom)
            env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
            env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),
                       RS_BUSINESS=str(r.TEST/"shop_prompts.lua"),RS_MODE=mode)
            with (folder/"run.log").open("w") as log:
                subprocess.run([r.MESEN,"--testrunner","--timeout=200",target,r.TEST/"opening.lua"],
                               cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=220,check=True)
            check(target.read_bytes()==rom,"Changed shop cartridge")
    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(run,[(i,mode) for i in (0,1) for mode in SCENES]))
    (root/"shop.json").write_text(json.dumps([r.sha(x) for x in build[:2]])+"\n")


def verify_trace(mode,rows):
    scenes = SCENES[mode]
    finish = scenes[-1][0]+10
    check(rows[:2]==[(0,"sram","8192"),(7877,"menu","00 00")] and rows[-1]==(finish,"done",str(finish)),
          "Incomplete shop route")
    expected = []
    for frame,key in scenes:
        wallet = 5000 if mode=="buy" else 100
        # The stock game reserves a zero-count slot on a quote, even after B.
        bag = "560211036A049305A706AC07C2084009"
        tail = "0900" if mode=="buy" and frame>=8250 else "FF00"
        if key=="bought":
            wallet,tail = 4400,"0901"
        if key=="sold":
            wallet,bag = 5099,"5601"+bag[4:]
        expected.append((frame,f"{key} {wallet} {bag}{tail}"))
    check([(f,v) for f,k,v in rows if k=="screen"]==expected,"Changed shop transaction")
    calls = [("B182",item_fields.BUY)]
    if mode=="buy":
        calls += [("B02F",(9,))]*2
    if mode=="sell":
        calls += [("64FC",item_fields.SELL),("B02F",(86,)),("64FC",item_fields.SELL)]
    check([v for _,k,v in rows if k=="item"]==[f"{caller} {item:02X} {512*(i%4):04X}"
          for caller,ids in calls for i,item in enumerate(ids)],"Changed item draw sequence")


# Reviewed Japanese quantity, unit and total cost at (48,206), including the currency sign.
PRICES = {
    "quote":"b72b0cbc6db793d2f0360cce837314199be8f9e462bd851f8a910eee0abe037e",
    "two":"5bc201c5c36218180d39d01b160e9d0f769f9bb7f2b8383e3b58a02e544a3346",
    "offer":"57ea180f5f5983e13810115037ff5c3f2248b6c8c6be40fbf8801451628b8a80",
}


def fields(key):
    yield 80,30,48,False,(("Shop",12),)
    if key in ("shop","sell"):
        yield 48,94,80,key=="shop",(("Buy",8),("items",32))
        yield 48,126,80,key=="sell",(("Sell",9),("items",32))
    elif key in ("bag","offer","sold"):
        yield 48,94,32,False,(("Sell",9),)
        yield 256,14,48,False,(("Items",9),)
    else:
        yield 48,94,32,False,(("Buy",8),)
    if key in ("quote","two","repeat"):
        yield 176,174,16,False,(("x",4),)
        yield 192,174,48,False,(("In use",7),)
    if key in ("quote","two","repeat","offer"):
        yield 64,206,16,False,(("x",4),)


def verify_prompts(key,screen,diff):
    for x,y,w,selected,runs in fields(key):
        box = (x,y,x+w,y+32)
        pixels = screen.crop(box).load()
        color = (0,0,255) if selected else (8,8,8)
        ink = {(cx+dx-1,cy*2+i,color) for label,dx in runs
               for cx,cy in latin.compose(label,batch.FONT)[0] for i in range(2)}
        seen = {(i,j,pixels[i,j]) for i in range(w) for j in range(32)
                if pixels[i,j] in ((8,8,8),(0,0,255))}
        check(seen==ink,f"Wrong shop lettering or selection on {key} at {x},{y}")
        diff.paste((0,0,0),box)
    check(diff.getbbox() is None,f"Changed pixels outside shop labels on {key} at {diff.getbbox()}")


def verify(root,build):
    rom,image = build[:2]
    check(json.loads((root/"shop.json").read_text())==[r.sha(rom),r.sha(image)],"Wrong shop cartridges")
    labels = item_fields.inventory_english.reviewed_names(rom)
    count = 0
    for mode,scenes in SCENES.items():
        left,right = root/("jp-"+mode),root/("en-"+mode)
        rows = r.read_trace(left)
        verify_trace(mode,rows)
        check(rows==r.read_trace(right),"Changed shop state or timing on "+mode)
        for _,key in scenes:
            with Image.open(left/(key+".png")) as a,Image.open(right/(key+".png")) as b:
                jp,en = a.convert("RGB"),b.convert("RGB")
            if key in PRICES or key=="repeat":
                check(r.sha(jp.crop((48,206,192,238)).tobytes())==PRICES["quote" if key=="repeat" else key],
                      "Wrong price or quantity on "+key)
            diff = item_fields.name_difference(key,jp,en,rom,labels)
            verify_prompts(key,en,diff)
            count += 1
    return count


def gallery(root):
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RS3 · Shop transactions</title>
<style>body{background:#101921;color:#eef1eb;font:17px/1.5 system-ui;max-width:1080px;margin:2em auto;padding:0 1em}
h1,h2{color:#ffda92;line-height:1.15}a,small{color:#a5dfd0}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
img{display:block;width:100%;image-rendering:pixelated}h2{margin:1.6em 0 .4em}
@media(max-width:700px){section{display:block}}</style>
<body><small>ROMANCING SaGa 3 · SHOP 2 · MESEN</small><h1>Buying and selling in Bold</h1>
<p>From Katarina’s opening, the test opens shop 2 and supplies eight item stacks.
It sets the wallet to 5,000 for the purchase. Every transaction uses the controller.
The Japanese stats below each item are still in progress.</p>
<nav><a href="#quote">Buy</a> · <a href="#sell">Sell</a> · <a href="#refused">Insufficient funds</a> ·
<a href="battle-weapons.html">Battle menus</a> · <a href="name-entry.html">Keyboard trial</a></nav>"""]
    for mode,name,title in (
        ("buy","shop","Buy items or sell items"),("buy","list","Choose a Broadsword"),
        ("buy","quote","One sword costs 600 aurum"),("buy","two","Two swords cost 1,200"),
        ("buy","cancel","Cancel and keep 5,000"),("buy","repeat","Ask for one sword again"),
        ("buy","bought","Buy one and keep 4,400"),("sell","sell","Switch to Sell items"),
        ("sell","bag","Select the Dragon Scale Shield"),("sell","offer","Offer of 4,999 for one shield"),
        ("sell","sold","One shield left and 5,099 in the wallet"),
        ("poor","refused","With only 100, the shop stays on the list")):
        html.append(f'<h2 id="{name}">{title}</h2><section>')
        for side,caption in (("jp","Japanese Rev 1"),("en","English shop")):
            data = base64.b64encode((root/(side+"-"+mode)/(name+".png")).read_bytes()).decode()
            html.append(f'<div><small>{caption}</small><img width="512" style="max-width:100%" '
                        f'alt="{caption} · {title}" src="data:image/png;base64,{data}"></div>')
        html.append("</section>")
    (r.WORK/"shop-prompts.html").write_text("\n".join(html)+"</body></html>\n",encoding="utf-8")
