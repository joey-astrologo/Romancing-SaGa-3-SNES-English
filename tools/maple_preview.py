"""Compare Maple with Cedar and export the verified private image."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import tempfile

from . import atlas_build, atlas_preview, battle_brook, battle_grove, battle_maple, battle_names
from . import brook_build, brook_preview, camp_maple, cedar_build, creation_cedar, creation_maple
from . import direct_panel, grove_build, grove_effects, grove_preview, harbor_build, latest, maple_build
from . import maple_names, panel_check, party_maple, places, post_combat, regression as r
from . import relay_build, relocation, ridge_build, summit_build, target_cedar, target_grove, tech_heading, vale_build
from .remaster import check

ROM = "RS3-English-Maple.sfc"
IPS = "RS3-JP-v1.1-to-English-Maple.ips"
VERSIONS = ("cedar","maple")


class Targets:
    replay = staticmethod(target_grove.replay)

    @staticmethod
    def verify(root,base,image):
        return target_grove.verify(root,base,image,restore=lambda x:target_cedar.apply(target_grove.apply(x)))


class Battle:
    replay = staticmethod(battle_brook.replay)

    @staticmethod
    def verify(root,base,image):
        return battle_brook.verify(root,base,image,restore=lambda x:battle_maple.apply(battle_brook.apply(x)))


class Creation:
    replay = staticmethod(creation_cedar.replay)

    @staticmethod
    def verify(root,base,image):
        return maple_names.creation(root,base,image)


PAIRS = (("creation",Creation),("actors",battle_grove),("targets",Targets),
         ("headings",tech_heading),("switch",panel_check),("battle",Battle))


def builds():
    commands,field,atlas = atlas_preview.builds()
    harbor = harbor_build.build(relay_build.build(atlas))
    summit = summit_build.build(harbor)
    ridge = ridge_build.build(summit)
    vale = vale_build.build(ridge)
    brook = brook_build.build(vale)
    grove = grove_build.build(brook)
    parent = cedar_build.build(grove)
    trial = maple_build.build(parent)
    def without(image):
        return trial[0],image,*trial[2:]
    # Remove both name changes together. The file and party renderer
    # depends on the proportional code installed by the keyboard.
    party = maple_build.control(parent,trial,party_maple)
    setup = maple_build.control(parent,without(party),creation_maple)
    speech = maple_build.control(parent,trial,battle_maple)
    labels = cedar_build.control(grove,trial,target_cedar)
    # Restore the switch call only. The creation pages still use the
    # relocated drawing code and the rest of the graphics in that bank.
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    a = direct_panel.CALL
    check(trial[1][a:a+3]==bytes.fromhex("20 70 2e") and
          atlas[1][a:a+3]==bytes.fromhex("20 45 2e"),"Changed party call")
    switch = relocation.apply(trial[1],[(a,atlas[1][a:a+3])],end)[0]
    controls = dict(creation=setup,actors=grove_build.control(brook,trial,battle_grove),
                    targets=grove_build.control(brook,without(labels),target_grove),
                    battle=brook_build.control(vale,without(speech),battle_brook),
                    headings=ridge_build.control(summit,trial,tech_heading),
                    switch=switch,forest=atlas_build.control(field,trial,places))
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,reference,jobs,*,cached=False,camp_controls=None,space_control=None):
    from . import popup_english, popup_status
    def boss():
        path = root/"boss"
        path.mkdir()
        post_combat.capture(path,trial,("menus",),cedar=True)
        (path/"rom.sha256").write_text(r.sha(trial[1]))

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

    brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,camp_controls,
                         PAIRS,VERSIONS,camp_maple,maple_build.CEDAR,space_control=space_control,
                         additional=(("boss",boss),("effects",effects)))

    maple_names.extra(root/"samples",trial[1],parent[1])
    maple_names.fights(root,trial[1])
    from . import event_direct,maple_expansion
    event_direct.replay(root/"expanded",trial,expected=maple_build.MAPLE)
    maple_expansion.capture(root/"pool",trial)


def victories(root,reference,parent,trial):
    """Compare action and HP changes with both Rev 1 and Cedar."""
    control = reference
    for folder,cart in ((control,parent),(root,trial)):
        check((folder/"rom.sha256").read_text().strip()==r.sha(cart[1]),"Wrong boss cartridge")
    results = {}
    for key in post_combat.SCENES:
        _,original = post_combat.verify_case(r.WORK/"grove3/boss"/("jp"+key),key,"jp",parent)
        _,previous = post_combat.verify_case(control/("menus"+key),key,"menus",parent)
        report,current = post_combat.verify_case(root/("menus"+key),key,"menus",trial)
        check(original==previous==current,"Changed boss action or HP timeline in "+key)
        check((control/("menus"+key)/"trace.tsv").read_bytes()==(root/("menus"+key)/"trace.tsv").read_bytes(),
              "Changed boss selection or event timing in "+key)
        results[key] = dict(report,samples=len(current),menu=battle_maple.verify(control,root,key),
                            target=target_cedar.verify(control,root,key))
    return results


def verify(root,commands,controls,parent,trial,reference):
    from . import event_direct, maple_expansion, maple_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Maple cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected verified Cedar recordings")
    prior = {key:reference/key for key,*_ in brook_preview.LISTS}
    result = brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,PAIRS,
                                         camp_maple,maple_build.CEDAR,prior,normalize=maple_names.normalize)
    result["combat_files"] = grove_preview.compare_combat(root,reference,parent)
    bosses = result["victories"] = victories(root/"boss",reference/"boss",parent,trial)
    result["effects"] = grove_effects.verify(root,parent,trial)
    result["reply"] = trial[2]["maple"]
    setup,actors,targets = (result[key] for key in ("creation","actors","targets"))
    check(result["matrix"]["markers"]==1541 and result["passages"]==114 and result["reply"]==60989
          and setup["defaults"]==8 and setup["edits"]==15 and setup["menu_fields"]==5
          and setup["pages"]==20 and setup["cycle"]==21 and setup["seeds"]==8
          and setup["stars"]==5 and setup["weapons"]==9 and setup["custom"]=="W"*8
          and actors["headers"]==32 and actors["screens"]==29 and actors["commands"]==78
          and targets["draws"]==11 and set(targets["labels"])=={"Lobo","Faye"}
          and sum(v["samples"] for v in bosses.values())==126
          and sum(v["target"]["draws"] for v in bosses.values())==8
          and sum(v["menu"]["announcements"] for v in bosses.values())==7,"Incomplete Maple checks")
    result["samples"] = maple_names.verify(root,parent[1],trial[1])
    result["expanded"] = event_direct.verify(root/"expanded",trial,root,expected=maple_build.MAPLE,version="maple")
    result["pool"] = maple_expansion.verify(root/"pool",trial,root)
    camp_maple.gallery(root/"camp")
    maple_gallery.gallery(root,result,reference)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Maple patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Maple test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"cedar1")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching Cedar, Japanese and pilot controls")
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="maple-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,cached=args.cached_controls)
    result = verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/maple-preview.html")


if __name__=="__main__":
    main()
