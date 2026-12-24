"""Compact the decimal amount in victory text using the Bold dialogue masks."""
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from . import batch, latin, name_entry, post_combat, regression as r
from . import reward_birch as b, reward_willow as w
from .remaster import check

REPLACEMENTS = {
    0x2FDE20:"dc2e77d4156a0f0d61f309fc9ae596c7916096980b44cceaa5595dc4793c6498",
    0x2F952D:"0c44ead5bc8c483290a121ff38f8bb1fa0f12dc019d0b57d55c09edbbdc8444e",
}


AMOUNTS = (76,1,8,10,11,101,888,1111,8888,11111,12345,58888,60987)
TIMES = (12438,12439,12439,12439,12440)


def edits(image):
    for pos,raw in ((0x2CF4B,"2220deef"),(0x3D9AA4,w.SOURCES[0x3D9AA4])):
        check(image[pos:pos+len(raw)//2]==bytes.fromhex(raw),"Changed victory payment hook")
    for start,end,digest in w.ROUTINES:
        check(r.sha(image[start:end])==digest,"Changed payment formatter")
    plural = w.strips()[6:]
    singular = b.strips()[6:]
    for pos,data in zip((0x16A660,0x3EEF5F,0x2A4DEB,0x2A5373),(*plural,*(s[64:] for s in singular))):
        check(image[pos:pos+len(data)]==data,"Changed payment label")
    for pos,n in ((0x2FDE20,221),(0x2F952D,64)):
        check(r.sha(image[pos:pos+n])==REPLACEMENTS[pos],"Changed Birch reward renderer")
    check(image[0x2DDB00:0x2DDD80]==batch.MASKS[44*64:54*64],"Changed Bold digits")
    code = name_entry.assemble("reward_aspen")
    check(len(code)<=384+140 and not any(code[221:224]) and not any(code[362:384]),"Digit renderer overflow")
    check(list(code[352:362])==[batch.CODES[str(i)]-44 for i in range(10)],"Wrong digit order")
    # The first singular patch now starts at x=72, one tile earlier.
    gold = image[0x2F952D:0x2F956D]
    gold = gold.replace(bytes.fromhex("9fa08a7e"),bytes.fromhex("9f908a7e"))
    gold = gold.replace(bytes.fromhex("9fa08c7e"),bytes.fromhex("9f908c7e"))
    spans = [(0x2FDE20,code[:221]),(0x2F952D,gold),(0x3FF761,code[224:362]),(0x3D6174,code[384:])]
    for pos,data in spans:
        if pos not in REPLACEMENTS:
            check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied digit space")
    return sorted(spans)


def apply(image):
    result = bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)] = data
    digest = sum(result)&65535
    struct.pack_into("<HH",result,0xFFDC,digest^65535,digest)
    return bytes(result)


def layout(amount):
    """Leave a four-pixel space between visible digit and suffix ink."""
    check(type(amount) is int and 1<=amount<=99999,"Invalid victory amount")
    text = str(amount)
    count = len(text)
    suffix = b.GOLD if amount==1 else w.GOLD
    return text,count-1,suffix,8*count


def verify_transfer(control,trial,amount):
    text,left,suffix,offset = layout(amount)
    data = bytearray((control/"reward-before.bin").read_bytes())
    check(len(data)==1024 and data==(trial/"reward-before.bin").read_bytes(),"Changed payment input")
    number = w.text_strips(text,offset,left,speech=False)
    label = w.text_strips(suffix,80,2,speech=False)
    for i,start in enumerate((0x40,0x240)):
        block = number[i]+label[i]
        data[start:start+len(block)] = block
    check(data==(trial/"reward-after.bin").read_bytes(),"Changed payment buffer "+text)


