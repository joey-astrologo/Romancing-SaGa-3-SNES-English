"""English party details using only the local actor panel's draws."""
from contextlib import closing
from pathlib import Path
import sqlite3
import struct
import tempfile
import subprocess
import os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageChops
from . import name_entry, regression as r, shop_prompts, latin, batch
from .remaster import check

CALLS=(0x53C06,0x53C76)
SHIM=0x52E45
CODE=0x3D9CB0
TABLE=0x3D9E00
DATA=0x3D7290
LAYOUT=0x3D7750
SEX=("M","F","?")
FIELDS=((17,4,4,"Phys DEF"),(24,4,4,"Mag DEF"),(26,2,3,"Sex"),(18,8,3,"Tech"),(18,10,3,"Spell"))+tuple(
    (17,12+2*i,3,text)for i,text in enumerate(("Strength","Dex","Agility","Stamina","Magic","Will","Charm")))


def titles(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("SELECT slot,raw,decoded,archive_ja,archive_en FROM slots WHERE category='titles' ORDER BY slot").fetchall()
    check(len(rows)==28 and image[0x3D1C80:0x3D1D98]==b"".join(row[1] for row in rows),"Changed titles")
    check(all(slot==i and en and decoded==ja for i,(slot,_,decoded,ja,en) in enumerate(rows)),
          "Unmatched title")
    return tuple(row[4] for row in rows)


def pack(names):
    check(len(names)==28 and all(names),"Missing status title")
    table=bytearray(292)
    a,b=bytearray(),bytearray()
    known={}
    for i,text in enumerate((*names,*SEX)):
        offset=i*10 if i<28 else 280+4*(i-28)
        width=latin.compose(text,batch.FONT)[1]
        n=(width+13)//16
        check(n<=(8 if i<28 else 2),"Title clipped")
        if text not in known:
            payload=shop_prompts.cell_data(text,n,0)
            dest,addr=(a,0x9F30) if len(a)+len(payload)<=0x8d0 else (b,0xB830)
            known[text]=(addr+len(dest),len(payload))
            dest.extend(payload)
        struct.pack_into("<HH",table,offset,*known[text])
    check(len(b)<=0x7d0,"Panel title overflow")
    tiles,layout=bytearray(),bytearray()
    for x,y,n,text in FIELDS:
        layout.extend((x,y,n))
        for i in range(n):
            layout.extend(struct.pack("<H",0x228+len(tiles)//8+4*i))
        tiles.extend(shop_prompts.cell_data(text,n,0))
    layout.append(255)
    check(len(tiles)==1216 and len(layout)<=176,"Panel map overflow")
    return [(TABLE,bytes(table)),(0x3D9F30,bytes(a)),(0x3DB830,bytes(b)),(DATA,bytes(tiles)),(LAYOUT,bytes(layout))]


def edits(image):
    for addr,signature in ((0x5D209,"08 E2 20 20 55 F9 C2 20 A5 06 48"),
                           (0x5D84E,"08 5A DA E2 20 A0 00 20 84 3C"),
                           (0x5F955,"A5 05 F0 FC 64 05 60")):
        check(image[addr:addr+len(bytes.fromhex(signature))]==bytes.fromhex(signature),"Changed panel reader")
    code=name_entry.assemble("status_panel")
    check(len(code)<=TABLE-CODE and code[0x90:0x92]==bytes.fromhex("C2 20"),"Status code overflow")
    # Save the chosen party index across the original draw and wait for DMA.
    # Prepare returns carry clear on unsupported title IDs. Otherwise queue
    # the combined graphics and tilemap with the game's own uploader.
    shim=bytes.fromhex("08 E2 20 A5 06 48 20 09 D2 20 55 F9 68 DA 5A 22 40 9D FD 90 12 "
                       "20 55 F9 A2 00 0C 8E 26 2B A2 00 10 8E 24 2B 20 4E D8 7A FA 28 60")
    check(len(shim)<=59,"Status mode dispatch overflow")
    chunks=[(CODE,code),(SHIM,shim),*pack(titles(image))]
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==bytes([255])*len(data),f"Occupied panel storage {pos:06X}")
    for pos in CALLS:
        check(image[pos:pos+3]==bytes.fromhex("20 09 D2"),"Changed panel title call")
        chunks.append((pos,bytes.fromhex("20 45 2E")))
    return sorted(chunks)


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


def capture(folder,image,case=None):
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed reset fixture")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"panel.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_BUSINESS=str(r.TEST/"status_panel.lua"))
        script="opening.lua"
        if case is not None:
            env.update(RS_PANEL_STATE=str(folder.parent/"trial/room.mss"),RS_PANEL_TITLE=str(case))
            script="status_panel_case.lua"
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=180",target,r.TEST/script],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=190,check=True)
        check(target.read_bytes()==image,"Changed status cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(capture,(root/"control",root/"trial"),(base,image)))
        list(pool.map(lambda i:capture(root/f"title-{i:02}",image,i),range(28)))


SCREENS=((745,"profile"),(7960,"menu"),(8050,"panel"),(8140,"back"),(8230,"again"),(8340,"equipment"))


def tiles(text,cells):
    """Build both SNES bitplanes directly from Bold, including unused columns."""
    data=bytearray(cells*64)
    for x,y in latin.compose(text,batch.FONT)[0]:
        x-=1
        check(0<=x<16*cells and 0<=y<16,"Status label clipped")
        data[64*(x//16)+32*(y//8)+16*((x%16)//8)+2*(y%8)] |= 128>>(x%8)
    return bytes(data)


def expected_header(title,sex):
    return tiles(title,8)+tiles(SEX[sex],2)


def screenshot(folder,key):
    with Image.open(folder/(key+".png")) as shot:
        check(shot.size==(512,448),"Unexpected party resolution")
        return shot.convert("RGB")


def labels(folder,index,key,title,sex):
    payload=expected_header(title,sex)+b"".join(tiles(t,n)for _,_,n,t in FIELDS)
    check((folder/f"english{index}.bin").read_bytes()==payload,"Incorrect English status buffer")
    image=screenshot(folder,key)
    areas=[]
    for x,y,w,text in (*FIELDS,(17,2,8,title),(29,2,2,SEX[sex])):
        left,top=16*x,16*y-2
        actual={(i,j)for i in range(16*w)for j in range(32) if image.getpixel((left+i,top+j))==(8,8,8)}
        expected={(i-1,j*2+d) for i,j in latin.compose(text,batch.FONT)[0] for d in (0,1)}
        check(actual==expected,f"Changed {text} at {left},{top} in {folder}/{key}")
        areas.append((left,top,left+16*w,top+32))
    return areas


def elapsed(data):
    # C5:0ECF increments the 60 Hz play timer in F30A..F30D.
    h,m,s,t=data[138:142]
    return ((h*60+m)*60+s)*60+t


def same_actor(a,b,delta):
    check(len(a)==len(b)==256 and a[:138]==b[:138] and a[142:]==b[142:],"Actor or inventory changed")
    check(elapsed(b)-elapsed(a)==delta,"Unexpected play-timer difference")


def verify_route(root,base,image):
    control,trial=root/"control",root/"trial"
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"image.sha256").read_text().strip()==r.sha(cart),"Status cartridge drift")
        trace=r.read_trace(folder)
        check(trace[0]==(0,"sram","8192") and trace[-1]==(8350,"done","8350"),"Incomplete status route")
        check([(t,v)for t,k,v in trace if k=="screen"]==list(SCREENS),"Missing panel screen")
        check([(t,v)for t,k,v in trace if k=="complete"]==
              [(726,"1"),(7985,"2"),(8165,"3")],"Changed status or profile timing")
        check([v for _,k,v in trace if k=="buffer"]==["1140 0200 0026"]*3,
              "Unexpected map length or DMA destination")
        overlays=[(7987,"2 1000 0C00 00BC"),(8167,"3 1000 0C00 00BC")] if folder==trial else []
        check([(t,v)for t,k,v in trace if k=="overlay"]==overlays,"Unexpected overlay timing or size")
    def timeline(folder):
        return [item for item in r.read_trace(folder) if item[1]!="overlay"]
    check(timeline(control)==timeline(trial),"Changed opening, actor or menu timeline")
    for stem in ("header","body"):
        for count in range(1,4):
            payload=f"{stem}{count}.bin"
            check((control/payload).read_bytes()==(trial/payload).read_bytes(),"Changed original panel buffer")
    for _,key in SCREENS:
        passes={"panel":1,"back":1,"again":2,"equipment":2}.get(key,0)
        same_actor((control/(key+".bin")).read_bytes(),(trial/(key+".bin")).read_bytes(),-2*passes)
        old,new=(screenshot(side,key) for side in (control,trial))
        diff=ImageChops.difference(old,new)
        if key in ("panel","again"):
            for area in labels(trial,2 if key=="panel" else 3,key,"Loanne Noble",1):
                diff.paste((0,0,0),area)
        check(diff.getbbox() is None,f"Changed pixels outside status panel on {key}: {diff.getbbox()}")


def verify(root,base,image):
    verify_route(root,base,image)
    names=titles(base)
    digest=r.sha(image)
    for i,name in enumerate(names):
        folder=root/f"title-{i:02}"
        check((folder/"image.sha256").read_text().strip()==digest,"Changed title cartridge")
        rows=r.read_trace(folder)
        check(rows==[(7800,"fixture",str(i)),(7960,"screen","menu"),(7983,"title",f"{0x1C80+i*10:04X}"),
                     (7983,"sex",f"{0xFA08+4*(i%3):04X}"),(7985,"buffer","1140 0200 0026"),
                     (7985,"complete","1"),(7987,"overlay","1 1000 0C00 00BC"),
                     (8050,"screen","panel"),(8055,"done","8055")],
              f"Wrong title route {i}")
        before=(folder/"menu.bin").read_bytes()
        same_actor(before,(folder/"panel.bin").read_bytes(),83)
        check(before[2]==i and before[3]>>6==(2,1,0)[i%3],
              "Changed actor title/sex bits")
        labels(folder,1,"panel",name,i%3)
    return dict(titles=len(names),sex_values=len(SEX),labels=len(FIELDS),screens=len(SCREENS))
