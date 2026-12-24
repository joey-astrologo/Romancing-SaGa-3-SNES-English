"""Read victory digits from the end of the native decimal buffer."""
import struct

from . import name_entry, regression as r, reward_aspen
from .remaster import check

DIGITS, SINGULAR = 0x3FF761, 0x2F952D
REPLACEMENTS = {
    DIGITS:"1e4cabee6173242dab468678b868ccc6a414061104532061ce1fbd2c0fe73861",
    SINGULAR:"5dd0e0c47bd3dc612b142fe1d7ac49e4356351f8a50a14f0cbba6d1b52040d08",
}


def edits(image):
    old=name_entry.assemble("reward_aspen")
    new=name_entry.assemble("reward_aspen",defines=("RightAligned",))
    labels=image[SINGULAR:SINGULAR+64]
    check(r.sha(labels)==REPLACEMENTS[SINGULAR] and labels[8:12]==bytes.fromhex("afd7097e"),
          "Unexpected singular payment reader")
    check(r.sha(image[DIGITS:DIGITS+138])==REPLACEMENTS[DIGITS] and
          image[DIGITS:DIGITS+138]==old[224:362] and old[:224]==new[:224] and old[352:]==new[352:] and
          new[351]==0 and new[224:352].count(bytes.fromhex("a9d80938e501aa"))==1,
          "Unexpected payment digit reader")
    return [(SINGULAR,labels[:9]+b"\xd8"+labels[10:]),(DIGITS,new[224:362])]


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


def verify(root,base,image):
    check(all(image[k:k+len(data)]==data for k,data in edits(base)),
          "Wrong ordinary reward reader")
    for amount in reward_aspen.AMOUNTS:
        n=len(str(amount))
        for side in ("control","trial"):
            actual=(root/side/str(amount)/"decimal.tsv").read_text().splitlines()
            check(actual==[f"{0x9d9-n:04X} {n} {amount}"],"Changed native decimal pointer")
    return reward_aspen.verify(root,base,image)
