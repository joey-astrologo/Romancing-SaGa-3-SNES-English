"""Regression join of the private Sinon, weapon, potion and shop builds."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import item_potions as potions, shop_digits as digits, inventory_heading as banner
from . import weapon_skill_audit as skills, elm_preview as elm, juniper_merge, aspen_expansion
from .remaster import check

r=digits.r
ROOT=r.WORK/"shop-join"
POTION="141d56353e469f5c42691acaae3d5bc97a8be972420f41de1b72ddd4e00af8d0"


def build(source):
    base=skills.apply(banner.combine(source,"Inventory"))
    battle=potions.apply(base)
    check(r.sha(battle)==POTION,"Changed potion cartridge")
    cart=bytearray(digits.apply(base))
    juniper_merge.overlay(cart,base,battle,[(p,p+len(data)) for p,data in potions.edits(base)])
    return banner.checksum(cart)


def scenes(root,image):
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(skills.capture,root/"weapon","trial",image)]
        for name,idx in potions.CASES.items():
            jobs.append(pool.submit(skills.creation_cedar.capture,root/name,image,idx,driver="item_potions.lua"))
        for job in jobs:
            job.result()
    digits.capture(root/"shop",skills.apply(skills.CART.read_bytes()),image)


def compatibility(root,row,parent,image):
    root.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda case:elm.boot(root,image,case),elm.boot_cases()))
    juniper_merge.probe(root/"routing",row,image)
    aspen_expansion.marker_probe(root/"routing/markers53",image,arrival=True)
    commands=elm.command_preview.builds()[1][1]
    (root/"names").mkdir()
    elm.name_entry.save_trial(root/"names",image,english=True)
    elm.slot_check.capture(root/"saves",parent,(row[0],image),2,elm.VERSIONS)
    elm.slot_check.mixed(root,image,commands,elm.VERSIONS[1])
    elm.player_check.run(root,commands,image,field=True,english=True,tavern_hold=5850,arrival=True)


SHA="c953c0a0e76fd4bb3cb27e4d091c00090eab8ae9ac453eb0e4e0abbbb1ab6f47"


def compare_recording(folder,reference,control,frames,*,candidate=SHA):
    check((folder/"image.sha256").read_text().strip()==candidate and
          (reference/"image.sha256").read_text().strip()==control,"Wrong reference cartridge")
    def data(d):
        return {p.name for p in d.iterdir() if p.suffix in {".state",".vram",".bin",".srm",".tsv"}
                and p.name!="clocks.tsv"}
    names=data(reference)
    check(names==data(folder) and "trace.tsv" in names,"Different evidence files")
    for name in names:
        check((folder/name).read_bytes()==(reference/name).read_bytes(),f"Changed {folder.name}/{name}")
    for frame in frames:
        name=str(frame)+".png"
        check((folder/name).read_bytes()==(reference/name).read_bytes(),f"Changed {folder.name}/{name}")
    return dict(data_files=len(names),frames=len(frames))


def verify_scenes(root,image):
    from PIL import ImageChops
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong joined cartridge")
    base=skills.apply(skills.CART.read_bytes())
    result={"sha256":SHA,"shop":digits.verify(root/"shop",base,image,expected=SHA)}
    for name in potions.CASES:
        frames=[240,330,420,510]
        if name=="depetrifier":
            frames.append(780)
        else:
            frames.extend(["action580","action1530",1890])
            frames.extend([1140,1200,1740] if name=="balm" else [1230,1290,1800])
        result[name]=compare_recording(root/name,potions.ROOT/"trial"/name,POTION,frames)
    parent=skills.ROOT/"paired"
    skills.verify(parent,skills.CART.read_bytes())
    old,new=parent/"trial",root/"weapon/trial"
    result["weapons"]=compare_recording(new,old,skills.TRIAL,[])
    poses=0
    for key,mode,*_ in skills.schedule(base):
        a,b=(skills.helptext.status_panel.screenshot(d,key) for d in (old,new))
        diff=ImageChops.difference(a,b)
        if diff.getbbox():
            box=(64,32,96,96) if mode=="bag" else (42,22,86,86)
            approved=skills.helptext.item_stats_check.PORTRAITS if mode=="bag" else {
                "1c4421b0c29856c2","1afaa27687a5e427","f0048350b2650100","46082ec982e9266a"}
            check(all(r.sha(p.crop(box).tobytes())[:16] in approved for p in (a,b)),"Unknown hero pose")
            diff.paste(0,box)
            check(diff.getbbox() is None,"Different weapon menu "+key)
            poses+=1
        result["weapons"]["frames"]+=1
    result["weapons"]["poses"]=poses
    return result


def verify_safety(root,row,parent,source,expanded,image,*,candidate=SHA,orders=None,radom=False,loanne=False,compact=None,larch=False,caldawing=False,throne=False):
    check(r.sha(image)==candidate,"Wrong safety cartridge")
    commands=elm.command_preview.builds()[1][1]
    elm.name_entry.verify_save(root/"names")
    return dict(boot=elm.check_boot(root,image,r.WORK/"juniper2/matrix"),
                routing=juniper_merge.verify_routing(root/"routing",row,image,
                    elm=elm.camp.compile_events(source),arrival=banner.tavern_84c.compile_events(expanded),
                    orders=orders,radom=radom,loanne=loanne,larch=larch,caldawing=caldawing,throne=throne),
                saves=elm.slot_check.verify(root,parent,(row[0],image),commands,elm.VERSIONS,compact=compact),
                player=elm.player_check.verify(root,image,version=elm.VERSIONS[1]))


def main():
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    option=cli.add_mutually_exclusive_group(required=True)
    option.add_argument("--capture",type=Path)
    option.add_argument("--recheck",type=Path)
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    row,parent,source,_,expanded=elm.builds()
    image=build(expanded)
    check(r.sha(image)==SHA,"Joined cartridge drift")
    if args.capture:
        scenes(root,image)
        compatibility(root/"safety",row,parent,image)
    report=verify_scenes(root,image)
    report["safety"]=verify_safety(root/"safety",row,parent,source,expanded,image)
    (root/"verified.json").write_text(json.dumps(report,indent=2)+"\n")
    digits.gallery(root/"shop",report["shop"])
    print(SHA,report["weapons"],report["safety"]["saves"])


if __name__=="__main__":
    main()
