"""Trace the Rev 1 item name reads during Ellen's first command."""
import base64
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops

from . import ability, batch, font, inventory_check as inv, inventory_english, latin, regression as r, sfc
from .remaster import check


def capture(root,rom,*,shop=False):
    (root/"initial.srm").write_bytes(r.fills()["FF"])
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed initial state")
    with tempfile.TemporaryDirectory(dir=root) as private:
        target = Path(private)/"items.sfc"
        target.write_bytes(rom)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=private,RS_OUT=str(root),RS_POWER=str(r.POWER))
        if shop:
            env.update(RS_BUSINESS=str(r.TEST/"item_shop.lua"))
        else:
            env.update(RS_ABILITY="1",RS_LAST="10701",RS_WINDOWS=str(r.TEST/"item_fields.lua"))
        with (root/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=200",target,r.TEST/"opening.lua"],
                                    cwd=private,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=220)
        check(result.returncode==0 and target.read_bytes()==rom,"Item replay failed")


BUY = (9,20,48,49,50,96,176,184,80,0)
SELL = (86,17,106,147,167,172,194,64)
SHOTS = [(7950,"shop"),(8100,"list"),(8310,"second"),(8640,"sell"),(8820,"bag"),(9000,"offer")]


def verify_calls(rows,rom):
    check(rom[0x3E97DC:0x3E97E6]==bytes(BUY),"Changed shop 2 stock")
    check(rows[:2]==[(0,"sram","8192"),(7877,"menu","00 00")] and rows[-1]==(9010,"done","9010"),
          "Wrong shop route")
    check([(f,v) for f,k,v in rows if k=="screen"]==SHOTS,"Missing shop screen")
    want = [f"{caller} {slot:02X} {i%4*512:04X}" for caller,items in
            (("B182",BUY),("64FC",SELL),("B02F",SELL[:1])) for i,slot in enumerate(items)]
    check([v for _,k,v in rows if k=="item"]==want,"Changed shop item, caller or tile offset")


def name_difference(key,original,translated,rom,labels):
    check(original.size==translated.size==(512,448),"Wrong shop resolution")
    diff = ImageChops.difference(original,translated)
    panes = [(288,46,SELL if key in ("bag","offer","sold") else BUY)]
    if key=="offer":
        panes.append((64,142,SELL[:1]))
    elif key in ("quote","two","repeat"):
        panes.append((64,142,BUY[:1]))
    for left,top,items in panes:
        for i,slot in enumerate(items):
            y0 = top+i*32
            raw = rom[inv.address(slot):inv.address(slot)+8]
            codes = [int.from_bytes(t,"big") for t in sfc.tokenize(raw)]
            points,_ = latin.compose(labels[slot],batch.FONT)
            english = {(x-1,y*2+dy) for x,y in points for dy in range(2)}
            box = (left,y0,left+128,y0+32)
            for screen,expected in ((original,inv.ink(rom,codes)),(translated,english)):
                crop = screen.crop(box)
                actual = {(x,y) for x in range(128) for y in range(32) if crop.getpixel((x,y))==(8,8,8)}
                check(actual==expected,f"Wrong lettering for shop item {slot} on {key}")
            diff.paste((0,0,0),box)
    return diff


def verify_pair(key,original,translated,rom,labels):
    diff = name_difference(key,original,translated,rom,labels)
    check(diff.getbbox() is None,f"Changed pixels outside item fields on {key}")


def verify_shop(root,rom):
    labels = inventory_english.reviewed_names(rom)
    for label in ("jp","en"):
        verify_calls(r.read_trace(root/label),rom)
    for _,key in SHOTS:
        with Image.open(root/"jp"/(key+".png")) as a,Image.open(root/"en"/(key+".png")) as b:
            verify_pair(key,a.convert("RGB"),b.convert("RGB"),rom,labels)


# Capture name, weapon ID, right edge of the interior (exclusive), label.
BATTLE = (("khamsin",255,112,"Khamsin"),("longsword",8,80,"Longsword"),("hand_axe",30,112,"Hand Axe"))


