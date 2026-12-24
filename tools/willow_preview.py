"""Replay Willow against Maple and export the private cartridge after verification."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import tempfile

from . import action_willow, battle_maple, brook_preview, camp_willow, enemy_willow
from . import grove_effects, grove_preview, latest, maple_build, maple_names, maple_preview
from . import post_combat, regression as r, reward_willow, target_cedar, willow_build, willow_expansion
from .remaster import check

ROM = "RS3-English-Willow.sfc"
IPS = "RS3-JP-v1.1-to-English-Willow.ips"
VERSIONS = ("maple","willow")


def compose(commands,controls,previous,parent):
    trial = willow_build.build(parent)
    updated = {key:willow_build.rebase(parent,trial,image) for key,image in controls.items()}
    return commands,updated,parent,trial


def builds():
    return compose(*maple_preview.builds())


def record_boss(folder,build):
    folder.mkdir()
    post_combat.capture(folder,build,("menus",),wrapper=r.TEST/"willow-boss.lua")
    (folder/"rom.sha256").write_text(r.sha(build[1]))


def capture(root,commands,controls,parent,trial,reference,jobs,*,cached=False,camp_controls=None,
            space_control=None,boss_control=None):
    from . import popup_english, popup_status
    def boss():
        path=root/"boss"
        record_boss(path,trial)
        if boss_control:
            shutil.copytree(boss_control,path/"control")
        else:
            record_boss(path/"control",parent)

    def effects():
        if not cached:
            return grove_effects.capture(root,parent,trial)
        for src,dest in (("pops/en","pops/brook"),("pops/jp","pops/jp"),
                         ("status/blind","status/blind"),("status/confuse","status/confuse"),
                         ("status/alternate","status/alternate")):
            shutil.copytree(reference/src,root/dest)
        path=root/"pops/en"
        path.mkdir()
        popup_english.oam.capture(path,trial[1],"popup_assignment.lua",sync_opening=True,checkpoint=True)
        popup_status.capture(root/"status","english",trial[1],checkpoint=path/"12400.mss")
        (path/"image.sha256").write_text(r.sha(trial[1]))

    with ThreadPoolExecutor(3) as pool:
        boss_job=pool.submit(boss)
        shared=pool.submit(brook_preview.record,root,commands,controls,parent,trial,reference,jobs,cached,
                           camp_controls,maple_preview.PAIRS,VERSIONS,camp_willow,maple_build.MAPLE,
                           space_control=space_control,additional=(("effects",effects),))
        samples=pool.submit(maple_names.extra,root/"samples",trial[1],parent[1],
                            cached=reference/"samples/trial" if cached else None)
        boss_job.result()
        print("Recorded boss",flush=True)
        amounts=pool.submit(reward_willow.amounts,root/"amounts",parent,trial[1])
        video=pool.submit(action_willow.transition,root/"video",parent,trial)
        samples.result()
        print("Recorded samples",flush=True)
        amounts.result()
        print("Recorded amounts",flush=True)
        expanded=pool.submit(willow_expansion.capture,root/"expanded",trial,trial[2]["sha256"])
        shared.result()
        maple_names.fights(root,trial[1])
        print("Recorded fights",flush=True)
        video.result()
        expanded.result()
        print("Recorded expansion",flush=True)


def victories(root,reference,parent,trial):
    control=root/"control"
    for path,cart in ((control,parent),(reference,parent),(root,trial)):
        check((path/"rom.sha256").read_text().strip()==r.sha(cart[1]),"Wrong boss cartridge")
    results={}
    for key in post_combat.SCENES:
        _,original=post_combat.verify_case(r.WORK/"grove3/boss"/("jp"+key),key,"jp",parent)
        _,previous=post_combat.verify_case(control/("menus"+key),key,"menus",parent)
        report,current=post_combat.verify_case(root/("menus"+key),key,"menus",trial)
        check(original==previous==current,"Changed boss action or HP timeline in "+key)
        for file in ("trace.tsv","script.tsv","targets.tsv","announcements.tsv","menu.png","speech.png","target.png"):
            data=[(side/("menus"+key)/file).read_bytes() for side in (reference,control,root)]
            check(data[0]==data[1]==data[2],f"Changed {key} recording in {file}")
        results[key]=dict(report,samples=len(current),
                          menu=battle_maple.verify(r.WORK/"cedar1/boss",root,key),
                          target=target_cedar.verify(control,root,key),
                          actors=enemy_willow.verify(control,root,key,actions=True),
                          actions=action_willow.verify(control,root,key,actors=True),
                          rewards=reward_willow.verify(control,root,key))
    return results


def verify(root,commands,controls,parent,trial,reference):
    from . import willow_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Willow cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected Maple recordings")
    prior={key:reference/key for key,*_ in brook_preview.LISTS}
    result=brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,
        maple_preview.PAIRS,camp_willow,maple_build.MAPLE,prior)
    result["combat_files"]=grove_preview.compare_combat(root,reference,parent)
    bosses=result["victories"]=victories(root/"boss",reference/"boss",parent,trial)
    result["effects"]=grove_effects.verify(root,parent,trial)
    result["question"]=trial[2]["willow"]
    setup,actors,targets=(result[key] for key in ("creation","actors","targets"))
    check(result["passages"]==115 and result["question"]==60972
          and setup["defaults"]==8 and setup["edits"]==15 and setup["menu_fields"]==5
          and setup["pages"]==20 and setup["cycle"]==21 and setup["seeds"]==8
          and setup["stars"]==5 and setup["weapons"]==9 and setup["custom"]=="W"*8
          and actors["headers"]==32 and actors["screens"]==29 and actors["commands"]==78
          and targets["draws"]==11 and set(targets["labels"])=={"Lobo","Faye"}
          and sum(v["samples"] for v in bosses.values())==126
          and sum(v["target"]["draws"] for v in bosses.values())==8
          and sum(v["menu"]["announcements"] for v in bosses.values())==7
          and sum(len(v["actions"]) for v in bosses.values())==4,"Incomplete Willow checks")
    result["video"]=action_willow.verify_transition(root,parent,trial)
    video=root/"video"
    for path,source in ((video/"control",root/"boss/control"),(video/"trial",root/"boss")):
        for turn in (1,3):
            name=f"menus6E6/enemy-{turn}-output.bin"
            check((path/name).read_bytes()==(source/name).read_bytes(),"Wrong Gwayne actor staging")
    result["video"]["other_turns"]=enemy_willow.verify_vram(video/"control",video/"trial")
    result["amounts"]=reward_willow.verify_amounts(root/"amounts",parent[1],trial[1])
    result["samples"]=maple_names.verify(root,parent[1],trial[1],version="willow")
    result["expanded"]=willow_expansion.verify(root/"expanded",trial,root,result["sha256"],"willow")
    camp_willow.gallery(root/"camp")
    willow_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Willow patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from Willow test cartridge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"maple1")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching Maple, Japanese and pilot controls")
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts = builds()
    root = args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="willow-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,cached=args.cached_controls)
    result = verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/willow-preview.html")


if __name__=="__main__":
    main()
