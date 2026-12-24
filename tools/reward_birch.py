"""Extend the Willow victory renderer using small patches to its Bold strips."""
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from . import batch, latin, name_entry, post_combat, regression as r, reward_willow as w
from .remaster import check

REPLACEMENTS = {
    0x18DB70:"1a3ab74f299bb73aa9cb8132b838f18059ce7ddac0c7a6866614d9470c406db5",
    0x18DE70:"42dc2565a1e82667d075a5d3360499f26d92fb31b907e3dd664c7ec55f8d9cc2",
    0x2FDE20:"ef214f4cf8ac8fc0ed43d24fa8d8bfdbe3e89b13a524c7b1370b8451078477fc",
}
PLURALS = (2,10,11,101,1111,11111)
GAIN = "MP Increased!"
GOLD = "aurum gained."
ITEM = "Fish Scale!"
LEFT = batch.width(w.ITEM[1])-batch.width(ITEM)
MASKS = (0x2F5F00,0x2F5C0A,0x23F94C,0x2FF84B,0x3AFCCD,0x19EF40,0x16A660,0x3EEF5F)
SOURCES = {0x3D0958:"227e22cd50505050",**w.SOURCES,**dict(w.HOOKS)}
ROUTINES = (
    (0x2CDC2,0x2CDDE,"28d71ce580688ad9db8cc88f77dc84221f142bf84d06e5049bf4b030561f7600"),
    (0x2CE7A,0x2CEE6,"cdd28a4b1116639fd47430e41a30fa992f83bed10ca56698fb2877f3aa7694be"),
    *w.ROUTINES,
)


