"""Attacking boss names in the lower left panel."""
import struct

from . import batch, latin, name_entry, regression as r, target_cedar
from .remaster import check

HOOK = 0x2C9E2
CODE = 0x3FFB04
REPLACEMENTS = {}
SOURCES = {"6E6":"cdb18583ae505050","A16":"82db8e96e5cb5050"}


def edits(image):
    check(r.sha(image[0x2C9A0:HOOK+5])=="99e313730cf12a17335bc2695e635b9353c4fea474a4d289fa851d36bbfeef3c",
          "Changed attacking actor or draw")
    check(r.sha(image[0x3EAADA:0x3EAB45])=="02dcc956eb017d66dbbad964a51cfeb496438023be3f5fbcb0d471902cfe5e49",
          "Changed native glyph loop")
    check(r.sha(image[0x3EC22F:0x3EC28B])=="3e771887d3194cc57ed51eeec03c54cf01e3b24839898e2cdd397da60d14e80f",
          "Changed native coordinate conversion")
    for key,(slot,_,text,cells,pos,_) in target_cedar.TARGETS.items():
        start=0x3D0A80+8*slot
        check(image[start:start+8]==bytes.fromhex(SOURCES[key]),"Changed boss source")
        tiles=target_cedar.tiles(text,cells)
        check((pos,len(tiles))=={"6E6":(0x2A4E60,352),"A16":(0x21FE20,384)}[key] and
              image[pos:pos+len(tiles)]==tiles,"Changed target tiles")
        if key=="A16":
            check(tiles[176:192]==bytes.fromhex("005500aa")*4,"Missing blank Naga tail")
    code=name_entry.assemble("enemy_willow")
    check(0<len(code)<=252 and image[CODE:CODE+len(code)]==b"\xff"*len(code),"Occupied enemy code")
    return [(HOOK,bytes.fromhex("22 04 FB FF")),(CODE,code)]


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xFFDC,total^65535,total)
    return bytes(result)


# Start frame, command owner and action ID. The Deadly Fumes call crosses
# two frame boundaries. All other observed calls cross one.
TURNS = {
    "6E6": ((8713,0x1597,0xA7),(9463,0x1597,0x73),(9896,0x1597,0x09)),
    "A16": ((9245,0x1597,0x94),(9803,0x15A6,0xA4),(10175,0x1597,0x6F),
            (10629,0x15A6,0x97),(11272,0x1597,0x73),(11499,0x15A6,0x97),
            (11825,0x1597,0xA1)),
}
BUFFERS = {
    "6E6": ("de1aaaaaa2a80443769ac77da5f65408ac841fbed492da3ccd87f81bbda55efb",
            "8d8c50d654d1ffbe97b733f0565e0a8d3856d1168a88df67cb4c7203dcdd375b"),
    "A16": ("658e0a59fb68b91378cd94e85fa09812b343c4b6e079c3926bead82e11e1e537",
            "2f7fb9150e2a1ba91a0f2835cc6a814ea044a57f69a1cfbc9e4a643b77d4188f"),
}


def trace(key):
    slot,_,_,cells,_,_=target_cedar.TARGETS[key]
    return [f"{t+delay} {pc} FD{0xA80+slot*8:04X} 1504 {cells+1:04X} {owner:04X} {action:02X}"
            for t,owner,action in TURNS[key]
            for pc,delay in (("C2C9E2",0),("C2C9E6",1+int(action==0xA4)))]


def verify_screen(old,new,key,index,actions=False):
    from PIL import ImageChops
    _,_,text,cells,_,_=target_cedar.TARGETS[key]
    ink,width=latin.compose(text,batch.FONT)
    edge={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    right=24+16*cells
    check(old.size==new.size==(256,224),"Unexpected enemy screen resolution")
    for color,points in (((222,)*3,ink),((24,)*3,edge)):
        shown={(x-24,y-167) for x in range(24,right) for y in range(167,183)
               if new.getpixel((x,y))==color}
        check(shown==points,"Changed actor name or outline "+text)
    # The third Gwayne panel retains its native red palette.
    panel=(132,0,0) if (key,index)==("6E6",3) else (0,66,99)
    check(all(new.getpixel((x+24,y+167))==panel for x in range(16*cells) for y in range(16)
              if (x+y)%2 and (x,y) not in ink and (x,y) not in edge),"Changed panel shading")
    difference=ImageChops.difference(old,new)
    difference.paste(0,(24,167,right,183))
    if actions:
        # The combined runner validates this region via action_willow.verify.
        difference.paste(0,(30,7,152,23))
    check(difference.getbbox() is None,"Changed screen outside actor panel "+text)
    return dict(name=text,width=width,ink=len(ink),outline=len(edge))


def verify(control,trial,key,*,actions=False):
    """Compare every attacker panel on one assisted boss route."""
    from PIL import Image
    a,b=(root/("menus"+key) for root in (control,trial))
    for folder in (a,b):
        check((folder/"enemy.tsv").read_text().splitlines()==trace(key),"Changed actor calls or timing")
    check((a/"trace.tsv").read_bytes()==(b/"trace.tsv").read_bytes(),"Changed battle events")
    _,_,text,cells,_,_=target_cedar.TARGETS[key]
    data=target_cedar.tiles(text,cells)
    half=len(data)//2
    for i in range(1,len(TURNS[key])+1):
        name=f"enemy-{i}"
        raw=(a/(name+"-input.bin")).read_bytes()
        expected=bytearray((a/(name+"-output.bin")).read_bytes())
        check((r.sha(raw),r.sha(expected))==BUFFERS[key],"Changed actor control buffers")
        check((b/(name+"-input.bin")).read_bytes()==raw,"Changed initial actor tiles")
        for start,offset in ((32,0),(544,half)):
            expected[start:start+half]=data[offset:offset+half]
            if key=="A16":
                expected[start+half:start+half+16]=bytes.fromhex("005500aa")*4
        check((b/(name+"-output.bin")).read_bytes()==expected,"Wrong actor panel staging")
        old,new=(Image.open(p/(name+".png")).convert("RGB") for p in (a,b))
        result=verify_screen(old,new,key,i,actions)
    return dict(result,draws=len(TURNS[key]))


def verify_vram(control,trial):
    """Check Gwayne's first and third turns across 43 end-of-frame VRAM snapshots."""
    a,b=(root/"menus6E6" for root in (control,trial))
    frames=0
    for turn,start,upload,end in ((1,8710,8721,8730),(3,9893,9903,9914)):
        old,new=((p/f"enemy-{turn}-output.bin").read_bytes() for p in (a,b))
        check(len(old)==len(new)==1024 and old!=new,"Missing actor graphics")
        for t in range(start,end+1):
            left,right=((p/f"{t}.bin").read_bytes() for p in (a,b))
            check(len(left)==len(right)==65536,"Missing VRAM")
            check((left[0x6A00:0x6E00]==old)==(t>=upload),"Unexpected Maple actor timing")
            check((right[0x6A00:0x6E00]==new)==(t>=upload),"Unexpected Willow actor timing")
            expected=left if t<upload else left[:0x6A00]+new+left[0x6E00:]
            check(right==expected,"Changed VRAM timing or neighboring graphics on frame "+str(t))
            frames+=1
    return frames
