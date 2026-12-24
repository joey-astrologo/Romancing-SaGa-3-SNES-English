"""Draw the solo HP increase with two new tiles in each of the WP strips."""
from . import batch, latin, name_entry, regression as r, reward_willow
from .remaster import check

LABEL = "HP Increased!"
HOOK, ROUTINE, DATA = 0x2CD9E, 0x3DA88C, 0x2FDFC0


def strips():
    return reward_willow.text_strips(LABEL,104,(104-batch.width(LABEL))//2,speech=True)


def edits(image):
    check(r.sha(image[0x2CD7A:0x2CDB7])=="0e1b0d8bb1b24d65ef0917c941c78527ad4fcca0c13c13bc5763af323c513fe3"
          and image[0x3D9A10:0x3D9A14]==bytes.fromhex("230a230c")
          and image[0x3D9A5E:0x3D9A63]==bytes.fromhex("b882b7e1ea"),"Changed HP message")
    data = bytearray()
    for start,old,new in zip((0x2F5F00,0x2F5C0A),reward_willow.strips(),strips()):
        check(image[start:start+240]==old and old[16:32]+new[16:48]+old[64:224]==new,
              "Changed shared WP lettering")
        data.extend(new[16:48])
    code = name_entry.assemble("aspen_hp")
    check(len(code)<=116 and len(data)==64,"HP extension overflow")
    for pos,blob in ((ROUTINE,code),(DATA,data)):
        check(image[pos:pos+len(blob)]==b"\xff"*len(blob),"Occupied HP space")
    return [(HOOK,bytes.fromhex("22 8c a8 fd")),(ROUTINE,code),(DATA,bytes(data))]
