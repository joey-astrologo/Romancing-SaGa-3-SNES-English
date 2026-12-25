"""Private expanded join of the shop, inventory, and eight battle items."""
from concurrent.futures import ThreadPoolExecutor
from . import help_packet as packet, field_page, item_attack as attacks, shop_join as join
from .remaster import check

ROOT=join.r.WORK/"cypress/fixed"
r=join.r


def shared(expanded):
    image=join.build(expanded)
    check(r.sha(image)==join.SHA,"Unexpected join")
    page=field_page.build(field_page.page.build(image))
    base=packet.apply(packet.stacks.apply(page))
    check(r.sha(base)==packet.SHA,"Changed quantity trial")
    cart=bytearray(base)
    parent=attacks.w.parent()
    for stage in (attacks.w,attacks):
        edited=stage.apply(parent)
        join.juniper_merge.overlay(cart,parent,edited,[(pos,pos+len(buf)) for pos,buf in stage.edits(parent)])
        parent=edited
    return join.banner.checksum(cart)


SHA="caca82367123013bfcc97a8cfd045600b84281b7aaf52b1159869ac645a63801"


def isolate(image):
    """Only the item branch should pay for the two extra action calls."""
    check(r.sha(image)==SHARED,"Wrong action control")
    stock=join.skills.CART.read_bytes()
    check(r.sha(stock)==join.skills.PARENT,"Wrong forest control")
    start,end=0x2cc41,0x2cc7c
    check(image[0x2cbc4:0x2cbcc]==bytes.fromhex("20ec06 2041cc 8029") and
          image[0x2cbf5:0x2cbfc]==bytes.fromhex("a51d 0980 851d 60"),"Unexpected item branch")
    check(stock[start:end]==bytes.fromhex("2285b5fe 8580 a220fc 8e1919 2277bdfe a51b 0908 851b "
                                         "a919 8d1f19 a904 857a a901 857b a902 857d a6aa da a5ac "
                                         "48 2214a4fe 68 85ac fa 86aa 22205efa"),"Action prefix changed")
    check(image[start:end]==bytes.fromhex("2210405d")+stock[start+4:end-4]+bytes.fromhex("2280405d"),
          "Unexpected item handlers")
    # The prefix has only absolute long calls and no relative branches.
    # PEA supplies the return word for the native RTS at C2:CCA4.
    prefix=bytes.fromhex("f4 f4 cb")+image[start:end]+bytes.fromhex("5c 7c cc c2")
    dest=0x5e6000
    check(image[dest:dest+len(prefix)]==image[0x1e6000:0x1e6000+len(prefix)],"Item mirror occupied")
    # The common resolver has several callers. Only the action caller
    # should enter the copied prefix. Its stack already has a caller PC.
    check(image[0x2cc3e:start]==bytes.fromhex("200706") and
          image[0x2065b:0x20662]==bytes.fromhex("a28002 a908 801a") and
          image[0x2067c:0x20695]==bytes.fromhex("85c0 854b 86aa 202702 c220 a5c4 18 65aa 85aa e220 a9fd 85ac 60")
          and image[0x20227:0x20242]==bytes.fromhex("e220 a5bf 8f024200 a5c0 8f034200 eaeaeaea c220 af164200 85c4 60"),
          "Item address resolver changed")
    route=join.digits.name_entry.assemble("item_route")
    route+=image[0x2067c:0x20682]+image[0x20227:0x20241]+image[0x20685:0x20694]+bytes.fromhex("5c03605e")
    check(len(route)<=256 and image[0x5e6100:0x5e6200]==image[0x1e6100:0x1e6200],"Item code occupied")
    out=bytearray(image)
    out[0x2065b:0x20662]=bytes.fromhex("5c 00 61 5e ea ea ea")
    out[0x5e6100:0x5e6100+len(route)]=route
    out[0x2cbc7:0x2cbcc]=bytes.fromhex("5c 00 60 5e ea")
    out[dest:dest+len(prefix)]=prefix
    out[start:end]=stock[start:end]
    return join.banner.checksum(out)


def build(expanded):
    return isolate(shared(expanded))


def battles():
    for case,idx in {**join.potions.CASES,"quality":1,"supreme":2}.items():
        script="item_potions.lua" if case in join.potions.CASES else "item_wide_potions.lua"
        yield case,idx,script,attacks.ROOT/"trial/retained"/case
    for idx,case in attacks.CASES.items():
        yield case,idx,"item_attack.lua",attacks.ROOT/"trial"/case


def scenes(root,image):
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    jobs=[(case,idx,script) for case,idx,script,_ in battles()]
    jobs.extend([("visit",3,"shop_exit.lua"),("counts",2,"stack_watch.lua"),
                 ("menu",3,"stack_watch.lua"),("field",0,"item_help_use.lua")])
    with ThreadPoolExecutor(4) as pool:
        tasks=[pool.submit(join.skills.creation_cedar.capture,root/case,image,idx,driver=script)
               for case,idx,script in jobs]
        for task in tasks:
            task.result()


SHARED="7b6ba2f79c01f2e6a3a409c9c5d967ef6f316d8756bef6a6acedc3eef779af4d"


def routes(root,expanded,image):
    from . import tavern_84c_forest as forest
    forest.capture_pair(root/"camp",expanded,image)
    join.elm.creation_fast.replay(root/"fast",image)
    join.elm.creation_empty.replay(root/"empty",image)


