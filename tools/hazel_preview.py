"""Rebuild the private Hazel preview and recheck the complete evidence before export."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from . import alder_preview, hazel_build, hazel_expansion, digits_hazel
from . import brook_preview, brook_storage, camp_hazel, digits_alder, digits_spruce
from . import grove_effects, profile_guard, menu_residue
from . import latest, linden_build, maple_names, maple_preview, regression as r
from . import camp_alder_pulses, script_progress, skill_linden, spruce_build, willow_build
from .remaster import check

ROM="RS3-English-Hazel.sfc"
IPS="RS3-JP-v1.1-to-English-Hazel.ips"
VERSIONS=("alder","hazel")
PAIRS=tuple((name,digits_hazel.Switch if name=="switch" else module)
            for name,module in maple_preview.PAIRS)


def builds():
    commands,controls,_,parent=alder_preview.builds()
    trial=hazel_build.build(parent)
    controls={k:willow_build.rebase(parent,trial,v) for k,v in controls.items()}
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,reference,jobs,cached=False):
    # Preserve the last untranslated controls for pixel and register comparisons.
    linden=linden_build.build()
    def menus():
        maple_names.extra(root/"samples",trial[1],parent[1],
                          cached=reference/"samples/trial" if cached else None)
        digits_spruce.replay(root/"ages",digits_spruce.control(linden,trial),trial[1])
        digits_hazel.replay(root/"lp",digits_hazel.control(parent,trial),trial[1])
        digits_hazel.range_test(root/"lp/range",trial[1])
        digits_alder.range_test(root/"hp-range",trial[1])

    with ThreadPoolExecutor(3) as pool:
        jobs_running=[pool.submit(alder_preview.capture_battles,root,parent,trial,linden,spruce_build.build()),pool.submit(menus),pool.submit(hazel_expansion.capture,root/"expanded",trial)]
        brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,None,
                             PAIRS,VERSIONS,camp_hazel,brook_storage.ALDER,
                             additional=(("effects",lambda:grove_effects.capture(root,parent,trial)),))
        for running in jobs_running:
            running.result()
        maple_names.fights(root,trial[1])
        for version,cart in zip(VERSIONS,(parent,trial)):
            camp_alder_pulses.probe(root/"camp",version,cart[1])


def verify(root,commands,controls,parent,trial,reference):
    from . import hazel_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Hazel cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected Alder recordings")
    prior={key:reference/key for key,*_ in brook_preview.LISTS}
    result=brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,
        PAIRS,camp_hazel,brook_storage.ALDER,prior,route_count=50,prior_panel=menu_residue.alder_to_hazel)
    linden=linden_build.build()
    result["pulses"]={version:camp_alder_pulses.probe(root/"camp",version,cart[1],recheck=True)
                      for version,cart in zip(VERSIONS,(parent,trial))}
    alder_preview.check_battles(root,reference,result,parent,trial,linden,spruce_build.build())
    result["profiles"]=profile_guard.compare(reference/"ages",root/"ages",parent[1],trial[1])
    lp=digits_hazel.control(parent,trial)
    check(r.sha(lp)==trial[2]["hazel_lp_parent"],"Wrong LP comparison")
    result["lp"]=digits_hazel.verify(root/"lp",lp,trial[1])
    result["lp_range"]=digits_hazel.verify_range(root/"lp/range",trial[1])
    result["hp_range"]=digits_alder.verify_range(root/"hp-range",trial[1])
    result["costs"]=skill_linden.verify(root/"costs",trial[1])
    result["samples"]=maple_names.verify(root,parent[1],trial[1],version="hazel")
    result["expanded"]=hazel_expansion.verify(root/"expanded",trial,root,parent)
    check(result["passages"]==124 and result["events"]==53 and result["matrix"]["markers"]==1704
          and result["creation"]["custom"]=="W"*8 and result["actors"]["commands"]==78
          and result["targets"]["draws"]==11 and sum(map(len,result["party_skills"].values()))==26,
          "Incomplete Hazel checks")
    result["source_review"]=script_progress.write(trial,result,"Hazel")
    camp_hazel.gallery(root/"camp")
    digits_hazel.gallery(root/"lp",root/"lp/index.html")
    hazel_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(trial[1])==hazel_expansion.PARENT and
          r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Hazel image or patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from verified Hazel cartridge")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"alder1")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching earlier recordings")
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts=builds()
    root=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="hazel-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,args.cached_controls)
    result=verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/hazel-preview.html")


if __name__=="__main__":
    main()
