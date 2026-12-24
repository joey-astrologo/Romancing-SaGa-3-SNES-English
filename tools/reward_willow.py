"""Translate the victory messages observed in the two assisted boss encounters."""
import struct

from . import battle_brook, batch, latin, name_entry, regression as r
from .remaster import check

REPLACEMENTS = {}
HOOKS = ((0x2CDDE,"2270dbd8"),(0x2CEE6,"2270ded8"),(0x2CF4B,"2220deef"))
GAIN = "WP Increased!"
ITEM = ("You receive","Dragon Scale!")
GOLD = "aurums gained."
SOURCES = {
    0x3D9A56:"21a569fa20c369fab882b7e1ea",
    0x3D9A72:"20b36620bd7960",
    0x3D9AA4:"86e5a8a27c20b36620bd7960",
    0x3D9B26:"7c",
    0x3D0960:"215a22cd50505050",
    0x3D982E:"a400b000",
}
ROUTINES = (
    (0x3EABFA,0x3EAC41,"615e6defc54a7eb105bfdbcd8c3e6460d43665bacef9c75f0ac58d1c5d2e190f"),
    (0x2CF11,0x2CF4B,"b08c2caf2bae825b7c6f2091f8c6d735042877eed117bd0f8432757ff1216aab"),
    (0x3EAADA,0x3EAB45,"02dcc956eb017d66dbbad964a51cfeb496438023be3f5fbcb0d471902cfe5e49"),
)