def battle_row(screen,rom,slot,right):
    check(screen.size==(256,224),"Wrong command resolution")
    edge = [(24,24,24)]+[(222,222,222)]*4+[(24,24,24)]
    for x in (24,right):
        for y in range(33,45):
            check([screen.getpixel((x+i,y)) for i in range(6)]==edge,"Command border changed")
    raw = rom[inv.address(slot):inv.address(slot)+8]
    codes = [int.from_bytes(t,"big") for t in sfc.tokenize(raw)]
    want = {(29+14*i+x,30+y) for i,code in enumerate(codes) for x,y in font.glyph(rom,code)}
    seen = {(x,y) for x in range(30,right) for y in range(31,47)
            if screen.getpixel((x,y))==(222,222,222)}
    check(want==seen,f"Changed battle lettering in slot {slot}")


def verify_battle(root,rom):
    combat = [(frame,value) for frame,kind,value in r.read_trace(root) if kind=="combat"]
    check(combat==[(f,ability.COMBAT[f]) for f in (10680,10700)],"Wrong battle commands")
    seen = []
    for row in (root/"items.tsv").read_text().splitlines():
        _,pc,addr,value,*_ = row.split()
        seen.append((int(pc,16),int(addr,16),int(value,16)))
    calls = []
    widths = {}
    for key,slot,right,text in BATTLE:
        start = inv.address(slot)
        raw = rom[start:start+8]
        starts = []
        draws = []
        i = 0
        while i<len(raw):
            starts.append((0xFEB5A6,0xC00000+start+i,raw[i]))
            if raw[i]==0x50:
                break
            draws.append((0xFEAB02,0xC00000+start+i,raw[i]))
            if 0x20<=raw[i]<0x24:
                i += 1
                draws.append((0xFEAB1A,0xC00000+start+i,raw[i]))
            i += 1
        calls.extend(starts*2+draws)
        with Image.open(root/(key+".png")) as im:
            battle_row(im.convert("RGB"),rom,slot,right)
        widths[text] = dict(interior=right-30,outlined=latin.compose(text,batch.FONT)[1])
    check(seen==calls,"Changed item source or battle reader")
    return widths


def gallery(shop,battle):
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Shop and battle item names</title>
<style>body{background:#11191f;color:#edf3ec;font:16px/1.5 system-ui;max-width:1100px;margin:2em auto;padding:0 1em}
h1,h2,strong{color:#ffdc97}img{width:100%;image-rendering:pixelated;display:block}small{color:#b9d6ca}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}@media(max-width:750px){section{display:block}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · ASSISTED SHOP ENTRY</small><h1>Shop item names</h1>
<p>The test opens shop 2 through the menu dispatcher with eight seeded stacks.
The name fields are 128 pixels wide. All pixels outside those fields match between cartridges.</p>"""]
    def picture(path,title):
        data = base64.b64encode(path.read_bytes()).decode()
        html.append(f'<div><small>{title}</small><img alt="{title}" src="data:image/png;base64,{data}"></div>')
    for key,title in (("list","Buy list"),("bag","Sell list"),("offer","Sale offer")):
        html.append(f'<h2>{title}</h2><section>')
        for label,version in (("jp","Japanese Rev 1"),("en","Expanded preview")):
            picture(shop/label/(key+".png"),version)
        html.append("</section>")
    html.append("""<h2>Battle commands</h2><p>The Japanese command panel changes width.
    Longsword would need 57 pixels with an outline, seven beyond the current interior.</p><section>""")
    for key,_,right,text in BATTLE:
        picture(battle/(key+".png"),f"{text} · {right-30} px interior")
    html.append("</section></body></html>")
    (r.WORK/"item-fields.html").write_text("\n".join(html),encoding="utf-8")


def main():
    from . import plus
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="item-fields-"))
    print(root,flush=True)
    rom,expanded,report,*_ = plus.build(expanded=True)
    for label,image in (("jp",rom),("en",expanded)):
        (root/label).mkdir()
        capture(root/label,image,shop=True)
    verify_shop(root,rom)
    capture(root,rom)
    widths = verify_battle(root,rom)
    gallery(root,root)
    result = dict(shop_frames=len(SHOTS),expanded=report["sha256"],battle=widths)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)


if __name__=="__main__":
    main()
