"""High-resolution equipment category headings on the Roster preview."""
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops

from . import batch, latin, regression as r, shop_prompts as shop
from .remaster import check

GUARD=0x529E0
CODE=0x52AAA
HOOK=0x53411
STATS=0x55939
ACTION=0x16BE8C
TABLE=0x16BDC0
SOURCE=0x3DF8FF
COUNT=38
LABELS=((33,"Arms",94),(35,"Armor",222))


def lettering(text):
    points,width=latin.compose(text,batch.FONT)
    offset=(34-width)//2
    check(width-2<=32,"Equipment heading exceeds two cells")
    return {(x-1+offset,y) for x,y in points}


def pack():
    data=bytearray(COUNT*2)
    for first,text,_ in LABELS:
        for i in range(2):
            struct.pack_into("<H",data,(first+i)*2,TABLE%65536+len(data)+32*i)
        width=latin.compose(text,batch.FONT)[1]
        data.extend(shop.cell_data(text,2,(34-width)//2))
    return bytes(data)


def check_sources(image):
    check(image[0x5340C:0x53421]==bytes.fromhex(
          "A2 FF F8 86 75 A9 FD 85 77 A2 00 00 86 0A A9 26 85 06 20 03 DE"),"Changed second atlas load")
    check(image[0x3DF939:0x3DF942]==bytes.fromhex("21 19 21 B0 21 A2 21 E3 E5"),"Changed equipment glyphs")
    check(image[0x5DCF9:0x5DD01]==bytes.fromhex("BF E3 F8 FD 18 69 43 F9"),"Changed menu index")
    starts=struct.unpack_from("<14H",image,0x3DF8E3)
    refs=image[0x3DF943:0x3DF976]
    check(starts==tuple(range(0,41,4))+(45,48,51) and
          refs[45:]==bytes.fromhex("31 32 1A 33 34 1A") and
          all(refs.count(i)==1 for i in range(0x31,0x35)),"Changed or shared category tile references")
    reader=shop.assemble()
    check(image[shop.CODE:shop.CODE+len(reader)]==reader,"Changed fixed-cell reader")


def edits(image,*,categories=False):
    check_sources(image)
    # PHP, PHX, LDX #table offset, JMP to the fixed-cell reader after its prologue.
    entry=struct.pack("<BBBHBH",0x08,0xDA,0xA2,TABLE-shop.TABLE,0x4C,0xF96C)
    check(image[STATS:STATS+3]==bytes.fromhex("20 00 2E") and
          image[0x3DFA27:0x3DFA2A]==bytes.fromhex("6A BF 5D"),"Changed equipment action")
    stat=bytearray(image[0x16A700:0x16A730])
    check(stat[4:10]==bytes(6),"Occupied equipment action")
    for i in range(3):
        struct.pack_into("<H",stat,4+2*i,ACTION%65536+48+32*i)
    stat.extend(shop.cell_data("Remove",3,0))
    entry+=struct.pack("<BBBHBH",0x08,0xDA,0xA2,ACTION-shop.TABLE,0x4C,0xF96C)
    # The first list leaves $77=FD and $0A=0. Reuse them to test the menu
    # mode without an extra subroutine call on character creation. A7 75
    # reads the first source byte for timing before the stock reader.
    route=bytes.fromhex("A5 00 D0 03 4C E0 29 A9 26 85 06 A7 75")
    guard=bytes.fromhex("20 D4 F9" if categories else "EA EA EA")
    guard+=bytes.fromhex("A9 26 85 06 20 AA 2A 4C 21 34")
    chunks=[(GUARD,guard),(CODE,entry),(TABLE,pack()),(ACTION,bytes(stat))]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==bytes([255])*len(data),"Occupied equipment storage")
    return sorted([*chunks,(HOOK,route),(STATS,struct.pack("<BH",0x20,CODE%65536+8))])


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    checksum=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,checksum^65535,checksum)
    return bytes(result)


