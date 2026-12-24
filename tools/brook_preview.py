"""Validate Brook against Vale and Rev 1 and export the tested private cartridge."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import shutil
import tempfile

from . import atlas_build, atlas_preview, battle_brook, brook_build, brook_storage
from . import camp_brook, creation_brook, creation_vale, forest_save, harbor_build
from . import latest, menu_watch, name_entry, names_preview, panel_check, places, player_check
from . import regression as r, relay_build, relay_preview, ridge_build, skill_strips, slot_check
from . import spell_menu, summit_build, tech_final, tech_heading, vale_build
from .remaster import check

ROM = "RS3-English-Brook.sfc"
IPS = "RS3-JP-v1.1-to-English-Brook.ips"
VERSIONS = ("vale","brook")
PAIRS = (("creation",creation_brook),("battle",battle_brook),("headings",tech_heading),("switch",panel_check))
LISTS = (*skill_strips.LISTS,("final",tech_final,"tech_final.lua",16950))


def builds():
    commands,field,atlas = atlas_preview.builds()
    harbor = harbor_build.build(relay_build.build(atlas))
    summit = summit_build.build(harbor)
    ridge = ridge_build.build(summit)
    parent = vale_build.build(ridge)
    trial = brook_build.build(parent)
    # The switch trial restores older title routines and must unwind the two
    # roster changes before restoring the matching profile and title data.
    creation = brook_build.control(parent,trial,creation_brook)
    old = vale_build.control(ridge,(trial[0],creation,*trial[2:]),creation_vale)
    controls = dict(creation=creation,battle=brook_build.control(parent,trial,battle_brook),
                    headings=ridge_build.control(summit,trial,tech_heading),
                    switch=ridge_build.switch_control(harbor,summit,(trial[0],old,*trial[2:]),atlas),
                    forest=atlas_build.control(field,trial,places))
    return commands,controls,parent,trial


def castle(root,trial):
    """Check the actual video RAM independently of the screenshot delivery time."""
    from . import batch, combined, opening_english
    item, = [x for x in trial[3]["840"]["passages"] if x["line"]==58455]
    page = combined.LetteredPage(tuple(row["text"] for row in item["rows"]),(),glyphs=batch.FONT)
    blocks = tuple((batch.width(line)+15)//16 for line in page.lines)
    for i in range(3):
        replay = root/"castle"/str(i)
        check((replay/"image.sha256").read_text().strip()==r.sha(trial[1]),"Wrong castle image")
        capture = replay/"passages840"
        for name in ("trace.tsv","windows.tsv","calls.tsv"):
            check((capture/name).read_bytes()==(root/"matrix/passages840"/name).read_bytes(),
                  "Castle trace changed "+name)
        names_preview.check_short_pause(capture,trial)
        for frame in range(1770,1774):
            data = (capture/f"cue{frame}.bin").read_bytes()
            tick = opening_english.verify_tiles(data,page,blocks,slots=9,height=3,starts=(9,18,26))
            check(tick==frame,"Wrong castle tile frame")
    return dict(replays=3,tiles=12,screens=9)


def capture(root,commands,controls,parent,trial,reference,jobs,*,cached=False,camp_controls=None):
    record(root,commands,controls,parent,trial,reference,jobs,cached,camp_controls,
           PAIRS,VERSIONS,camp_brook,brook_storage.VALE)


def record(root,commands,controls,parent,trial,reference,jobs,cached,camp_controls,
           pairs,versions,camp,expected,*,additional=(),space_control=None):
    """Record a fresh candidate against the corresponding previous release."""
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    check((reference/"test.sfc").read_bytes()==parent[1],"Wrong previous cartridge")
    for i in range(3):
        replay = root/"castle"/str(i)
        replay.mkdir(parents=True)
        names_preview.mc.linked_check.replay(replay,"passages840",image,return_event=0x840,fixture="passages",last=3500)
        (replay/"image.sha256").write_text(r.sha(image))

    def pair(key,module):
        (root/key).mkdir()
        module.replay(root/key,controls[key],image)
        if key=="battle":
            battle_brook.replay_previous(root/key,controls[key],image)

    def menus():
        for key,_,script,last in LISTS:
            spell_menu.capture(root/key,image,script=script,last=last)
            print("Recorded",key,flush=True)

    def saves():
        slot_check.capture(root/"saves",parent,trial,min(jobs,3),versions)
        slot_check.mixed(root,image,commands,versions[1])

    def names():
        (root/"names").mkdir()
        name_entry.save_trial(root/"names",image)
        player_check.run(root,commands,image,field=True)
        forest_save.replay(root,controls["forest"],image)

    def natural():
        if cached:
            shutil.copytree(reference/"natural/trial",root/"natural/control")
            spell_menu.capture(root/"natural/trial",image)
        else:
            spell_menu.replay(root/"natural",parent[1],image)

    def space():
        # Observe the unmodified parent, since the new code reads these
        # addresses by design. Compare with that same uninstrumented run.
        folder = root/"space"
        if space_control:
            shutil.copytree(space_control,folder)
            return
        folder.mkdir()
        shutil.copytree(reference/"matrix/passages4C0",folder/"matrix/passages4C0")
        menu_watch.replay(folder,parent[1],parent[1],regions=brook_storage.ranges(parent,expected))

    with ThreadPoolExecutor(min(jobs,5)) as pool:
        tasks = {}
        def submit(key,fn,*args,**opts):
            tasks[pool.submit(fn,*args,**opts)] = key
        submit("matrix",names_preview.matrix,root/"matrix",trial,jobs,
               reference=reference/"matrix" if cached else None,short_capture=root/"castle/0")
        submit("saves",saves)
        submit("menus",menus)
        submit("camp",camp.run_variant,root/"camp",parent,trial,controls=camp_controls)
        for key,module in pairs:
            submit(key,pair,key,module)
        for key,fn in additional:
            submit(key,fn)
        submit("names",names)
        submit("forest menus",natural)
        submit("storage",space)
        for task in as_completed(tasks):
            task.result()
            print("Recorded",tasks[task],flush=True)


def verify_common(root,commands,controls,parent,trial,reference,versions,pairs,camp,expected,prior,*,forest_field=None,normalize=None,route_count=49,prior_panel=None):
    image,report = trial[1:3]
    name_entry.verify_save(root/"names")
    result = dict(sha256=r.sha(image),ips=report["ips"],passages=report["passages"],
                  events=len(trial[4]),capacity=relay_build.capacity(trial),
                  castle=castle(root,trial),storage=brook_storage.verify(root/"space",parent,trial,expected),
                  names=player_check.verify(root,image,version=versions[1]),
                  saves=slot_check.verify(root,parent,trial,commands,versions),
                  forest_save=forest_save.verify(root,controls["forest"],image),
                  natural=relay_preview.natural(root/"natural",parent[1],image,forest_poses=True,verify_field=forest_field,normalize=normalize),
                  camp=camp.verify(root/"camp",parent,trial))
    for key,module in pairs:
        result[key] = module.verify(root/key,controls[key],image)
    result["earlier_battle"] = battle_brook.verify_previous(root/"battle",controls["battle"],image)
    result["skills"] = skill_strips.compare_lists(root,image,parent[1],LISTS,prior,normalize=normalize,prior_panel=prior_panel)
    result["matrix"] = names_preview.check_matrix(root/"matrix",trial,mapping=camp.cursor_map,
                                                  markers=len(trial[5]),passages=report["passages"])
    check(result["matrix"]["routes"]==route_count and result["names"]["imports"]==6
          and result["switch"]["native_title_frames"]==0 and result["headings"]["screens"]==18
          and result["battle"]["rows"]==27 and result["battle"]["samples"]==876
          and len(result["battle"]["spoken"])==5 and len(result["battle"]["commands"])==7
          and result["earlier_battle"]["samples"]==447
          and sum(x["draws"] for x in result["skills"].values())==539
          and sum(x["screens"] for x in result["skills"].values())==264,"Incomplete shared checks")
    return result


def verify(root,commands,controls,parent,trial,reference):
    image,report = trial[1:3]
    check((root/"test.sfc").read_bytes()==image,"Wrong Brook cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected verified Vale recordings")
    prior = {key:reference/key for key,*_ in skill_strips.LISTS}
    prior["final"] = reference/"final/trial"
    result = verify_common(root,commands,controls,parent,trial,reference,VERSIONS,PAIRS,camp_brook,
                           brook_storage.VALE,prior)
    result["clause"] = report["brook_clause"]
    check(result["creation"]["pages"]==31 and result["creation"]["seeds"]==8
          and result["matrix"]["markers"]==1423 and report["passages"]==111,"Incomplete Brook checks")
    from . import brook_gallery
    battle_brook.gallery(root/"battle",r.WORK/"battle-brook.html")
    camp_brook.gallery(root/"camp")
    brook_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Brook patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Brook test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"vale2")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching Vale, Japanese and pilot controls")
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="brook-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,cached=args.cached_controls)
    result = verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/brook-preview.html")


if __name__=="__main__":
    main()
