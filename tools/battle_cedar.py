"""Bold Dragon Scale Blade and Doppelslasher for the assisted boss fights."""
import struct

from . import batch, battle_brook, latin, name_entry
from .remaster import check

REPLACEMENTS = {}
BLADE = "Dragon Scale Blade"
SKILL = "Doppelslasher"
HOOKS = (
    (0x2380F,"2240e1ff","22e00eea"),
    (0x2384B,"2200e1ff","22a2fad9"),
)


def panel(text):
    # The right edge occupies the last eight pixels of the seven-cell field.
    check(batch.width(text)<=104,"Clipped command")
    data = battle_brook.tiles(text,7,False)
    return data[:224]+data[240:464]


def edits(image):
    check(image[0x3D0308:0x3D0310]==bytes.fromhex("215a22cd6921a650"),"Changed blade source")
    check(image[0x3D28CE:0x3D28D8]==bytes.fromhex("20d5219521a650505050"),"Changed skill source")
    code = name_entry.assemble("battle_cedar")
    root = 0xFAA2-0x0EE0
    check(not any(code[160:root]) and len(code)<=root+158,"Battle code overflow")
    spans = [(0x2A0EE0,code[:160]),(0x19FAA2,code[root:]),(0x19FB40,panel(BLADE)),
             (0x19FD00,panel(SKILL))]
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


def verify_menu(control,trial):
    from PIL import ImageChops
    check(control.size==trial.size==(256,224),"Unexpected battle resolution")
    counts = {}
    for text,top in ((BLADE,31),(SKILL,47)):
        ink,_ = latin.compose(text,batch.FONT)
        edge = {(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
        for color,points in (((222,)*3,ink),((24,)*3,edge)):
            actual = {(x-32,y-top) for x in range(30,136) for y in range(top,top+16)
                      if trial.getpixel((x,y))==color}
            check(actual==points,"Unexpected ink or outline in "+text)
        counts[text] = len(ink)
    diff = ImageChops.difference(control,trial)
    # The native frame reserves 40 additional pixels for the wider list.
    # Check its right rail and the two horizontal bars including the join.
    check(trial.crop((136,31,142,63)).tobytes()==control.crop((96,31,102,63)).tobytes(),
          "Changed right rail")
    for y in (27,63):
        for x in range(30,136):
            src = min(x,95)
            for dy in range(4):
                check(control.getpixel((src,y+dy))==trial.getpixel((x,y+dy)),"Changed horizontal bar")
    diff.paste(0,(30,27,142,67))
    check(diff.getbbox() is None,"Changed battle frame, header, WP, cursor or scenery")
    return counts


def verify(control,trial,key):
    """Check two directories produced by post_combat.capture(..., ['menus'], cedar=True)."""
    from PIL import Image

    def image(folder,name):
        with Image.open(folder/(name+".png")) as shot:
            return shot.convert("RGB")

    a,b = (root/("menus"+key) for root in (control,trial))
    result = verify_menu(image(a,"menu"),image(b,"menu"))
    for filename in ("speech-input.bin","speech-output.bin"):
        data = (a/filename).read_bytes()
        check(len(data)==1024 and data==(b/filename).read_bytes(),"Changed announcement staging")
    check(image(a,"speech").tobytes()==image(b,"speech").tobytes(),"Changed announcement")
    starts = {"6E6":(8397,9147,10140,10647),"A16":(9486,10312,10955)}[key]
    calls = [f"{t+delay} {pc} 28CE 0D14 0005" for t in starts
             for delay,pc in ((0,"C2CC1A"),(int(key=="A16"),"C2CC1E"))]
    for d in (a,b):
        check((d/"announcements.tsv").read_text().splitlines()==calls,"Changed Doppelslasher timing")
    def actions(folder):
        rows = (folder/"trace.tsv").read_text().splitlines()
        return [row.split() for row in rows if row.split()[1] in ("action","hp")]
    previous = actions(a)
    check(previous and previous==actions(b),"Changed boss battle timing or outcome")
    return dict(commands=result,announcements=len(starts),actions=len(previous))
