"""Private Ash gate for Squall and Water of Life. No changes to combat mechanics."""
from . import combat_next as spells
from .remaster import check

r=spells.r
ROOT=r.WORK/"ash-spells"
BASE=r.WORK/"ash/base/test.sfc"
CONTROL="5b6124b1efe134b500d01a51476518e237893cacf37fcdb16fba8bd63908170f"
TRIAL="fc79fea6c0971fc65530e4a3dce7e0a74cc95b7c5d10342804cf4d69a278e980"
PARRY=0x3fe6ae
ORIGINAL=0x3fe63d


def reader(image):
    check(r.sha(image[0x3fe600:0x3fe700])==
          "8304872cbb750d633ec33a767d45331864c8dbf6a18949f1ed1ac00938d0223c",
          "Changed command fallback, Parry or reserved space")


def edits(radom):
    """Like combat_next.edits, keep the timing of all lower command IDs."""
    reader(radom)
    patch=dict(spells.edits(radom))
    # The short path already loads the pointer and performs CMP #$2856.
    # Use its flags instead of sending every row through two long jumps.
    # BCS to Parry for >= $2856. Lower pointers keep the original fallthrough.
    branch=0x3fe63b
    check(radom[branch:branch+2]==bytes([0xf0,PARRY-branch-2]),"Changed Parry branch")
    patch[branch]=b"\xb0"
    to_spells=patch.pop(0x3fe634)
    check(to_spells==bytes.fromhex("5c80535b"),"Unexpected spell entry")
    # BNE skips the original Parry routine only on greater pointers.
    # Move the code by two bytes, adjusting the one relative exit to Original.
    routine=bytearray(radom[PARRY:PARRY+35])
    check(routine[5:7]==bytes([0xd0,(ORIGINAL-PARRY-7)&255])
          and routine[-3:]==bytes.fromhex("4c3de6"),"Changed Parry exits")
    routine[6]-=2
    patch[PARRY]=bytes([0xd0,len(routine)])+routine+to_spells
    # The pointer comparison has already run. Jump straight to the common
    # restore, otherwise high pointers would loop back into the spell check.
    block=bytearray(patch[spells.art.CODE])
    check(block[0x32:0x36]==bytes.fromhex("5c38e6ff"),"Unexpected Squall return")
    block[0x33]=ORIGINAL&255
    patch[spells.art.CODE]=bytes(block)
    return sorted(patch.items())


def overlay(image):
    base=spells.CART.read_bytes()
    check(len(image)==len(base),"Expected expanded Ash")
    spells.source(image)
    reader(image)
    out=bytearray(image)
    for pos,data in edits(base):
        end=pos+len(data)
        check(image[pos:end]==base[pos:end],f"Changed Ash spell input at {pos:06x}")
        out[pos:end]=data
    result=spells.parent.pine.join.banner.checksum(out)
    if r.sha(image)==CONTROL:
        check(r.sha(result)==TRIAL,"Changed Ash candidate")
    return result


def capture(root,control=BASE.parent):
    """Recreate the spell follow-up in a fresh directory, one emulator at a time."""
    import shutil
    from . import army_next
    base=(control/"test.sfc").read_bytes()
    check(r.sha(base)==CONTROL,"Expected Ash")
    image=overlay(base)
    root.mkdir(parents=True)
    d=root/"both"
    d.mkdir()
    (d/"test.sfc").write_bytes(image)
    shutil.copytree(control/"control",d/"control")
    army_next.capture(d/"trial",image,candidate=TRIAL)
    spells.replay(root/"proof",base,image)
    spells.bosses(root/"proof",base,image)
    spells.follow(root,image)
    return spells.gallery(root/"proof",base,image,ash=True)


def compare_forest(root,control):
    """Use the immediately preceding Ash image to isolate the spell changes."""
    from . import forest_outcome as forest
    cases=[]
    for i,(_,_,end) in enumerate(forest.forest.EVENTS):
        left,right=[d/"forest"/str(i) for d in (control,root)]
        a,b=forest.record(left,CONTROL,i),forest.record(right,TRIAL,i)
        info=forest.compare(a,b,i)
        info.update(item=i,changed_later=[])
        for frame,key in forest.forest.frames(i,True,None).items():
            if (left/(key+".png")).read_bytes()!=(right/(key+".png")).read_bytes():
                check(key in ("back","roaming","later") and info["roaming"] and frame>=info["roaming"],
                      f"Unexpected change in item {i} at {key}")
                info["changed_later"].append(key)
        cases.append(info)
    forest.check_shift(c["next_delta"] for c in cases)
    return cases


def verify(root=ROOT,control=BASE.parent):
    """Check both spell captures, seven boss calls, the army and all eight items."""
    from . import army_next
    base=(control/"test.sfc").read_bytes()
    check(r.sha(base)==CONTROL,"Expected Ash control")
    image=(root/"both/test.sfc").read_bytes()
    proof=root/"proof"
    panels=spells.verify(proof,base,image,ash=True)
    bosses=spells.verify_bosses(proof,base,image,ash=True)
    army=army_next.verify_pair(root/"both",candidate=TRIAL)
    check((control/"trial/sha256.txt").read_text().strip()==CONTROL,"Unexpected army control")
    for key in ("trace.tsv","battle.tsv"):
        check((control/"trial"/key).read_bytes()==(root/"both/trial"/key).read_bytes(),
              "Changed army "+key)
    return dict(panels=panels,bosses=bosses,army_frames=army["battle_frames"],
                forest=compare_forest(root,control))
