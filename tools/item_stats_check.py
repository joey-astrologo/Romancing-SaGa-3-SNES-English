"""Check Bold stat labels, cursor positions and transactions against the Menus preview."""
import base64
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops

from . import batch, inventory_check as inv, inventory_english, latin, regression as r, shop_prompts as shop
from .remaster import check

# Capture one eight-item page per batch and move down all eight rows.
SCREENS = [(frame,key) for key,(frame,*_) in inv.SCREENS.items()] + [
    (9030+690*(i//8)+60*(i%8),f"stack{i:03d}") for i in range(256)]
# The animated character and pulsing hand can be sampled on adjacent phases.
PORTRAITS = {"297f5b2bfa6824de","7fb45b343e3843ed","0eb5aba109a11f4c","69052bf112a6c7e1",
             "2d84f62db35aa655","a484c56d75016f12"}
HANDS = {"8f8268c4f9489920","56b77f9f3c856ffc"}


def capture_menu(folder,rom):
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"stats.sfc"
        target.write_bytes(rom)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_BUSINESS=str(r.TEST/"item_stats.lua"))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=400",target,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=420,check=True)
        check(target.read_bytes()==rom,"Changed cartridge in stat test")
    (folder/"image.sha256").write_text(r.sha(rom)+"\n")


def capture(root,parent,trial):
    with ThreadPoolExecutor(3) as pool:
        tasks = [pool.submit(capture_menu,root/side,b[1]) for side,b in (("menus",parent),("trial",trial))]
        (root/"shop").mkdir()
        shop.capture(root/"shop",(parent[1],trial[1]),3)
        for task in tasks:
            task.result()


def verify_trace(rows):
    check(rows[0]==(0,"sram","8192") and rows[-1]==(30850,"done","30850"),"Wrong menu duration")
    check([(t,v) for t,k,v in rows if k=="screen"]==SCREENS,"Incomplete stat screens")
    check([v for _,k,v in rows if k=="scene"]==["800","840","841","401","842","B48","B3A"],
          "Changed menu route")
    bags = [(7800,inv.BAG)]+[(8910+690*i,s[3]) for i,s in enumerate(inv.SWEEP.values())]
    check([(t,v) for t,k,v in rows if k=="stack"]==
          [(t,f"{n:02X} {i+1 if i else 99}") for t,bag in bags for i,n in enumerate(bag)],
          "Wrong stat test inventory")
    check([v for _,k,v in rows if k=="name"]==[
        f"{0xC00000+inv.address(slot):06X} {dest*512:04X}"
        for _,_,_,bag,buffers in (*inv.SCREENS.values(),*inv.SWEEP.values()) for slot,dest in zip(bag,buffers)],
        "Changed item reads")


# These original glyphs and positions are independent of the trial's pointer table.
DEF = (0x21A2,0x21AA)
HEADINGS = (
    ((0x2119,0x21B0,0x2232,0xFA),"Wpn ATK",(("Wpn ATK",8),)),
    ((0x2175,0x23DD),"Skill",(("Skill",5),)),
    ((0x20BE,0x216F,*DEF),"Phys DEF",(("Phys",3),("DEF",36))),
    ((0x20B0,0x21BA,*DEF),"Mag DEF",(("Mag",3),("DEF",36))),
    ((0x21BB,0x2265,*DEF),"Ailm DEF",(("Ailm",3),("DEF",36))),
    ((*DEF,0xFA),"DEF",(("DEF",4),)),
    ((0x2198,0x236A,0x2238),"Evade",(("Evade",1),)),
    ((0x2151,0x21C4,0x21F0),"Blocks",(("Blocks",7),)),
)
ELEMENTS = dict(zip((0x21EB,0x21B6,0x2139,0x2213,0x2246,0x2260,0x22CA,0x21BB),
                    ("Sl","Bl","Pi","Sh","Ht","Cl","Lt","St")))
ELEMENTS.update({0x2399:"Pi",0x21BD:"Sh"})
STATES = {(0x20B8,0x21F6):"KO",(0x21A9,0x21D7):"Stone",(0xA0,0x9C):"Para",(0x2216,0x77):"Sleep",
          (0x22B8,0x2320):"Blind",(0x21C8,0x20DB):"Mind",(0x21D6,):"Ps",(0x8E,0x91,0xAE):"Stun"}


def patterns(rom):
    def center(label,n):
        return ((label,(n*16+2-latin.compose(label,batch.FONT)[1])//2),)
    def make(rows):
        result = {}
        for codes,label,runs in rows:
            # One set per cell lets us match without assuming which item is selected.
            key = tuple(frozenset(inv.ink(rom,[c])) for c in codes)
            ink = {(x-1+dx,y*2+d) for text,dx in runs for x,y in latin.compose(text,batch.FONT)[0] for d in (0,1)}
            result[key] = label,ink
        return result
    return (make(HEADINGS),make(HEADINGS[2:4]+(((0x2198,0x236A),"Evade",(("Evade",1),)),)),
            make([((code,),text,center(text,1)) for code,text in ELEMENTS.items()]),
            make([(codes,label,center(label,len(codes))) for codes,label in STATES.items()]))


def verify_frame(key,old,new,refs,*,store=False):
    check(old.size==new.size==(512,448),"Unexpected menu resolution")
    diff = ImageChops.difference(old,new)
    headers,totals,elements,states = refs
    labels = []

    def match(table,x,y):
        def foreground(image,n):
            pane=image.crop((x,y,x+n*16,y+32))
            return {(i%pane.width,i//pane.width):c for i,c in enumerate(pane.getdata()) if c[1]<80}
        left = foreground(old,1)
        if not left:
            return 0
        for cells,(label,ink) in table.items():
            n=len(cells)
            if cells[0]!=left.keys():
                continue
            source = foreground(old,n)
            if set(source)!={(i*16+u,v) for i,cell in enumerate(cells) for u,v in cell}:
                continue
            target = foreground(new,n)
            # Translucent stat windows have two blue-channel values per color.
            check(ink==target.keys() and {c[:2] for c in source.values()}=={c[:2] for c in target.values()},
                  f"Incorrect {label} on {key} at {x},{y}")
            labels.append(label)
            diff.paste((0,0,0),(x,y,x+16*n,y+32))
            return n
        return 0

    if key in ("equipped","replacement"):
        for top in (350,382):
            check(match(totals,48,top)==4,"Missing defense total")
    if key.startswith("stack"):
        row=int(key[-3:])%8
        y=60+row*32
        check(r.sha(old.crop((261,y,282,y+16)).tobytes())[:12]=="c30fc5a4b521","Wrong selected item")
    if key in ("replacement","equipped"):
        box = (42,22,86,86)
        if diff.crop(box).getbbox():
            check(all(r.sha(im.crop(box).tobytes())[:16] in
                      {"1c4421b0c29856c2","1afaa27687a5e427","f0048350b2650100"} for im in (old,new)),
                  "Unknown gear portrait phase")
            diff.paste((0,0,0),box)
    if key=="replacement" or key.startswith("stack"):
        box,allowed = ((60,106,92,134),HANDS) if key=="replacement" else ((64,32,96,96),PORTRAITS)
        if diff.crop(box).getbbox():
            check(all(r.sha(im.crop(box).tobytes())[:16] in allowed for im in (old,new)),"New animation phase")
            diff.paste((0,0,0),box)
    x,top = (16,318) if store else (272,334)
    for y in range(top,top+96,32):
        if match(headers,x,y):
            label=labels[-1]
            if label=="DEF":
                match(totals,x+64,y)
            if label in ("Phys DEF","Mag DEF","Blocks","Ailm DEF"):
                start = {"Blocks":4,"Ailm DEF":5}.get(label,10)
                i=start
                while i<14:
                    i+=match(states if label=="Ailm DEF" else elements,x+16*i,y) or 1
    check(diff.getbbox() is None,f"Unexpected pixels on {key} at {diff.getbbox()}")
    return labels


def pair(key,src,dest,refs,*,store=False):
    with Image.open(src/(key+".png")) as a,Image.open(dest/(key+".png")) as b:
        return verify_frame(key,a.convert("RGB"),b.convert("RGB"),refs,store=store)


def verify(root,parent,trial):
    rom,control = parent[:2]
    image = trial[1]
    refs = patterns(rom)
    labels = inventory_english.reviewed_names(rom)
    for folder,cart in ((root/"menus",control),(root/"trial",image)):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Wrong stat replay cartridge")
        check({f.stem for f in folder.glob("*.png")}=={key for _,key in SCREENS},"Wrong stat screens")
    rows = r.read_trace(root/"menus")
    verify_trace(rows)
    check(rows==r.read_trace(root/"trial"),"Changed inventory timing or slots")
    counts = Counter()
    changed = []
    for _,key in SCREENS:
        fields = pair(key,root/"menus",root/"trial",refs)
        counts.update(fields)
        if key.startswith("stack"):
            slot = int(key[-3:])
            if fields:
                changed.append(slot)
            if slot%8==0:
                inv.verify_screen(root/"trial"/(key+".png"),rom,f"page{slot//8:02d}",labels)
        else:
            inv.verify_screen(root/"trial"/(key+".png"),rom,key,labels)
    check(counts=={"Phys DEF":130,"Mag DEF":130,"Wpn ATK":75,"Bl":29,"Evade":25,"Ailm DEF":19,
                   "Skill":18,"Pi":18,"Lt":17,"DEF":16,"Blocks":16,"Sl":15,"Ht":14,"Sh":13,
                   "Cl":12,"Blind":12,"St":11,"KO":2,"Sleep":2,"Mind":2,"Ps":1,"Stun":1},
          "Missing stat or resistance coverage")
    shoproot = root/"shop"
    check(json.loads((shoproot/"shop.json").read_text())==[r.sha(control),r.sha(image)],"Wrong shop controls")
    total = 0
    for mode,scenes in shop.SCENES.items():
        a,b = shoproot/("jp-"+mode),shoproot/("en-"+mode)
        before = r.read_trace(a)
        shop.verify_trace(mode,before)
        check(before==r.read_trace(b),"Changed shop transaction")
        for _,key in scenes:
            fields = pair(key,a,b,refs,store=True)
            if key in ("bag","offer","sold"):
                check(fields==["DEF","Evade","Blocks","Sl","Bl","Pi","Sh","Ht","Cl","Lt"],
                      "Wrong shield stats")
            else:
                check(fields==([] if key in ("shop","sell") else ["Wpn ATK"]),"Wrong weapon stats")
            total += 1
    return dict(inventory=len(changed),shop=total,screens=len(SCREENS),fields=dict(counts))


def gallery(root,rom):
    labels = inventory_english.reviewed_names(rom)
    page = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Equipment stats</title>
<style>body{background:#111b26;color:#eef3fb;max-width:1080px;margin:2em auto;padding:0 1rem;font:17px/1.55 system-ui}
h1,h2{color:#ffdb92;line-height:1.1}small,a{color:#b3e5d8}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
img{display:block;image-rendering:pixelated;width:100%}h2{margin:1.5em 0 .4em}nav{margin:1em 0}
@media(max-width:700px){section{display:block}}</style>
<body><small>ROMANCING SaGa 3 · EQUIPMENT AND INVENTORY</small><h1>Comparing item stats</h1>
<p>Menus preview on the left and new English stats on the right. The item list uses eight test stacks per page.
The glove selects each item in turn. The values, resistance colors and item order come from the game.</p>
<nav><a href="#shield">Shields</a> · <a href="#gear">Armor</a> · <a href="#shop">Shops</a> ·
<a href="battle-techniques.html">Techniques</a> · <a href="name-entry.html">Keyboard experiment</a></nav>
<p>Wpn ATK means weapon attack power. Phys, Mag and Ailm DEF cover physical damage, magic and ailments.
For shields, DEF can say Evade when a successful block avoids the hit. The next row gives the chance.</p>
<p>The eight damage types are Sl (slash), Bl (blunt), Pi (pierce), Sh (shot), Ht (heat), Cl (cold),
Lt (lightning) and St (status). A dot marks a type the shield does not block.</p>"""]
    def show(title,key,left,right,anchor):
        page.append(f'<h2 id="{anchor}">{escape(title)}</h2><section>')
        for path,side in ((left,"Menus preview"),(right,"New stats")):
            data=base64.b64encode((path/(key+".png")).read_bytes()).decode()
            page.append(f'<div><small>{side}</small><img alt="{side} · {escape(title)}" src="data:image/png;base64,{data}"></div>')
        page.append("</section>")
    for key,title,anchor in (("equipped","Katarina’s equipment","equipped"),("replacement","Compare weapons","compare")):
        show(title,key,root/"menus",root/"trial",anchor)
    for i,anchor in ((9,"weapon"),(86,"shield"),(87,"evade"),(95,"bangle"),(96,"gear"),(176,"helm")):
        show(f"{i} · {labels[i]}",f"stack{i:03d}",root/"menus",root/"trial",anchor)
    for mode,key,title,anchor in (("buy","two","Two swords for 1,200","shop"),("sell","offer","A shield for 4,999","sale")):
        show(title,key,root/"shop"/("jp-"+mode),root/"shop"/("en-"+mode),anchor)
    (r.WORK/"item-stats.html").write_text("\n".join(page)+"</body></html>\n",encoding="utf-8")
