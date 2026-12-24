"""Build and check Linden, then optionally export the private 4 MiB cartridge."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from . import aspen_preview, birch_preview, brook_preview, brook_storage, camp_linden
from . import gain_linden, grove_effects, grove_preview, latest, linden_build, linden_cases
from . import linden_expansion, maple_names, maple_preview, regression as r, reward_aspen
from . import skill_linden, willow_build
from .remaster import check

ROM="RS3-English-Linden.sfc"
IPS="RS3-JP-v1.1-to-English-Linden.ips"
VERSIONS=("aspen","linden")


def builds():
    commands,controls,_,parent=aspen_preview.builds()
    trial=linden_build.build(parent)
    controls={k:willow_build.rebase(parent,trial,v) for k,v in controls.items()}
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,reference,jobs,cached=False):
    def battles():
        birch_preview.record_boss(root/"boss",trial)
        reward_aspen.replay(root/"rewards",parent,trial[1])
        maple_names.extra(root/"samples",trial[1],parent[1],
                          cached=reference/"samples/trial" if cached else None)
        linden_cases.capture(root/"cases",parent,trial)
        gain_linden.replay(root/"gains",parent,trial[1],root/"cases/menus6E6/start.mss")
        skill_linden.replay(root/"costs",trial[1])

    with ThreadPoolExecutor(3) as pool:
        boss=pool.submit(battles)
        uploads=pool.submit(aspen_preview.video,root/"video/trial",trial)
        expansion=pool.submit(linden_expansion.capture,root/"expanded",trial)
        brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,None,
                             maple_preview.PAIRS,VERSIONS,camp_linden,brook_storage.ASPEN,
                             additional=(("effects",lambda:grove_effects.capture(root,parent,trial)),))
        boss.result()
        maple_names.fights(root,trial[1])
        uploads.result()
        expansion.result()


def panels(old,new,key):
    # The new dispatch changes a handful of CPU instructions. Require the
    # same call and return frames and the original tile and actor addresses.
    before,after=([line.split() for line in path.read_text().splitlines()] for path in (old,new))
    check(len(before)==len(after)=={"A16":16,"6E6":4}[key],"Missing boss panels")
    for i,(x,y) in enumerate(zip(before,after)):
        check(x[:-1]==y[:-1] and abs(int(x[-1])-int(y[-1]))<(1 if i%2==0 else 128),
              "Changed boss panel timing or placement")


def verify(root,commands,controls,parent,trial,reference):
    from . import linden_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Linden cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected Aspen recordings")
    prior={key:reference/key for key,*_ in brook_preview.LISTS}
    result=brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,
        maple_preview.PAIRS,camp_linden,brook_storage.ASPEN,prior)
    result["combat_files"]=grove_preview.compare_combat(root,reference,parent)
    result["victories"]=aspen_preview.victories(root,reference,parent,trial,panel_check=panels)
    result["effects"]=grove_effects.verify(root,parent,trial)
    result["rewards"]=reward_aspen.verify(root/"rewards",parent[1],trial[1])
    result["cases"]=linden_cases.verify(root/"cases",parent,trial)
    result["gains"]=gain_linden.verify(root/"gains",parent[1],trial[1])
    result["costs"]=skill_linden.verify(root/"costs",trial[1])
    result["samples"]=maple_names.verify(root,parent[1],trial[1],version="linden")
    result["expanded"]=linden_expansion.verify(root/"expanded",trial,root)
    check(result["passages"]==117 and result["events"]==52 and result["matrix"]["markers"]==1615
          and result["creation"]["custom"]=="W"*8 and result["actors"]["commands"]==78
          and result["targets"]["draws"]==11,"Incomplete Linden checks")
    camp_linden.gallery(root/"camp")
    skill_linden.gallery(root/"costs",r.WORK/"linden-skills.html")
    linden_gallery.gallery(root)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Linden patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from verified Linden cartridge")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"aspen3")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching earlier recordings")
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts=builds()
    root=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="linden-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,args.cached_controls)
    result=verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/linden-preview.html")


if __name__=="__main__":
    main()
