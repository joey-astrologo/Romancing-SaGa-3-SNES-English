"""Rebuild Roster, run emulator checks and export the verified pair on request."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import tempfile

from . import camp_loanne, latest, name_entry, names_preview, party_names, player_check
from . import regression as r, roster, slot_check, technique_help
from .remaster import check

ROM = "RS3-English-Roster.sfc"
IPS = "RS3-JP-v1.1-to-English-Roster.ips"


def capture(root,commands,names,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    party,skills = roster.controls(names,trial)
    for sub in ("party","skills","names"):
        (root/sub).mkdir()
    # The short pause in event 840 needs an uncontended video worker.
    names_preview.matrix(root/"matrix",trial,jobs)

    def custom():
        name_entry.save_trial(root/"names",image)
        player_check.run(root,commands,image)

    with ThreadPoolExecutor(min(jobs,3)) as pool:
        runs = (pool.submit(camp_loanne.run_variant,root/"camp",names,trial),
                pool.submit(party_names.replay,root/"party",party,image),
                pool.submit(technique_help.replay,root/"skills",skills,image),
                pool.submit(custom))
        for task in runs:
            task.result()
    slot_check.capture(root/"saves",names,trial,jobs)
    slot_check.mixed(root,image,commands)


def verify(root,commands,names,trial):
    image = trial[1]
    check((root/"test.sfc").read_bytes()==image,"Different test cartridge")
    party,skills = roster.controls(names,trial)
    name_entry.verify_save(root/"names")
    result = dict(sha256=r.sha(image),ips=trial[2]["ips"],
                  saves=slot_check.verify(root,names,trial,commands),
                  names=player_check.verify(root,image,version="roster"),
                  party=party_names.verify(root/"party",party,image),
                  skills=technique_help.verify(root/"skills",skills,image),
                  camp=camp_loanne.verify(root/"camp",names,trial),
                  matrix=names_preview.check_matrix(root/"matrix",trial,mapping=camp_loanne.cursor_map,
                                                    markers=1198,passages=101))
    check(result["matrix"]["routes"]==49 and result["names"]["imports"]==6
          and result["party"]["draws"]==71 and result["skills"]["samples"]==438,
          "Incomplete Roster replay")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    gallery(root)
    return result


def gallery(root):
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romancing SaGa 3 · Roster preview</title>
<style>
body{max-width:1080px;margin:2rem auto;padding:0 1rem;background:#111b23;color:#f1ede4;font:17px/1.55 system-ui}
h1,h2{color:#ffda95;line-height:1.15}h2{margin:2.1em 0 .6em;font-size:1.25rem}
small,figcaption{color:#b1dacb}figcaption{padding:.6em 0}p{max-width:76ch}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0}
img{display:block;width:100%;image-rendering:pixelated}
@media(max-width:740px){section{grid-template-columns:1fr}}
</style><body><small>ROMANCING SaGa 3 · SUPER FAMICOM · ENGLISH PREVIEW</small>
<h1>Roster</h1>
<p>All captures come from the emulator. The first comparison uses the previous Names build on the left.
The remaining screens show Roster. Some menu labels are still Japanese.</p>"""]

    def pair(title,first,second):
        html.append(f"<h2>{title}</h2><section>")
        for path,caption in (first,second):
            data = base64.b64encode((root/(path+".png")).read_bytes()).decode()
            html.append(f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" '
                        f'src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")

    pair("All three files at Loanne Palace",("saves/names/all","Names · previous build"),
         ("saves/roster/all","Roster · same controller inputs and save bytes"))
    pair("Confirming an overwrite",("saves/roster/confirm","Yes is selected initially"),
         ("saves/roster/no","Moving right selects No and keeps the file intact on confirmation"))
    pair("Saving and loading",("saves/roster/saved3","The game confirms the third save"),
         ("saves/file-2/load","Continue · the second file is selected"))
    html.append("<p>The Continue test combines three game-written files in a temporary save. "
                "All three names come from the individual files. Each loaded in a separate session.</p>")
    pair("Katarina’s party and equipment",("party/trial/party","Main menu · eight name cells"),
         ("party/trial/equipment","Equipment · same name and inventory"))
    pair("Khalid’s techniques",("skills/trial/menu/parry","Parry · 0 WP"),
         ("skills/trial/menu/slash","Artful Slash · 2 WP"))
    pair("English help and a weapon technique",("skills/trial/menu/third","Sweep · 0 WP"),
         ("skills/trial/seed/third","Demilune · temporary test entry with no native help"))
    pair("Battle calls",("skills/trial/slash/speech","Artful Slash"),("skills/trial/moon/speech","Demilune"))
    pair("The messenger from Loanne",("camp/mikhail/cleared","Mikhail’s route"),
         ("camp/julian/cleared","Julian’s route after Garuda"))
    html.append("<p>The game looks up Loanne during the speech. The first row uses all 224 pixels.</p></body></html>")
    (r.WORK/"roster-preview.html").write_text("\n".join(html),encoding="utf-8")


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
    commands,_,names = names_preview.builds()
    trial = roster.build(names)
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="roster-"))
    print(root,trial[2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,commands[1],names,trial,args.jobs)
    result = verify(root,commands[1],names,trial)
    if args.preview:
        publish(trial)
    print("PASS",result["matrix"],result["saves"],"Open work/roster-preview.html")


if __name__=="__main__":
    main()
