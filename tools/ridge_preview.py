"""Capture and verify Ridge before exporting the private ROM and IPS."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from . import atlas_build, atlas_preview, camp_north, creation_lower, event_direct, forest_save
from . import harbor_build, latest, menu_watch, name_entry, names_preview, panel_check, places, player_check
from . import regression as r, relay_build, relay_preview, ridge_build, slot_check, spell_list, spell_menu
from . import summit_build, summit_preview, tech_heading, tech_list, tech_more, tech_next
from .remaster import check

ROM = "RS3-English-Ridge.sfc"
IPS = "RS3-JP-v1.1-to-English-Ridge.ips"
VERSIONS = ("summit","ridge")
PAIRS = (("creation",creation_lower),("skills",tech_next),("headings",tech_heading),("switch",panel_check))
SHARED = (("clubs",tech_more),("previous",tech_list),("spells",spell_list))


def builds():
    commands,field,atlas = atlas_preview.builds()
    harbor = harbor_build.build(relay_build.build(atlas))
    parent = summit_build.build(harbor)
    trial = ridge_build.build(parent)
    controls = {key:ridge_build.control(parent,trial,module) for key,module in PAIRS if module in ridge_build.MODULES}
    controls["switch"] = ridge_build.switch_control(harbor,parent,trial,atlas)
    controls["forest"] = atlas_build.control(field,trial,places)
    return commands,controls,harbor,parent,trial


def capture(root,commands,controls,harbor,parent,trial,jobs):
    image = trial[1]
    (root/"test.sfc").write_bytes(image)
    names_preview.matrix(root/"matrix",trial,jobs)

    def menus():
        for key,module in PAIRS:
            (root/key).mkdir()
            module.replay(root/key,controls[key],image)
        for key,module in (*SHARED,("natural",spell_menu)):
            module.replay(root/key,controls["skills"],image)

    def saves():
        (root/"names").mkdir()
        name_entry.save_trial(root/"names",image)
        player_check.run(root,commands,image,field=True)
        slot_check.capture(root/"saves",parent,trial,min(jobs,3),VERSIONS)
        slot_check.mixed(root,image,commands,VERSIONS[1])
        forest_save.replay(root,controls["forest"],image)

    with ThreadPoolExecutor(min(jobs,3)) as pool:
        tasks = [pool.submit(camp_north.run_variant,root/"camp",parent,trial),
                 pool.submit(menus),pool.submit(saves)]
        for task in tasks:
            task.result()
    menu_watch.replay(root,parent[1],image)
    event_direct.replay(root/"expanded",harbor)


def verify(root,commands,controls,harbor,parent,trial):
    image,report = trial[1:3]
    check((root/"test.sfc").read_bytes()==image,"Different Ridge cartridge")
    name_entry.verify_save(root/"names")
    result = dict(sha256=r.sha(image),ips=report["ips"],passages=report["passages"],
                  script_gaps=report["script_gaps"],capacity=relay_build.capacity(trial),
                  expanded=event_direct.verify(root/"expanded",harbor,r.WORK/"harbor3"),
                  room_watch=menu_watch.verify(root,parent[1],image),
                  names=player_check.verify(root,image,version=VERSIONS[1]),
                  saves=slot_check.verify(root,parent,trial,commands,VERSIONS),
                  forest_save=forest_save.verify(root,controls["forest"],image),
                  natural=relay_preview.natural(root/"natural",controls["skills"],image,forest_poses=True),
                  camp=camp_north.verify(root/"camp",parent,trial))
    for key,module in PAIRS:
        result[key] = module.verify(root/key,controls[key],image)
    for key,module in SHARED:
        result[key] = summit_preview.shared_reader(root/key,controls["skills"],image,module,reader=tech_next)
    result["matrix"] = names_preview.check_matrix(root/"matrix",trial,mapping=camp_north.cursor_map,
                                                   markers=1373,passages=109)
    check(result["matrix"]["routes"]==49 and result["names"]["imports"]==6
          and result["creation"]["heroes"]==result["creation"]["seeds"]==8
          and result["switch"]["native_title_frames"]==0 and result["expanded"]["full"]["hits"]==3072
          and result["spells"]["spells"]==42 and result["spells"]["screens"]==48
          and result["previous"]["screens"]==63 and result["clubs"]["screens"]==45
          and result["skills"]["new"]==35 and result["skills"]["screens"]==45
          and result["headings"]["headings"]==9 and result["headings"]["screens"]==18,
          "Incomplete Ridge checks")
    for path,data in ((root,result),(root/"expanded",result["expanded"])):
        (path/"results.json").write_text(json.dumps(data,indent=2)+"\n")
    from . import ridge_gallery
    tech_next.gallery(root/"skills",r.WORK/"tech-next.html")
    camp_north.gallery(root/"camp")
    ridge_gallery.gallery(root)
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Ridge patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Ridge test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="ridge-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.jobs)
    result = verify(root,*carts)
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],result["skills"],"Open work/ridge-preview.html")


if __name__=="__main__":
    main()
