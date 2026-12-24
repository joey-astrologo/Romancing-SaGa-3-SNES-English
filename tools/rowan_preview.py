"""Rebuild the private Rowan preview and recheck the complete evidence before export."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile

from . import alder_preview, hazel_preview, rowan_build, rowan_expansion, digits_rowan
from . import brook_preview, brook_storage, camp_rowan, digits_alder, digits_spruce
from . import grove_effects, profile_guard, menu_residue, reward_rowan, wallet_english
from . import forest_watch, sprite_streams, rowan_watch, rowan_wallet_relay, rowan_crowns, rowan_audit
from . import latest, linden_build, maple_names, maple_preview, regression as r
from . import camp_alder_pulses, script_progress, skill_linden, spruce_build, willow_build
from .remaster import check

ROM="RS3-English-Rowan.sfc"
IPS="RS3-JP-v1.1-to-English-Rowan.ips"
VERSIONS=("hazel","rowan")
PAIRS=tuple((name,digits_rowan.Switch if name=="switch" else module)
            for name,module in maple_preview.PAIRS)


def builds():
    commands,controls,_,parent=hazel_preview.builds()
    trial=rowan_build.build(parent)
    controls={k:willow_build.rebase(parent,trial,v) for k,v in controls.items()}
    return commands,controls,parent,trial


def capture(root,commands,controls,parent,trial,reference,jobs,cached=False):
    # Preserve the last untranslated controls for pixel and register comparisons.
    linden=linden_build.build()
    def menus():
        maple_names.extra(root/"samples",trial[1],parent[1],
                          cached=reference/"samples/trial" if cached else None)
        digits_spruce.replay(root/"ages",digits_spruce.control(linden,trial),trial[1])
        digits_rowan.replay(root/"tech",digits_rowan.control(parent,trial),trial[1])
        digits_rowan.range_test(root/"tech/range",trial[1])
        digits_alder.range_test(root/"hp-range",trial[1])
        wallet_english.replay(root/"wallet",parent[1],trial[1])
        rowan_wallet_relay.lookup(root/"terminator",parent[1],trial[1],capture=True)
        forest_watch.capture(root/"forest-watch",parent)
        rowan_watch.capture(root/"extra-watch",parent)
        rowan_crowns.replay(root/"crowns",rowan_crowns.control(trial[1]),trial[1])

    with ThreadPoolExecutor(3) as pool:
        jobs_running=[pool.submit(alder_preview.capture_battles,root,parent,trial,linden,spruce_build.build()),pool.submit(menus),pool.submit(rowan_expansion.capture,root/"expanded",trial)]
        brook_preview.record(root,commands,controls,parent,trial,reference,jobs,cached,None,
                             PAIRS,VERSIONS,camp_rowan,brook_storage.HAZEL,
                             additional=(("effects",lambda:grove_effects.capture(root,parent,trial)),))
        for running in jobs_running:
            running.result()
        maple_names.fights(root,trial[1])
        for version,cart in zip(VERSIONS,(parent,trial)):
            camp_alder_pulses.probe(root/"camp",version,cart[1])


def verify(root,commands,controls,parent,trial,reference):
    from . import rowan_gallery, steam_fidelity
    check((root/"test.sfc").read_bytes()==trial[1],"Wrong Rowan cartridge")
    check((reference/"test.sfc").read_bytes()==parent[1],"Expected Hazel recordings")
    prior={key:reference/key for key,*_ in brook_preview.LISTS}
    result=brook_preview.verify_common(root,commands,controls,parent,trial,reference,VERSIONS,
        PAIRS,camp_rowan,brook_storage.HAZEL,prior,route_count=53,prior_panel=menu_residue.hazel_to_rowan)
    linden=linden_build.build()
    result["pulses"]={version:camp_alder_pulses.probe(root/"camp",version,cart[1],recheck=True)
                      for version,cart in zip(VERSIONS,(parent,trial))}
    alder_preview.check_battles(root,reference,result,parent,trial,linden,spruce_build.build())
    result["profiles"]=profile_guard.compare(reference/"ages",root/"ages",parent[1],trial[1])
    tech=digits_rowan.control(parent,trial)
    check(r.sha(tech)=="62bc2df6b995e5a5a90710efcd2b59d439e0601055d4898df94ef65fb2988174",
          "Wrong Tech comparison")
    result["tech"]=digits_rowan.verify(root/"tech",tech,trial[1])
    result["tech_range"]=digits_rowan.verify_range(root/"tech/range",trial[1])
    result["hp_range"]=digits_alder.verify_range(root/"hp-range",trial[1])
    result["costs"]=skill_linden.verify(root/"costs",trial[1])
    result["samples"]=maple_names.verify(root,parent[1],trial[1],version="rowan")
    result["expanded"]=rowan_expansion.verify(root/"expanded",trial,root)
    result["sprites"]=sprite_streams.audit(trial[0],trial[1])
    result["forest_access"]=forest_watch.verify(root/"forest-watch",parent,trial)
    result["terminator"]=rowan_wallet_relay.lookup(root/"terminator",parent[1],trial[1])
    result["native"]=rowan_audit.audit(trial[1])
    expanded=rowan_expansion.relocate(trial)[0]
    check(result["native"]==rowan_audit.audit(expanded[:len(trial[1])]),"Changed expansion assets")
    result["extra_access"]=rowan_watch.verify(root/"extra-watch",parent)
    result["crowns"]=rowan_crowns.verify(root/"crowns",rowan_crowns.control(trial[1]),trial[1])
    result["rewards"]=reward_rowan.verify(root/"rewards",parent[1],trial[1])
    result["wallet"]=rowan_wallet_relay.verify(root/"wallet",parent[1],trial[1])
    check(result["passages"]==130 and result["events"]==56 and result["matrix"]["markers"]==1773
          and result["capacity"]["bytes"]==209 and len(result["wallet"]["cases"])==15
          and result["creation"]["custom"]=="W"*8 and result["actors"]["commands"]==78
          and result["targets"]["draws"]==11 and sum(map(len,result["party_skills"].values()))==26,
          "Incomplete Rowan checks")
    result["steam_wording"]=steam_fidelity.write(r.WORK/"steam-fidelity",trial)
    result["source_review"]=script_progress.write(trial,result,"Rowan")
    camp_rowan.gallery(root/"camp")
    digits_rowan.gallery(root/"tech",root/"tech/index.html")
    wallet_english.gallery(root/"wallet")
    rowan_crowns.gallery(root/"crowns",root/"crowns/index.html")
    rowan_gallery.gallery(root,result)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def publish(trial):
    check(r.sha(trial[1])==rowan_expansion.PARENT and
          r.sha(latest.ips(trial[1],trial[2]["spans"]))==trial[2]["ips"],"Wrong Rowan image or patch")
    latest.export(*trial[:3],latest.DEST,rom_name=ROM,patch_name=IPS)
    check(latest.apply(trial[0],(latest.DEST/IPS).read_bytes())==
          (latest.DEST/ROM).read_bytes()==trial[1],"Export differs from verified Rowan cartridge")


def hardware_test(trial,digest):
    """Write a separate, opt-in hardware test with a unique save basename."""
    image,_,_=rowan_expansion.relocate(trial)
    check(len(image)==0x800000 and r.sha(image)==digest,"Wrong ExHiROM trial")
    target=r.WORK/"rowan-hardware"/"RS3-Rowan-ExHiROM.sfc"
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with target.open("xb") as output:
            output.write(image)
    check(target.read_bytes()==image,"Different hardware file at "+str(target))
    return target


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--reference",type=Path,default=r.WORK/"hazel2")
    parser.add_argument("--cached-controls",action="store_true",help="Reuse matching earlier recordings")
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--hardware-test",action="store_true",help="Keep the experimental image under work")
    args=parser.parse_args()
    check(args.jobs>0,"Need a positive worker count")
    carts=builds()
    root=args.recheck.resolve() if args.recheck else Path(tempfile.mkdtemp(dir=r.WORK,prefix="rowan-"))
    print(root,carts[-1][2]["sha256"],flush=True)
    if not args.recheck:
        capture(root,*carts,args.reference.resolve(),args.jobs,args.cached_controls)
    result=verify(root,*carts,args.reference.resolve())
    if args.preview:
        publish(carts[-1])
    if args.hardware_test:
        print(hardware_test(carts[-1],result["expanded"]["sha256"]))
    print("PASS",result["matrix"],"Open work/rowan-preview.html")


if __name__=="__main__":
    main()
