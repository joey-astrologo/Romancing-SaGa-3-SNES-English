"""Record Cedar from power-on, check it against Grove and export the tested cartridge."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile

from . import atlas_build, atlas_preview, battle_brook, battle_cedar, battle_grove, brook_build, brook_preview
from . import camp_cedar, cedar_build, cedar_storage, creation_brook, creation_cedar, creation_grove, creation_vale
from . import grove_build, grove_effects, grove_preview, harbor_build, latest, panel_check, places, post_combat
from . import popup_english, popup_status, regression as r, relay_build, relocation, ridge_build, summit_build
from . import target_cedar, target_grove, tech_heading, vale_build
from .remaster import check

ROM = "RS3-English-Cedar.sfc"
IPS = "RS3-JP-v1.1-to-English-Cedar.ips"
VERSIONS = ("grove","cedar")


class Targets:
    replay = staticmethod(target_grove.replay)

    @staticmethod
    def verify(root,base,image):
        return target_grove.verify(root,base,image,restore=lambda x:target_cedar.apply(target_grove.apply(x)))


PAIRS = (("creation",creation_cedar),("actors",battle_grove),("targets",Targets),
         ("headings",tech_heading),("switch",panel_check),("battle",battle_brook))


def builds():
    commands,field,atlas = atlas_preview.builds()
    harbor = harbor_build.build(relay_build.build(atlas))
    summit = summit_build.build(harbor)
    ridge = ridge_build.build(summit)
    vale = vale_build.build(ridge)
    brook = brook_build.build(vale)
    parent = grove_build.build(brook)
    trial = cedar_build.build(parent)
    def without(image):
        return trial[0],image,*trial[2:]
    # Unwind every affected layer in reverse order. Controls for the older
    # labels remove both draws, then the verifier reapplies them in order.
    keyboard = cedar_build.control(parent,trial,creation_cedar)
    labels = cedar_build.control(parent,trial,target_cedar)
    setup = grove_build.control(brook,without(keyboard),creation_grove)
    roster = brook_build.control(vale,without(setup),creation_brook)
    old = vale_build.control(ridge,without(roster),creation_vale)
    switch = ridge_build.switch_control(harbor,summit,without(old),atlas)
    # Unwinding the keyboard also restores the old M in Monika's name.
    # Keep the same high-resolution alphabet on both party screens.
    pos = creation_cedar.ATLAS
    glyphs = creation_cedar.atlas()
    check(switch[pos:pos+len(glyphs)]==parent[1][pos:pos+len(glyphs)]
          and trial[1][pos:pos+len(glyphs)]==glyphs,"Unexpected switch glyphs")
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    switch = relocation.apply(switch,[(pos,glyphs)],end)[0]
    controls = dict(creation=keyboard,actors=grove_build.control(brook,trial,battle_grove),
                    targets=grove_build.control(brook,without(labels),target_grove),
                    battle=brook_build.control(vale,trial,battle_brook),
                    headings=ridge_build.control(summit,trial,tech_heading),
                    switch=switch,
                    forest=atlas_build.control(field,trial,places))
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,reference,jobs,*,cached=False,camp_controls=None,boss_controls=None):
    def effects():
        if not cached:
            return grove_effects.capture(root,parent,trial)
        for src,dest in (("pops/en","pops/brook"),("pops/jp","pops/jp"),
                         ("status/blind","status/blind"),("status/confuse","status/confuse"),
                         ("status/alternate","status/alternate")):
            shutil.copytree(reference/src,root/dest)
        path = root/"pops/en"
        path.mkdir()
        popup_english.oam.capture(path,trial[1],"popup_assignment.lua",sync_opening=True,checkpoint=True)
        popup_status.capture(root/"status","english",trial[1],checkpoint=path/"12400.mss")
        (path/"image.sha256").write_text(r.sha(trial[1]))

    def boss():
        d = root/"boss"
        d.mkdir()
        if boss_controls:
            shutil.copytree(boss_controls,d/"control")
        else:
            (d/"control").mkdir()
            post_combat.capture(d/"control",parent,("menus",),cedar=True)
            (d/"control/rom.sha256").write_text(r.sha(parent[1]))
        post_combat.capture(d,trial,("menus",),cedar=True)
        (d/"rom.sha256").write_text(r.sha(trial[1]))

    brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,camp_controls,
                         PAIRS,VERSIONS,camp_cedar,cedar_build.GROVE,
                         additional=(("boss",boss),("effects",effects)))
    cedar_storage.capture(root/"space",parent,trial)


def victories(root,reference,parent,trial):
    """Compare action and HP changes with both Rev 1 and Grove."""
    control = root/"control"
    for folder,cart in ((control,parent),(root,trial)):
        check((folder/"rom.sha256").read_text().strip()==r.sha(cart[1]),"Wrong boss cartridge")
    results = {}
    for key in post_combat.SCENES:
        _,original = post_combat.verify_case(reference/("jp"+key),key,"jp",parent)
        _,previous = post_combat.verify_case(control/("menus"+key),key,"menus",parent)
        report,current = post_combat.verify_case(root/("menus"+key),key,"menus",trial)
        check(original==previous==current,"Changed boss action or HP timeline in "+key)
        check((control/("menus"+key)/"trace.tsv").read_bytes()==(root/("menus"+key)/"trace.tsv").read_bytes(),
              "Changed boss selection or event timing in "+key)
        results[key] = dict(report,samples=len(current),menu=battle_cedar.verify(control,root,key),
                            target=target_cedar.verify(control,root,key))
    return results


def verify(root,commands,controls,parent,trial,reference):
    from . import cedar_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Cedar cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected verified Grove recordings")
    prior = {key:reference/key for key,*_ in brook_preview.LISTS}
    result = brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,PAIRS,
                                         camp_cedar,cedar_build.GROVE,prior,forest_field=creation_cedar.field)
    result["combat_files"] = grove_preview.compare_combat(root,reference,parent)
    bosses = result["victories"] = victories(root/"boss",reference/"boss",parent,trial)
    result["effects"] = grove_effects.verify(root,parent,trial)
    result["reward"] = trial[2]["cedar"]
    setup,actors,targets = (result[key] for key in ("creation","actors","targets"))
    check(result["matrix"]["markers"]==1527 and result["passages"]==113 and result["reward"]==60902
          and setup["defaults"]==8 and setup["edits"]==15 and setup["menu_fields"]==5
          and setup["pages"]==20 and setup["cycle"]==21 and setup["seeds"]==8
          and setup["stars"]==5 and setup["weapons"]==9 and setup["custom"]=="W"*8
          and actors["headers"]==32 and actors["screens"]==29 and actors["commands"]==78
          and targets["draws"]==11 and set(targets["labels"])=={"Lobo","Faye"}
          and sum(v["samples"] for v in bosses.values())==126
          and sum(v["target"]["draws"] for v in bosses.values())==8
          and sum(v["menu"]["announcements"] for v in bosses.values())==7,"Incomplete Cedar checks")
    camp_cedar.gallery(root/"camp")
    cedar_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Cedar patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Cedar test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"grove3")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching Grove, Japanese and pilot controls")
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="cedar-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,cached=args.cached_controls)
    result = verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/cedar-preview.html")


if __name__=="__main__":
    main()
