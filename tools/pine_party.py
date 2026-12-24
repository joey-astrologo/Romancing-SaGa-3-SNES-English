"""Combine the party listing with Pine's two army events and Radom's speech."""
from concurrent.futures import ThreadPoolExecutor
import shutil

from . import party_digits as digits,pine_radom as speech
from .remaster import check

pine=speech.pine
r=pine.r
ROOT=r.WORK/"pine-party/roster"


def build(parent):
    check(r.sha(parent)==speech.SHA,"Expected Pine with Radom's reply")
    control=digits.ROM.read_bytes()
    trial=digits.build(control)
    check(r.sha(trial)==digits.SHA,"Unexpected party overlay")
    out=bytearray(parent)
    claims=[(0x57f91,0x57f95),(0x5da2b,0x5da30),(0x5d038,0x5d045),(0x5d06b,0x5d078),
            (0x5e7000,0x5ea000),(0x5f0000,0x5ffa00)]
    pine.join.juniper_merge.overlay(out,control,trial,claims)
    return pine.join.banner.checksum(out)


SHA="b41a6a64144e4ff12ab8f6577eced259449ca74d489922a0982e1f6eb7a10f5d"


def capture(root,parent,image,row,previous):
    check(r.sha(image)==SHA and r.sha(parent)==speech.SHA,"Unexpected party combination")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    shutil.copytree(speech.ROOT/"control",root/"control")
    with ThreadPoolExecutor(2) as pool:
        safety=pool.submit(pine.join.compatibility,root/"safety",row,previous,image)
        digits.capture(root/"party",parent,image)
        speech.radom.capture(root/"trial",image,candidate=SHA)
        for route in ("prep","battle"):
            pine.army.record(root/"settled",image,route,candidate=SHA)
        for n in range(8):
            pine.forest.capture(root,"forest",image,n,follow=True)
        safety.result()


NAMES=(("ellen","Luna"),("monika","Luna"),("monika","WWWWWWWW"))


def live(root,image):
    from . import camp_original as camp
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda pair:camp.trial(root/"live",image,*pair,candidate=SHA),camp.WALKS))


def check_names(root,image):
    from . import camp_original as camp
    info=camp.literal.compile_events(r.rom_bytes())
    result={}
    for hero,text in NAMES:
        shown="Monika" if hero=="ellen" else text
        path=root/"live"/hero/text
        branch=info[camp.names.OUTCOME[hero]]
        data,_=camp.verify_one(root/"live",image,hero,text,branch,candidate=SHA)
        check(camp.names.line_mask(path/"423167.png",16,31,128)==
              camp.names.glyphs("Guard")|camp.names.glyphs(shown,35),"Guard spacing for "+shown)
        earlier=camp.ROOT/"joined"/hero/text
        check((earlier/"423167.png").read_bytes()==(path/"423167.png").read_bytes(),"Changed Guard screen")
        result[shown]=dict(blank_pixels=5,lookups=data["live"],event=data["branch"])
    return result


# Compare the old and new fields independently of each core's pixel blending.
FIELDS={
    "bsnes":("6d253fd974a432ee2c5b60eb107d5811b6cbc4c54d214af22dba85fb9e4e41d5",
             "db54f50300f16a21f89cf2d27692c5112b1828ca78cea8a08100ce9532e1caf1"),
    "bsnes2014_accuracy":("f74f224cada05e01cd2b6d436884696968f0638defd68bd49f7ea48b3f3f2623",
                          "e257625df56f154c53f8ff8edb20f191b0343690267031bc9adf29f23c98caae"),
    "snes9x":("38786305b210a546e69d5b38914b1a34a2472409387b18df9e9a5b5772ce28bf",
              "565a0f4da4f91256f385d9935fb683ae42b53cf13eb7959f8b81088414dfd230")
}


def menu(folder,shot,core,expected):
    from PIL import Image,ImageChops
    prior=pine.ROOT/"safety/saves"/folder.name
    check((prior/"image.sha256").read_text()==pine.SHA,"Wrong Pine save control")
    old,new=[Image.open(d/(shot+".png")).convert("RGB") for d in (prior,folder)]
    check(old.size==new.size==(512,224),"Menu dimensions")
    if expected:
        check(expected=="512x224 "+r.sha(old.tobytes()),"Wrong baseline menu")
    box=(128,40,240,47)
    check(tuple(r.sha(im.crop(box).tobytes()) for im in (old,new))==FIELDS[core],"Wrong HP 145 or LP 10")
    diff=ImageChops.difference(old,new)
    diff.paste(0,box)
    check(diff.getbbox() is None,"Changed save menu outside party figures")
    return "512x224 "+r.sha(new.tobytes())


def verify_story(root,image):
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Unexpected party trial")
    for route in ("prep","battle"):
        folder=root/"settled"/route
        check((folder/"sha256.txt").read_text().strip()==SHA,"Wrong army cartridge")
        for f in (pine.ROOT/"settled"/route).iterdir():
            if f.suffix in (".png",".json",".tsv"):
                check(f.read_bytes()==(folder/f.name).read_bytes(),"Changed orders "+f.name)
    return speech.radom.verify_pair(root,candidate=SHA)


def verify_safety(root,parts,image):
    row,parent,source,_,expanded=parts
    info=pine.army.compile_events(pine.join.skills.CART.read_bytes())
    return pine.join.verify_safety(root/"safety",row,parent,source,expanded,image,candidate=SHA,
                                   orders=info,radom=True,compact=menu)


def verify(root,parts):
    from . import forest_outcome
    base=speech.build(pine.build(pine.base(parts[-1])))
    image=build(base)
    return dict(sha256=SHA,base=speech.SHA,party=digits.verify(root/"party",base,image,base=speech.SHA,candidate=SHA),
                names=check_names(root,image),army=verify_story(root,image),safety=verify_safety(root,parts,image),
                forest=forest_outcome.verify(root,image))


def write(root,parts):
    import json
    report=verify(root,parts)
    digits.gallery(root/"party",report["party"])
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    import argparse
    from pathlib import Path
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    args=cli.parse_args()
    root=(args.capture or args.recheck).resolve()
    parts=pine.join.elm.builds()
    if args.capture:
        parent=speech.build(pine.build(pine.base(parts[-1])))
        image=build(parent)
        capture(root,parent,image,*parts[:2])
        live(root,image)
    print(write(root,parts)["sha256"])