def verify_battles(root,image,*,candidate=SHA,repeats=None):
    check(r.sha(image)==candidate and (root/"test.sfc").read_bytes()==image,"Unexpected Cypress image")
    attacks.verify()
    results={}
    for case,item,_,reference in battles():
        folder=(repeats or {}).get(case,root/case)
        if case in join.potions.CASES:
            frames=[240,420]
            frames.extend([780] if item==4 else ["action580",1140 if item==1 else 1230,"action1530"])
        elif case in ("quality","supreme"):
            frames=[key for _,_,key in attacks.w.PANELS[item]]
        else:
            frames=[key for _,_,key in attacks.PANELS[item]]
            for key in frames:
                attacks.screen(reference,folder,item,key)
        # During the second command, the attack animation can still be in motion.
        exact=[key for key in frames if not (item>=5 and key==1230)]
        report=join.compare_recording(folder,reference,attacks.TRIAL,exact,candidate=candidate)
        report["panels"]=frames
        results[case]=report
    return results


def verify_inventory(root,image):
    from PIL import Image,ImageChops
    use=attacks.p.use
    stacks=packet.stacks
    results={}
    for key,reference in (("visit",stacks.ROOT/"visit"),("counts",packet.ROOT/"after"),
                          ("menu",packet.ROOT/"cursor"),("field",packet.ROOT/"field")):
        folder=root/key
        check((folder/"image.sha256").read_text().strip()==SHA,"Wrong menu "+key)
        check(r.read_trace(folder)==r.read_trace(reference),"Different state in "+key)
        if key in ("counts","menu"):
            check(stacks.beam(folder)==stacks.beam(reference),"Different transfer timing")
        files=list(reference.glob("*.state"))+list(reference.glob("*.bin"))
        check(all(f.read_bytes()==(folder/f.name).read_bytes() for f in files),"Changed party records")
        if key=="field":
            results[key]=use.field_pixels(use.ROOT/"Elm/field",folder,"Inventory",image)
            continue
        shots=list(reference.glob("*.png"))
        for f in shots:
            a,b=[Image.open(d/f.name).convert("RGB") for d in (reference,folder)]
            diff=ImageChops.difference(a,b)
            if not diff.getbbox():
                continue
            if key=="visit" and f.stem in ("9510","9630","9750","10110","10710"):
                diff.paste(0,(85,84,91,91))
            elif a.size==(512,448):
                box=(64,32,96,96)
                valid=use.items.item_stats_check.PORTRAITS
                check(all(r.sha(im.crop(box).tobytes())[:16] in valid for im in (a,b)),"New portrait")
                diff.paste(0,box)
            check(not diff.getbbox(),"Changed Cypress pixels on "+str(f))
        results[key]=len(shots)
    return results


def verify_routes(root,image):
    from . import tavern_84c_forest as forest
    report=forest.verify_pair(root/"camp",join.elm.SHA,SHA)
    return dict(camp=report,fast=join.elm.creation_fast.verify(root/"fast",image),
                empty=join.elm.creation_empty.verify(root/"empty",image))


def verify_failure(bad,good):
    """Demonstrate that the rejected shared hooks fail the same forest replay."""
    from . import tavern_84c_forest as h
    result={}
    for hero,frame in (("julian",16602),("khalid",14862)):
        rel=f"{h.CAMP_HOLD[hero]}-300/{hero}"
        a=h.f.read(good/rel,SHA,hero,"wait")
        b=h.f.read(bad/rel,SHARED,hero,"wait")
        pos=(frame-h.f.FIRST)*h.f.SIZE
        check(a[:pos]==b[:pos] and a[pos+0x30d]==b[pos+0x30d]+1,"Clock regression not reproduced")
        if hero=="khalid":
            check(a[pos+1300]==61 and b[pos+1300]==60 and
                  (good/rel/"camp.png").read_bytes()!=(bad/rel/"camp.png").read_bytes(),
                  "Old RNG drift not reproduced")
        else:
            check(a[pos+h.f.SIZE:]==b[pos+h.f.SIZE:],"Unexpected persistent Julian drift")
        result[hero]=frame
    return result


def verify(root,row,parent,source,expanded,image):
    panels=root/"panels"
    result=dict(sha256=SHA,battles=verify_battles(panels,image),inventory=verify_inventory(panels,image),
                routes=verify_routes(root,image),rejected=verify_failure(ROOT.parent/"camp",root/"camp"))
    result["safety"]=join.verify_safety(root/"safety",row,parent,source,expanded,image,candidate=SHA)
    return result


def main():
    import argparse
    import json
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    row,parent,source,_,expanded=join.elm.builds()
    image=build(expanded)
    check(r.sha(image)==SHA,"Unexpected Cypress image")
    if args.capture:
        scenes(root/"panels",image)
        routes(root,expanded,image)
        join.compatibility(root/"safety",row,parent,image)
    result=verify(root,row,parent,source,expanded,image)
    (root/"verified.json").write_text(json.dumps(result,indent=2)+"\n")
    join.elm.creation_fast.gallery(root/"fast",image)
    join.elm.creation_empty.gallery(root/"empty")
    from .cypress_review import gallery
    gallery(root,result)
    print(SHA,result["safety"]["saves"])


if __name__=="__main__":
    main()
