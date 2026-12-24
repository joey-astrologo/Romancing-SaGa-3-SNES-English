"""Record the Aspen comparison and refresh the private build only after verification."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from . import aspen_build, aspen_cases, birch_preview, brook_preview, brook_storage
from . import camp_aspen, grove_effects, grove_preview, latest, maple_names, maple_preview
from . import post_combat, regression as r, reward_aspen, willow_build
from .remaster import check

ROM="RS3-English-Aspen.sfc"
IPS="RS3-JP-v1.1-to-English-Aspen.ips"
VERSIONS=("birch","aspen")


def builds():
    commands,controls,_,parent=birch_preview.builds()
    trial=aspen_build.build(parent)
    controls={k:willow_build.rebase(parent,trial,v) for k,v in controls.items()}
    return commands,controls,parent,trial


def video(folder,trial):
    folder.mkdir(parents=True)
    for key,wrapper,name in (("6E6","willow-windup.lua","sha256.txt"),
                             ("A16","birch-video.lua","roof.sha256")):
        post_combat.replay(folder,trial,key,"menus",wrapper=r.TEST/wrapper)
        (folder/name).write_text(r.sha(trial[1]))


def capture(root,commands,controls,parent,trial,reference,jobs,cached=False):
    def battles():
        birch_preview.record_boss(root/"boss",trial)
        reward_aspen.replay(root/"rewards",parent,trial[1])
        maple_names.extra(root/"samples",trial[1],parent[1],
                          cached=reference/"samples/trial" if cached else None)
        aspen_cases.capture(root/"cases",parent,trial)

    with ThreadPoolExecutor(2) as pool:
        boss=pool.submit(battles)
        uploads=pool.submit(video,root/"video/trial",trial)
        brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,None,
                             maple_preview.PAIRS,VERSIONS,camp_aspen,brook_storage.BIRCH,
                             additional=(("effects",lambda:grove_effects.capture(root,parent,trial)),))
        boss.result()
        maple_names.fights(root,trial[1])
        uploads.result()


def victories(root,reference,parent,trial,*,panel_check=None,roof_frames=(),castle_frames=()):
    for path,cart in ((reference,parent),(root,trial)):
        for file in ("boss/rom.sha256","video/trial/sha256.txt","video/trial/roof.sha256"):
            check((path/file).read_text().strip()==r.sha(cart[1]),"Wrong victory image")
    results={}
    for key in post_combat.SCENES:
        old,new=(path/"boss"/("menus"+key) for path in (reference,root))
        _,original=post_combat.verify_case(r.WORK/"grove3/boss"/("jp"+key),key,"jp",parent)
        _,previous=post_combat.verify_case(old,key,"menus",parent)
        report,current=post_combat.verify_case(new,key,"menus",trial)
        check(original==previous==current,"Changed action or HP timeline in "+key)
        # Sprite animations in PNG captures can be one refresh apart. Compare the
        # exact uploads at emulated frame boundaries and the settled text screens.
        a,b=(path/"video/trial"/("menus"+key) for path in (reference,root))
        for path in old.iterdir():
            if path.name=="panels.tsv" and panel_check is not None:
                panel_check(path,new/path.name,key)
                continue
            if key=="A16" and path.name in ("reward-after.bin","reward.png"):
                continue
            if path.suffix in (".tsv",".bin",".txt",".png") and path.name not in ("attack.png","defeat.png"):
                valid=[path.read_bytes()]
                if path.name=="reply.png":
                    # Mesen samples the moving window on either of two refreshes.
                    # Both references are from Birch. verify_case also checks the
                    # complete tile buffer, foreground, and exact pause/close frames.
                    valid.append((a/path.name).read_bytes())
                data=(new/path.name).read_bytes()
                if (key,path.name)==("A16","reply.png") and roof_frames:
                    check(r.sha(data) in roof_frames,"Unexpected rooftop reply frame")
                elif (key,path.name)==("6E6","reply.png") and castle_frames:
                    check(r.sha(data) in castle_frames and
                          all(r.sha(frame) in castle_frames for frame in valid),"Unexpected castle reply frame")
                else:
                    check(data in valid,"Changed battle data "+str(path))
        frames=sorted(p for p in a.glob("*.bin") if p.stem.isdigit())
        check(len(frames)=={"6E6":98,"A16":60}[key],"Missing video reference")
        for path in frames:
            check(path.stat().st_size==65536 and path.read_bytes()==(b/path.name).read_bytes(),
                  "Changed video RAM "+str(path))
        results[key]=dict(report,samples=len(current),uploads=len(frames))
        if key=="A16":
            results[key]["payment"]=reward_aspen.verify_boss(old,new)
    check(sum(v["samples"] for v in results.values())==126,"Incomplete boss fights")
    return results


def verify(root,commands,controls,parent,trial,reference):
    from . import aspen_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Aspen cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected Birch recordings")
    prior={key:reference/key for key,*_ in brook_preview.LISTS}
    result=brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,
        maple_preview.PAIRS,camp_aspen,brook_storage.BIRCH,prior)
    result["combat_files"]=grove_preview.compare_combat(root,reference,parent)
    result["victories"]=victories(root,reference,parent,trial)
    result["effects"]=grove_effects.verify(root,parent,trial)
    result["rewards"]=reward_aspen.verify(root/"rewards",parent[1],trial[1])
    result["cases"]=aspen_cases.verify(root/"cases",parent,trial)
    result["samples"]=maple_names.verify(root,parent[1],trial[1],version="aspen")
    check(result["passages"]==116 and result["events"]==52 and result["matrix"]["markers"]==1600
          and result["creation"]["custom"]=="W"*8 and result["actors"]["commands"]==78
          and result["targets"]["draws"]==11,"Incomplete Aspen checks")
    camp_aspen.gallery(root/"camp")
    aspen_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Aspen patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from verified Aspen cartridge")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"birch2")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching earlier recordings")
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts=builds()
    root=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="aspen-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,args.cached_controls)
    result=verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/aspen-preview.html")


if __name__=="__main__":
    main()
