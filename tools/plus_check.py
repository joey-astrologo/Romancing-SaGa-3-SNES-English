"""Replay and optionally export the combined dialogue, inventory and battle preview."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import tempfile

from PIL import Image, ImageChops

from . import batch, compatibility as compat, core_room, inventory_english as inv, latin, latest
from . import map_windows, multibank_check as dialogue, plus, popup_english as popup, regression as r
from . import popup_status
from .remaster import check


def capture(root,build,roms,jobs):
    expanded = build[2]["expanded"]
    (root/"images.json").write_text(json.dumps({k:r.sha(v) for k,v in roms.items()},indent=2)+"\n")
    (root/"battle").mkdir()
    for case in ("battle/jp","battle/en","sweep","control"):
        (root/case).mkdir()
    if expanded:
        (root/"status").mkdir()

    def battle(i,name):
        folder = root/"battle"/name
        popup.oam.capture(folder,build[i],"popup_assignment.lua",sync_opening=bool(i),checkpoint=expanded)
        if expanded:
            # Each side resumes its own battle after booting its own cartridge.
            for case in (("english",) if i else ("blind","confuse","alternate")):
                popup_status.capture(root/"status",case,build[i],checkpoint=folder/"12400.mss")

    def equipment(core,version):
        folder = root/f"{core}-{version}"
        folder.mkdir()
        r.launch_core(folder,roms[version],core,r.fills()["FF"],"equipment")

    with ThreadPoolExecutor(jobs) as pool:
        tasks = [pool.submit(equipment,core,version) for core in core_room.CORES
                 for version in ("japanese","multibank")]
        for i,name in enumerate(("jp","en")):
            tasks.append(pool.submit(battle,i,name))
            tasks.append(pool.submit(inv.inv.capture,root/("sweep" if i else "control"),build[i],sweep=True))
        for task in tasks:
            task.result()
    (root/"maps").mkdir()
    map_windows.capture(root/"maps",*build[:2],map_windows.CASES)
    (root/"dialogue").mkdir()
    dialogue.capture(root/"dialogue",build,jobs)
    compat.capture_mesen(root,roms,jobs,inventory=True)
    compat.saves(root,roms,jobs)
    compat.capture_cores(root,roms,jobs)
    if build[2].get("shop"):
        from . import battle_weapons, post_combat, shop_prompts
        (root/"shop").mkdir()
        shop_prompts.capture(root/"shop",build,jobs)
        battle_weapons.run(root/"panels",plus.build(expanded=True)[1],build[1])
        (root/"boss").mkdir()
        post_combat.capture(root/"boss",build,("jp","menus"))
        (root/"boss/rom.sha256").write_text(r.sha(build[1]))


def equipment_pixels(original,translated,core,labels):
    check(original.size==translated.size==(512,224),"Unexpected equipment resolution")
    _,left,top,slots,_ = inv.inv.SCREENS["equipped"]
    top //= 2
    # bsnes averages neighboring horizontal pixels in high resolution.
    filtered = core=="bsnes"
    field = (left,top,left+128+int(filtered),top+16*len(slots))
    diff = ImageChops.difference(original,translated)
    diff.paste((0,0,0),field)
    check(diff.getbbox() is None,"Changed equipment outside item fields")
    ink = {(x-1,y+16*i) for i,slot in enumerate(slots)
           for x,y in latin.compose(labels[slot],batch.FONT)[0]}
    pane = translated.crop(field)
    if filtered:
        # Validate the blended edges as well as the fully dark interior.
        check(r.sha(pane.tobytes())=="6762e9b3babb58c7f07910f5c8b67219de1c064f0f44b5a5f810ac7e6291d2fe",
              "Changed bsnes equipment pixels")
        ink = {(x,y) for x,y in ink if (x-1,y) in ink}
    black = (2,2,2) if filtered else (8,8,8)
    seen = {(x,y) for y in range(pane.height) for x in range(pane.width) if pane.getpixel((x,y))==black}
    check(seen==ink,"Wrong equipment names on "+core)
    return len(ink)


def equipment_pair(root,core,labels):
    pictures,states = [],[]
    for version in ("japanese","multibank"):
        folder = root/f"{core}-{version}"
        data = json.loads((folder/"core.json").read_text())
        check(data["route"]=="equipment" and data["frames"]==8160 and data["captures"]=={"8160":"equipped"},
              "Wrong equipment schedule")
        if core!="bsnes":
            state = data["state"]["8160"]
            check(state["event"]=="B3A" and state["active"]==0,"Wrong equipment scene")
            states.append(state)
        with Image.open(folder/"equipped.png") as screen:
            pictures.append(screen.convert("RGB"))
    check(not states or states[0]==states[1],"Equipment changed the story state")
    return equipment_pixels(*pictures,core,labels)


def verify_dialogue(root,build):
    rom,_,audit,_,rows,markers = build
    selection = dialogue.selector_probe.verify(rom,rows,(root/"selector/lookups.tsv").read_text())
    routing = dialogue.verify_marker_log(root/"markers",markers)
    expected = json.loads((r.TEST/"multibank.json").read_text())
    check(expected.pop("image")==audit["dialogue"],"Wrong dialogue source")
    result = dialogue.verify(root,build)
    check(result==expected,"Changed dialogue timing, window or marker coverage")
    return dict(selection=selection,routing=routing,lines=len(result["scenes"]),screens=result["screen_checks"])


def verify(root,build,roms):
    rom,image,audit,events,rows,_ = build
    expanded = audit["expanded"]
    check(json.loads((root/"images.json").read_text())=={k:r.sha(v) for k,v in roms.items()},
          "Wrong preview ROMs")
    labels = inv.reviewed_names(rom) if expanded else inv.candidates(rom)
    equipment = {core:equipment_pair(root,core,labels) for core in core_room.CORES}
    sweep = inv.verify_sweep(root/"sweep",root/"control",rom,labels,reviewed=expanded)
    battle = root/"battle"
    effects = popup.verify(battle,rom,relocated=rows,blind=expanded)
    def history(folder):
        return [(f,v.split()[0]) for f,k,v in r.read_trace(folder) if k=="event"]
    check(history(battle/"en")==history(battle/"jp"),"Battle event timing changed")
    poses = {name:len(data["oam"]) for name,data in effects.items()}
    if expanded:
        popup_status.verify(root/"status",rom)
        poses["blind"] = sum(bool(popup_status.state("english",t,(root/"status/english"/f"{t}.bin").read_bytes()))
                             for t in range(12959,12990))
        check(poses["blind"]==31,"Incomplete Blind animation")
    maps = map_windows.verify(root/"maps",rom,image,audit,events)
    report = compat.compare(root,build,roms)
    report.update(dialogue=verify_dialogue(root/"dialogue",build),equipment=equipment,inventory=sweep,
                  effects=poses,
                  windows=sum(len(v) for k,v in maps.items() if k.startswith("en")),ips=audit["ips"])
    if audit.get("shop"):
        from . import battle_weapons, post_combat, shop_prompts
        report["shop"] = shop_prompts.verify(root/"shop",build)
        check((root/"panels/control/sha256.txt").read_text().strip()==audit["parent"],
              "Wrong battle menu control")
        report["weapons"] = battle_weapons.verify(root/"panels",image)
        report["victories"] = post_combat.verify_menus(root/"boss",build)
        shop_prompts.gallery(root/"shop")
        battle_weapons.gallery(root/"panels")
    else:
        gallery(root,report)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


def gallery(root,report):
    expanded = "blind" in report["effects"]
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Combined preview</title>
<style>body{background:#101820;color:#f7f0df;font:17px/1.5 system-ui;max-width:1100px;margin:2em auto;padding:0 1em}
h1,h2{color:#ffdb91}a,small{color:#acdacf}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
img{width:100%;height:auto;aspect-ratio:8/7;image-rendering:pixelated;display:block;margin-top:.3em}
@media(max-width:760px){section{display:block}}</style><body>
<small>ROMANCING SaGa 3 · COMBINED PREVIEW</small><h1>Equipment, battle and dialogue</h1>
<p>Japanese Rev 1 on the left and English on the right. The menu captures use the same controller
inputs on both cartridges, with Katarina’s starting equipment. The 512-pixel menu frames are displayed
at the game’s usual proportions.</p><nav><a href="inventory-sweep.html">All 255 items</a> ·
<a href="map-windows-review.html">Original maps</a> · <a href="popup-english.html">Battle animation study</a> ·
<a href="popup-status.html">Separate BLIND trial</a></nav>"""]
    if expanded:
        html[0] = html[0].replace("inventory-sweep.html","inventory-reviewed.html").replace(
            "COMBINED PREVIEW","EXPANDED PREVIEW").replace("Separate BLIND trial","Status diagnostics")
    def pair(title,paths):
        html.append(f"<h2>{title}</h2><section>")
        for caption,path in zip(("Japanese Rev 1","Combined preview"),paths):
            data = base64.b64encode(path.read_bytes()).decode()
            html.append(f'<div><small>{caption}</small><img alt="{caption} · {title}" src="data:image/png;base64,{data}"></div>')
        html.append("</section>")
    for core in report["equipment"]:
        pair(report["cores"][core+"-wait"]["core"],[root/f"{core}-{v}"/"equipped.png" for v in ("japanese","multibank")])
    if expanded:
        html.append("<p>Item 167 is Mystery Suit in the last row. The full inventory uses test stacks. "
                    "Nine original placeholders keep their hexadecimal IDs.</p>")
        pair("Inventory · items 160–167",[root/v/"page20.png" for v in ("control","sweep")])
    html.append("<p>Mesen’s inventory comparison uses eight test stacks. Blue lettering follows the original menu palette.</p>")
    pair("Inventory · items 224–231",[root/v/"page28.png" for v in ("control","sweep")])
    html.append("<p>Mesen follows Julian into battle. Faster confirmations during his English opening bring both games to the same encounter on the same frame.</p>")
    for name,tick in (("STUN",11072),("MISS",12752)):
        pair(name,[root/"battle"/v/"popup"/f"{tick}.png" for v in ("jp","en")])
    if expanded:
        html.append("<p>For this test, Eye Gouge replaces a queued attack in both battles. "
                    "The game applies 29 damage and then displays the status.</p>")
        pair("BLIND",[root/"status"/v/"12984.png" for v in ("blind","english")])
    html.append("<p>These scenes use the original maps with supplied entrances and story flags. "
                "Each pair shows a window that crossed the camera edge in the earlier test room.</p>")
    for title,key,page in (("Muse’s house","54E",38),("Faros house","722",6),
                           ("War council · orders","859",11),("War council · reply","859",21)):
        pair(title,[root/"maps"/(v+key)/f"page{page}.png" for v in ("jp","en")])
    html.append("</body></html>")
    page = "preview-expanded.html" if expanded else "preview-plus.html"
    (r.WORK/page).write_text("\n".join(html),encoding="utf-8")


