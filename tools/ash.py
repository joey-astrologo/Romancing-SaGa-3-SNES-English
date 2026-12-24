"""Private combination of the party screen, live dialogue, Loanne and combat improvements."""
from concurrent.futures import ThreadPoolExecutor
import shutil
import os
from pathlib import Path

from . import army_next, camp_spaces, combat_next, forest_outcome, item_target, pine_party as party
from .remaster import check

r=party.r
pine=party.pine
ROOT=r.WORK/"ash"


def layers(base,*,spells=False,targets=True,items=False):
    check(r.sha(base)==party.SHA,"Wrong party input")
    radom=(party.speech.ROOT/"test.sfc").read_bytes()
    army=army_next.build(radom)
    check(r.sha(army)==army_next.SHA,"Wrong Loanne input")
    ranges=((0x3c3238,2),(0x532c55,4),(0x532d3d,4),(0x533400,128),(0x533800,1024),(0x540680,16))
    # Check all bytes, including unoccupied gaps in each claimed region.
    scratch=bytearray(radom)
    pine.join.juniper_merge.overlay(scratch,radom,army,[(p,p+n) for p,n in ranges])
    patches=[(radom,[(p,army[p:p+n])for p,n in ranges]),(base,camp_spaces.edits(base))]
    if targets:
        patches.append((party.digits.ROM.read_bytes(),item_target.edits(party.digits.ROM.read_bytes())))
    if spells=="both":
        patches.append((radom,combat_next.edits(radom)))
    elif spells=="squall":
        parent=pine.join.skills.CART.read_bytes()
        mp=combat_next.mp
        patches.append((parent,[*combat_next.art.edits(parent,gap=3),(mp.POS,mp.MP)]))
    else:
        check(spells is False,"Unknown spell variant")
    extra=[edit for _,edits in patches for edit in edits]
    if items:
        labels=(r.WORK/"cypress/resume.sfc").read_bytes()
        check(r.sha(labels)==pine.forest.SHA,"Unexpected Cypress")
        patches.append((pine.forest.control(),[(a,labels[a:b]) for a,b in forest_outcome.ITEMS]))
    out=bytearray(base)
    for source,edits in patches:
        for pc,data in edits:
            end=pc+len(data)
            check(out[pc:end]==source[pc:end]==base[pc:end],f"Collision at {pc:06x}")
            out[pc:end]=data
    image=pine.join.banner.checksum(out)
    forest_outcome.check_image(image,r.sha(image),battle_items=items,extra_edits=extra)
    return image,extra


def expedition(root,image):
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    shutil.copytree(army_next.ROOT/"evidence/control",root/"control")
    with ThreadPoolExecutor(3) as pool:
        story=pool.submit(army_next.capture,root/"trial",image,candidate=r.sha(image))
        jobs=[pool.submit(pine.forest.capture,root,"forest",image,n,follow=True)for n in range(8)]
        for job in jobs:
            job.result()
        story.result()


SHA="5b6124b1efe134b500d01a51476518e237893cacf37fcdb16fba8bd63908170f"


def matrix(root,image,parts,*,candidate=SHA):
    from . import camp_widths
    check(r.sha(image)==candidate,"Wrong Ash")
    with ThreadPoolExecutor(2) as pool:
        safety=pool.submit(pine.join.compatibility,root/"safety",*parts[:2],image)
        camp_spaces.capture(root/"camp",image)
        camp_widths.capture(root/"camp/widths",image,candidate=candidate)
        for name in ("prep","battle"):
            pine.army.record(root/"settled",image,name,candidate=candidate)
        safety.result()


def check_routes(root,image,extra,*,candidate=SHA,battle_items=False,ellen=None):
    from . import camp_widths
    check(r.sha(image)==candidate and image==(root/"test.sfc").read_bytes(),"Wrong Ash image")
    for route in ("prep","battle"):
        folder=root/"settled"/route
        check((folder/"sha256.txt").read_text().strip()==candidate,"Mixed army images")
        for expected in (pine.ROOT/"settled"/route).iterdir():
            if expected.suffix in (".png",".json",".tsv"):
                check((folder/expected.name).read_bytes()==expected.read_bytes(),"Army change "+expected.name)
    return dict(sha256=candidate,army=army_next.verify_pair(root,candidate=candidate),
                camp=camp_spaces.verify(root/"camp",image,candidate=candidate,ellen=ellen),
                widths=camp_widths.verify(root/"camp/widths",image,candidate=candidate,controls=root/"camp"),
                forest=forest_outcome.verify(root,image,candidate=candidate,extra_edits=extra,battle_items=battle_items))


def verify_safety(root,parts,image,*,candidate=SHA):
    row,parent,source,_,expanded=parts
    info=pine.army.compile_events(pine.join.skills.CART.read_bytes())
    return pine.join.verify_safety(root/"safety",row,parent,source,expanded,image,candidate=candidate,
                                   orders=info,radom=True,loanne=True,compact=party.menu)


def rebuild(parts):
    radom=party.speech.build(pine.build(pine.base(parts[-1])))
    base=party.build(radom)
    check(r.sha(camp_spaces.build(base))==camp_spaces.SHA,"Wrong name spacing build")
    image,extra=layers(base)
    check(r.sha(image)==SHA,"Unexpected Ash build")
    return image,extra


def write(root,parts,image,extra,targets):
    import json
    from . import ash_review,camp_widths,item_target_join
    report=check_routes(root,image,extra)
    report["targets"]=item_target_join.verify(targets,image,candidate=SHA)
    report["safety"]=verify_safety(root,parts,image)
    camp_widths.write(root/"camp/widths",image,candidate=SHA,controls=root/"camp")
    camp_spaces.gallery(root/"camp",report["camp"])
    item_target_join.gallery(targets,image,candidate=SHA)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    ash_review.render(root,report,targets)
    return report


def stage(image):
    import tempfile
    check(r.sha(image)==SHA,"Wrong Ash hardware trial")
    dest=r.WORK/"ash-hardware"
    dest.mkdir(exist_ok=True)
    target=dest/"RS3-Ash-ExHiROM.sfc"
    if target.exists():
        check(target.read_bytes()==image,"Unrecognized existing hardware file")
    else:
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            trial=Path(tmp)/target.name
            trial.write_bytes(image)
            check(r.sha(trial.read_bytes())==SHA,"Hardware copy failed")
            os.link(trial,target)
    return target


if __name__=="__main__":
    import argparse
    from . import item_target_join
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    cli.add_argument("--targets",type=Path)
    cli.add_argument("--stage",action="store_true")
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    targets=(args.targets or (root/"targets" if args.capture or (root/"targets").exists() else item_target_join.ROOT)).resolve()
    parts=pine.join.elm.builds()
    image,extra=rebuild(parts)
    if args.capture:
        expedition(root,image)
        matrix(root,image,parts)
        item_target_join.replay(targets,image,candidate=SHA)
    report=write(root,parts,image,extra,targets)
    print(SHA,report["safety"]["routing"])
    if args.stage:
        print(stage(image))
