"""Join the compact attributes, English items and spell commands in a private trial."""
from . import ash_actions as actions, ash_digits as digits, ash_items as items
from .remaster import check

ash=items.ash
r=items.r
ROOT=r.WORK/"yew"


def join(image,source,edits):
    out=bytearray(image)
    last=0
    for pc,data in sorted(edits):
        end=pc+len(data)
        check(last<=pc<end<=len(image) and image[pc:end]==source[pc:end],f"Collision at {pc:06x}")
        out[pc:end]=data
        last=end
    return ash.pine.join.banner.checksum(out)


def images():
    _,parent,extra=items.builds()
    spells=actions.CART.read_bytes()
    original=digits.joined.CART.read_bytes()
    commands=actions.edits(spells)
    attributes=digits.edits(original)
    base=join(parent,spells,commands)
    image=join(base,original,attributes)
    check(join(join(parent,original,attributes),spells,commands)==image,"Conflicting overlays")
    return base,image,extra+commands+attributes


BASE="f92f093d7fb529e07f6377b1b992ba7386f162e75e090db8364c03dcefd3e8a8"
SHA="f98767d2510cf071ef2e0f91800794ebf22fa073b79fd8ddf8cc0aac07d1e05c"


def matrix(root,parts,image):
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong Yew matrix image")
    ash.matrix(root,image,parts,candidate=SHA)


def verify(root,parts,image,extra):
    check(r.sha(image)==SHA,"Wrong Yew")
    from . import yew_ellen
    report=ash.check_routes(root,image,extra,candidate=SHA,battle_items=True,ellen=yew_ellen.compare)
    report["transitions"]=yew_ellen.verify(root.parent/"transitions")
    report["safety"]=ash.verify_safety(root,parts,image,candidate=SHA)
    return report


def field(root,image):
    check(r.sha(image)==SHA,"Wrong Yew field cartridge")
    items.intro.capture_pair(root/"opening",ash.pine.join.elm.ROM.read_bytes(),image)


def panels(root,image):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(image)==SHA,"Wrong Yew panel cartridge")
    def run(row):
        name,index,script,_=row
        items.cypress.join.skills.creation_cedar.capture(root/name,image,index,driver=script)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,items.cypress.battles()))


def check_field(root,image):
    check(r.sha(image)==SHA,"Unexpected Yew")
    opening=items.intro.verify_pair(root/"opening",ash.pine.join.elm.SHA,SHA)
    # Compare against the preceding joint item build through all later idles.
    for i in range(8):
        before,after=[folder/"forest"/str(i)for folder in (items.ROOT,root)]
        for name in ("party.z",*["%s.png"%key for key in items.forest.forest.frames(i,True,None).values()]):
            check((before/name).read_bytes()==(after/name).read_bytes(),f"Changed Yew forest {i} {name}")
    return opening


def complete(root,parts,base,image,extra):
    from . import ash_exit_report
    check(r.sha(base)==BASE and r.sha(image)==SHA,"Unrecognized pair")
    check(ash.rebuild(parts)[0]==digits.joined.CART.read_bytes(),"Changed original Ash")
    report=verify(root/"trial",parts,image,extra)
    report["openings"]=check_field(root/"trial",image)
    report["items"]=items.cypress.verify_battles(root/"trial",image,candidate=SHA)
    report["digits"]=digits.verify(root/"digits/pairs",image,control=BASE,candidate=SHA)
    control,expected=actions.yew_pair()
    check(image==expected,"Wrong action trial")
    report["actions"]=actions.verify(root/"actions",control,image,yew=True)
    groups=ash_exit_report.verify(ash_exit_report.ROOT)
    report["preceding_item_study"]={title:{k:ash_exit_report.a.counts(v)for k,v in group.items()}
                                      for title,group in groups.items()}
    return report


def capture(root,parts,base,image):
    from . import yew_ellen
    check(r.sha(base)==BASE and r.sha(image)==SHA,"Wrong Yew pair")
    trial=root/"trial"
    ash.expedition(trial,image)
    matrix(trial,parts,image)
    field(trial,image)
    panels(trial,image)
    yew_ellen.record(root/"transitions")
    digits.replay(root/"digits/pairs",base,image,control=BASE,candidate=SHA)
    actions.replay(root/"actions",*actions.yew_pair(),yew=True)


def write(root,parts,base,image,extra):
    import json
    from . import camp_widths,yew_review
    report=complete(root,parts,base,image,extra)
    camp=root/"trial/camp"
    camp_widths.write(camp/"widths",image,candidate=SHA,controls=camp)
    ash.camp_spaces.gallery(camp,dict(report["camp"],transitions=report["transitions"]))
    digits.gallery(root/"digits",image,control=BASE,candidate=SHA,title="Yew")
    actions.gallery(root/"actions",*actions.yew_pair(),yew=True)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    yew_review.render(root,report)
    return report


def stage(image):
    import tempfile,os
    from pathlib import Path
    check(r.sha(image)==SHA,"Wrong Yew hardware image")
    dest=r.WORK/"yew-hardware"
    dest.mkdir(exist_ok=True)
    target=dest/"RS3-Yew-ExHiROM.sfc"
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=dest)as tmp:
            path=Path(tmp)/target.name
            path.write_bytes(image)
            check(r.sha(path.read_bytes())==SHA,"Hardware staging failed")
            os.link(path,target)
    check(target.read_bytes()==image,"Refusing to replace another test file")
    return target


if __name__=="__main__":
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    cli.add_argument("--stage",action="store_true")
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    base,image,extra=images()
    parts=ash.pine.join.elm.builds()
    if args.capture:
        capture(root,parts,base,image)
    report=write(root,parts,base,image,extra)
    print(SHA,report["transitions"])
    if args.stage:
        print(stage(image))
