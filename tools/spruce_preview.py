"""Build and check Spruce, then optionally export the private 4 MiB cartridge."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from . import aspen_preview, birch_preview, brook_preview, brook_storage, camp_spruce
from . import gain_linden, grove_effects, grove_preview, latest, spruce_build, spruce_cases
from . import spruce_expansion, maple_names, maple_preview, regression as r, reward_aspen
from . import skill_linden, willow_build, aspen_build, gain_spruce, digits_spruce, linden_preview
from .remaster import check

ROM="RS3-English-Spruce.sfc"
IPS="RS3-JP-v1.1-to-English-Spruce.ips"
VERSIONS=("linden","spruce")


# The moving window has three documented refresh positions in Birch.
# A fourth also occurs in work/enemy-willow/three/menusA16/reply.png.
# Rowan reproduced it alongside the same 60 full VRAM snapshots.
# Keep exact image hashes in addition to the draw, foreground and tile checks.
ROOF_FRAMES=(
    "1c8894197fe6129e2bdafe7ced63fbbf15e63abf2c5d72992da2463aca63c06a",
    "2fdb4143fb6715ee690d6fde4fb258041fd27df2754139ba8793f1aa2a94c2d5",
    "a136f9914f536d5d1e8775e53fc46874abae4f866eb6c900c97c5469c0537fb8",
    "4db7221efc7ed0760d3e21018afd444cd92aa7e41deb1b57b343180c07f16bfd",
)


def builds():
    commands,controls,_,parent=linden_preview.builds()
    trial=spruce_build.build(parent)
    controls={k:willow_build.rebase(parent,trial,v) for k,v in controls.items()}
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,reference,jobs,cached=False):
    def battles():
        birch_preview.record_boss(root/"boss",trial)
        reward_aspen.replay(root/"rewards",parent,trial[1])
        maple_names.extra(root/"samples",trial[1],parent[1],
                          cached=reference/"samples/trial" if cached else None)
        spruce_cases.capture(root/"cases",parent,trial)
        gain_linden.replay(root/"gains",aspen_build.build(),trial[1],root/"cases/menus6E6/start.mss")
        gain_spruce.replay(root/"party",parent,trial[1],root/"cases/forest/start.mss")
        digits_spruce.replay(root/"ages",digits_spruce.control(parent,trial),trial[1])
        skill_linden.replay(root/"costs",trial[1])

    with ThreadPoolExecutor(3) as pool:
        boss=pool.submit(battles)
        uploads=pool.submit(aspen_preview.video,root/"video/trial",trial)
        expansion=pool.submit(spruce_expansion.capture,root/"expanded-final",trial)
        brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,None,
                             maple_preview.PAIRS,VERSIONS,camp_spruce,brook_storage.LINDEN,
                             additional=(("effects",lambda:grove_effects.capture(root,parent,trial)),))
        boss.result()
        maple_names.fights(root,trial[1])
        camp_spruce.probe_presses(root/"camp",parent,trial)
        uploads.result()
        expansion.result()


def verify(root,commands,controls,parent,trial,reference):
    from . import script_progress, spruce_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Spruce cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected Linden recordings")
    prior={key:reference/key for key,*_ in brook_preview.LISTS}
    result=brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,
        maple_preview.PAIRS,camp_spruce,brook_storage.LINDEN,prior,route_count=50)
    result["camp"]["pulses"]=camp_spruce.probe_presses(root/"camp",parent,trial,recheck=True)
    result["combat_files"]=grove_preview.compare_combat(root,reference,parent)
    result["victories"]=aspen_preview.victories(root,reference,parent,trial,roof_frames=ROOF_FRAMES)
    result["effects"]=grove_effects.verify(root,parent,trial)
    result["rewards"]=reward_aspen.verify(root/"rewards",parent[1],trial[1])
    result["cases"]=spruce_cases.verify(root/"cases",parent,trial)
    result["gains"]=gain_linden.verify(root/"gains",aspen_build.build()[1],trial[1])
    result["party"]=gain_spruce.verify(root/"party",parent[1],trial[1])
    ages=digits_spruce.control(parent,trial)
    check(r.sha(ages)==trial[2]["spruce_age_parent"],"Unexpected control for compact ages")
    result["ages"]=digits_spruce.verify(root/"ages",ages,trial[1])
    result["costs"]=skill_linden.verify(root/"costs",trial[1])
    result["samples"]=maple_names.verify(root,parent[1],trial[1],version="spruce")
    result["expanded"]=spruce_expansion.verify(root/"expanded-final",trial,root)
    check(result["passages"]==118 and result["events"]==53 and result["matrix"]["markers"]==1626
          and result["creation"]["custom"]=="W"*8 and result["actors"]["commands"]==78
          and result["targets"]["draws"]==11,"Incomplete Spruce checks")
    camp_spruce.gallery(root/"camp")
    digits_spruce.gallery(root/"ages",r.WORK/"spruce-digits.html")
    result["source_review"]=script_progress.write(trial,result,"Spruce")
    spruce_gallery.gallery(root)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Spruce patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from verified Spruce cartridge")


def hardware_test(trial,digest):
    """Write a separate, opt-in hardware test with a unique save basename."""
    image,_,_=spruce_expansion.relocate(trial)
    check(len(image)==0x800000 and r.sha(image)==digest,"Wrong ExHiROM trial")
    target=r.WORK/"spruce-hardware"/"RS3-Spruce-ExHiROM.sfc"
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with target.open("xb") as output:
            output.write(image)
    check(target.read_bytes()==image,"Different hardware file at "+str(target))
    return target


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"linden1")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching earlier recordings")
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--hardware-test",action="store_true",help="Keep the experimental ExHiROM under work")
    args=parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts=builds()
    root=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="spruce-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,args.cached_controls)
    result=verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    if args.hardware_test:
        print(hardware_test(carts[-1],result["expanded"]["sha256"]))
    print("PASS",result["matrix"],"Open work/spruce-preview.html")


if __name__=="__main__":
    main()