def strips():
    gain = w.text_strips(GAIN,120,(120-batch.width(GAIN))//2,speech=True)
    coins = w.text_strips(GOLD,80,2,speech=False)
    item = w.text_strips(ITEM,80,LEFT,speech=False)
    old = w.strips()
    return (*gain,*old[2:4],*(a[:16]+b for a,b in zip(old[4:6],item)),*coins)


def edits(image):
    for pos,raw in SOURCES.items():
        check(image[pos:pos+len(raw)//2]==bytes.fromhex(raw),"Changed reward source")
    for start,end,digest in ROUTINES:
        check(r.sha(image[start:end])==digest,"Changed reward rendering")
    for pos,row in zip(MASKS,w.strips()):
        check(image[pos:pos+len(row)]==row,"Changed Willow reward strips")
    for pos,n in ((0x18DB70,144),(0x18DE70,91),(0x2FDE20,221)):
        check(r.sha(image[pos:pos+n])==REPLACEMENTS[pos],"Changed Willow reward handler")
    code = name_entry.assemble("reward_birch")
    check(len(code)==208+128 and code[143]==0 and code[207]==0,"Reward overflow")
    # Replace the normal return only. The native fallback never reaches it.
    gold = image[0x2FDE20:0x2FDEFD]
    end = bytes.fromhex("7a fa 68 28 6b")
    check(gold.count(end)==1,"Unexpected Willow gold epilogue")
    gold = gold.replace(end,bytes.fromhex("5c 2d 95 ef ea"))
    spans = [(0x18DB70,code[:144]),(0x18DE70,code[208:299]),(0x18DECB,code[299:]),
             (0x2FDE20,gold),(0x2F952D,code[144:208])]
    old,new = w.strips(),strips()
    chunks = []
    for index,start,stop in ((0,32,64),(1,32,64),(4,16,96),(5,16,96),(6,64,160),(7,64,160)):
        a,b = old[index],new[index]
        check(a[:start]+b[start:stop]+a[stop:]==b,"Reward no longer fits tile patch")
        chunks.append(b[start:stop])
    spans.append((0x2F2862,b"".join(chunks[:2])))
    spans.extend(zip((0x2E3700,0x2F1B85,0x2A4DEB,0x2A5373),chunks[2:]))
    for pos,data in spans:
        if pos not in REPLACEMENTS:
            check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied reward extension")
    return sorted(spans)


def apply(image):
    result = bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)] = data
    digest = sum(result)&65535
    struct.pack_into("<HH",result,0xFFDC,digest^65535,digest)
    return bytes(result)


def replay(root,base,trial,checkpoints=None):
    """Run matched display substitutions on both cartridges after the fights."""
    root = root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    fixture = r.TEST/"reward_birch.lua"
    if checkpoints is None:
        checkpoints = root/"checkpoints"
        checkpoints.mkdir()
        post_combat.capture(checkpoints,base,("menus",),wrapper=fixture)
    for key in post_combat.SCENES:
        checkpoint = (checkpoints/("menus"+key)/"start.mss").resolve()
        for side,image in (("control",base[1]),("trial",trial)):
            folder = root/side/key
            folder.mkdir(parents=True)
            env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                target = Path(tmp)/"reward.sfc"
                target.write_bytes(image)
                env.update(HOME=tmp,RS_OUT=str(folder),RS_TEST=str(r.TEST),
                           RS_REWARD_STATE=str(checkpoint),RS_SCENE=key)
                with (folder/"run.log").open("w") as log:
                    subprocess.run([r.MESEN,"--testrunner","--timeout=40",target,fixture],env=env,
                                   cwd=tmp,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=60)
                check(target.read_bytes()==image,"Changed reward cartridge")
            (folder/"sha256.txt").write_text(r.sha(image)+"\n")
    return verify(root,base[1],trial)


def verify_transfer(control,trial,kind):
    name = "gain" if kind=="gain" else "reward"
    data = bytearray((control/(name+"-before.bin")).read_bytes())
    check(len(data)==(2048 if kind=="item" else 1024)
          and data==(trial/(name+"-before.bin")).read_bytes(),"Different reward inputs")
    masks = strips()
    for pos,i in w.placements(kind,1):
        data[pos:pos+len(masks[i])] = masks[i]
    check(data==(trial/(name+"-after.bin")).read_bytes(),"Changed reward staging "+kind)


def verify_screen(control,trial,kind):
    from PIL import ImageChops
    check(control.size==trial.size==(256,224),"Wrong screen size")
    diff = ImageChops.difference(control,trial)
    counts = {}
    if kind=="gain":
        ink,width = latin.compose(GAIN,batch.FONT)
        expected = {(112+(120-width)//2+x,103+y) for x,y in ink}
        for x in range(112,232):
            for y in range(103,119):
                color = (24,)*3 if (x,y) in expected else (123,107,90)
                check(trial.getpixel((x,y))==color,"Unexpected MP bubble")
        diff.paste(0,(112,103,232,119))
        counts[GAIN] = len(ink)
    else:
        rows = ((w.ITEM[0],32,31,32),(ITEM,32,47,32+LEFT)) if kind=="item" else ((GOLD,48,31,50),)
        for text,left,top,start in rows:
            ink,_ = latin.compose(text,batch.FONT)
            outline = {(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
            for shade,want in ((222,ink),(24,outline)):
                seen = {(x-start,y-top) for y in range(top,top+16) for x in range(left,left+80)
                        if trial.getpixel((x,y))==(shade,)*3}
                check(seen==want,"Changed reward ink or outline "+text)
            diff.paste(0,(30 if kind=="item" else 80,top,left+80,top+16))
            counts[text] = len(ink)
    check(diff.getbbox() is None,"Changed frame outside "+kind)
    return counts


def verify(root,base,trial):
    """Check the paired post-victory display fixtures, independent of combat."""
    from PIL import Image
    results = {}
    for key,tick in (("6E6",11185),("A16",12412)):
        a,b = (root/side/key for side in ("control","trial"))
        calls = [f"{tick} C2CDDE FD9A5E 0D16 0009 01",f"{tick+1} C2CDE2 FD9A5E 0D16 0009 01"]
        if key=="A16":
            calls += ["12438 C2CF4B FD9AA4 0407 000B 01","12440 C2CF4F FD9AA4 0407 000B 01"]
            for d in (a,b):
                check((d/"digits.bin").read_bytes()==b"\x01","Wrong native digits")
            w.verify_transfer(a,a,"gold",1)
        else:
            calls += ["11199 C2CEE6 FD9A72 0604 0005 DB","11200 C2CEEA FD9A72 0604 0005 DB"]
        for d,image in ((a,base),(b,trial)):
            check((d/"sha256.txt").read_text().strip()==r.sha(image),"Wrong cartridge")
            check((d/"rewards.tsv").read_text().splitlines()==calls,"Reward timing or selector changed")
        counts = {}
        for kind in ("gain","gold" if key=="A16" else "item"):
            verify_transfer(a,b,kind)
            name = "gain.png" if kind=="gain" else "reward.png"
            with Image.open(a/name) as old,Image.open(b/name) as new:
                counts.update(verify_screen(old.convert("RGB"),new.convert("RGB"),kind))
        results[key] = dict(ink=counts,gain=tick+7,reward=int(calls[-1].split()[0])+12)
    return results
