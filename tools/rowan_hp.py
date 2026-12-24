"""Move the equipment digit selector out of Japanese sprite stream 0D."""
from . import regression as r
from .remaster import check

OLD=0x2296BE
NEW=0x2D5F60
CALLER=0x2A4BBB
SIZE=68
REPLACEMENTS={
    OLD:"069d459e3633ecbd8deb42f3d8bbd80e90a83fc50a34b4bf6c645b52944317b6",
    CALLER:"b95ffd1ce932bdfb388594d5bfdab42d999fb1dee1e606c4baab3ffd4140951f",
}
BEFORE=bytes.fromhex("5c be 96 e2")
AFTER=bytes.fromhex("5c 60 5f ed")


def check_original(image):
    for addr,size in ((CALLER,69),(OLD,SIZE)):
        check(r.sha(image[addr:addr+size])==REPLACEMENTS[addr],"Changed HP selector or caller")


def edits(image):
    check_original(image)
    original=r.rom_bytes()[OLD:OLD+SIZE]
    check(original==bytes([255])*SIZE,"Changed Japanese sprite 0D")
    check(image[NEW-1:NEW+SIZE+1]==bytes([255])*(SIZE+2),"Occupied Rowan HP location")
    caller=image[CALLER:CALLER+69]
    check(caller[54:58]==BEFORE and image.count(BEFORE)==1,"Unexpected HP selector jump")
    return [(OLD,original),(CALLER,caller.replace(BEFORE,AFTER)),(NEW,image[OLD:OLD+SIZE])]


def verify(image):
    check(image[OLD:OLD+SIZE]==bytes([255])*SIZE,"Sprite 0D was not restored")
    check(r.sha(image[NEW:NEW+SIZE])==REPLACEMENTS[OLD],"Moved HP selector was modified")
    caller=image[CALLER:CALLER+69]
    check(caller[54:58]==AFTER and r.sha(caller)=="2b2fb12d62e304f56063dd8f1665fc444a428472174e137fb97d07b31b8d8c7c",
          "Changed HP jump after relocation")
    return dict(start="ED5F60",size=SIZE,restored="E296BE",jump="EA4BF1")