def text_strips(text,span,left,*,speech):
    ink,width = latin.compose(text,batch.FONT)
    check(0<=left and left+width<=span and span%8==0,"Clipped battle reward")
    ink = {(x+left,y) for x,y in ink}
    outline = {(x+i,y+j) for x,y in ink for i,j in ((0,-1),(0,1),(-1,0),(1,0))}
    rows = [bytearray(2*span) for _ in range(2)]
    for y in range(16):
        for x in range(span):
            value = 1 if (x,y) in ink else 2 if speech else 3 if (x,y) in outline else 2*((x+y)&1)
            pos = x//8*16+2*(y%8)
            for bit in (0,1):
                rows[y//8][pos+bit] |= ((value>>bit)&1)<<(7-x%8)
    return tuple(bytes(row) for row in rows)


def strips():
    gain = text_strips(GAIN,120,(120-batch.width(GAIN))//2,speech=True)
    first,second = (battle_brook.tiles(text,5,False) for text in ITEM)
    coins = text_strips(GOLD,80,2,speech=False)
    return (*gain,first[:176],first[176:],second[:176],second[176:],*coins)


def edits(image):
    for pos,raw in SOURCES.items():
        check(image[pos:pos+len(raw)//2]==bytes.fromhex(raw),"Changed victory source")
    for start,end,digest in ROUTINES:
        check(r.sha(image[start:end])==digest,"Changed reward rendering")
    code = name_entry.assemble("reward_willow")
    start = 0xDB70
    a,b,c = 0xDC20-start,0xDCFD-start,0xDE70-start
    check(not any(code[144:a]) and not any(code[b:c]) and len(code)<=c+144,"Reward code overflow")
    spans = [(0x18DB70,code[:144]),(0x2FDE20,code[a:b]),(0x18DE70,code[c:])]
    spans.extend(zip((0x2F5F00,0x2F5C0A,0x23F94C,0x2FF84B,0x3AFCCD,0x19EF40,0x16A660,0x3EEF5F),strips()))
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied reward space")
    for pos,new in HOOKS:
        check(image[pos:pos+4]==bytes.fromhex("22 da aa fe"),"Changed reward hook")
        spans.append((pos,bytes.fromhex(new)))
    return sorted(spans)


def apply(image):
    result = bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)] = data
    digest = sum(result)&65535
    struct.pack_into("<HH",result,0xFFDC,digest^65535,digest)
    return bytes(result)


def placements(kind,count=2):
    if kind=="gain":
        return ((0xE0,0),(0x2E0,1))
    if kind=="item":
        return tuple((0x30+0x200*i,2+i) for i in range(4))
    check(kind=="gold" and 1<=count<=5,"Unexpected reward amount")
    start = (0x60,0x70,0x90,0xB0,0xD0)[count-1]
    return ((start,6),(start+0x200,7))


def verify_transfer(a,b,kind,count=2):
    name = "gain" if kind=="gain" else "reward"
    path = name+"-before.bin"
    data = bytearray((a/path).read_bytes())
    check(len(data)==(2048 if kind=="item" else 1024) and data==(b/path).read_bytes(),
          "Different reward input "+name)
    masks = strips()
    for start,i in placements(kind,count):
        data[start:start+len(masks[i])] = masks[i]
    check(data==(b/(name+"-after.bin")).read_bytes(),"Changed reward staging "+kind)


def verify_screen(control,trial,kind,count=2):
    from PIL import ImageChops
    check(control.size==trial.size==(256,224),"Wrong reward screen")
    diff = ImageChops.difference(control,trial)
    counts = {}
    if kind=="gain":
        ink,width = latin.compose(GAIN,batch.FONT)
        expected = {(x+112+(120-width)//2,y+103) for x,y in ink}
        for x in range(112,232):
            for y in range(103,119):
                color = (24,)*3 if (x,y) in expected else (123,107,90)
                check(trial.getpixel((x,y))==color,"Unexpected WP bubble")
        diff.paste(0,(112,103,232,119))
        counts[GAIN] = len(ink)
    else:
        left = 32 if kind=="item" else placements(kind,count)[0][0]//2
        start = left if kind=="item" else left+2
        right = left+(80 if kind=="item" else 144)
        for top,text in zip((31,47),ITEM if kind=="item" else (GOLD,)):
            ink,_ = latin.compose(text,batch.FONT)
            outline = {(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
            for shade,want in ((222,ink),(24,outline)):
                seen = {(x-start,y-top) for y in range(top,top+16) for x in range(left,right)
                        if trial.getpixel((x,y))==(shade,)*3}
                check(seen==want,"Changed reward ink or outline "+text)
            # Japanese text begins 14 pixels after each native digit.
            # Clear its partial tile too. verify_transfer checks that tile
            # against the untouched digits from before the suffix draw.
            old_left = 30 if kind=="item" else 31+14*count
            diff.paste(0,(min(left,old_left),top,right,top+16))
            counts[text] = len(ink)
    check(diff.getbbox() is None,"Changed reward frame, digits or scenery "+kind)
    return counts


def verify(control,trial,key,*,birch=False):
    """Verify the two menus folders produced by the Willow boss wrapper."""
    from PIL import Image
    a,b = (root/("menus"+key) for root in (control,trial))
    tick = {"6E6":11185,"A16":12412}[key]
    calls = [f"{tick} C2CDDE FD9A5E 0D16 0009 00",f"{tick+1} C2CDE2 FD9A5E 0D16 0009 00"]
    value = None
    if key=="A16":
        calls += ["12439 C2CF4B FD9AA4 0409 000C 02","12441 C2CF4F FD9AA4 0409 000C 02"]
        for folder in (a,b):
            check((folder/"digits.bin").read_bytes()==bytes([7,6]),"Wrong native currency digits")
        value = 76
    else:
        calls += ["11199 C2CEE6 FD9A72 0604 0005 DC","11200 C2CEEA FD9A72 0604 0005 DC"]
    for folder in (a,b):
        check((folder/"rewards.tsv").read_text().splitlines()==calls,"Changed reward timing")

    def pair(name):
        for folder in (a,b):
            with Image.open(folder/(name+".png")) as image:
                yield image.convert("RGB")
    counts = {}
    for kind in ("gain","gold" if value else "item"):
        verify_transfer(a,b,kind)
        counts.update(verify_screen(*pair("gain" if kind=="gain" else "reward"),kind))
    gain = tick+7
    if birch and key=="A16":
        gain += 4
        check((b/"gain-frame.txt").read_text().strip()==str(gain),"Wrong rooftop WP screenshot frame")
    return dict(ink=counts,amount=value,item=220 if key=="6E6" else None,gain=gain,reward=int(calls[-1].split()[0])+12)


AMOUNTS = (8,76,888,8888,58888)


def amounts(root,base,trial,checkpoint=None,*,amounts=AMOUNTS):
    """Replay digit widths from a Maple rooftop checkpoint before the formatter runs."""
    import os
    import subprocess
    import tempfile
    from pathlib import Path
    from . import post_combat
    root.mkdir(parents=True,exist_ok=True)
    fixture = r.TEST/"reward_amounts.lua"
    if checkpoint is None:
        post_combat.replay(root,base,"A16","menus",wrapper=fixture)
        checkpoint = root/"menusA16/amount.mss"
    for name,image in (("control",base[1]),("trial",trial)):
        for amount in amounts:
            folder = root/name/str(amount)
            folder.mkdir(parents=True)
            env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                target = Path(tmp)/"amount.sfc"
                target.write_bytes(image)
                env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_TEST=str(r.TEST),
                           RS_AMOUNT_STATE=str(checkpoint.resolve()),RS_AMOUNT=str(amount))
                with (folder/"run.log").open("w") as log:
                    subprocess.run([r.MESEN,"--testrunner","--timeout=40",target,fixture],env=env,
                                   cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=60)
                check(target.read_bytes()==image,"Changed reward cartridge")
            (folder/"sha256.txt").write_text(r.sha(image)+"\n")
    return verify_amounts(root,base[1],trial,amounts=amounts)


def verify_amounts(root,base,trial,*,amounts=AMOUNTS):
    from PIL import Image
    results = {}
    for amount in amounts:
        digits = bytes(map(int,str(amount)))
        count = len(digits)
        a,b = (root/side/str(amount) for side in ("control","trial"))
        times = []
        for d,image in ((a,base),(b,trial)):
            check((d/"sha256.txt").read_text().strip()==r.sha(image),"Wrong currency cartridge")
            check((d/"digits.bin").read_bytes()==digits,"Wrong displayed amount")
            rows = [row.split() for row in (d/"rewards.tsv").read_text().splitlines()]
            check(len(rows)==4,"Incomplete reward draw trace")
            for row,pc in zip(rows[-2:],("C2CF4B","C2CF4F")):
                check(row[1:]==[pc,"FD9AA4",f"04{5+2*count:02X}",f"{10+count:04X}",f"{count:02X}"],
                      "Unexpected digit layout")
            times.append([int(row[0]) for row in rows[-2:]])
        check(times[0]==times[1],"Currency timing changed")
        verify_transfer(a,b,"gold",count)
        with Image.open(a/"reward.png") as old, Image.open(b/"reward.png") as new:
            verify_screen(old.convert("RGB"),new.convert("RGB"),"gold",count)
        results[amount] = times[1]
    return results
