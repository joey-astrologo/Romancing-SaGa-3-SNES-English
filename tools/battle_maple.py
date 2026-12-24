"""The spoken Doppelslasher technique at battle resolution."""
import struct

from . import batch, battle_brook, battle_cedar, latin, name_entry, regression as r
from .remaster import check

REPLACEMENTS = {}
SKILL = battle_cedar.SKILL
HOOKS = (
    (0x2CBFF,"2285b5fe","22d00fea"),
    (0x2CC1A,"2240e5d9","22800fea"),
    (0x2CD06,"22d0a4fe","22d0fad9"),
)


# The frame path enters three bank-local routines by address. Pin their
# entry points, return instruction and the native coordinate calculation.
ROUTINES = (
    (0x3EA4D0,0x3EA813,"4eb5bdde5108e3144216d5a3a3f3a9496c5c5346caac838ed4da82eb02fbd3db"),
    (0x2CD0F,0x2CD7A,"c98a3c334cbe7c3e434e060574eee11e18621ac967d3f33fed2c7038621f8e05"),
    (0x2BF98,0x2BFC0,"93cf110ec8672c1391fd80615a8074761368903d4c93cd111de8b7ff73338031"),
)


def edits(image):
    for begin,end,digest in ROUTINES:
        check(r.sha(image[begin:end])==digest,"Changed speech frame or actor lookup")
    check(image[0x3D28CE:0x3D28D8]==bytes.fromhex("20d5219521a650505050"),"Changed skill source")
    code = name_entry.assemble("battle_maple")
    root = 0xFAD0-0x0F80
    check(not any(code[128:root]) and len(code)<=root+112,"Battle code overflow")
    spans = [(0x2A0F80,code[:128]),(0x19FAD0,code[root:]),
             (0x19FEC0,battle_brook.tiles(SKILL,5,True))]
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied battle storage")
    for pos,old,new in HOOKS:
        check(image[pos:pos+4]==bytes.fromhex(old),"Unexpected battle hook")
        spans.append((pos,bytes.fromhex(new)))
    return sorted(spans)


def apply(image):
    result = bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)] = data
    digest = sum(result)&65535
    struct.pack_into("<HH",result,0xFFDC,digest^65535,digest)
    return bytes(result)


def verify_buffers(folder):
    # The six-cell window occupies two 512-byte strips starting at $9C00.
    # Include the frame, punctuation space and all untouched bytes.
    strip = bytearray(512)
    strip[0xE0:0x1B0] = b"\x05\x07"*8+b"\x00\xff"*88+b"\xa0\xe0"*8
    expected = strip*2
    check((folder/"speech-input.bin").read_bytes()==expected,"Wrong speech frame")
    tiles = battle_brook.tiles(SKILL,5,True)
    expected[0xF0:0x190],expected[0x2F0:0x390] = tiles[:160],tiles[160:]
    check((folder/"speech-output.bin").read_bytes()==expected,"Unexpected speech staging")


def verify_menu(control,trial):
    check(control.size==trial.size==(256,224) and control.tobytes()==trial.tobytes(),
          "Changed command screen")
    counts = {}
    for top,text in ((31,battle_cedar.BLADE),(47,SKILL)):
        ink,_ = latin.compose(text,batch.FONT)
        edge = {(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
        for color,points in (((222,)*3,ink),((24,)*3,edge)):
            actual = {(x-32,y-top) for x in range(30,136) for y in range(top,top+16)
                      if trial.getpixel((x,y))==color}
            check(actual==points,"Unexpected ink or outline in "+text)
        counts[text] = len(ink)
    return counts


def verify_speech(control,trial):
    check(control.size==trial.size==(256,224),"Changed speech resolution")
    ink,width = latin.compose(SKILL,batch.FONT)
    label = {(x+120+(80-width)//2,y+103) for x,y in ink}
    mark = {(190,y) for y in (*range(106,113),114,115)}
    check(all(control.getpixel(xy)==(24,)*3 for xy in mark),"Changed native punctuation")
    expected = label | {(x+14,y) for x,y in mark}
    # The native bubble grows 14 pixels on its left side. Extend its
    # straight sections and copy the curved corners, leaving every pixel
    # outside the new outline exactly as it appeared in the control.
    screen = control.copy()
    for y in range(98,124):
        start = (122,120,119,118,118,117)[min(5,y-98,123-y)]
        for x in range(start,120 if 103<=y<119 else 136):
            screen.putpixel((x,y),control.getpixel((x+14,y)))
    for y in range(103,119):
        for x in range(120,208):
            value = (24,)*3 if (x,y) in expected else (123,107,90)
            screen.putpixel((x,y),value)
    check(screen.tobytes()==trial.tobytes(),"Changed speech, frame, scenery or actor")
    return len(label)


def verify(control,trial,key):
    """Compare the two boss folders captured with post_combat.capture(...,cedar=True)."""
    from PIL import Image
    a,b = (root/("menus"+key) for root in (control,trial))

    def pair(name):
        for folder in (a,b):
            with Image.open(folder/(name+".png")) as shot:
                yield shot.convert("RGB")

    commands = verify_menu(*pair("menu"))
    verify_buffers(b)
    pixels = verify_speech(*pair("speech"))
    starts = {"6E6":(8397,9147,10140,10647),"A16":(9486,10312,10955)}[key]
    for folder,width,left in ((a,5,20),(b,6,19)):
        calls = [f"{t+delay} {pc} 28CE 0D{offset:02X} {width:04X}" for t in starts
                 for delay,pc,offset in ((0,"C2CC1A",left),(int(key=="A16"),"C2CC1E",20))]
        check((folder/"announcements.tsv").read_text().splitlines()==calls,"Changed Doppelslasher timing")

    def actions(folder):
        rows = (folder/"trace.tsv").read_text().splitlines()
        return [row.split() for row in rows if row.split()[1] in ("action","hp")]
    previous = actions(a)
    check(len(previous)=={"A16":68,"6E6":58}[key] and previous==actions(b),"Changed boss timing or damage")
    return dict(commands=commands,announcements=len(starts),actions=len(previous),spoken=pixels)
