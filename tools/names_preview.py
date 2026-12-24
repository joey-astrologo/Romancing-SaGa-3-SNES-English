"""Verify and export the Names preview, retaining earlier playable references."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
import shutil
from pathlib import Path
import tempfile

from . import battle_names, camp_guard, command_preview, compatibility as co, latest
from . import multibank_check as mc, name_entry, player_check, player_names, regression as r, tomahawk
from .remaster import check


def builds():
    commands = command_preview.builds()[1]
    guard = camp_guard.build(commands)
    trial = player_names.build(guard)
    return commands,guard,trial


def core_cases():
    # The old "renamed" fixture enters six kana after the original Sarah.
    # The new controller and VWF replays exercise the two English tabs.
    return [(core,scenario) for core,scenario in co.core_cases() if scenario!="renamed"]


def matrix(root,trial,jobs,*,reference=None,short_capture=None):
    root.mkdir()
    roms = co.images(trial)
    (root/"images.json").write_text(json.dumps({k:r.sha(v) for k,v in roms.items()}))
    versions = ("ending","multibank")
    if reference is not None:
        # Reuse only the immutable controls from a verified earlier comparison.
        # The candidate still runs every route and both sides are checked again.
        previous = json.loads((reference/"images.json").read_text())
        check(all(previous[k]==r.sha(roms[k]) for k in ("japanese","ending")),
              "Opening controls use different cartridges")
        controls = [f"mesen-ending-{hero}" for hero in co.ROUTES]
        controls.extend(f"{core}-ending-{case}" for core,case in core_cases())
        for name,opts in mc.routes(trial[2]):
            control=reference/("jp-"+name)
            if not control.is_dir():
                continue
            if "last" in opts:
                end=(control/"trace.tsv").read_text().splitlines()[-1].split()
                if end[:2]!=[str(opts["last"]),"done"]:
                    continue
            controls.append(control.name)
        for name in controls:
            shutil.copytree(reference/name,root/name)
        versions = ("multibank",)
    # This short pause leaves only six ticks before the next dispatch.
    # Record it separately to avoid competing with other video workers.
    short = "passages840"
    if short_capture is None:
        mc.linked_check.replay(root,short,trial[1],**dict(mc.routes(trial[2]))[short])
    else:
        check((short_capture/"image.sha256").read_text().strip()==r.sha(trial[1]),"Wrong short capture")
        shutil.copytree(short_capture/short,root/short)

    def core_run(core,case,key):
        folder = root/f"{core}-{key}-{case}"
        folder.mkdir()
        seed = r.fills().get(case,r.fills()["FF"])
        r.launch_core(folder,roms[key],core,seed,"" if case in r.fills() else case)

    with ThreadPoolExecutor(jobs) as pool:
        tasks = []
        for key in versions:
            for hero in co.ROUTES:
                tasks.append(pool.submit(co.mesen,root,roms,hero,key,inventory=True))
            for core,case in core_cases():
                tasks.append(pool.submit(core_run,core,case,key))
        for name,opts in mc.routes(trial[2]):
            for tag,data in (("jp-",trial[0]),("",trial[1])):
                if (tag and reference is not None and (root/(tag+name)).is_dir()) or (not tag and name==short):
                    continue
                tasks.append(pool.submit(mc.linked_check.replay,root,tag+name,data,**opts))
        for task in tasks:
            task.result()


def capture(root,commands,guard,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    for name in ("names","actors","saves"):
        (root/name).mkdir()
    with ThreadPoolExecutor(3) as pool:
        tasks = [pool.submit(tomahawk.run,root/"axe",commands[1],image),
                 pool.submit(battle_names.replay,root/"actors",player_names.build(guard,battle=False)[1],image),
                 pool.submit(camp_guard.run_variant,root/"camp",commands,trial)]
        fixed = player_names.build(guard,proportional=False)[1]
        name_entry.replay(root/"names",images=(commands[1],fixed,image))
        player_check.run(root,commands[1],image)
        for task in tasks:
            task.result()
    co.saves(root/"saves",co.images(trial),jobs)
    matrix(root/"matrix",trial,jobs)


def check_short_pause(folder,trial):
    item, = [p for p in trial[3]["840"]["passages"] if p["line"]==58455]
    pin = mc.references()["840"]["58455"]
    check(pin["en_page"]=="cue1771" and pin["close"]==1772,"Changed short pause")
    for frame in (1771,1772,1773):
        mc.check_screen(folder,"840",item,dict(pin,en_page=f"cue{frame}"))


def check_matrix(root,trial,*,mapping=camp_guard.cursor_map,markers=1174,passages=100,
                 matched=None,ending=None):
    roms = co.images(trial)
    check(json.loads((root/"images.json").read_text())=={k:r.sha(v) for k,v in roms.items()},
          "Wrong opening images")
    moved = mapping(trial)
    cores = {c+"-"+case:ending(root,c,trial) if case=="ending" and ending else
             co.core_pair(root,c,case,trial,moved,candidate=matched if case=="field-julian" else None)
             for c,case in core_cases()}
    mesen = {k:co.compare_mesen(root,k,trial,candidate=matched if k in ("julian","khalid","ellen") else None)
             for k in co.ROUTES}
    lines = {n for m in mesen.values() for n in m["timing"]}
    check(len(cores)==36 and len(mesen)==9 and lines=={v for shots in co.core_boot.NATURAL.values()
                                                       for v in shots.values()},"Missing opening coverage")
    dialogue = mc.verify(root,trial)
    check_short_pause(root/"passages840",trial)
    expected = json.loads((r.TEST/"multibank.json").read_text())["scenes"]
    expected["61099"] = dict(event="852",route="deep852",start=13308,jp=13346,en=13346,
                             close=13482,retained="852")
    expected["61192"].update(start=8050,en=8066)
    # Dynamic passages have separate checks for the live lookup.
    check(dialogue["scenes"]==expected and dialogue["visited"]==len(trial[5])==markers
          and len(expected)==99 and trial[2]["passages"]==passages,"Changed script dispatches")
    return dict(mesen=len(mesen),cores=len(cores),opening_lines=len(lines),markers=len(trial[5]),
                static_passages=len(expected),routes=len(list(mc.routes(trial[2]))))


def verify(root,commands,guard,trial):
    image = trial[1]
    check((root/"test.sfc").read_bytes()==image,"Different test cartridge")
    name_entry.verify(root/"names")
    result = dict(sha256=r.sha(image),ips=trial[2]["ips"],
                  names=player_check.verify(root,image),
                  saves=co.verify_saves(root/"saves",co.images(trial)),
                  actors=battle_names.verify(root/"actors",player_names.build(guard,battle=False)[1],image),
                  tomahawk=tomahawk.verify(root/"axe",image),
                  camp=camp_guard.verify(root/"camp",commands,trial),
                  matrix=check_matrix(root/"matrix",trial))
    check(result["saves"]==dict(writes=9,reloads=27,screens=171) and len(result["actors"])==7
          and result["tomahawk"]["combat"]==9,"Incomplete preview checks")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    gallery(root)
    return result


def gallery(root):
    html = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Names preview</title>
<style>body{background:#10191e;color:#eef4ee;font:17px/1.5 system-ui;max-width:1060px;margin:2em auto;padding:0 1em}
h1,h2{color:#ffdc97}h2{font-size:1.2em;margin-top:2em}img{width:100%;image-rendering:pixelated;display:block}
small,figcaption{color:#b9d6ca}figure{margin:0}section{display:grid;gap:12px;grid-template-columns:1fr 1fr}
figcaption{padding-bottom:.4em}p{max-width:78ch}a{color:#ffdc97}
@media(max-width:580px){section{grid-template-columns:1fr}}</style>
<body><small>ROMANCING SaGa 3 · NAMES PREVIEW</small><h1>From the keyboard to battle</h1>
<p>Julian’s new name is ABC. Both pictures come from one Snes9x playthrough using only controller input.
Erase the original name completely with B, enter letters with A and confirm with Start.</p>"""]
    def pair(title,photos):
        html.append(f"<h2>{title}</h2><section>")
        for file,caption in photos:
            data = base64.b64encode((root/(file+".png")).read_bytes()).decode()
            html.append(f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" '
                        f'src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")

    pair("Julian · controller only",[("live/profile","Profile · fixed input slots"),
                                     ("live/player","First battle · proportional Bold")])
    pair("Sarah · dialogue",[("names/before-full/2330","Fixed spacing · control"),
                             ("names/full/2330","Names preview · 50 pixels including outline")])
    pair("Katarina · slot one",[("names/save/saved","Save · ABC in both rows"),
                               ("names/load/load","Continue · fresh Snes9x process")])
    pair("Japanese custom save · あいう",[("legacy/load/load","Commands · original keyboard"),
                                         ("kana-snes9x/load","Names · same save loaded unchanged")])
    pair("Ellen · Tomahawk",[("axe/trial/call","Spoken attack"),("axe/trial/technique","Technique and help")])
    pair("War camp · live name",[("camp/julian-base/61192","Commands"),("camp/julian/61192","Names")])
    html.append("""<p>More comparisons are available for <a href="battle-names.html">battle names</a>,
<a href="tomahawk.html">Tomahawk</a> and <a href="camp-guard-review.html">the camp scene</a>.</p></body></html>""")
    (r.WORK/"names-preview.html").write_text("\n".join(html),encoding="utf-8")


def publish(trial):
    dest = latest.DEST
    dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        latest.export(*trial[:3],tmp)
        check(r.sha((Path(tmp)/latest.PATCH).read_bytes())==trial[2]["ips"],"Changed patch")
        for src,name in ((latest.ROM,"RS3-English-Names.sfc"),(latest.PATCH,"RS3-JP-v1.1-to-English-Names.ips")):
            os.replace(Path(tmp)/src,dest/name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck or Path(tempfile.mkdtemp(dir=r.WORK,prefix="names-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.jobs)
    result = verify(root,*carts)
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/names-preview.html")


if __name__=="__main__":
    main()
