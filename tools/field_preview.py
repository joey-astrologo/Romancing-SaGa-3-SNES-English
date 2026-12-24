"""Controller, rendering and compatibility checks for the playable Field build."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
import os
from pathlib import Path
import tempfile

from . import camp_next, field_build, field_check, field_menu, gear_labels, latest
from . import name_entry, names_preview, player_check, regression as r, roster, slot_check, tech_categories
from .remaster import check

ROM = "RS3-English-Field.sfc"
IPS = "RS3-JP-v1.1-to-English-Field.ips"
VERSIONS = ("roster","field")
PAIRS = (("gear",gear_labels,gear_labels),("categories",tech_categories,tech_categories),
         ("menu",field_menu,field_check))


def builds():
    commands,_,names = names_preview.builds()
    parent = roster.build(names)
    return commands[1],parent,field_build.build(parent)


def capture(root,commands,parent,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    names_preview.matrix(root/"matrix",trial,jobs)

    def menus():
        for sub,component,checker in PAIRS:
            (root/sub).mkdir()
            checker.replay(root/sub,field_build.control(parent,trial,component),image)

    def saves():
        folder = root/"names"
        folder.mkdir()
        name_entry.save_trial(folder,image)
        player_check.run(root,commands,image,field=True)
        slot_check.capture(root/"saves",parent,trial,min(jobs,3),VERSIONS)
        slot_check.mixed(root,image,commands,"field")

    with ThreadPoolExecutor(min(jobs,3)) as pool:
        tasks = [pool.submit(camp_next.run_variant,root/"camp",parent,trial),
                 pool.submit(menus),pool.submit(saves)]
        for task in tasks:
            task.result()


def verify(root,commands,parent,trial):
    image = trial[1]
    check((root/"test.sfc").read_bytes()==image,"Different test cartridge")
    name_entry.verify_save(root/"names")
    report = trial[2]
    result = dict(sha256=r.sha(image),ips=report["ips"],passages=report["passages"],
                  script_gaps=report["script_gaps"],
                  names=player_check.verify(root,image,version="field"),
                  saves=slot_check.verify(root,parent,trial,commands,VERSIONS))
    for sub,component,checker in PAIRS:
        result[sub] = checker.verify(root/sub,field_build.control(parent,trial,component),image)
    result["camp"] = camp_next.verify(root/"camp",parent,trial)
    result["matrix"] = names_preview.check_matrix(root/"matrix",trial,mapping=camp_next.cursor_map,
                                                   markers=1215,passages=103)
    check(result["matrix"]["routes"]==49 and result["names"]["imports"]==6
          and result["menu"]==dict(screens=54,commands=8,locked_commands=7,formations=26,fallbacks=6)
          and result["categories"]["screens"]==17 and result["gear"]["screens"]==8,
          "Incomplete Field checks")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    gallery(root)
    gear_labels.gallery(root/"gear")
    tech_categories.gallery(root/"categories",r.WORK/"tech-categories.html")
    camp_next.gallery(root/"camp")
    return result


def gallery(root):
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romancing SaGa 3 · Field preview</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1100px;padding:2em 1em;background:#101820;color:#f6f1e5;font:17px/1.55 system-ui}
h1,h2{color:#ffdd91;line-height:1.18}h1{font-size:2.3rem;margin:.34em 0}h2{margin:2em 0 .55em;font-size:1.4rem}
small,figcaption{color:#b0dbd2}p{max-width:78ch}a{color:#ffdb94}figure{margin:0}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.1em}
img{width:100%;display:block;image-rendering:pixelated}figcaption{margin:.4em 0}
details{margin:2em 0}summary{color:#ffdb94;cursor:pointer}nav{display:flex;gap:1.4em;flex-wrap:wrap}
@media(max-width:740px){section{grid-template-columns:1fr}}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM</small>
<h1>Field preview</h1>
<p>Open Katarina’s party menu to see all eight commands. Follow Julian to Sinon Woods
to see the six-character party, then open Khalid’s skills after the battle.</p>
<nav><a href="#party">Party</a><a href="#gear">Equipment</a><a href="#skills">Skills</a>
<a href="#camp">War camp</a><a href="#formations">Formation names</a></nav>"""]

    def pair(first,second):
        html.append("<section>")
        for path,caption in (first,second):
            data = base64.b64encode((root/(path+".png")).read_bytes()).decode()
            label = escape(caption)
            html.append(f'<figure><figcaption>{label}</figcaption>'
                        f'<img alt="{label}" src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")

    html.append('<h2 id="party">The party menu</h2>')
    pair(("menu/control/natural/7960","Previous command labels"),
         ("menu/trial/natural/7960","Field · Katarina at Loanne Palace"))
    pair(("categories/trial/13430","Julian’s party · Desert Lance"),
         ("menu/trial/locked/8170","Test with saving disabled · cursor wraps to Equipment"))
    html.append('<h2 id="gear">Removing the Silk Shirt</h2>')
    pair(("gear/trial/equipped","Arms and Armor"),("gear/trial/remove","Remove selected"))
    html.append("<p>Confirming Remove returned one Silk Shirt to inventory. The blinking hand can briefly overlap the last letter of Armor.</p>")
    html.append('<h2 id="skills">Khalid’s skills</h2>')
    pair(("categories/control/13706","Previous category labels"),("categories/trial/13706","Field · Sword selected"))
    pair(("categories/trial/14396","Forget · Artful Slash selected"),("categories/trial/14456","After confirming · Parry and Sweep remain"))
    html.append('<h2 id="camp">The Tornado</h2>')
    pair(("camp/julian/61038","Julian · the first pause"),("camp/julian/61059","The challenge fills the same window"))
    pair(("camp/julian/61063","The reply"),("camp/mikhail/61059","Mikhail’s route"))
    html.append('<h2 id="formations">Formation names</h2><p>These tests change only the formation number in Katarina’s opening menu. They show how the names fit. The game keeps the original text for six records with no matching name.</p>')
    pair(("menu/trial/3/7960","Rising Phoenix"),("menu/trial/9/7960","Hunter’s Gambit"))
    html.append("<details><summary>Inspect all 32 formation slots</summary>")
    names = field_menu.formations((root/"test.sfc").read_bytes())
    for i in range(0,len(names),2):
        pair(*[(f"menu/trial/{j}/7960",f"{j:02d} · {names[j] or 'Original Japanese record'}") for j in (i,i+1)])
    html.append("</details></body></html>")
    (r.WORK/"field-preview.html").write_text("\n".join(html),encoding="utf-8")


def publish(trial):
    dest = latest.DEST
    dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        latest.export(*trial[:3],tmp)
        check(r.sha((Path(tmp)/latest.PATCH).read_bytes())==trial[2]["ips"],"Changed patch")
        for src,name in ((latest.ROM,ROM),(latest.PATCH,IPS)):
            os.replace(Path(tmp)/src,dest/name)
    check(latest.apply(trial[0],(dest/IPS).read_bytes())==(dest/ROM).read_bytes()==trial[1],
          "Published files differ from verified cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="field-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.jobs)
    result = verify(root,*carts)
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],result["menu"],"Open work/field-preview.html")


if __name__=="__main__":
    main()
