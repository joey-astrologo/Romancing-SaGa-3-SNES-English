"""Repeat the private Juniper checks. Only the aligned Rowan control can be staged."""
import argparse
import json
from pathlib import Path

from . import camp_juniper, camp_literal, juniper_bank, juniper_checks, juniper_drop
from . import regression as r, rowan_build, rowan_expansion as rx, spell_menu
from .remaster import check


def capture_drop(root,parent):
    root.mkdir(parents=True)
    base=rx.relocate(parent)[0]
    trial=juniper_drop.apply(base)
    aligned=rx.relocate(parent,align_miss=True)[0]
    for folder,image in (("control",base),("trial",trial),("standard",parent[1]),
                         ("aligned",aligned),("aligned-drop",juniper_drop.apply(aligned))):
        juniper_drop.capture(root/folder,image)
    for key in ("fish","dragon","other"):
        for name,image in (("control",base),("trial",trial)):
            spell_menu.capture(root/key/name,image,script="juniper_scale.lua",last=13300)


def council(parent,reference):
    root=r.WORK/"camp-juniper"
    base=rx.relocate(parent)[0]
    image=juniper_checks.english(parent,mp=True)[0]
    label=r.sha(image)[:8]
    probes=r.WORK/"juniperqa"/label
    checks=dict(relocation=juniper_bank.verify(r.WORK/"juniper-bank",parent),
                routing=juniper_checks.verify(probes,parent),
                playback=juniper_checks.verify_play(probes,parent),
                field=camp_juniper.verify_english(root/label/"capture",root/"field",base,image))
    branch=camp_literal.build(image)
    checks["branches"]=camp_literal.verify(r.WORK/"camp-literal"/r.sha(branch)[:8],
                                          reference/"expanded/branches",branch)
    from . import camp_council, camp_julian, camp_supplies
    julian=camp_julian.build(branch)
    checks["julian"]=camp_julian.verify(r.WORK/"camp-julian"/r.sha(julian)[:8],
                                        reference/"expanded/julian854",julian)
    restored=camp_council.build(julian)
    checks["council852"]=camp_council.verify(r.WORK/"camp-council"/r.sha(restored)[:8],julian,restored)
    folder=r.WORK/"camp-supplies"
    trial=camp_supplies.build(image,parent[5])
    records=folder/r.sha(trial)[:8]
    old=reference/"expanded/thomas853"
    checks["supplies"]=camp_supplies.verify(records,old,image,parent[5])
    combined=camp_supplies.build(julian,parent[5])
    checks["combined"]=camp_supplies.check_combination(folder/r.sha(combined)[:8],old,julian,parent[5])
    (folder/"index.html").write_text(camp_supplies.gallery(records,old))
    check(checks["field"]["trial"]==checks["routing"]["sha256"]==checks["playback"]["sha256"],
          "Mixed council revisions")
    (probes/"combined.json").write_text(json.dumps(checks,indent=2)+"\n")
    return checks


def hardware(parent,reference,aligned,drops,*,stage=False):
    scenes=rx.verify(aligned,parent,reference,align_miss=True)
    report=juniper_drop.verify(drops,parent)
    juniper_drop.gallery(drops)
    image=rx.relocate(parent,align_miss=True)[0]
    check(scenes["sha256"]==report["aligned"]==r.sha(image)==rx.ALIGNED,"Wrong expanded revision")
    (aligned/"results.json").write_text(json.dumps(scenes,indent=2)+"\n")
    if stage:
        file=r.WORK/"rowan-hardware/RS3-Rowan-ExHiROM-Aligned.sfc"
        file.parent.mkdir(exist_ok=True)
        if not file.exists():
            with file.open("xb") as output:
                output.write(image)
        check(file.read_bytes()==image,"Existing file does not match the tested image")
        print(file)
    return scenes["sha256"]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference",type=Path,default=r.WORK/"rowan4")
    parser.add_argument("--aligned",type=Path,default=r.WORK/"juniper-aligned")
    parser.add_argument("--drops",type=Path,default=r.WORK/"juniper-drop")
    parser.add_argument("--capture",action="store_true",help="Use fresh --aligned and --drops paths")
    parser.add_argument("--council-only",action="store_true")
    parser.add_argument("--hardware-test",action="store_true")
    args=parser.parse_args()
    check(not (args.council_only and (args.capture or args.hardware_test)),"Incompatible options")
    parent=rowan_build.build()
    check((args.reference/"test.sfc").read_bytes()==parent[1],"Wrong standard control")
    if args.council_only:
        print(council(parent,args.reference)["routing"])
        return
    if args.capture:
        check(not args.aligned.exists() and not args.drops.exists(),"Choose fresh recording paths")
        rx.capture(args.aligned,parent,align_miss=True)
        capture_drop(args.drops,parent)
    print(hardware(parent,args.reference,args.aligned,args.drops,stage=args.hardware_test))


if __name__=="__main__":
    main()