def export(build,report):
    rom,image,audit = build[:3]
    expanded = audit["expanded"]
    effects = {"stun":31,"miss":31}
    if expanded:
        effects["blind"] = 31
    check(report.get("passed") and report.get("images",{}).get("multibank")==r.sha(image)
          and report.get("ips")==audit["ips"] and report.get("inventory",{}).get("english")==(255 if expanded else 241)
          and report.get("effects")==effects and report.get("windows")==14
          and report.get("dialogue",{}).get("lines")==98
          and report.get("saves")==dict(writes=9,reloads=27,screens=171)
          and set(report.get("equipment",{}))==set(core_room.CORES)
          and set(report.get("mesen",{}))==set(compat.ROUTES)
          and set(report.get("cores",{}))=={core+"-"+key for core,key in compat.core_cases()},
          "Missing combined preview evidence")
    edition = "Expanded" if expanded else "Plus"
    if audit.get("shop"):
        check(audit.get("weapons") and report.get("shop")==16
              and report.get("victories")=={"A16":12727,"6E6":11541}
              and {k:v.get("interior") for k,v in report.get("weapons",{}).items()}
              =={"Longsword":66,"Khamsin":82,"Hand Axe":82},"Missing shop or weapon checks")
        edition = "Menus"
    dest = latest.DEST if edition=="Menus" else latest.DEST.parent/("preview-"+edition.lower())
    dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        latest.export(rom,image,audit,tmp)
        for path,name in ((latest.PATCH,f"RS3-JP-v1.1-to-English-{edition}.ips"),(latest.ROM,f"RS3-English-{edition}.sfc")):
            os.replace(Path(tmp)/path,dest/name)
    print(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--expanded",action="store_true",help="Include reviewed item names and BLIND")
    parser.add_argument("--menus",action="store_true",help="Expanded plus shops and three battle weapons")
    parser.add_argument("--preview",action="store_true",help="Export the verified ROM and IPS in a separate build folder")
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive worker count")
    if args.menus:
        from . import shop_prompts
        build = shop_prompts.build(weapons=True)
    else:
        build = plus.build(expanded=args.expanded)
    roms = compat.images(build)
    root = args.recheck or Path(tempfile.mkdtemp(dir=r.WORK,prefix="plus-"))
    print(root,flush=True)
    if not args.recheck:
        capture(root,build,roms,args.jobs)
    report = verify(root,build,roms)
    if args.preview:
        export(build,report)
    page = "shop-prompts" if args.menus else "preview-expanded" if args.expanded else "preview-plus"
    print(f"PASS. Open work/{page}.html")


if __name__=="__main__":
    main()
