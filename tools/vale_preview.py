"""Replay Vale on the original cartridge layout and export a verified private preview."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from . import atlas_build, atlas_preview, camp_vale, creation_vale, forest_save, harbor_build
from . import latest, menu_watch, name_entry, names_preview, panel_check, places, player_check
from . import regression as r, relay_build, relay_preview, ridge_build, skill_strips, slot_check
from . import spell_menu, summit_build, tech_final, tech_heading, vale_build, vale_skills
from .remaster import check

ROM = "RS3-English-Vale.sfc"
IPS = "RS3-JP-v1.1-to-English-Vale.ips"
VERSIONS = ("ridge","vale")
PAIRS = (("creation",creation_vale),("final",tech_final),("headings",tech_heading),("switch",panel_check))


def builds():
    commands,field,atlas = atlas_preview.builds()
    harbor = harbor_build.build(relay_build.build(atlas))
    summit = summit_build.build(harbor)
    parent = ridge_build.build(summit)
    trial = vale_build.build(parent)
    before = vale_build.control(parent,trial,creation_vale)
    controls = dict(creation=before,final=vale_build.control(parent,trial,vale_skills),
                    headings=ridge_build.control(summit,trial,tech_heading),
                    switch=ridge_build.switch_control(harbor,summit,(trial[0],before,*trial[2:]),atlas),
                    forest=atlas_build.control(field,trial,places))
    return commands,controls,vale_build.watch_ranges(summit,parent),parent,trial


def capture(root,commands,controls,regions,parent,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    names_preview.matrix(root/"matrix",trial,jobs)

    def menus():
        for key,module in PAIRS:
            (root/key).mkdir()
            module.replay(root/key,controls[key],image)
        spell_menu.replay(root/"natural",parent[1],image)
        for key,_,script,last in skill_strips.LISTS:
            spell_menu.capture(root/key,image,script=script,last=last)

    def saves():
        (root/"names").mkdir()
        name_entry.save_trial(root/"names",image)
        player_check.run(root,commands,image,field=True)
        slot_check.capture(root/"saves",parent,trial,min(jobs,3),VERSIONS)
        slot_check.mixed(root,image,commands,VERSIONS[1])
        forest_save.replay(root,controls["forest"],image)

    with ThreadPoolExecutor(min(jobs,3)) as pool:
        tasks = [pool.submit(camp_vale.run_variant,root/"camp",parent,trial),
                 pool.submit(menus),pool.submit(saves)]
        for task in tasks:
            task.result()
    menu_watch.replay(root,parent[1],image,regions=regions)


def verify(root,commands,controls,regions,parent,trial,reference):
    image,report = trial[1:3]
    check((root/"test.sfc").read_bytes()==image,"Different Vale cartridge")
    name_entry.verify_save(root/"names")
    result = dict(sha256=r.sha(image),ips=report["ips"],passages=report["passages"],
                  script_gaps=report["script_gaps"],capacity=relay_build.capacity(trial),
                  compression=report["compression"],added_skills=report["added_skills"],
                  room_watch=menu_watch.verify(root,parent[1],image,regions=regions),
                  names=player_check.verify(root,image,version=VERSIONS[1]),
                  saves=slot_check.verify(root,parent,trial,commands,VERSIONS),
                  forest_save=forest_save.verify(root,controls["forest"],image),
                  natural=relay_preview.natural(root/"natural",parent[1],image,forest_poses=True),
                  camp=camp_vale.verify(root/"camp",parent,trial))
    for key,module in PAIRS:
        result[key] = module.verify(root/key,controls[key],image)
    prior = result["prior"] = skill_strips.compare(root,reference,image)
    result["matrix"] = names_preview.check_matrix(root/"matrix",trial,mapping=camp_vale.cursor_map,
                                                   markers=1392,passages=110)
    check(result["matrix"]["routes"]==49 and result["names"]["imports"]==6
          and result["switch"]["native_title_frames"]==0 and result["headings"]["screens"]==18
          and result["final"]["new"]==49 and result["final"]["screens"]==63
          and sum(x["draws"] for x in prior.values())==441
          and sum(x["screens"] for x in prior.values())==201,"Incomplete Vale checks")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    from . import vale_gallery
    tech_final.gallery(root/"final",r.WORK/"tech-final.html")
    camp_vale.gallery(root/"camp")
    vale_gallery.gallery(root)
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Vale patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Vale test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"ridge2")
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="vale-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.jobs)
    result = verify(root,*carts,args.reference)
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],result["final"],"Open work/vale-preview.html")


if __name__=="__main__":
    main()
