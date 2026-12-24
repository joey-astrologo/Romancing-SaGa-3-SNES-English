"""Reproduce the private Juniper cartridge, controller comparisons and patch."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
from PIL import Image
from . import brook_preview, camp_rowan, command_preview, compatibility as co, core_room
from . import creation_back, creation_cedar, creation_delete, creation_empty, digits_juniper as mp, juniper_columns
from . import juniper_forest as forest, juniper_tavern as tavern, latest, name_entry
from . import names_preview, player_check, regression as r, rowan_audit, rowan_build
from . import skill_strips, slot_check, spell_menu
from .remaster import check

ROM="RS3-English-Juniper.sfc"
IPS="RS3-JP-v1.1-to-English-Juniper.ips"
VERSIONS=("rowan","juniper")
HEROES=("julian","khalid","ellen")
SHA="3614487cf55ff44a6c673fb4ab2b2f9fc9303bd0ca86d6efef356d6c853ef4bc"
PATCH="f0a3b99ea656a3cc4f67c77d6268b9a7ca5dcc49cc79d6418bcac98a328ae142"


def builds():
    parent=rowan_build.build()
    stage=tavern.standard(parent)
    trial=creation_delete.combine(stage)
    return parent,stage,trial


def control(parent):
    base=tavern.install(juniper_columns.build(parent)[1])
    return creation_back.apply(creation_delete.apply(base))


def matched(folder,image):
    folder.mkdir()
    def record(key):
        start=4410 if key=="khalid" else 5940 if key=="snes9x" else 5910
        if key in r.LIBRETRO:
            path=folder/f"{key}-multibank-field-julian"
            path.mkdir()
            r.launch_core(path,image,key,r.fills()["FF"],"field-julian",tavern_hold=start)
        else:
            co.mesen(folder,dict(multibank=image),key,"multibank",inventory=True,tavern_hold=start)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(record,(*HEROES,*r.LIBRETRO)))


def capture(root,parent,stage,trial,reference,jobs):
    image=trial[1]
    (root/"test.sfc").write_bytes(image)
    commands=command_preview.builds()[1][1]
    creation_cedar.capture(root/"original",parent[1],11)
    creation_delete.replay(root/"erase",image)
    creation_empty.replay(root/"empty",image)
    base=creation_delete.apply(stage[1])
    creation_back.replay(root/"back",base,image)
    creation_back.snes(root/"back",base,image)
    (root/"names").mkdir()
    name_entry.save_trial(root/"names",image,english=True)
    player_check.run(root,commands,image,field=True,english=True,tavern_hold=5850)
    slot_check.capture(root/"saves",parent,trial,jobs,VERSIONS)
    slot_check.mixed(root,image,commands,VERSIONS[1])
    names_preview.matrix(root/"matrix",trial,jobs,reference=reference/"matrix")
    (root/"camp").mkdir()
    for hero in ("ellen","sarah"):
        camp_rowan.replay(root/"camp",hero+"-trial",trial,True)
    matched(root/"matched",image)
    for hero in tavern.pilot.CASES:
        tavern.pilot.capture(root/"tavern"/hero,image,hero,tavern.plan(),english=True)
    for hero in forest.HOLD:
        for key,cart,mode in (("rowan",parent[1],"normal"),("juniper",image,"wait")):
            forest.capture(root/"forest"/key/hero,cart,hero,mode)
    for key,_,script,last in brook_preview.LISTS:
        spell_menu.capture(root/key,image,script=script,last=last,tavern_hold=5850)
    for key,cart in (("control",control(parent)),("trial",image)):
        for path,script in (("","digits_juniper.lua"),("assisted","digits_juniper_assisted.lua")):
            spell_menu.capture(root/"mp"/path/key,cart,script=script,last=14150,tavern_hold=5850)
    mp.range_test(root/"mp/range",image)


def ending(root,core,trial):
    """All 17 core captures agree, including the partially printed page."""
    check(trial[2].get("tavern_steam")==list(tavern.pilot.IDS),"Expected Steam tavern")
    path=root/f"{core}-multibank-ending"
    ref=json.loads((root/f"{core}-ending-ending/core.json").read_text())
    info=json.loads((path/"core.json").read_text())
    ref.pop("state")
    states=info.pop("state")
    check(info==ref and info["frames"]==6500 and info["route"]=="ending","Changed pilot controls")
    if core=="bsnes":
        check(not states,"Unexpected bsnes RAM access")
    else:
        check(r.sha(json.dumps(states,sort_keys=True).encode())==
              "0ff9c3e3ac233fd21b8f94b15c9f87cefe537729f0619463e5f0097747c97ef2",
              "Changed tavern lookup, actor or exit")
    frames=[]
    pages=[f"{n:02}" for n in range(1,8)]+["walk"]+[f"{n:02}" for n in range(8,16)]+[None]
    check(len(info["captures"])==len(pages)==len(list(path.glob("*.png"))),"Wrong pilot sample count")
    def ink(data):
        return {i for i in range(0,len(data),3) if data[i:i+3]==b"\x1f"*3}
    for (t,label),page in zip(info["captures"].items(),pages):
        with Image.open(path/(label+".png")) as pic:
            frames.append(core_room.pixels(pic,core))
        if page:
            with Image.open(root.parent/"tavern/julian"/(page+".png")) as pic:
                delta=ink(core_room.pixels(pic,"mesen")) ^ ink(frames[-1])
            check(len(delta)==(265 if t=="5724" else 0),"Changed pilot lettering at "+t)
    check(r.sha(b"".join(frames))=="843077fe28644bd9f400571cd4ea9fa742c0696e69fe681c117965379f58664e",
          "Changed pilot frames")
    return dict(screens=len(frames),frames=6500)


def matrix(root,trial,reference):
    # Normal input exits the shorter tavern earlier. Also compare equal clocks.
    for key in HEROES:
        def events(path):
            trace=r.read_trace(path/"matrix"/("mesen-multibank-"+key))
            check(trace[-1][1]=="done","Incomplete natural route")
            return [(f,x.split()[0]) for f,k,x in trace if k=="event"]
        a,b=events(reference),events(root)
        check([k for f,k in a]==[k for f,k in b] and dict((k,f) for f,k in a)["84C"]==
              dict((k,f) for f,k in b)["84C"]+60,"Changed natural route "+key)
    return names_preview.check_matrix(root/"matrix",trial,mapping=camp_rowan.cursor_map,
              markers=1773,passages=130,matched=root/"matched",ending=ending)


def verify(root,parent,stage,trial,reference):
    image=trial[1]
    check((root/"test.sfc").read_bytes()==image and r.sha(image)==SHA and
          trial[2]["ips"]==PATCH,"Unexpected Juniper cartridge or patch")
    check(latest.apply(trial[0],latest.ips(image,trial[2]["spans"]))==image,"Patch does not reproduce ROM")
    commands=command_preview.builds()[1][1]
    check((root/"original/image.sha256").read_text().strip()==r.sha(parent[1]),"Wrong original keyboard")
    name_entry.verify_save(root/"names")
    base=creation_delete.apply(stage[1])
    result=dict(sha256=SHA,ips=PATCH,native=rowan_audit.audit(image),
                edits=creation_delete.verify(root/"erase",image),
                reentry=creation_empty.verify(root/"empty",image),
                redraw=creation_back.verify(root/"back",base,image),
                snes9x=creation_back.verify_snes(root/"back",base,image),
                names=player_check.verify(root,image,version="juniper"),
                saves=slot_check.verify(root,parent,trial,commands,VERSIONS))
    result["tavern"]={}
    for key in tavern.pilot.CASES:
        old=tavern.pilot.ROOT/key/"control"
        new=root/"tavern"/key
        check((old/"sha256.txt").read_text().strip()==tavern.pilot.HASHES["control"] and
              (new/"sha256.txt").read_text().strip()==SHA,"Wrong pilot recording")
        result["tavern"][key]=tavern.pilot.verify_pair(old,new,tavern.plan(),key)
    check(sum(v["exact_screens"] for v in result["tavern"].values())==28,"Incomplete tavern captures")
    result["matrix"]=matrix(root,trial,reference)
    result["forest"]=forest.verify(root/"forest",dict(rowan=parent[1],juniper=image),"rowan","juniper")
    result["mp"]=mp.verify(root/"mp",control(parent),image)
    result["range"]=mp.verify_range(root/"mp/range",image)
    result["lists"]=skill_strips.compare_lists(root,image,parent[1],brook_preview.LISTS,
                   {k:reference/k for k,*_ in brook_preview.LISTS},prior_panel=mp.prior_panel)
    check(result["reentry"]==440 and result["edits"]==152 and result["matrix"]["routes"]==53,
          "Incomplete creation or dialogue checks")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    mp.gallery(root/"mp",root/"mp/index.html")
    gallery(root)
    return result


def gallery(root):
    import base64
    html=["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Juniper · Playtest</title>
<style>body{font:17px/1.5 system-ui;background:#101920;color:#ecefe9;max-width:1080px;margin:2em auto;
padding:0 1em}h1,h2,a{color:#ffdb97}p{max-width:76ch}figure{margin:0}figcaption,small{color:#b6d8d1;
margin:.5em 0}section{display:grid;gap:1em;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr))}
img{width:100%;image-rendering:pixelated;display:block}</style><body>
<small>ROMANCING SaGa 3 · PRIVATE PLAYTEST · 4 MiB</small><h1>Juniper</h1>
<p>B removes one English letter at a time. The blue letter previews the highlighted key.
Start or OK accepts a nonempty name. Returning to either roster restores the English labels.</p>"""]
    def pair(title,*pics):
        html.append(f"<h2>{title}</h2><section>")
        for caption,path in pics:
            data=base64.b64encode(path.read_bytes()).decode()
            html.append(f'<figure><figcaption>{caption}</figcaption><img loading="lazy" '
                        f'alt="{caption}" src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")
    pair("First press of B",("Rowan",root/"original/650.png"),
         ("Juniper · Julia",root/"erase/Julian/620.png"))
    pair("Clearing and replacing a name",("Nothing committed",root/"erase/Julian/770.png"),
         ("Replacement confirmed",root/"erase/Julian/1100.png"))
    for hero in ("Julian","Sarah"):
        pair("Back to the roster · "+hero,("Before",root/f"back/control/{hero}/back.png"),
             ("Juniper",root/f"back/trial/{hero}/back.png"))
    pair("Custom names",("Julian as ABC · battle",root/"live-field/player.png"),
         ("Katarina as ABC · Continue",root/"names/load/load.png"))
    html.append("<h2>At the tavern</h2><p>Four passages now use the full Steam wording. "
                "Both columns show emulator captures. The earlier text comes from the Rowan expansion control.</p>")
    for a,b,label in (("05","05","Sarah"),("06","06","The invitation"),("walk","walk","The kitchen"),
                      ("12","12","The cargo"),("15","16","The final exchange")):
        pair(label,("Rowan",tavern.pilot.ROOT/("julian/control/"+a+".png")),
             ("Juniper",root/("tavern/julian/"+b+".png")))
    html.append('<p><a href="mp/index.html">Equipment MP comparisons</a></p></body></html>')
    (root/"index.html").write_text("\n".join(html))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=3)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"rowan4")
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts=builds()
    root=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="juniper-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs)
    result=verify(root,*carts,args.reference.resolve())
    if args.preview:
        latest.export(*carts[-1][:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    print(result["matrix"],root/"index.html")


if __name__=="__main__":
    main()