def capture(folder,image):
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power state")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"gear.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_BUSINESS=str(r.TEST/"gear_labels.lua"))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=180",target,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=190,check=True)
        check(target.read_bytes()==image,"Changed equipment cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(capture,(root/"control",root/"trial"),(base,image)))


SHOTS=((7960,"party"),(8050,"profile"),(8160,"equipped"),(8220,"second"),(8400,"armor"),
       (8550,"picker"),(8640,"remove"),(8760,"after"))


def expected_buffer(old,areas):
    buf=bytearray(old)
    for first,cells,points in areas:
        start=64*first
        for i in range(start,start+64*cells,2):
            buf[i]=0
        for x,y in points:
            check(0<=x<16*cells and 0<=y<16,"Equipment label overflow")
            i=start+64*(x//16)+32*(y//8)+16*((x%16)//8)+2*(y%8)
            buf[i]|=128>>(x%8)
    return bytes(buf)


def foreground(image,left,top,width,color):
    return {(x,y) for x in range(width) for y in range(32) if image.getpixel((x+left,y+top))==color}


def verify(root,base,image):
    control,trial=root/"control",root/"trial"
    check(image[HOOK:HOOK+7]==bytes.fromhex("A5 00 D0 03 4C E0 29")
          and image[GUARD+7:GUARD+10]==bytes.fromhex("20 AA 2A") and image[STATS:STATS+3]==bytes.fromhex("20 B2 2A"),
          "Missing equipment calls")
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Mismatched equipment cartridge")
    rows=r.read_trace(trial)
    check(rows==r.read_trace(control) and rows[-1]==(8770,"done","8770"),"Changed menu timing or actor route")
    check([(t,v)for t,k,v in rows if k=="screen"]==list(SHOTS),"Missing equipment screens")
    check([v for t,k,v in rows if k=="record"]==["000B 54C2 0003 F595","000C 55C2 0003 F595"],
          "Changed equipment tilemap lookup")
    check([v for t,k,v in rows if k=="draw" and t>7800]==[
        "C53411 FDF8FF 0E40 0000","C53421 FDF8FF 0980 0000",
        "C55939 FDFA23 0018 0000","C5593C FDFA23 0600 0000"],"Changed equipment draw source")
    remove={(x-1,y)for x,y in latin.compose("Remove",batch.FONT)[0]}
    for filename,cells,areas in (("groups.bin",COUNT,[(i,2,lettering(text))for i,text,_ in LABELS]),
                                ("stats.bin",24,[(2,3,remove)])):
        old,new=[(folder/filename).read_bytes()for folder in (control,trial)]
        check(len(old)==cells*64 and new==expected_buffer(old,areas),f"Wrong staging in {filename}")
    for _,key in SHOTS:
        states=[(folder/(key+".bin")).read_bytes() for folder in (control,trial)]
        check(len(states[0])==256 and states[0]==states[1],"Changed gear or inventory in "+key)
        with Image.open(control/(key+".png")) as a,Image.open(trial/(key+".png")) as b:
            check(a.size==b.size==(512,448),"Wrong equipment resolution")
            old,new=a.convert("RGB"),b.convert("RGB")
        diff=ImageChops.difference(old,new)
        if key in ("party","profile"):
            diff.paste((0,0,0),(0,24,100,106))
            diff.paste((0,0,0),(256,50,288,84))
        else:
            areas=[(32,y,32,(8,8,8),lettering(text)) for _,text,y in LABELS]
            if key in ("picker","remove"):
                areas.append((320,302,48,(0,0,255),remove))
            for x,y,width,color,points in areas:
                expected={(i,j*2+dy) for i,j in points for dy in (0,1)}
                # The stock glove blinks over the foot of the r on this row.
                if key in ("picker","remove","armor","after") and y==222 and new.getpixel((60,240))==(49,49,49):
                    check(all(new.getpixel((60,j))==(49,49,49) for j in range(240,246)),"Unexpected glove edge")
                    expected-={(28,j) for j in range(18,24)}
                check(foreground(new,x,y,width,color)==expected,f"Wrong label in {key} at {x},{y}")
                diff.paste((0,0,0),(x,y,x+width,y+32))
            # Ignore only the animated portrait and blinking hand sprites.
            diff.paste((0,0,0),(36,16,98,92))
            for x,y in ((64,94),(64,126),(60,222),(256,46),(256,302)):
                diff.paste((0,0,0),(x,y,x+40,y+40))
        check(diff.getbbox() is None,f"Changed menu outside labels in {key}: {diff.getbbox()}")
    start,end=[(trial/(key+".bin")).read_bytes()for key in ("equipped","after")]
    check((start[0x4B],end[0x4B],start[0xAE:0xB0],end[0xAE:0xB0])==(169,255,b"\xff\x00",b"\xa9\x01"),
          "Silk Shirt was not returned to the first empty bag slot")
    return dict(screens=len(SHOTS),cells=7,removed=169,labels=["Arms","Armor","Remove"])


def gallery(root):
    html=["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Equipment headings</title>
<style>body{background:#10191e;color:#eef4ee;font:17px/1.45 system-ui;max-width:1024px;margin:2em auto;padding:0 1em}
h1,h2{color:#ffdc97}h2{font-size:1.2em}img{width:100%;image-rendering:pixelated;display:block}
small,figcaption{color:#b9d6ca}figure{margin:0}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}
figcaption{padding-bottom:.4em}@media(max-width:560px){section{grid-template-columns:1fr}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · KATARINA</small><h1>Equipment headings</h1>
<p>Both headings fit the original two cells. The blue Remove command uses three cells.
The original blinking hand can momentarily cover the foot of the final r in Armor.</p>"""]
    for shot,title in (("second","Arms and Armor"),("picker","Replacement choices"),("remove","Remove selected"),
                       ("after","Silk Shirt returned to the bag")):
        html.append(f"<h2>{title}</h2><section>")
        for side,label in (("control","Previous labels"),("trial","English labels")):
            data=base64.b64encode((root/side/(shot+".png")).read_bytes()).decode()
            html.append(f'<figure><figcaption>{label}</figcaption><img alt="{title} · {label}" '
                        f'src="data:image/png;base64,{data}"></figure>')
        html.append("</section>")
    html.append("</body></html>")
    (r.WORK/"gear-labels.html").write_text("\n".join(html),encoding="utf-8")


def main():
    from . import roster
    _,base,*_=roster.build()
    image=apply(base)
    root=Path(tempfile.mkdtemp(dir=r.WORK,prefix="gear-labels-"))
    print(root,flush=True)
    replay(root,base,image)
    print(verify(root,base,image))
    gallery(root)


if __name__=="__main__":
    main()