def verify_screen(control,trial,amount):
    from PIL import ImageChops
    check(control.size==trial.size==(256,224),"Wrong victory resolution")
    text,left,suffix,offset = layout(amount)
    ink = set()
    counts = {}
    for value,start in ((text,32+left),(suffix,32+offset+2)):
        points,_ = latin.compose(value,batch.FONT)
        ink.update((start+x,31+y) for x,y in points)
        counts[value] = len(points)
    outline = {(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    right = 80+w.placements("gold",len(text))[0][0]//2
    for shade,want in ((222,ink),(24,outline)):
        seen = {(x,y) for x in range(32,right) for y in range(31,47)
                if trial.getpixel((x,y))==(shade,)*3}
        check(seen==want,"Missing or extra payment pixels "+text)
    diff = ImageChops.difference(control,trial)
    diff.paste(0,(32,31,right,47))
    check(diff.getbbox() is None,"Changed payment surroundings "+text)
    return counts


def verify_boss(control,trial,amount=76):
    """Pair of menusA16 directories, or one pair of width fixtures."""
    from PIL import Image
    text,_,_,_ = layout(amount)
    count = len(text)
    tick = TIMES[count-1]
    entries = [f"{tick+i} C2CF{pc} FD9AA4 04{5+2*count:02X} {10+count:04X} {count:02X}"
               for i,pc in ((0,"4B"),(2,"4F"))]
    for folder in (control,trial):
        check((folder/"digits.bin").read_bytes()==bytes(map(int,text)),"Wrong decimal amount")
        check((folder/"rewards.tsv").read_text().splitlines()[-2:]==entries,"Changed payment timing")
    verify_transfer(control,trial,amount)
    with Image.open(control/"reward.png") as old,Image.open(trial/"reward.png") as new:
        counts = verify_screen(old.convert("RGB"),new.convert("RGB"),amount)
    return dict(amount=amount,draw=tick,end=tick+2,shot=tick+14,ink=counts)


def replay(root,parent,trial,checkpoint=None,*,amounts=AMOUNTS,right_aligned=False):
    """Replay ordinary 76 and substituted widths from a Birch victory checkpoint."""
    root = root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    fixture = r.TEST/"reward_aspen.lua"
    if checkpoint is None:
        post_combat.replay(root,parent,"A16","menus",wrapper=fixture)
        checkpoint = root/"menusA16/amount.mss"
    for amount in amounts:
        text,_,_,_ = layout(amount)
        for side,image in (("control",parent[1]),("trial",trial)):
            folder = root/side/text
            folder.mkdir(parents=True)
            env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                target = Path(tmp)/"amount.sfc"
                target.write_bytes(image)
                env.update(HOME=tmp,RS_OUT=str(folder),RS_TEST=str(r.TEST),
                           RS_AMOUNT_STATE=str(checkpoint.resolve()),RS_AMOUNT=text)
                if right_aligned:
                    env["RS_RIGHT_ALIGNED"]="1"
                with (folder/"run.log").open("w") as log:
                    subprocess.run([r.MESEN,"--testrunner","--timeout=40",target,fixture],env=env,
                                   cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=60)
                check(target.read_bytes()==image,"Changed payment cartridge")
            (folder/"sha256.txt").write_text(r.sha(image)+"\n")
    return verify(root,parent[1],trial,amounts=amounts)


def verify(root,base,trial,*,amounts=AMOUNTS):
    results = {}
    for amount in amounts:
        a,d = (root/side/str(amount) for side in ("control","trial"))
        for folder,image in ((a,base),(d,trial)):
            check((folder/"sha256.txt").read_text().strip()==r.sha(image),"Wrong payment cartridge")
        old,new = ((folder/"formatter.tsv").read_text() for folder in (a,d))
        check(old==new,"Payment registers or wallet changed")
        rows = [row.split() for row in new.splitlines()]
        check([row[0] for row in rows]==["start","amount","draw","return","end"],"Missing payment sample")
        check([row[-3:] for row in rows]==[["100","0","0"]]+[["176","0","0"]]*4,
              "Changed wallet or bank deposit")
        check(rows[2][2:]==rows[3][2:] and rows[2][3:5]==["0900","7E"],"Changed payment CPU state")
        results[amount] = verify_boss(a,d,amount)
    return results
