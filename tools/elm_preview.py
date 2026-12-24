"""Capture and recheck the private expanded Elm hardware trial."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from . import camp_elm as camp, command_preview, core_room, creation_empty, creation_fast
from . import creation_delete, elm_build, help_atlas, help_merge, help_modes, help_use
from . import juniper_forest as forest, juniper_items, juniper_merge, juniper_names as names
from . import juniper_preview, juniper_tavern, name_entry, player_check, regression as r
from . import rowan_build, slot_check, spell_menu
from .remaster import check

SHA=help_modes.FINAL[elm_build.SHA]
VERSIONS=("juniper","elm")
EXTRAS=("extra40D","protected","packed","capped","kit","deep852")
ROM=r.WORK/"elm-hardware/RS3-Elm-ExHiROM.sfc"
REFERENCE=r.WORK/"camp-elm/fa34f352"


def builds():
    row=rowan_build.build()
    parent=creation_delete.combine(juniper_tavern.standard(row))
    source=juniper_tavern.expanded(row)
    base=elm_build.combine(source)
    image=help_merge.attach(base,row[1])
    check(r.sha(parent[1])==juniper_preview.SHA and r.sha(image)==SHA,"Changed Elm lineage")
    return row,parent,source,base,image


def boot_cases():
    for core in core_room.CORES:
        for key,seed in r.fills().items():
            yield core,key,seed


def boot(root,image,case):
    core,key,seed=case
    folder=root/"boot"/f"{core}-multibank-{key}"
    folder.mkdir(parents=True)
    r.launch_core(folder,image,core,seed,"")
    (folder/"sha256.txt").write_text(r.sha(image))


def check_boot(root,image,reference):
    check(json.loads((reference/"images.json").read_text())["multibank"]==juniper_preview.SHA,
          "Expected Juniper boot controls")
    results={}
    for core,key,_ in boot_cases():
        folder=root/"boot"/f"{core}-multibank-{key}"
        before=reference/folder.name
        check((folder/"sha256.txt").read_text()==r.sha(image),"Mixed boot images")
        shots={p.name for p in before.glob("*.png")}
        check(shots and shots=={p.name for p in folder.glob("*.png")} and
              all((before/p).read_bytes()==(folder/p).read_bytes() for p in shots|{"core.json"}),
              "Changed boot "+folder.name)
        results[folder.name]=len(shots)
    return results


def sweep(root,side,cart,rowan):
    folder=root/"help"/side
    spell_menu.capture(folder/"start",cart,script="help_paging_start.lua",last=13310,tavern_hold=5850)
    for key in ("spells","skills"):
        help_atlas.capture_sweep(folder,key,cart,rowan)
    help_atlas.focus(folder,cart,rowan,paged=side=="trial")


def capture(root,row,parent,source,base,image):
    root.mkdir(parents=True)
    (root/"trial.sfc").write_bytes(image)
    (root/"control.sfc").write_bytes(base)
    juniper_merge.probe(root/"routing",row,image)
    elm_build.capture_pair(root,image)
    juniper_items.capture(root/"extra",row,image,cases=EXTRAS)
    creation_fast.replay(root/"fast",image)
    creation_empty.replay(root/"empty",image)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda case:boot(root,image,case),boot_cases()))
        for folder,cart in (("baseline",base),("forest",image)):
            list(pool.map(lambda hero:forest.capture(root/folder/hero,cart,hero,"wait"),forest.HOLD))
        list(pool.map(lambda pair:live_capture(root,image,*pair),names.ALIGNED_CASES))
        list(pool.map(lambda side:sweep(root,side,base if side=="control" else image,row[1]),("control","trial")))
    help_use.record(root/"use",base,image)
    commands=command_preview.builds()[1][1]
    (root/"names").mkdir()
    name_entry.save_trial(root/"names",image,english=True)
    slot_check.capture(root/"saves",parent,(row[0],image),2,VERSIONS)
    slot_check.mixed(root,image,commands,VERSIONS[1])
    player_check.run(root,commands,image,field=True,english=True,tavern_hold=5850)


def check_forest(root,base,image):
    result={}
    for hero in forest.HOLD:
        a,b=root/"baseline"/hero,root/"forest"/hero
        before=forest.read(a,r.sha(base),hero,"wait")
        after=forest.read(b,r.sha(image),hero,"wait")
        check(before==after,"Help changed forest state for "+hero)
        for name in forest.shots(hero,"wait").values():
            check((a/(name+".png")).read_bytes()==(b/(name+".png")).read_bytes(),
                  "Changed forest screenshot "+hero+" "+name)
        result[hero]=dict(frames=forest.LAST-forest.FIRST,inventory=forest.supplies(after,hero))
    return result


def live_capture(root,image,hero,text):
    delay=101 if text=="WWWWWWWW" else 61
    names.capture(root/"live",image,hero,text,delay,paired=True)


def check_live(root,image):
    results=[]
    for hero,text in names.ALIGNED_CASES:
        results.append(names.verify_one(root/"live",image,hero,text))
        name="Monika" if hero=="julian" else text
        path=root/"live"/hero/text/"423167.png"
        check(names.line_mask(path,16,31,128)==names.glyphs("Guard")|names.glyphs(name,35),
              "Incorrect five-pixel name spacing for "+name)
    return results


def verify(root,row,parent,source,base,image):
    check(r.sha(image)==SHA and (root/"trial.sfc").read_bytes()==image and
          r.sha(base)==elm_build.SHA and (root/"control.sfc").read_bytes()==base,"Wrong Elm pair")
    result=dict(sha256=SHA,control=elm_build.SHA)
    result["boot"]=check_boot(root,image,r.WORK/"juniper2/matrix")
    result["forest"]=check_forest(root,base,image)
    result["routing"]=juniper_merge.verify_routing(root/"routing",row,image,elm=camp.compile_events(source))
    result["camp"]=elm_build.verify_pair(root,source,image,REFERENCE)
    result["items"]=juniper_items.verify(root/"extra",row,image,cases=EXTRAS)
    result["fast"]=creation_fast.verify(root/"fast",image)
    result["empty"]=creation_empty.verify(root/"empty",image)
    result["names"]=check_live(root,image)
    commands=command_preview.builds()[1][1]
    name_entry.verify_save(root/"names")
    result["saves"]=slot_check.verify(root,parent,(row[0],image),commands,VERSIONS)
    result["player"]=player_check.verify(root,image,version=VERSIONS[1])
    result["help"]=help_atlas.verify_pair(root/"help",base,image,row[1])
    result["use"]=help_use.verify(root/"use",row[1])
    check(result["use"]["sha256"]==SHA,"Wrong help gameplay trial")
    return result


def gallery(root,rowan,image,result):
    from base64 import b64encode
    from html import escape
    import os
    help_atlas.gallery(root/"help",rowan,result["help"])
    help_use.gallery(root/"use",rowan)
    creation_fast.gallery(root/"fast",image)
    creation_empty.gallery(root/"empty")
    old=REFERENCE/"control/khalid"
    luna=names.ROOT/"aligned/runs/monika/Luna"
    check((old/"image.sha256").read_text().strip()==juniper_tavern.EXPANDED and
          (luna/"sha256.txt").read_text().strip()==juniper_tavern.EXPANDED,"Wrong comparison originals")
    def frame(path,title):
        path=root/path
        src="data:image/png;base64,"+b64encode(path.read_bytes()).decode()
        link=escape(os.path.relpath(path,root))
        return f'<figure><figcaption>{escape(title)}</figcaption><a href="{link}"><img alt="{escape(title)}" src="{src}"></a></figure>'
    def group(*frames):
        return '<div class="grid">'+''.join(frame(*f) for f in frames)+'</div>'
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Elm · Camp dialogue and menu help</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1152px;padding:2rem 4% 6rem;background:#10202a;color:#f5f1e6;font:17px/1.55 system-ui}
h1,h2{font:clamp(2rem,4vw,3.3rem)/1.12 Georgia,serif;color:#ffe1a0;margin:.3em 0}
h2{font-size:1.85rem}header,section{border-bottom:1px solid #49606c;padding:1.3rem 0 2rem}
small{letter-spacing:.13em;color:#9ed6c4}p{max-width:79ch}a{color:#a3e1d8;text-underline-offset:4px}
nav{display:flex;flex-wrap:wrap;gap:.6em 1.2em}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(305px,100%),1fr));gap:1rem;margin:1rem 0}
img{width:100%;image-rendering:pixelated;display:block}figure{margin:0}figcaption{font-size:.94em;margin-bottom:.4rem}
button{padding:.45rem .9rem;border:1px solid #92cfc1;border-radius:5px;background:#173745;color:#fff;font:inherit;cursor:pointer}
button:hover,button:focus-visible{background:#315363}output{padding-left:.8rem}details{margin-top:1rem}
</style>
<header><small>RS3 &nbsp; / &nbsp; PRIVATE 8 MiB TRIAL &nbsp; / &nbsp; 05774d11</small>
<h1>Elm · Back at camp</h1>
<p>See how the soldiers answer Khalid, compare the names in the guard order and try the new help timing. These are captures from Snes9x and Mesen. Open a picture to see it at its original size.</p>
<nav><a href="#names">Names</a><a href="#help">Timed help</a><a href="#entry">Name entry</a>
<a href="help/index.html">145 descriptions</a><a href="use/index.html">Help in play</a><a href="verified.json">Test results</a></nav></header>
<section><small>01 &nbsp; / &nbsp; WAR CAMP</small><h2>Four soldiers, one reply</h2>''',
         group((old/"61763a.png","Before · original Japanese cheer"),
               ("field/khalid/61763a.png","Elm · centered over the four speakers")),
         '''<p>Both heroes hear the report. Khalid can then volunteer to lead the troops. The two scenes add 15 English passages and restore the complete Steam wording in three more.</p>''',
         group(("field/mikhail/61779a.png","Mikhail · enemy movements"),("field/khalid/61751a.png","Khalid · taking command"))]
    for hero in ("mikhail","khalid"):
        out.append(f'<details><summary>All {result["camp"]["heroes"][hero]} screens with {hero.title()}</summary>')
        times=camp.shots(hero,True,True)
        keys={key for _,key,_ in camp.views(hero,True)}
        frames=[(f"field/{hero}/{tag}.png",f"Frame {t} · Steam {tag[:-1]}") for t,tag in sorted(times.items()) if tag in keys]
        check(len(frames)==result["camp"]["heroes"][hero],"Incomplete gallery")
        out.extend((group(*frames),"</details>"))
    out.extend(['''</section><section id="names"><small>02 &nbsp; / &nbsp; BOLD LETTERING</small><h2>Five pixels after “Guard”</h2>
<p>The first run uses JulianA as the player and keeps Monika’s default name. The next two use Monika as the player. Each name starts at the same horizontal position.</p>''',
                group(("live/julian/JulianA/423167.png","Default · Monika"),
                      ("live/monika/Luna/423167.png","Edited · Luna"),
                      ("live/monika/WWWWWWWW/423167.png","Eight wide letters")),
                group((luna/"420063.png","Before · edited name"),("live/monika/Luna/420063.png","Elm · comma attached to Luna")),
                '''</section><section id="help"><small>03 &nbsp; / &nbsp; SKILLS AND SPELLS</small><h2>Two seconds per page</h2>
<p>Artful Slash in the opening party. Play cycles through the two captured pages. The game counts 120 visible frames per page and resets when you select another ability.</p>'''])
    tick=next(t for t,k,_,seed in result["help"]["skills"]["visits"] if k==17 and not seed)
    out.extend(['<div class="grid">',
                frame(f"help/control/skills/{tick}-0.png","Before · short description"),'<div id="pages">',
                frame(f"help/trial/skills/{tick}-0.png","Elm · first page"),
                frame(f"help/trial/skills/{tick}-1.png","Elm · second page"),
                '''</div></div><button id="play">Play</button> <button id="next">Next page</button><output id="count"></output>
<p>61 descriptions fit on a single page. The other 84 rotate. The gallery includes the original party and marked test loadouts.</p>
<nav><a href="help/index.html">Browse all 145</a><a href="use/index.html">Squall, held buttons and changing skills</a></nav>
</section><section id="entry"><small>04 &nbsp; / &nbsp; CHARACTER CREATION</small><h2>Erase, then back out</h2>
<p>One B press erases one English letter. After the last letter, the blue A previews the highlighted key. The name is empty until you select a letter.</p>''',
                group(("fast/Julian/605.png","Julian · first deletion"),("empty/Julian/830.png","No committed letters")),
                group(("empty/Julian/1040.png","Back to Male"),("empty/Monika/1040.png","Back to Female")),
                '''<nav><a href="fast/index.html">Rapid input</a><a href="empty/index.html">All eight heroes</a></nav></section>
<p>Private test build. Some items, battle labels and story events still show Japanese. Physical testing of this version is pending.</p>
<script>
const pages=document.querySelectorAll('#pages figure'),play=document.querySelector('#play');
let page=0,timer=null;
function render(){pages.forEach((p,i)=>p.hidden=i!==page);document.querySelector('#count').value='Page '+(page+1)+' of 2'}
function next(){page=1-page;render()}
function stop(){clearInterval(timer);timer=null;play.textContent='Play'}
play.onclick=()=>{if(timer){stop();return}page=0;render();timer=setInterval(next,2000);play.textContent='Pause'};
document.querySelector('#next').onclick=()=>{stop();next()};
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});render();
</script></html>'''])
    (root/"index.html").write_text(''.join(out),encoding="utf-8")


def stage(image,path):
    check(len(image)==0x800000 and r.sha(image)==SHA,"Unverified Elm cartridge")
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        with path.open("xb") as f:
            f.write(image)
    check(path.read_bytes()==image,"Different cartridge already occupies the trial path")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    parser.add_argument("--stage",action="store_true")
    args=parser.parse_args()
    root=(args.capture or args.recheck).resolve()
    data=builds()
    if args.capture:
        capture(root,*data)
    result=verify(root,*data)
    gallery(root,data[0][1],data[-1],result)
    (root/"verified.json").write_text(json.dumps(result,indent=2)+"\n")
    if args.stage:
        stage(data[-1],ROM)
    print(SHA,root/"index.html")


if __name__=="__main__":
    main()
