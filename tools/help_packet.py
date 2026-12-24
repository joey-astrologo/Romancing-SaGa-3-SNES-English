"""Trim redundant Panacea map writes in the field inventory."""
from . import stack_digits as stacks
from .remaster import check

r=stacks.r
ROOT=r.WORK/"help-packet"


def apply(image):
    check(r.sha(image)==stacks.SHA,"Wrong stack build")
    check(image[0x5a40d0:0x5a40d6]==bytes.fromhex("7aabfaa54a6b"),"Unexpected item transfer")
    check(image[0x5e5000:0x5e5100]==image[0x1e5000:0x1e5100],"Help storage in use")
    code=stacks.digits.name_entry.assemble("help_packet")
    check(len(code)<=256,"Oversized upload handler")
    cart=bytearray(image)
    cart[0x5a40d0:0x5a40d6]=bytes.fromhex("5c00505eeaea")
    cart[0x5e5000:0x5e5000+len(code)]=code
    return stacks.digits.inventory_heading.checksum(cart)


SHA="5e02a925bf280e0ff80decad9e26c8f0db845eaf6ee0ff9f8c219a2e1f48905c"


def replay(root,trial):
    from concurrent.futures import ThreadPoolExecutor
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(trial)
    with ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(stacks.field.join.skills.creation_cedar.capture,root/key,trial,idx,driver=script)
              for key,idx,script in (("after",2,"stack_watch.lua"),("cursor",3,"stack_watch.lua"),
                                     ("field",0,"item_help_use.lua"),("exit",2,"item_help_exit.lua"))]
        for job in jobs:
            job.result()


def check_beam(before,after,expected):
    first,second=[stacks.beam(folder) for folder in (before,after)]
    check(list(first)==list(second),"Map update missing")
    changes={f:(first[f],line) for f,line in second.items() if first[f]!=line}
    check(changes=={f:(0,252) for f in expected},"Map change outside the Panacea draw")
    return len(changes)


def verify(root,image):
    from . import item_help_use as use
    from PIL import Image,ImageChops
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong help image")
    result={"sha256":SHA}
    for key in ("after","cursor","field","exit"):
        control=stacks.ROOT/key
        folder=root/key
        check((folder/"image.sha256").read_text().strip()==SHA and
              stacks.states(control)==stacks.states(folder),"Changed help state on "+key)
        for pattern in ("*.state","*.bin"):
            for file in control.glob(pattern):
                check(file.read_bytes()==(folder/file.name).read_bytes(),"Changed party or menu state")
        if key in ("cursor","after"):
            expected=[8971] if key=="cursor" else [8168+270*i for i in range(13)]
            result[key]=check_beam(control,folder,expected)
            for file in control.glob("*.png"):
                a,b=(Image.open(p/file.name).convert("RGB") for p in (control,folder))
                diff=ImageChops.difference(a,b)
                if diff.getbbox():
                    box=(64,32,96,96)
                    check(all(r.sha(im.crop(box).tobytes())[:16] in use.items.item_stats_check.PORTRAITS
                              for im in (a,b)),"Unknown walk frame")
                    diff.paste(0,box)
                    check(not diff.getbbox(),"Changed help pixels on "+file.name)
        if key=="field":
            result["field"]=use.field_pixels(use.ROOT/"Elm/field",folder,"Inventory",image)
    return result


if __name__=="__main__":
    import argparse
    import json
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--capture",type=Path)
    args=cli.parse_args()
    root=args.capture.resolve() if args.capture else ROOT
    image=apply((stacks.ROOT/"test.sfc").read_bytes())
    if args.capture:
        replay(root,image)
    report=verify(root,image)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)
