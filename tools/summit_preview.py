"""Capture and verify Summit before exporting the private ROM and IPS."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
from pathlib import Path
import tempfile

from . import atlas_build, atlas_preview, camp_request, creation_stats, event_bank, forest_save
from . import harbor_build, latest, name_entry, names_preview, panel_check, places, player_check
from . import regression as r, relay_build, relay_preview, slot_check, spell_list, spell_menu
from . import summit_build, tech_list, tech_more
from .remaster import check

ROM = "RS3-English-Summit.sfc"
IPS = "RS3-JP-v1.1-to-English-Summit.ips"
VERSIONS = ("harbor","summit")


def builds():
    commands,field,atlas = atlas_preview.builds()
    parent = harbor_build.build(relay_build.build(atlas))
    trial = summit_build.build(parent)
    controls = dict(creation=summit_build.control(parent,trial,creation_stats),
                    skills=summit_build.control(parent,trial,tech_more),
                    switch=summit_build.switch_control(parent,trial,atlas),
                    forest=atlas_build.control(field,trial,places))
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    names_preview.matrix(root/"matrix",trial,jobs)

    def menus():
        for key,module in (("creation",creation_stats),("skills",tech_more),("switch",panel_check)):
            (root/key).mkdir()
            module.replay(root/key,controls[key],image)
        tech_list.replay(root/"previous",controls["skills"],image)
        spell_list.replay(root/"spells",controls["skills"],image)
        spell_menu.replay(root/"natural",controls["skills"],image)

    def saves():
        (root/"names").mkdir()
        name_entry.save_trial(root/"names",image)
        player_check.run(root,commands,image,field=True)
        slot_check.capture(root/"saves",parent,trial,min(jobs,3),VERSIONS)
        slot_check.mixed(root,image,commands,VERSIONS[1])
        forest_save.replay(root,controls["forest"],image)

    with ThreadPoolExecutor(min(jobs,3)) as pool:
        tasks = [pool.submit(camp_request.run_variant,root/"camp",parent,trial),
                 pool.submit(menus),pool.submit(saves)]
        for task in tasks:
            task.result()
    event_bank.replay(root/"expanded",parent)


def shared_reader(root,base,image,module,*,reader=tech_more):
    """Require both versions to draw the original English pages identically."""
    check(reader.apply(base)==image,"Wrong control for the shared reader")
    info = module.verify_pages(root,base,image)
    _,calls,_ = module.expected(module.fields(base))
    spell_list.verify_buffers(root/"control",calls)
    for i in range(1,len(calls)+1):
        for suffix in ("before","after"):
            check((root/"control"/f"{i}-{suffix}.bin").read_bytes()==
                  (root/"trial"/f"{i}-{suffix}.bin").read_bytes(),"Shared staging drift")
    return dict(info,new=0)


def verify(root,commands,controls,parent,trial):
    image,report = trial[1:3]
    check((root/"test.sfc").read_bytes()==image,"Different Summit cartridge")
    name_entry.verify_save(root/"names")
    result = dict(sha256=r.sha(image),ips=report["ips"],passages=report["passages"],
                  script_gaps=report["script_gaps"],capacity=relay_build.capacity(trial),
                  expanded=event_bank.verify(root/"expanded",parent,r.WORK/"harbor3"),
                  names=player_check.verify(root,image,version=VERSIONS[1]),
                  saves=slot_check.verify(root,parent,trial,commands,VERSIONS),
                  forest_save=forest_save.verify(root,controls["forest"],image),
                  natural=relay_preview.natural(root/"natural",controls["skills"],image,forest_poses=True),
                  creation=creation_stats.verify(root/"creation",controls["creation"],image),
                  spells=shared_reader(root/"spells",controls["skills"],image,spell_list),
                  previous=shared_reader(root/"previous",controls["skills"],image,tech_list),
                  skills=tech_more.verify(root/"skills",controls["skills"],image),
                  switch=panel_check.verify(root/"switch",controls["switch"],image),
                  camp=camp_request.verify(root/"camp",parent,trial))
    result["matrix"] = names_preview.check_matrix(root/"matrix",trial,mapping=camp_request.cursor_map,
                                                   markers=1313,passages=108)
    check(result["matrix"]["routes"]==49 and result["names"]["imports"]==6
          and result["creation"]["heroes"]==result["creation"]["seeds"]==8
          and result["switch"]["native_title_frames"]==0 and result["expanded"]["markers"]==144
          and result["spells"]["spells"]==42 and result["spells"]["screens"]==48
          and result["previous"]["screens"]==63 and result["skills"]["new"]==36 and result["skills"]["screens"]==45,
          "Incomplete Summit checks")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    gallery(root)
    tech_more.gallery(root/"skills",r.WORK/"tech-more.html")
    camp_request.gallery(root/"camp")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Summit patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Summit test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="summit-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.jobs)
    result = verify(root,*carts)
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],result["skills"],"Open work/summit-preview.html")


def gallery(root):
    """Offline comparisons with keyboard-accessible selectors and embedded captures."""
    html = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Summit · Romancing SaGa 3</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:2.5rem 1rem 5rem;max-width:1100px;
color:#f9f2df;background:#101d26;font:17px/1.55 system-ui}
header{border-bottom:1px solid #45606d;padding-bottom:1.4rem}p{max-width:76ch}
small,figcaption{color:#9cdece}small{letter-spacing:.12em}h1,h2{font:700 3rem/1.12 Georgia,serif;
margin:.4em 0;color:#ffdc99}h2{font-size:1.8rem;margin-top:1.6em}
a{color:#ffdc99;text-underline-offset:.22em}nav{display:flex;gap:1.3rem;flex-wrap:wrap}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure{margin:0}figcaption{margin:.7rem 0 .4rem}img{display:block;width:100%;image-rendering:pixelated}
fieldset{padding:0;border:0;min-width:0;margin:0}legend{font-size:.92rem;margin:0 0 .4rem}
input{position:absolute;opacity:0}label{display:inline-block;color:#bcdfdd;padding:.28rem .8rem;
border-radius:1.4rem;border:1px solid #45606d;margin:.3rem .25rem .2rem 0;cursor:pointer}
input:checked+label{background:#ffdc99;color:#101d26;border-color:#ffdc99}
input:focus-visible+label{outline:3px solid white;outline-offset:3px}fieldset section{display:none}
footer{border-top:1px solid #45606d;margin-top:2rem;padding-top:1.2rem}
@media(max-width:680px){section{grid-template-columns:1fr}h1{font-size:2.4rem}}
</style><body id="top"><header><small>ROMANCING SaGa 3 · SUPER FAMICOM</small>
<h1>Summit preview</h1>
<nav><a href="#heroes">Confirmation</a><a href="#camp">War camp</a>
<a href="#skills">Weapon skills</a><a href="#bank">Storage test</a></nav></header>
<h2 id="heroes">Meet the eight protagonists</h2>
<p>Compare the title, sex and both defense labels at the top of the right page. The numbers come from the same character record. The lower stats and earlier setup options still use Japanese.</p>''']

    def pair(a,b):
        html.append("<section>")
        for path,caption in (a,b):
            data = base64.b64encode((root/(path+".png")).read_bytes()).decode()
            text = escape(caption)
            html.append(f'<figure><figcaption>{text}</figcaption><img loading="lazy" '
                        f'alt="{text}" src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")

    def choices(group,title,rows):
        html.append(f'<fieldset><legend>{escape(title)}</legend>')
        for i,(key,_,_) in enumerate(rows):
            ident = f"{group}{i}"
            html.append(f'<input type="radio" name="{group}" id="{ident}"'
                        +(' checked' if not i else '')+f'><label for="{ident}">{escape(key)}</label>')
        for i,(_,a,b) in enumerate(rows):
            html.append(f'<style>#{group}{i}:checked~section:nth-of-type({i+1}){{display:grid}}</style>')
            pair(a,b)
        html.append("</fieldset>")

    choices("hero","Choose a protagonist",[
        (name,(f"creation/control/{name}/profile",name+" · previous profile"),
              (f"creation/trial/{name}/profile",name+" · Summit"))
        for name in ("Monika","Julian","Thomas","Mikhail","Khalid","Sarah","Ellen","Katarina")])
    html.append('''<h2 id="camp">An escort for Monika</h2>
<p>The upper window now explains the destination before the lower window asks about it. Choose a moment in the exchange to compare Harbor and Summit on Mikhail’s route. Both runs use the same controller inputs from power-on.</p>''')
    choices("campStage","Choose a moment",[
        (title,("camp/mikhail-base/"+key,"Harbor · "+title),("camp/mikhail/"+key,"Summit · "+title))
        for key,title in (("vampires","Vampire reply"),("request","First request"),
                          ("following","Monika’s destination"),("podorui","Timed pause"))])
    html.append('''<p><a href="camp-request-review.html">See the other camp routes</a></p>
<h2 id="skills">Clubs, shortswords and Power Slash</h2>
<p>Follow the cursor on the left and the help text at bottom right. The test temporarily equips Khalid with eight skills per page. Summit keeps your party’s actual skills. The small mark beside Power Slash’s cost appears in both builds.</p>''')
    choices("skill","Choose a technique",[
        (name,(f"skills/control/{k}",group+" · previous labels"),(f"skills/trial/{k}",name+" · Summit"))
        for k,group,name in ((98,"Shortsword","Piercing Lightning"),(74,"Club","Crushing Blow"),
                             (82,"Club","Grand Slam"),(89,"Club","Quick Draw"),
                             (106,"Shortsword","Medicate"),(39,"Greatsword","Power Slash"))])
    html.append('''<p><a href="tech-more.html">Compare all five test lists</a></p>
<h2 id="bank">Reading the Sinon tavern scene from a new bank</h2>
<p>These captures come from the separate 8 MiB experiment built on Harbor. The script ran from bank 42. Each scene matched the corresponding 4 MiB capture on the same emulator. The playable Summit ROM remains 4 MiB.</p>''')
    choices("core","Choose an emulator",[
        (name,(f"expanded/{core}/60052","Monika arrives"),(f"expanded/{core}/60639","The party prepares to leave"))
        for core,name in (("snes9x","Snes9x"),("bsnes","bsnes"),("bsnes2014_accuracy","bsnes 2014 Accuracy"))])
    html.append('''<footer><nav><a href="harbor-preview.html">Harbor gallery</a>
<a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"summit-preview.html").write_text("\n".join(html)+"\n")


if __name__=="__main__":
    main()
