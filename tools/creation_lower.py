"""Finish the nine lower character-creation labels using the second menu transfer."""
from concurrent.futures import ThreadPoolExecutor
import os
import json
import subprocess
from pathlib import Path
import struct
import tempfile

from PIL import ImageChops
from . import batch, creation_labels as prompt, creation_profile as profile, creation_stats as stats
from . import latin, name_entry, player_check, regression as r, status_panel as panel
from .remaster import check

CODE=0x23FB40
LAYOUT=0x23FC00
TIMING=0x23FC80
DATA=0x23FD00
DELAYS=(5,5,5,5,5,5,8,7)
REPLACEMENTS={stats.CODE:"e08ebeb6e45954bf75fe57069f3530a8328787d2442999af95b7cb4e7d7fa72e"}


def pack(image):
    """Keep the first 11 cells and reuse the one blank in the remaining 27."""
    layout,graphics=bytearray(),bytearray()
    known={}
    for x,y,n,_ in panel.FIELDS:
        layout.extend((x,y,n))
        for i in range(n):
            cell=struct.unpack_from("<H",image,panel.LAYOUT+len(layout))[0]
            if cell>=0x254:
                offset=panel.DATA+(cell-0x228)*8
                data=bytes(image[offset:offset+32])
                if data not in known:
                    known[data]=0x380+len(graphics)//8
                    graphics.extend(data)
                cell=known[data]
            layout.extend(struct.pack("<H",cell))
    layout.append(255)
    check(len(layout)==113 and len(graphics)==704 and bytes(32) in known,"Changed lower label layout")
    return bytes(layout),bytes(graphics)


def edits(image):
    previous=image[stats.CODE:stats.CODE+114]
    check(r.sha(previous)==REPLACEMENTS[stats.CODE],"Expected Summit profile")
    check(image[stats.CALL:stats.CALL+3]==bytes.fromhex("20 F8 2A") and
          image[stats.STUB:stats.STUB+5]==bytes.fromhex("22 37 FA E3 60"),"Changed profile call")
    check(image[0x5F4A8:0x5F4E5]==r.rom_bytes()[0x5F4A8:0x5F4E5],"Changed second menu upload")
    for pos,data in panel.pack(panel.titles(image)):
        check(image[pos:pos+len(data)]==data,"Changed party graphics")
    layout,graphics=pack(image)
    lower=name_entry.assemble("creation_lower")
    # The secondary copy returns the displaced LDA #$1140. The original
    # writer consumes both sets of rows from a single map and timing table.
    updated=previous.replace(bytes.fromhex("A9 40 11"),bytes.fromhex("20 40 FB"))
    updated=updated.replace(bytes.fromhex("A9 00 FB"),bytes.fromhex("A9 00 FC"))
    updated=updated.replace(bytes.fromhex("BF 30 FB E3"),bytes.fromhex("BF 80 FC E3"))
    chunks=[(CODE,lower),(LAYOUT,layout),(TIMING,struct.pack("<8H",*DELAYS)),(DATA,graphics)]
    check(CODE+len(lower)<=LAYOUT and DATA+len(graphics)<=0x240000,"Profile storage overflow")
    for pos,data in chunks:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),f"Occupied profile storage at {pos:06X}")
    return [(stats.CODE,updated),*chunks]


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    total=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,total^65535,total)
    return bytes(result)


def capture(folder,image,index):
    folder.mkdir()
    check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed power fixture")
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"profile.sfc"
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        script="creation_labels.lua"
        if index==8:
            script="creation_stats.lua"
        if index==9:
            script="name_entry.lua"
            env.update(RS_NAME_CASE="wide",RS_NAME_DISPATCH="early")
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_CREATION=str(index),
                   RS_BUSINESS=str(r.TEST/"creation_lower.lua"),RS_CONFIRM=str(r.TEST/"creation_labels.lua"),
                   RS_SCRIPT=str(r.TEST/script))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=140",target,r.TEST/"opening.lua"],
                           env=env,cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=150,check=True)
        check(target.read_bytes()==image,"Changed profile cartridge")
    (folder/"image.sha256").write_text(r.sha(image)+"\n")


