"""Draw three identified enemy actions in their existing battle panels."""
from contextlib import closing
import sqlite3
import struct

from . import battle_brook, batch, latin, name_entry, regression as r, target_grove
from .remaster import check

HOOK = 0x2CC78
CODE = 0x399F15
REPLACEMENTS = {}
# Source, action number, Japanese text on each platform, Steam text, field and tile strips.
LABELS = {
    0x3788:(148,"凝視","凝視","Gaze",2,0x215E68,0x215EA8),
    0x363E:(115,"巻き付き","まきつき","Windup",4,0x2F33FD,0x2F3BEE),
    0x380A:(161,"ポイゾンスピット","ポイゾンスピッド","Spit Venom",8,0x2E3A00,0x2E3C00),
}


def strips(text,cells):
    n=(latin.compose(text,batch.FONT)[1]+7)//8*16
    tiles=battle_brook.tiles(text,cells,False)
    return tuple(tiles[i+16:i+16+n] for i in (0,len(tiles)//2))


def edits(image):
    check(image[HOOK-4:HOOK+8]==bytes.fromhex("ac fa 86 aa 22 da aa fe a0 00 00 b1"),
          "Unexpected enemy action hook")
    code=name_entry.assemble("action_willow")
    check(len(code)<=235,"Action hook overflow")
    chunks=[(CODE,code)]
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for source,(slot,ja,jp,en,count,a,b) in LABELS.items():
            row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                           "WHERE category='enemy_skills' AND slot=?",(slot,)).fetchone()
            pos=0x3D0000+source
            check(row==(pos,ja,jp,en,image[pos:pos+10]),"Changed enemy action "+en)
            hi,lo=strips(en,count)
            if b==a+len(hi):
                chunks.append((a,hi+lo))
            else:
                chunks.extend(((a,hi),(b,lo)))
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied action tiles")
    return [(HOOK,bytes.fromhex("22 15 9f f9")),*chunks]


def apply(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    checksum=sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,checksum^65535,checksum)
    return bytes(out)


EXPECTED = {
    "6E6":((8714,0x3846),(9464,0x363e)),
    "A16":((9247,0x3788),(9805,0x3828),(10177,0x3616),(10631,0x37a6),
           (11274,0x363e),(11501,0x37a6),(11828,0x380a),(12025,0x28b0)),
}


def verify(control,trial,key,*,actors=False):
    from PIL import Image,ImageChops
    a,b=(root/("menus"+key) for root in (control,trial))
    calls=(a/"actions.tsv").read_text()
    expected=calls
    if key=="6E6" and actors:
        # Gwayne's label precedes Windup. Enter the text call one frame
        # later, still returning at 9465. Check presentation separately.
        check(calls.count("9464 C2CC78 FD363E")==1 and "9465 C2CC7C FD363E" in calls,
              "Missing original Windup draw")
        expected=calls.replace("9464 C2CC78 FD363E","9465 C2CC78 FD363E")
    check(expected==(b/"actions.tsv").read_text(),"Changed action calls or timing in "+key)
    rows=[line.split() for line in calls.splitlines()]
    check(len(rows)==2*len(EXPECTED[key]),"Missing action samples")
    result={}
    for i,(frame,source) in enumerate(EXPECTED[key],1):
        start,end=rows[2*i-2:2*i]
        check(start[:3]==[str(frame),"C2CC78",f"FD{source:04X}"] and end[1]=="C2CC7C"
              and start[2:]==end[2:],"Wrong enemy action")
        name=f"action-{i}"
        before=(a/(name+"-input.bin")).read_bytes()
        check(len(before)==1024 and before==(b/(name+"-input.bin")).read_bytes(),
              "Changed action staging input")
        old,new=(Image.open(side/(name+".png")).convert("RGB") for side in (a,b))
        check(old.size==new.size==(256,224),"Unexpected action image dimensions")
        diff=ImageChops.difference(old,new)
        expected=bytearray((a/(name+"-output.bin")).read_bytes())
        if source in LABELS:
            slot,_,_,text,count,*_=LABELS[source]
            check(start[3:]==["0105",f"{count:04X}","1597",f"{slot:02X}"],"Unexpected command owner")
            expected=bytearray(before)
            for pos,data in zip((64,576),strips(text,count)):
                check(before[pos:pos+len(data)]==bytes.fromhex("005500aa")*(len(data)//4),
                      "Action would overwrite existing tiles")
                expected[pos:pos+len(data)]=data
            border=8 if count==8 else 0
            pixels=target_grove.verify_screen(b,text,count,name,border=border)
            diff.paste(0,(30,7,32+16*count-border,23))
            result[text]=dict(pixels,frame=frame,shot=name)
        check(len(expected)==1024 and expected==(b/(name+"-output.bin")).read_bytes(),
              "Wrong action graphics for "+name)
        if actors and source!=0x28b0:
            # The actor replay separately predicts every pixel in this panel.
            box=(24,167,104 if key=="6E6" else 120,183)
            for side,shot in ((a,old),(b,new)):
                with Image.open(side/f"enemy-{i}.png") as actor:
                    check(actor.convert("RGB").crop(box).tobytes()==shot.crop(box).tobytes(),
                          "Changed actor between draws")
            diff.paste(0,box)
        check(diff.getbbox() is None,f"Changed {key}/{name} outside panels at {diff.getbbox()}")
    return result


def transition(root,parent,trial):
    from . import post_combat
    from concurrent.futures import ThreadPoolExecutor
    def run(pair):
        name,build=pair
        path=root/name
        path.mkdir(parents=True)
        post_combat.replay(path,build,"6E6","menus",wrapper=r.TEST/"willow-windup.lua")
        (path/"sha256.txt").write_text(r.sha(build[1]))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,(("control",parent),("trial",trial))))


def verify_transition(root,parent,trial):
    """Match both full tile strips to the boss recording on every visible frame."""
    banks=(("action-2",0x4200,9468,9503),("enemy-2",0x6a00,9471,9506))
    captures=[]
    for side,build in (("control",parent),("trial",trial)):
        path=root/"video"/side
        check((path/"sha256.txt").read_text()==r.sha(build[1]),"Wrong VRAM probe cartridge")
        folder=path/"menus6E6"
        source=(root/"boss/control" if side=="control" else root/"boss")/"menus6E6"
        for name in ("trace.tsv","actions.tsv","enemy.tsv"):
            check((source/name).read_bytes()==(folder/name).read_bytes(),"VRAM probe changed "+name)
        buffers={}
        for label,start,_,_ in banks:
            name=label+"-output.bin"
            data=(source/name).read_bytes()
            check(len(data)==1024 and (folder/name).read_bytes()==data,"Wrong staging "+name)
            buffers[start]=data
        captures.append((folder,buffers))
    for frame in range(9456,9511):
        normalized=[]
        for path,buffers in captures:
            data=bytearray((path/f"{frame}.bin").read_bytes())
            check(len(data)==65536,"Incomplete Windup VRAM")
            for label,start,first,stop in banks:
                active=first<=frame<stop
                check((data[start:start+1024]==buffers[start])==active,
                      f"Wrong {label} upload at {frame}")
                if active:
                    data[start:start+1024]=bytes(1024)
            normalized.append(data)
        check(normalized[0]==normalized[1],f"VRAM changed outside translated panels at {frame}")
    return dict(frames=55,windup=[9468,9502],gwayne=[9471,9505])
