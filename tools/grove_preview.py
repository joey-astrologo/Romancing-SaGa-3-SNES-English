"""Run Grove's integrated comparisons and publish the verified private build."""
import argparse
import json
from pathlib import Path
import tempfile

from . import atlas_build, atlas_preview, battle_brook, battle_grove, brook_build, brook_preview
from . import camp_grove, creation_brook, creation_grove, creation_vale
from . import grove_build, grove_effects, harbor_build, latest, panel_check, places, post_combat
from . import regression as r, relay_build, ridge_build
from . import summit_build, target_grove, tech_heading, vale_build
from .remaster import check

ROM = "RS3-English-Grove.sfc"
IPS = "RS3-JP-v1.1-to-English-Grove.ips"
VERSIONS = ("brook","grove")
PAIRS = (("creation",creation_grove),("actors",battle_grove),("targets",target_grove),
         ("headings",tech_heading),("switch",panel_check),("battle",battle_brook))


def builds():
    commands,field,atlas = atlas_preview.builds()
    harbor = harbor_build.build(relay_build.build(atlas))
    summit = summit_build.build(harbor)
    ridge = ridge_build.build(summit)
    vale = vale_build.build(ridge)
    parent = brook_build.build(vale)
    trial = grove_build.build(parent)
    def without(image):
        return trial[0],image,*trial[2:]
    controls = {key:grove_build.control(parent,trial,module) for key,module in PAIRS if module in grove_build.MODULES}
    roster = brook_build.control(vale,without(controls["creation"]),creation_brook)
    old = vale_build.control(ridge,without(roster),creation_vale)
    controls.update(battle=brook_build.control(vale,trial,battle_brook),
                    headings=ridge_build.control(summit,trial,tech_heading),
                    switch=ridge_build.switch_control(harbor,summit,without(old),atlas),
                    forest=atlas_build.control(field,trial,places))
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,reference,jobs,*,cached=False,camp_controls=None,pairs=PAIRS):
    brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,camp_controls,
                         pairs,VERSIONS,camp_grove,grove_build.BROOK)
    grove_effects.capture(root,parent,trial)
    boss = root/"boss"
    boss.mkdir()
    post_combat.capture(boss,trial,("menus","jp"))
    (boss/"rom.sha256").write_text(r.sha(trial[1]))


def victories(root,trial):
    """Check both assisted wins with the original HP schedule and the new actor header."""
    check((root/"rom.sha256").read_text().strip()==r.sha(trial[1]),"Wrong victory cartridge")
    results = {}
    for key in post_combat.SCENES:
        jp,en = root/("jp"+key),root/("menus"+key)
        _,original = post_combat.verify_case(jp,key,"jp",trial)
        results[key],translated = post_combat.verify_case(en,key,"menus",trial)
        check(original==translated,"Changed boss action or HP timeline in "+key)
        battle_grove.check_screen(jp,en,"menu","Katarina",trial[0])
    return results


def compare_combat(root,reference,parent):
    """Detect gameplay changes shared by both sides of a command comparison."""
    actions = {}
    for key in (*battle_brook.RESULTS,"parry","slash","moon","axe"):
        before,after = (folder/"battle/trial"/key for folder in (reference,root))
        check((before/"sha256.txt").read_text().strip()==r.sha(parent[1]),"Wrong Brook action "+key)
        files = ("trace.tsv","tomahawk.tsv") if key=="axe" else ("rows.tsv",)
        if key in battle_brook.RESULTS:
            files += ("start.bin","end.bin")
        for name in files:
            check((before/name).read_bytes()==(after/name).read_bytes(),f"Changed Brook {key} {name}")
        actions[key] = len(files)
    return actions


def verify(root,commands,controls,parent,trial,reference):
    from . import grove_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Grove cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected verified Brook recordings")
    prior = {key:reference/key for key,*_ in brook_preview.LISTS}
    result = brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,PAIRS,
                                         camp_grove,grove_build.BROOK,prior)
    result["combat_files"] = compare_combat(root,reference,parent)
    result["victories"] = victories(root/"boss",trial)
    result["effects"] = grove_effects.verify(root,parent,trial)
    result["reply"] = trial[2]["grove"]
    setup,actors,targets = (result[key] for key in ("creation","actors","targets"))
    check(result["matrix"]["markers"]==1469 and result["passages"]==112 and result["reply"]==60876
          and setup["pages"]==20 and setup["cycle"]==21 and setup["seeds"]==8 and setup["stars"]==5 and setup["weapons"]==9
          and actors["headers"]==32 and actors["screens"]==29 and actors["commands"]==78
          and targets["draws"]==11 and set(targets["labels"])=={"Lobo","Faye"},"Incomplete Grove checks")
    battle_grove.gallery(root/"actors",r.WORK/"battle-grove.html")
    camp_grove.gallery(root/"camp")
    grove_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Grove patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Grove test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"brook1")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching Brook, Japanese and pilot controls")
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="grove-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,cached=args.cached_controls)
    result = verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/grove-preview.html")


if __name__=="__main__":
    main()