def replay(root,base,image):
    for side in ("control","trial"):
        (root/side).mkdir()
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/side/key,cart,i)
              for i,key in enumerate((*prompt.ROUTES,"wide"))
              for side,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()
    profile.seeds(root,base,image)


def graphics(old,new,image):
    """Compare 8 KiB of live profile VRAM, including both planes per glyph."""
    a,b=[(f/"graphics.bin").read_bytes()for f in (old,new)]
    check(len(a)==len(b)==8192,"Missing VRAM page")
    check(a[0x1800:0x1D80]==bytes(1408),"Profile VRAM no longer free")
    check(a[:0x1800]==b[:0x1800] and a[0x1D80:]==b[0x1D80:],"Changed neighboring graphics")
    cursor=LAYOUT+31
    cells=set()
    for x,y,n,text in panel.FIELDS[3:]:
        check(image[cursor:cursor+3]==bytes((x,y,n)),"Changed label location")
        row=bytearray()
        for tile in struct.unpack_from(f"<{n}H",image,cursor+3):
            check(0x380<=tile<0x3D8 and tile%4==0,"Label tile outside second upload")
            cells.add(tile)
            start=(tile-0x200)*16
            row.extend(b[start:start+64])
        check(row==panel.tiles(text,n),f"Incorrect live tiles for {text}")
        cursor+=3+2*n
    check(len(cells)==22 and image[cursor]==255,"Unused cell or missing map terminator")


def compare(old,new,key,*,custom=False):
    a,b=(panel.screenshot(folder,key)for folder in (old,new))
    diff=ImageChops.difference(a,b)
    for x,y,n,text in panel.FIELDS[3:]:
        left,top=16*x,16*y-2
        expected={(i-1,2*j+dy) for i,j in latin.compose(text,batch.FONT)[0] for dy in (0,1)}
        actual={(i,j) for i in range(16*n) for j in range(32)
                if b.getpixel((left+i,top+j))==(8,8,8)}
        check(expected==actual,f"Changed {text} in {new}/{key}")
        diff.paste((0,0,0),(left,top,left+16*n,top+32))
    if custom or key=="no":
        box=(48,16,80,90)
        center=1370 if custom else 745
        check(any(panel.screenshot(old,f"pose{t}").crop(box).tobytes()==b.crop(box).tobytes()
                  for t in range(center-8,center+25,4)),"Unrecognized portrait pose")
        diff.paste((0,0,0),box)
    check(diff.getbbox() is None,f"Unexpected pixel change at {key} in {new}: {diff.getbbox()}")


def timing(old,new,decline,route):
    left,right=r.read_trace(old),r.read_trace(new)
    check(left[0]==(0,"sram","8192") and left[-1]==(850,"done","850"),"Incomplete profile route")
    check(left[:2]==right[:2] and left[4:]==right[4:],"Changed intro timing")
    check(left[1]==(727,"list","FDFBCF 11 12C0 0440"),"Changed prompt source")
    check([(t,v)for t,k,v in right if k=="seed"]==([] if decline else [(770,"4F")]),"Changed Mesen seed")
    check([(t,v)for t,k,v in right if k=="scene"]==([] if decline else [(771,"800"),prompt.SCENES[route]]),
          "Wrong opening route")
    for index,pc,lo,hi in ((2,"C5973D",28588,28632),(3,"C59743",-20,0)):
        for trace in (left,right):
            tick,kind,value=trace[index]
            check((tick,kind,value.split()[0])==(725+index,"clock",pc),"Missing setup clock")
        change=int(right[index][2].split()[1])-int(left[index][2].split()[1])
        check(lo<=change<=hi,"Unexpected profile timing")


