"""Capture and verify Harbor before exporting the private ROM and IPS."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
from pathlib import Path
import tempfile

from . import atlas_build, atlas_preview, camp_podorui, creation_profile, direct_panel, directory_trial, event_storage
from . import forest_save, harbor_build, latest, name_entry, names_preview, panel_check, places
from . import player_check, regression as r, relay_build, relay_preview, slot_check, spell_list, spell_menu, tech_list
from .remaster import check

ROM = "RS3-English-Harbor.sfc"
IPS = "RS3-JP-v1.1-to-English-Harbor.ips"
VERSIONS = ("relay","harbor")


def builds():
    commands,field,atlas = atlas_preview.builds()
    parent = relay_build.build(atlas)
    trial = harbor_build.build(parent)
    controls = dict(creation=harbor_build.control(parent,trial,creation_profile),
                    skills=harbor_build.control(parent,trial,tech_list),
                    switch=relay_build.control(atlas,trial,direct_panel),
                    forest=atlas_build.control(field,trial,places))
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    names_preview.matrix(root/"matrix",trial,jobs)

    def menus():
        for key,module in (("creation",creation_profile),("skills",tech_list),("switch",panel_check)):
            (root/key).mkdir()
            module.replay(root/key,controls[key],image)
        spell_list.replay(root/"spells",controls["skills"],image)
        spell_menu.replay(root/"natural",controls["skills"],image)

    def saves():
        (root/"names").mkdir()
        name_entry.save_trial(root/"names",image)
        player_check.run(root,commands,image,field=True)
        slot_check.capture(root/"saves",parent,trial,min(jobs,3),VERSIONS)
        slot_check.mixed(root,image,commands,VERSIONS[1])
        forest_save.replay(root,controls["forest"],image)

    event_storage.replay(root/"storage",trial)
    with ThreadPoolExecutor(min(jobs,3)) as pool:
        tasks = [pool.submit(camp_podorui.run_variant,root/"camp",parent,trial),
                 pool.submit(menus),pool.submit(saves)]
        for task in tasks:
            task.result()
    directory_trial.replay(root/"mapping",trial)


def spells(root,base,image):
    """Both versions must draw the same English spells through the shared reader."""
    check(tech_list.apply(base)==image,"Wrong technique control for magic")
    info = spell_list.verify_pages(root,base,image)
    _,calls,_ = spell_list.expected(spell_list.fields(base))
    spell_list.verify_buffers(root/"control",calls)
    for i in range(1,len(calls)+1):
        for suffix in ("before","after"):
            check((root/"control"/f"{i}-{suffix}.bin").read_bytes()==
                  (root/"trial"/f"{i}-{suffix}.bin").read_bytes(),"Spell staging drift")
    return dict(info,new=0)


def verify(root,commands,controls,parent,trial):
    image,report = trial[1:3]
    check((root/"test.sfc").read_bytes()==image,"Different Harbor cartridge")
    name_entry.verify_save(root/"names")
    result = dict(sha256=r.sha(image),ips=report["ips"],passages=report["passages"],
                  script_gaps=report["script_gaps"],capacity=relay_build.capacity(trial),
                  mapping=directory_trial.verify(root/"mapping",trial),
                  storage=event_storage.verify(root/"storage",trial),
                  names=player_check.verify(root,image,version=VERSIONS[1]),
                  saves=slot_check.verify(root,parent,trial,commands,VERSIONS),
                  forest_save=forest_save.verify(root,controls["forest"],image),
                  natural=relay_preview.natural(root/"natural",controls["skills"],image,forest_poses=True),
                  creation=creation_profile.verify(root/"creation",controls["creation"],image),
                  spells=spells(root/"spells",controls["skills"],image),
                  skills=tech_list.verify(root/"skills",controls["skills"],image),
                  switch=panel_check.verify(root/"switch",controls["switch"],image),
                  camp=camp_podorui.verify(root/"camp",parent,trial))
    result["matrix"] = names_preview.check_matrix(root/"matrix",trial,mapping=camp_podorui.cursor_map,
                                                   markers=1276,passages=107)
    check(result["matrix"]["routes"]==49 and result["names"]["imports"]==6
          and result["creation"]["heroes"]==result["creation"]["seeds"]==8
          and result["switch"]["native_title_frames"]==0 and result["storage"]["events"]==48
          and result["spells"]["spells"]==42 and result["spells"]["screens"]==48
          and result["mapping"]["screens"]==57 and result["skills"]["new"]==51 and result["skills"]["screens"]==63,
          "Incomplete Harbor checks")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    gallery(root)
    tech_list.gallery(root/"skills",r.WORK/"tech-list.html")
    camp_podorui.gallery(root/"camp")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Harbor patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Harbor test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="harbor-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.jobs)
    result = verify(root,*carts)
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],result["skills"],"Open work/harbor-preview.html")


def gallery(root):
    """Offline comparisons with keyboard-accessible selectors and embedded captures."""
    html = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Harbor · Romancing SaGa 3</title>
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
<h1>Harbor preview</h1>
<nav><a href="#skills">Weapon skills</a><a href="#names">All eight heroes</a>
<a href="#custom">Custom names</a><a href="#camp">War camp</a></nav></header>
<h2 id="skills">Khalid’s Skills menu</h2>
<p>Follow the cursor down the left page and read the help at bottom right. These test lists give Khalid eight techniques at a time. The playable build keeps the skills your party has learned.</p>''']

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

    choices("skill","Choose a technique",[
        (name,(f"skills/control/{k}",group+" · previous labels"),(f"skills/trial/{k}",name+" · Harbor"))
        for k,group,name in ((25,"Sword","Dimensional Slash"),(46,"Greatsword","Incorporeal Stance"),
                             (62,"Axe","Twist and Turn"),(50,"Greatsword","Scattered Petals"))])
    html.append('''<p><a href="tech-list.html">Browse all seven test lists</a></p>
<h2 id="names">Confirm your character</h2>
<p>The default name above HP now uses the English spelling. The stat labels and earlier setup screens still need translation.</p>''')
    choices("hero","Choose a protagonist",[
        (name,(f"creation/control/{name}/profile",name+" · previous profile"),
              (f"creation/trial/{name}/profile",name+" · Harbor"))
        for name in ("Katarina","Julian","Thomas","Mikhail","Khalid","Sarah","Ellen","Monika")])
    html.append('''<h2 id="custom">Eight wide letters</h2>
<p>Sarah’s name was entered as eight W’s. The profile uses the game’s fixed cells. The dialogue renderer measures the name and places the comma immediately after it.</p>''')
    pair(("creation/trial/wide/1370","Confirmation · all eight letters"),
         ("creation/trial/wide/2330","Opening dialogue · live player name"))
    html.append("""<h2>Julian’s first encounter as ABC</h2>
<p>A second keyboard test follows Julian into the woods. These Snes9x captures check the same encounter and command windows at the original frames after the profile change.</p>""")
    pair(("live-field/khamsin","Khalid · Khamsin at frame 10,500"),
         ("live-field/player","ABC · Longsword and Parry at frame 10,600"))
    html.append('''<h2 id="camp">The road to Podorui</h2>
<p>Watch the lower window. The question pauses before the vampire reply appears. The earlier request above it is still in Japanese. These scenes use controller input from power-on.</p>''')
    choices("route","Choose a route",[(hero,(f"camp/{hero.lower()}/podorui",hero+" · timed pause"),
              (f"camp/{hero.lower()}/vampires",hero+" · waiting for A")) for hero in ("Mikhail","Julian","Khalid")])
    html.append('''<footer><nav><a href="camp-podorui-review.html">Compare the camp scenes</a>
<a href="relay-preview.html">Relay gallery</a><a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"harbor-preview.html").write_text("\n".join(html)+"\n")


if __name__=="__main__":
    main()
