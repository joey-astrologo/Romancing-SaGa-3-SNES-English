"""Character creation confirmation in the existing 17-cell field."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import tempfile

from PIL import ImageChops
from . import batch, latin, status_panel
from . import regression as r, shop_prompts as shop
from .remaster import check

CALL=0x5973D
STUB=0x52A12
TABLE=0x16BF20
DATA=0x16AD20
SOURCE=0x3DFBCF
POINTER=0x3DF976+2*0x2A
LABELS=((0,9,"Are you sure?",35),(12,2,"Yes",2),(14,3,"No",3))


def pack():
    table=bytearray(34)
    first,second=bytearray(),bytearray()
    cells={}
    for start,n,text,offset in LABELS:
        row=shop.cell_data(text,n,offset)
        for i in range(n):
            glyph=bytes(row[32*i:32*(i+1)])
            if glyph not in cells:
                if len(first)<224:
                    cells[glyph]=DATA%65536+len(first)
                    first.extend(glyph)
                else:
                    cells[glyph]=TABLE%65536+len(table)+len(second)
                    second.extend(glyph)
            struct.pack_into("<H",table,2*(start+i),cells[glyph])
    check(len(table)+len(second)<=224,"Prompt graphics overflow")
    return [(DATA,bytes(first)),(TABLE,bytes(table+second))]


def edits(image):
    source=image[SOURCE:SOURCE+17]
    check(source==bytes.fromhex("5A 79 C5 52 52 C5 5D 56 EB 50 50 50 6A 52 52 52 54"),
          "Changed confirmation source")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT ja,en FROM strings WHERE category='system' AND id IN (808,1252,1253) "
                        "ORDER BY id").fetchall()
        glyphs=dict(db.execute("SELECT code,glyph FROM glyphs WHERE length(code)=2"))
    local="".join(glyphs.get(f"{byte:02X}","") for byte in source)
    check(len(local)==17 and rows==[(local[start:start+n],text) for start,n,text,_ in LABELS],
          "Unmatched remaster confirmation")
    check(0x3DFA08+struct.unpack_from("<H",image,POINTER)[0]==SOURCE,"Changed prompt pointer")
    check(image[0x59721:CALL+6]==bytes.fromhex(
          "A9 2A 20 03 DD C2 20 A9 C0 12 8D 24 2B A9 40 04 8D 26 2B "
          "A9 11 00 85 06 64 0A E2 20 20 03 DE 20 55 F9"),
          "Changed creation reader")
    code=shop.assemble()
    check(image[shop.CODE:shop.CODE+len(code)]==code,"Changed fixed reader")
    # Save flags and X, then compensate for the quicker reader before the
    # native vblank wait. Check Khalid's exit and the tavern on Snes9x.
    stub=bytes.fromhex("08 DA A2 C3 00 CA D0 FD")+struct.pack("<BHBH",0xa2,TABLE-shop.TABLE,0x4c,0xF96C)
    chunks=[(STUB,stub),*pack()]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied prompt storage {pos:06X}")
    return sorted([*chunks,(CALL,struct.pack("<BH",0x20,STUB%65536))])


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


# Route order on the selection screen. The ninth case picks No as Katarina.
ACTORS=(0,3,5,4,2,1,6,7,7)
ROUTES=("Julian","Thomas","Mikhail","Khalid","Sarah","Ellen","Monika","Katarina","decline")
SCENES=((832,"846"),(832,"846"),(817,"844"),(819,"847"),
        (832,"846"),(832,"846"),(815,"840"),(813,"840"))


def capture(folder,image,route):
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power fixture")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"creation.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_CREATION=str(route),
                   RS_BUSINESS=str(r.TEST/"creation_labels.lua"))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=90",target,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=100,check=True)
        check(target.read_bytes()==image,"Changed creation cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    for side in ("control","trial"):
        (root/side).mkdir()
    with ThreadPoolExecutor(2) as pool:
        tasks=[pool.submit(capture,root/side/key,cart,i)
               for i,key in enumerate(ROUTES) for side,cart in (("control",base),("trial",image))]
        for task in tasks:
            task.result()


def expected_buffer():
    data=bytearray(17*64)
    for first,n,text,offset in LABELS:
        for x,y in latin.compose(text,batch.FONT)[0]:
            x+=offset-1
            check(0<=x<16*n and 0<=y<16,"Clipped confirmation")
            pos=64*(first+x//16)+32*(y//8)+16*((x%16)//8)+2*(y%8)
            data[pos] |= 128>>(x%8)
    return bytes(data)


def compare(old,new,key):
    diff=ImageChops.difference(old,new)
    if key in ("profile","no"):
        for (first,n,text,offset),(left,top) in zip(LABELS,((64,222),(80,254),(144,254))):
            colour=(0,0,255) if first==(12 if key=="profile" else 14) else (8,8,8)
            actual={(x,y) for x in range(n*16) for y in range(32)
                    if new.getpixel((left+x,top+y))==colour}
            expected={(x+offset-1,2*y+dy) for x,y in latin.compose(text,batch.FONT)[0] for dy in (0,1)}
            check(actual==expected,f"Changed {text} at {key}")
            diff.paste((0,0,0),(left,top,left+n*16,top+32))
    check(diff.getbbox() is None,f"Changed pixels beyond the prompt at {key}: {diff.getbbox()}")


def verify(root,base,image):
    check(apply(base)==image,"Expected isolated confirmation changes")
    for i,key in enumerate(ROUTES):
        a,b=(root/side/key for side in ("control","trial"))
        screens=[(745,"profile")]+([(765,"no"),(840,"roster")] if key=="decline" else [])
        actor=ACTORS[i]
        for side,cart in ((a,base),(b,image)):
            check((side/"image.sha256").read_text().strip()==r.sha(cart),"Changed creation cartridge")
            profile=(side/"profile.bin").read_bytes()
            src=0x3D1480+8*actor
            check(len(profile)==256 and profile[0]==actor and profile[128:136]==cart[src:src+8],
                  f"Wrong hero or default name at {key}")
            rows=r.read_trace(side)
            check(rows[:2]==[(0,"sram","8192"),(727,"list","FDFBCF 11 12C0 0440")] and
                  rows[-1]==(850,"done","850"),"Changed creation route")
            check([(t,v) for t,k,v in rows if k=="screen"]==screens,"Missing creation screens")
            check([(t,v) for t,k,v in rows if k=="seed"]==([] if key=="decline" else [(770,"4F")]),
                  "Unexpected horizontal counter sample")
            scenes=[(t,v)for t,k,v in rows if k=="scene"]
            check(scenes==([] if key=="decline" else [(771,"800"),SCENES[i]]),"Unexpected intro scene")
        left,right=r.read_trace(a),r.read_trace(b)
        for rows in (left,right):
            check(rows[3][:2]==(728,"clock") and rows[3][2].startswith("C59743 "),"Missing wait return")
        check(abs(int(left[3][2].split()[1])-int(right[3][2].split()[1]))<=20,
              "Confirmation wait changed by more than 20 master clocks")
        check(left[:3]+left[4:]==right[:3]+right[4:],f"Changed event timing at {key}")
        check((b/"buffer.bin").read_bytes()==expected_buffer(),"Incorrect confirmation buffer")
        for _,shot in screens:
            check((a/(shot+".bin")).read_bytes()==(b/(shot+".bin")).read_bytes(),"Player bytes changed")
            compare(status_panel.screenshot(a,shot),status_panel.screenshot(b,shot),shot)
    return dict(heroes=8,decline=True,screens=11,labels=len(LABELS))


def snes9x(root,base,image):
    """Independent checks for startup timing. Use the same core on both sides."""
    from . import camp_khalid

    for side,cart in (("before",base),("after",image)):
        directory=root/side
        directory.mkdir()
        r.launch_core(directory,cart,"snes9x",r.fills()["FF"],"ride")
        exit_row=camp_khalid.probe(cart)
        (directory/"khalid.txt").write_text(exit_row+"\n")
        check(exit_row=="9559 84E 250 712 39 FC2418 24B3 1","Khalid missed forest exit")
    check((root/"before/tavern.png").read_bytes()==(root/"after/tavern.png").read_bytes(),
          "Changed Snes9x tavern frame")


def main():
    from . import atlas_build

    base=atlas_build.build()[1]
    image=apply(base)
    root=Path(tempfile.mkdtemp(prefix="creation-",dir=r.WORK))
    print(root,r.sha(image),flush=True)
    replay(root,base,image)
    result=verify(root,base,image)
    snes9x(root,base,image)
    print("PASS",result)


if __name__=="__main__":
    main()