def verify_wide(old,new):
    from PIL import Image
    rows=r.read_trace(new)
    check(rows==r.read_trace(old) and rows[-1]==(2640,"done","2640"),"Changed Sarah route")
    name_entry.check_letters(new/"1370.png","W"*8,112,30)
    compare(old,new,"1370",custom=True)
    name_entry.check_row(new/"2330.png","W"*8,16,135)
    def frame(folder,tick):
        with Image.open(folder/f"{tick}.png") as shot:
            return shot.convert("RGB")
    a,b=frame(old,2330),frame(new,2330)
    diff=ImageChops.difference(a,b)
    # The dialogue advance arrow blinks, while every word stays on screen.
    box=(152,170,160,175)
    check(any(frame(old,t).crop(box).tobytes()==b.crop(box).tobytes() for t in (2310,2330,2340)),
          "Changed dialogue advance arrow")
    diff.paste((0,0,0),box)
    check(diff.getbbox() is None,"Changed custom-name dialogue")


def verify_roster(old,new):
    """Compare ten frames, including Khalid's walking transitions at 816 and 840."""
    for folder in (old,new):
        check((folder/"roster.png").read_bytes()==(folder/"walk840.png").read_bytes(),
              "Unexpected roster capture")
    for tick in range(812,849,4):
        a,b=(panel.screenshot(side,f"walk{tick}")for side in (old,new))
        diff=ImageChops.difference(a,b)
        if tick in (816,840):
            box=(50,300,88,362) if tick==816 else (48,300,86,362)
            check(any(panel.screenshot(old,f"walk{t}").crop(box).tobytes()==b.crop(box).tobytes()
                      for t in (tick-4,tick,tick+4)),"Changed Khalid walking pose")
            diff.paste((0,0,0),box)
        check(diff.getbbox() is None,f"Changed roster at frame {tick}")


def verify(root,base,image):
    check(apply(base)==image,"Expected isolated lower profile changes")
    for i,key in enumerate((*prompt.ROUTES,"wide")):
        old,new=(root/side/key for side in ("control","trial"))
        for folder,cart in ((old,base),(new,image)):
            digest=r.sha(cart)
            check((folder/"image.sha256").read_text().strip()==digest,"Changed profile cartridge")
            if key!="wide":
                check((folder/"buffer.bin").read_bytes()==prompt.expected_buffer(),"Changed confirmation")
            if i<8:
                state=json.loads((folder/"snes9x.json").read_text())
                check(state["core"]=="Snes9x" and state["sha256"]==digest and state["frames"]==850 and
                      state["state"]=={"850":{"hero":prompt.ACTORS[i],"seed":profile.SEEDS[i]}},
                      f"Changed {key} seed")
        graphics(old,new,image)
        if key=="wide":
            verify_wide(old,new)
            continue
        decline=key=="decline"
        timing(old,new,decline,i)
        for shot in ("profile","no","roster") if decline else ("profile",):
            record=(new/(shot+".bin")).read_bytes()
            check(record==(old/(shot+".bin")).read_bytes() and len(record)==256,"Changed player bytes")
            if shot=="roster":
                verify_roster(old,new)
            else:
                check(record[0]==prompt.ACTORS[i],"Wrong actor")
                compare(old,new,shot)
    return dict(heroes=8,labels=9,decline=True,custom="WWWWWWWW",screens=13,seeds=8,tiles=22)


def main():
    from . import summit_build
    base=summit_build.build()[1]
    image=apply(base)
    root=Path(tempfile.mkdtemp(prefix="creation-lower-",dir=r.WORK))
    print(root,r.sha(image),flush=True)
    replay(root,base,image)
    result=verify(root,base,image)
    prompt.snes9x(root,base,image)
    player_check.battle(root/"abc",image,field=True)
    result["battle"]=player_check.verify_battle(root/"abc",image,field=True)
    print("PASS",result)


if __name__=="__main__":
    main()
