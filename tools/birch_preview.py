"""Rebuild Birch, compare it to Willow and export only after replay verification."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import tempfile

from . import battle_maple, birch_build, birch_expansion, birch_panels, brook_preview, brook_storage
from . import camp_birch, grove_effects, grove_preview, latest, maple_names, maple_preview
from . import post_combat, regression as r, reward_birch, reward_willow, target_cedar
from . import willow_build, willow_preview
from .remaster import check

ROM="RS3-English-Birch.sfc"
IPS="RS3-JP-v1.1-to-English-Birch.ips"
VERSIONS=("willow","birch")


def builds():
    commands,controls,_,parent=willow_preview.builds()
    trial=birch_build.build(parent)
    controls={k:willow_build.rebase(parent,trial,v) for k,v in controls.items()}
    return commands,controls,parent,trial


def record_boss(folder,build):
    folder.mkdir()
    post_combat.capture(folder,build,("menus",),wrapper=r.TEST/"birch-boss.lua")
    (folder/"rom.sha256").write_text(r.sha(build[1]))


def capture(root,commands,controls,parent,trial,reference,jobs,cached=False):
    def battles():
        record_boss(root/"boss",trial)
        record_boss(root/"boss/control",parent)
        reward_birch.replay(root/"rewards",parent,trial[1])
        reward_willow.amounts(root/"amounts",parent,trial[1])
        reward_willow.amounts(root/"plural",parent,trial[1],root/"amounts/menusA16/amount.mss",
                              amounts=reward_birch.PLURALS)
        maple_names.extra(root/"samples",trial[1],parent[1],
                          cached=reference/"samples/trial" if cached else None)

    def effects():
        grove_effects.capture(root,parent,trial)

    with ThreadPoolExecutor(3) as pool:
        boss=pool.submit(battles)
        expanded=pool.submit(birch_expansion.capture,root/"expanded",trial,trial[2]["sha256"])
        video=pool.submit(birch_panels.video,root/"video",parent,trial)
        brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,None,
                             maple_preview.PAIRS,VERSIONS,camp_birch,brook_storage.WILLOW,
                             additional=(("effects",effects),))
        boss.result()
        maple_names.fights(root,trial[1])
        video.result()
        expanded.result()


def victories(root,reference,parent,trial):
    control=root/"control"
    for path,cart in ((control,parent),(reference,parent),(root,trial)):
        check((path/"rom.sha256").read_text().strip()==r.sha(cart[1]),"Wrong boss cartridge")
    results={}
    for key in post_combat.SCENES:
        _,original=post_combat.verify_case(r.WORK/"grove3/boss"/("jp"+key),key,"jp",parent)
        _,previous=post_combat.verify_case(control/("menus"+key),key,"menus",parent)
        report,current=post_combat.verify_case(root/("menus"+key),key,"menus",trial)
        check(original==previous==current,"Changed action or HP timeline in "+key)
        for file in ("trace.tsv","script.tsv","targets.tsv","announcements.tsv","enemy.tsv",
                     "actions.tsv","rewards.tsv","menu.png","speech.png","target.png"):
            data=[(side/("menus"+key)/file).read_bytes() for side in (reference,control,root)]
            check(data[0]==data[1]==data[2],f"Changed {key} recording in {file}")
        results[key]=dict(report,samples=len(current),
                          menu=battle_maple.verify(r.WORK/"cedar1/boss",root,key),
                          target=target_cedar.verify(control,root,key),
                          panels=birch_panels.verify(control,root,key),
                          rewards=reward_willow.verify(control,root,key,birch=True))
    check(sum(v["samples"] for v in results.values())==126
          and sum(v["target"]["draws"] for v in results.values())==8
          and sum(v["menu"]["announcements"] for v in results.values())==7
          and sum(len(v["panels"]) for v in results.values())==6,"Incomplete Birch battle checks")
    return results


def verify(root,commands,controls,parent,trial,reference):
    from . import birch_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Birch cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected Willow recordings")
    prior={key:reference/key for key,*_ in brook_preview.LISTS}
    result=brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,
        maple_preview.PAIRS,camp_birch,brook_storage.WILLOW,prior)
    result["combat_files"]=grove_preview.compare_combat(root,reference,parent)
    result["victories"]=victories(root/"boss",reference/"boss",parent,trial)
    result["effects"]=grove_effects.verify(root,parent,trial)
    setup,actors,targets=(result[key] for key in ("creation","actors","targets"))
    check(result["passages"]==116 and trial[2]["birch"]==61003 and result["matrix"]["markers"]==1600
          and setup["defaults"]==8 and setup["edits"]==15 and setup["menu_fields"]==5
          and setup["pages"]==20 and setup["cycle"]==21 and setup["seeds"]==8
          and setup["stars"]==5 and setup["weapons"]==9 and setup["custom"]=="W"*8
          and actors["headers"]==32 and actors["screens"]==29 and actors["commands"]==78
          and targets["draws"]==11 and set(targets["labels"])=={"Lobo","Faye"},"Incomplete Birch checks")
    result["video"]=birch_panels.verify_video(root,parent,trial)
    result["rewards"]=reward_birch.verify(root/"rewards",parent[1],trial[1])
    result["amounts"]=reward_willow.verify_amounts(root/"amounts",parent[1],trial[1])
    result["plural"]=reward_willow.verify_amounts(root/"plural",parent[1],trial[1],amounts=reward_birch.PLURALS)
    result["samples"]=maple_names.verify(root,parent[1],trial[1],version="birch")
    result["expanded"]=birch_expansion.verify(root/"expanded",trial,root,result["sha256"],"birch")
    camp_birch.gallery(root/"camp")
    birch_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Birch patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from verified Birch cartridge")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"willow5")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching earlier recordings")
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts=builds()
    root=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="birch-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,args.cached_controls)
    result=verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/birch-preview.html")


if __name__=="__main__":
    main()
