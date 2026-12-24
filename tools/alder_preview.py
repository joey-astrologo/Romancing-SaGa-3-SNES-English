"""Rebuild the private Alder preview and recheck the complete evidence before export."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from . import alder_build, alder_expansion, aspen_build, aspen_preview, birch_preview
from . import brook_preview, brook_storage, camp_alder, digits_alder, digits_spruce
from . import gain_alder, gain_alder_natural, gain_linden, gain_spruce, grove_effects, grove_preview
from . import latest, linden_build, maple_names, maple_preview, regression as r
from . import camp_alder_pulses, reward_aspen, script_progress, skill_linden, spruce_cases, spruce_preview, willow_build
from .remaster import check

ROM="RS3-English-Alder.sfc"
IPS="RS3-JP-v1.1-to-English-Alder.ips"
VERSIONS=("spruce","alder")
# Same two background poses as the Birch recordings. They differ at 15 pixels
# inside x=85..90, y=84..90. Keep the foreground and every other pixel pinned.
CASTLE_FRAMES=("0fa183a538581e96721122db73ea159869aa7befee5d8e56d3add4f6bee31b38",
               "62324bffc007d27a96dd9988a2a9e03dcb8ac614836ff854a1f5d124ee48d048")
PAIRS=tuple((name,digits_alder.Switch if name=="switch" else module)
            for name,module in maple_preview.PAIRS)


def builds():
    commands,controls,_,parent=spruce_preview.builds()
    trial=alder_build.build(parent)
    controls={k:willow_build.rebase(parent,trial,v) for k,v in controls.items()}
    return commands,controls,parent,trial


def capture_battles(root,parent,trial,linden,spruce):
    birch_preview.record_boss(root/"boss",trial)
    aspen_preview.video(root/"video/trial",trial)
    reward_aspen.replay(root/"rewards",parent,trial[1],right_aligned="rowan_reward_parent" in trial[2])
    skill_linden.replay(root/"costs",trial[1])
    spruce_cases.capture(root/"cases",linden,trial)
    gain_linden.replay(root/"gains",aspen_build.build(),trial[1],root/"cases/menus6E6/start.mss")
    gain_spruce.replay(root/"party",linden,trial[1],root/"cases/forest/start.mss")
    gain_alder.replay(root/"skills-party",spruce,trial[1])
    gain_alder_natural.replay(root/"natural-skill",spruce[1],trial[1])


def capture(root,commands,controls,parent,trial,reference,jobs,cached=False):
    # Preserve the last untranslated controls for pixel and register comparisons.
    linden=linden_build.build()
    def menus():
        maple_names.extra(root/"samples",trial[1],parent[1],
                          cached=reference/"samples/trial" if cached else None)
        digits_spruce.replay(root/"ages",digits_spruce.control(linden,trial),trial[1])
        digits_alder.replay(root/"hp",digits_alder.control(parent,trial),trial[1])
        digits_alder.range_test(root/"hp/range",trial[1])

    with ThreadPoolExecutor(3) as pool:
        jobs_running=[pool.submit(capture_battles,root,parent,trial,linden,parent),pool.submit(menus),pool.submit(alder_expansion.capture,root/"expanded",trial)]
        brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,None,
                             PAIRS,VERSIONS,camp_alder,brook_storage.SPRUCE,
                             additional=(("effects",lambda:grove_effects.capture(root,parent,trial)),))
        for running in jobs_running:
            running.result()
        maple_names.fights(root,trial[1])
        for version,cart in zip(VERSIONS,(parent,trial)):
            camp_alder_pulses.probe(root/"camp",version,cart[1])


def check_battles(root,reference,result,parent,trial,linden,spruce):
    result["combat_files"]=grove_preview.compare_combat(root,reference,parent)
    result["victories"]=aspen_preview.victories(root,reference,parent,trial,roof_frames=spruce_preview.ROOF_FRAMES,castle_frames=CASTLE_FRAMES)
    result["effects"]=grove_effects.verify(root,parent,trial)
    result["rewards"]=reward_aspen.verify(root/"rewards",parent[1],trial[1])
    result["cases"]=spruce_cases.verify(root/"cases",linden,trial)
    result["gains"]=gain_linden.verify(root/"gains",aspen_build.build()[1],trial[1])
    result["party"]=gain_spruce.verify(root/"party",linden[1],trial[1])
    result["party_skills"]=gain_alder.verify(root/"skills-party",spruce[1],trial[1])
    result["natural_skill"]=gain_alder_natural.verify(root/"natural-skill",spruce[1],trial[1])
    result["ages"]=digits_spruce.verify(root/"ages",digits_spruce.control(linden,trial),trial[1])


def verify(root,commands,controls,parent,trial,reference):
    from . import alder_gallery
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Alder cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected Spruce recordings")
    prior={key:reference/key for key,*_ in brook_preview.LISTS}
    result=brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,
        PAIRS,camp_alder,brook_storage.SPRUCE,prior,route_count=50)
    linden=linden_build.build()
    result["pulses"]={version:camp_alder_pulses.probe(root/"camp",version,cart[1],recheck=True)
                      for version,cart in zip(VERSIONS,(parent,trial))}
    check_battles(root,reference,result,parent,trial,linden,parent)
    hp=digits_alder.control(parent,trial)
    check(r.sha(hp)==trial[2]["alder_hp_parent"],"Wrong status comparison")
    result["hp"]=digits_alder.verify(root/"hp",hp,trial[1])
    result["hp_range"]=digits_alder.verify_range(root/"hp/range",trial[1])
    result["costs"]=skill_linden.verify(root/"costs",trial[1])
    result["samples"]=maple_names.verify(root,parent[1],trial[1],version="alder")
    result["expanded"]=alder_expansion.verify(root/"expanded",trial,root)
    check(result["passages"]==121 and result["events"]==53 and result["matrix"]["markers"]==1654
          and result["creation"]["custom"]=="W"*8 and result["actors"]["commands"]==78
          and result["targets"]["draws"]==11 and sum(map(len,result["party_skills"].values()))==26,
          "Incomplete Alder checks")
    result["source_review"]=script_progress.write(trial,result,"Alder")
    camp_alder.gallery(root/"camp")
    digits_alder.gallery(root/"hp",root/"hp/index.html")
    alder_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(trial[1])==alder_expansion.PARENT and
          r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Alder image or patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from verified Alder cartridge")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"spruce3")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching earlier recordings")
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts=builds()
    root=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="alder-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,args.cached_controls)
    result=verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    print("PASS",result["matrix"],"Open work/alder-preview.html")


if __name__=="__main__":
    main()
