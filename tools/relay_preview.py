"""Replay and optionally export the private Relay cartridge."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
from pathlib import Path
import tempfile

from PIL import Image, ImageChops
from . import atlas_build, atlas_preview, camp_advance, creation_labels, direct_panel, forest_save
from . import latest, name_entry, names_preview, panel_check, places, player_check, regression as r
from . import relay_build, slot_check, spell_list, spell_menu, technique_help
from .remaster import check

ROM = "RS3-English-Relay.sfc"
IPS = "RS3-JP-v1.1-to-English-Relay.ips"
VERSIONS = ("atlas","relay")
PAIRS = (("switch",direct_panel,panel_check),("creation",creation_labels,creation_labels),
         ("spells",spell_list,spell_list))


def builds():
    commands,field,parent = atlas_preview.builds()
    trial = relay_build.build(parent)
    return commands,atlas_build.control(field,trial,places),parent,trial


def capture(root,commands,forest,parent,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    names_preview.matrix(root/"matrix",trial,jobs)

    def menus():
        for sub,module,checker in PAIRS:
            (root/sub).mkdir()
            checker.replay(root/sub,relay_build.control(parent,trial,module),image)
        spell_menu.replay(root/"natural",relay_build.control(parent,trial,spell_list),image)

    def saves():
        (root/"names").mkdir()
        name_entry.save_trial(root/"names",image)
        player_check.run(root,commands,image,field=True)
        slot_check.capture(root/"saves",parent,trial,min(jobs,3),VERSIONS)
        slot_check.mixed(root,image,commands,VERSIONS[1])
        forest_save.replay(root,forest,image)

    with ThreadPoolExecutor(min(jobs,3)) as pool:
        tasks = [pool.submit(camp_advance.run_variant,root/"camp",parent,trial),
                 pool.submit(menus),pool.submit(saves)]
        for task in tasks:
            task.result()


def natural(root,base,image,*,forest_poses=False,verify_field=None,normalize=None):
    """The original six-party run exercises both Squall and Sweep fallback."""
    rows,calls = spell_menu.expected()
    folders = root/"control",root/"trial"
    for folder,cart in zip(folders,(base,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong forest cartridge")
        check((folder/"spells.tsv").read_text().splitlines()==rows,"Changed natural spell calls")
        technique_help.verify_staging(folder,calls)
    for _,shot in spell_menu.SHOTS:
        a,b = [(folder/f"{shot}.bin").read_bytes() for folder in folders]
        check(a==b and len(a)==1024 and b[0x19C:0x19E]==b"\x06\x06","Changed forest party")
        a,b = [Image.open(folder/f"{shot}.png").convert("RGB") for folder in folders]
        if normalize:
            a = normalize(a,b,shot if shot in ("Julian","Ellen","Sarah","Khalid","Monika") else "Thomas")
        if verify_field and shot=="Monika":
            # Both versions must render the full name in their own font.
            diff = ImageChops.difference(a,b)
            verify_field(a,b,diff,112,46,shot)
            check(diff.getbbox() is None,"Changed forest menu outside Monika's initials")
        else:
            spell_menu.verify_screen(a,b,shot,forest_poses=forest_poses)
    return dict(screens=len(spell_menu.SHOTS),spell="Squall",technique="Sweep",
                location=atlas_preview.forest(root))


def verify(root,commands,forest,parent,trial):
    image,report = trial[1:3]
    check((root/"test.sfc").read_bytes()==image,"Different Relay test cartridge")
    name_entry.verify_save(root/"names")
    result = dict(sha256=r.sha(image),ips=report["ips"],passages=report["passages"],
                  script_gaps=report["script_gaps"],capacity=relay_build.capacity(trial),
                  names=player_check.verify(root,image,version=VERSIONS[1]),
                  saves=slot_check.verify(root,parent,trial,commands,VERSIONS),
                  forest_save=forest_save.verify(root,forest,image),
                  natural=natural(root/"natural",relay_build.control(parent,trial,spell_list),image))
    for sub,module,checker in PAIRS:
        result[sub] = checker.verify(root/sub,relay_build.control(parent,trial,module),image)
    result["camp"] = camp_advance.verify(root/"camp",parent,trial)
    result["matrix"] = names_preview.check_matrix(root/"matrix",trial,mapping=camp_advance.cursor_map,
                                                   markers=1264,passages=105)
    check(result["matrix"]["routes"]==49 and result["names"]["imports"]==6
          and result["creation"]["heroes"]==8 and result["switch"]["native_title_frames"]==0
          and result["spells"]["spells"]==42 and result["spells"]["screens"]==48,
          "Incomplete Relay checks")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    gallery(root)
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Relay patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Relay test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="relay-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.jobs)
    result = verify(root,*carts)
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],result["switch"],"Open work/relay-preview.html")


def gallery(root):
    """One offline page, including a frame control for the transition."""
    html = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Romancing SaGa 3 · Relay</title>
<style>
*{box-sizing:border-box}body{background:#101a23;color:#f3eedf;margin:0 auto;max-width:1100px;
padding:2rem 1rem 6rem;font:17px/1.55 system-ui}
h1,h2{font:700 2.9rem/1.15 Georgia,serif;color:#ffda92;margin:.35em 0}
h2{font-size:1.7rem;border-top:1px solid #455663;padding-top:1em;margin-top:2em}
p{max-width:76ch}nav,.controls{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}
a,summary{color:#ffda92}details{margin-top:1.5rem}summary{cursor:pointer}
small,figcaption,output{color:#a1dfcf}section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure{margin:0;align-self:end}figcaption{margin:.8rem 0 .35rem}
img{width:100%;display:block;image-rendering:pixelated}
input{width:min(42vw,32rem);accent-color:#ffe4a1}button{background:#ffda92;color:#101a23;
font:600 1rem system-ui;cursor:pointer;padding:.5em .9em;border:0;border-radius:.35rem}
output{font-variant-numeric:tabular-nums} .controls{margin-top:1rem}
@media(max-width:700px){section{grid-template-columns:1fr}h1{font-size:2.25rem}}
</style><body id="top"><small>ROMANCING SaGa 3　 /　 SUPER FAMICOM</small>
<h1>Relay preview</h1>
<p>Compare the status panel as the cursor moves, inspect the spell menus and follow the first exchange at camp. Each side uses the same controller inputs in the emulator.</p>
<nav><a href="#switch">Party switch</a><a href="#spells">Magic</a><a href="#profile">Character creation</a>
<a href="#camp">War camp</a></nav>
<h2 id="switch">From Khalid to Monika</h2>
<p>Watch the title and defense labels at the top right. Drag the slider or play the 17 recorded frames in slow motion. The left panel uses Atlas’s original drawing code.</p>''']

    def png(path):
        return "data:image/png;base64,"+base64.b64encode((root/(path+".png")).read_bytes()).decode()

    def pair(*items):
        html.append("<section>")
        for path,text in items:
            caption = escape(text)
            html.append(f'<figure><figcaption>{caption}</figcaption>'
                        f'<img loading="lazy" alt="{caption}" src="{png(path)}"></figure>')
        html.append("</section>")

    frames = [[png(f"switch/{side}/{t}") for side in ("control","trial")] for t in range(13890,13907)]
    pair(("switch/control/13896","Atlas redraw · original text appears briefly"),
         ("switch/trial/13896","Relay · the title switches directly to English"))
    html.append('''<div class="controls"><button type="button">Play slowly</button>
<input type="range" min="0" max="16" value="6" aria-label="Switch frame">
<output>Frame 7 / 17</output></div>
<script>
const frames='''+json.dumps(frames)+''';
const pics=document.querySelectorAll('section:first-of-type img');
const slider=document.querySelector('input'),out=document.querySelector('output'),btn=document.querySelector('button');
let timer,paused=false;
function show(n){
  slider.value=n;out.textContent='Frame '+(n+1)+' / 17';
  pics.forEach((img,i)=>img.src=frames[n][i]);
}
function stop(){clearInterval(timer);timer=null;btn.textContent='Play slowly'}
slider.oninput=()=>{stop();paused=true;show(Number(slider.value))};
btn.onclick=()=>{
  if(timer){stop();paused=true;return}
  let n=paused && Number(slider.value)<16 ? Number(slider.value) : 0;
  paused=false;show(n);btn.textContent='Pause';
  timer=setInterval(()=>{show(++n);if(n===16)stop()},200);
};
</script>
<details><summary>All six party members after the first forest battle</summary>''')
    actors = panel_check.ACTORS
    for i in range(0,6,2):
        pair(*[(f"switch/trial/{13500+90*j}",actors[j][0]) for j in (i,i+1)])
    html.append('''</details><h2 id="spells">Six schools of magic</h2>
<p>Thomas has Squall here in ordinary play. For the full list tests the emulator temporarily gives him seven spells at a time. The playable build keeps the game’s spell assignments.</p>''')
    pair(("natural/trial/Thomas","Ordinary play · Squall"),("natural/trial/sweep","Back in Skills · Sweep"))
    pair(("spells/control/175","Earlier spell list · Tornado"),("spells/trial/175","Relay · Tornado and its help"))
    data = spell_list.fields((root/"test.sfc").read_bytes())
    for a,b in ((182,190),(192,207)):
        pair(*[(f"spells/trial/{i}",data[i][0][2]) for i in (a,b)])
    html.append('''<details><summary>Browse all 42 spell descriptions</summary>''')
    for i in range(170,212,2):
        pair(*[(f"spells/trial/{j}",data[j][0][2]) for j in (i,i+1)])
    html.append('''</details><h2 id="profile">Confirming a character</h2>
<p>Only the question and its two choices change on this screen. The default names and profile stats still use Japanese.</p>''')
    pair(("creation/control/Katarina/profile","Original prompt"),("creation/trial/Katarina/profile","Relay · Yes selected"))
    pair(("creation/trial/decline/no","Select No"),("creation/trial/decline/roster","Return to character selection"))
    html.append('<h2 id="camp">Monika arrives at camp</h2><p>The name still comes from the running game. The pause and the following line keep their original timing.</p>')
    pair(("camp/julian-base/greeting","Julian · Atlas"),("camp/julian/greeting","Julian · Relay"))
    pair(("camp/khalid/greeting","Khalid’s route"),("camp/mikhail/greeting","Mikhail’s route"))
    html.append('<p><a href="#top">Back to the top</a></p></body></html>')
    (r.WORK/"relay-preview.html").write_text("\n".join(html),encoding="utf-8")
    spell_list.gallery(root/"spells",r.WORK/"spell-list.html")


if __name__=="__main__":
    main()
