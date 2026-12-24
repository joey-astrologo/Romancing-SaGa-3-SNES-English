"""Replay, inspect and optionally publish the private Atlas build."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
from pathlib import Path
import tempfile

from PIL import Image
from . import atlas_build, camp_continued, field_check, field_preview, forest_save, latest, name_entry
from . import names_preview, party_switch, place_check, places, player_check, regression as r, slot_check
from . import spell_menu, status_panel
from .remaster import check

ROM = "RS3-English-Atlas.sfc"
IPS = "RS3-JP-v1.1-to-English-Atlas.ips"
VERSIONS = ("field","atlas")
PAIRS = (("locations",places,place_check),("status",status_panel,status_panel),
         ("spells",spell_menu,spell_menu),("switch",status_panel,party_switch))


def builds():
    commands,_,parent = field_preview.builds()
    return commands,parent,atlas_build.build(parent)


def capture(root,commands,parent,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    names_preview.matrix(root/"matrix",trial,jobs)

    def menus():
        for sub,module,checker in PAIRS:
            (root/sub).mkdir()
            checker.replay(root/sub,atlas_build.control(parent,trial,module),image)

    def saves():
        (root/"names").mkdir()
        name_entry.save_trial(root/"names",image)
        player_check.run(root,commands,image,field=True)
        slot_check.capture(root/"saves",parent,trial,min(3,jobs),VERSIONS)
        slot_check.mixed(root,image,commands,VERSIONS[1])
        forest_save.replay(root,atlas_build.control(parent,trial,places),image)

    with ThreadPoolExecutor(min(3,jobs)) as pool:
        tasks = [pool.submit(camp_continued.run_variant,root/"camp",parent,trial),
                 pool.submit(menus),pool.submit(saves)]
        for task in tasks:
            task.result()


def forest(root):
    # Check a real forest visit independently of the synthetic ID sweep.
    for side in ("control","trial"):
        folder = root/side
        check((folder/"place.bin").read_bytes()==bytes([80]),"Wrong forest map")
        with Image.open(folder/"party.png") as shot:
            field_check.lettering(shot.convert("RGB"),352,350,"Sinon Woodlands",1,10)
    return "Sinon Woodlands"


def verify(root,commands,parent,trial):
    image,report = trial[1:3]
    check((root/"test.sfc").read_bytes()==image,"Different Atlas test cartridge")
    name_entry.verify_save(root/"names")
    result = dict(sha256=r.sha(image),ips=report["ips"],passages=report["passages"],
                  script_gaps=report["script_gaps"],forest=forest(root/"spells"),
                  names=player_check.verify(root,image,version=VERSIONS[1]),
                  saves=slot_check.verify(root,parent,trial,commands,VERSIONS))
    for sub,module,checker in PAIRS:
        result[sub] = checker.verify(root/sub,atlas_build.control(parent,trial,module),image)
    result["forest_save"] = forest_save.verify(root,atlas_build.control(parent,trial,places),image)
    result["camp"] = camp_continued.verify(root/"camp",parent,trial)
    result["matrix"] = names_preview.check_matrix(root/"matrix",trial,mapping=camp_continued.cursor_map,
                                                   markers=1253,passages=104)
    check(result["matrix"]["routes"]==49 and result["names"]["imports"]==6
          and result["status"]["titles"]==28 and result["switch"]["wrap"]
          and result["locations"]["rows"]==512 and result["spells"]["members"]==6,
          "Incomplete Atlas coverage")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    gallery(root)
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Atlas patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Atlas test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="atlas-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.jobs)
    result = verify(root,*carts)
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],result["locations"],"Open work/atlas-preview.html")


def gallery(root):
    html = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romancing SaGa 3 · Atlas</title>
<style>
*{box-sizing:border-box}
body{margin:auto;max-width:1104px;padding:2rem 1rem 5rem;background:#101820;color:#f6f1e5;font:17px/1.55 system-ui}
h1,h2,summary,a{color:#ffdd91}h1{font:700 2.8rem/1.1 Georgia,serif;margin:.3em 0}
h2{font-size:1.45rem;line-height:1.2;margin:1.8em 0 .4em;border-top:1px solid #394652;padding-top:1em}
small,figcaption{color:#a9ddd4}nav{display:flex;gap:1.2rem;flex-wrap:wrap}p{max-width:75ch}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure{margin:0;align-self:end}figcaption{margin:.7em 0 .4em}
img{display:block;width:100%;image-rendering:pixelated}summary{cursor:pointer}details{margin:1.5em 0}
@media(max-width:740px){section{grid-template-columns:1fr}}
</style><body><small>ROMANCING SaGa 3　 /　 SUPER FAMICOM</small>
<h1>Atlas preview</h1>
<p>These captures come from the game running in Mesen and Snes9x. Each comparison keeps the other English changes enabled. The title and location tests use temporary values to exercise the full set.</p>
<nav><a href="#party">Character details</a><a href="#spells">Squall</a>
<a href="#places">Locations</a><a href="#camp">War camp</a></nav>''']

    def pair(*frames):
        html.append("<section>")
        for path,caption in frames:
            data = base64.b64encode((root/(path+".png")).read_bytes()).decode()
            label = escape(caption)
            size = ' style="aspect-ratio:8/7"' if path.startswith("forest-") else ""
            html.append(f'<figure><figcaption>{label}</figcaption>'
                        f'<img{size} loading="lazy" alt="{label}" src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")

    html.append('<h2 id="party">Katarina at Loanne Palace</h2>')
    pair(("status/control/panel","Original status fields"),("status/trial/panel","Atlas · Loanne Noble"))
    pair(("status/trial/back","B returns to the party menu"),("status/trial/equipment","A opens equipment"))
    pair(("switch/trial/13860","Khalid · Royal Nomad"),("switch/trial/13950","Monika · Marquis’s Sister"))
    html.append("<p>Switching characters can briefly show the original Japanese title and defense labels. The gallery shows each panel after it finishes drawing.</p>")
    html.append("<details><summary>Inspect the 28 title records</summary><p>These checks change Katarina’s title and cycle the sex field to check all three values.</p>")
    titles = status_panel.titles((root/"test.sfc").read_bytes())
    for i in range(0,len(titles),2):
        pair(*[(f"status/title-{j:02}/panel",f"{j:02} · {titles[j]}") for j in (i,i+1)])
    html.append('</details><h2 id="spells">Thomas and Squall</h2>')
    pair(("spells/control/Thomas","Original spell and help text"),("spells/trial/Thomas","Atlas · Squall costs 1 JP"))
    pair(("spells/trial/confirm","After pressing A · Thomas keeps all 6 JP"),
         ("spells/trial/sweep","Returning to Skills · Sweep"))
    html.append('<h2 id="places">Reading a location</h2>')
    pair(("spells/trial/party","Julian’s party after the first forest battle"),
         ("status/trial/menu","Katarina at Loanne Palace"))
    html.append("<p>Julian’s party wrote a real Snes9x save. A fresh session loaded the file and opened the party menu again. The save data matched the run with original place labels.</p>")
    pair(("forest-save/load/load","Continue · slot one"),("forest-save/load/reopened","After loading · all six party members"))
    html.append("<p>These next four screenshots use test IDs. Matriarch Mausoleum is the longest name. The final comparison changes only the location read for slot one. The active party stays at Loanne Palace.</p>")
    pair(("locations/control/7960","Original location field"),("locations/trial/7960","Atlas · Matriarch Mausoleum"))
    pair(("locations/control/8530","Slot one · original text"),("locations/trial/8530","Slot one · Buné’s Lair"))
    html.append('<h2 id="camp">The request at the war camp</h2><p>Follow Julian through the next three pauses. The text scrolls as the last sentence appears. The same scene is shown from Mikhail’s route.</p>')
    pair(("camp/julian/surprise","Julian · first pause"),("camp/julian/travel","Second pause · destination"))
    pair(("camp/julian/escort","Third pause · escort"),("camp/mikhail/escort","Mikhail · the same request"))
    html.append('<p><a href="#top">Back to the top</a></p></body></html>')
    (r.WORK/"atlas-preview.html").write_text("\n".join(html),encoding="utf-8")


if __name__=="__main__":
    main()
