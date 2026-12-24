"""Replays from power-on for the high-resolution name fields."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile

from . import batch, latin, name_entry, regression as r
from .remaster import check

NAMES=("Julian","JulianA","Abcdefgh","Iiiiiiii","WWWWWWWW")


def keys(text,erase):
    seq=["down"]+["b"]*erase
    x=y=0
    lower=False
    for letter in text:
        if lower!=letter.islower():
            seq+=["up"]*(y+1)+["left" if lower else "right","down"]
            lower=not lower
            y=0
        row,col=divmod(ord(letter.upper())-65,5)
        seq+=["down" if y<row else "up"]*abs(y-row)
        seq+=["right" if x<col else "left"]*abs(x-col)
        seq.append("a")
        x,y=col,row
    return seq


def capture(folder,image,hero,text):
    folder.mkdir(parents=True)
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    seq=keys(text,4 if hero=="Julian" else 2)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        cart=Path(tmp)/"test.sfc"
        cart.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_POWER=str(r.POWER),RS_HERO=hero,
                   RS_BUSINESS=str(r.TEST/"maple-names.lua"),RS_BUTTONS=" ".join(seq),
                   RS_PREVIEW=str(int(text=="JulianA")))
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=120",cart,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=135,check=True)
        check(cart.read_bytes()==image,"Changed keyboard ROM")
    (folder/"sha256.txt").write_text(r.sha(image))


def record(root,image):
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(capture,root/hero/text,image,hero,text)
              for hero in ("Julian","Sarah") for text in NAMES]
        for job in jobs:
            job.result()


def save(folder,image,text):
    import sys
    folder.mkdir(parents=True)
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)
        (path/"test.sfc").write_bytes(image)
        (path/"initial.srm").write_bytes(r.fills()["FF"])
        with (folder/"run.log").open("w") as out:
            subprocess.run([sys.executable,r.ROOT/"tools/maple_save.py",r.CORES/"snes9x_libretro.dylib",
                            text,*keys(text,4)],env=dict(os.environ,HOME=tmp),cwd=tmp,stdout=out,
                           stderr=subprocess.STDOUT,check=True,timeout=200)
        for file in [path/"core.json",path/"final.srm",*path.glob("*.png")]:
            file.replace(folder/file.name)
    (folder/"sha256.txt").write_text(r.sha(image))
    from . import slot_check
    slot_check.launch(folder/"load",image,"snes9x",(folder/"final.srm").read_bytes())


def saves(root,image):
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda text:save(root/"files"/text,image,text),NAMES))


def extra(root,image,parent,*,cached=None):
    from . import slot_check
    import shutil
    if cached:
        shutil.copytree(cached,root/"control")
    else:
        record(root/"control",parent)
        saves(root/"control",parent)
    record(root/"trial",image)
    saves(root/"trial",image)
    palette(root,image)
    def restore(pair):
        core,text=pair
        folder=root/"trial/files"/text
        slot_check.launch(folder/core,image,core,(folder/"final.srm").read_bytes())
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(restore,[(c,t) for c in r.LIBRETRO if c!="snes9x" for t in NAMES]))


def fights(root,image):
    from . import battle_names
    (root/"samples/fights").mkdir()
    for text in NAMES:
        battle_names.capture(root/"samples/fights"/text,image,
                             state=root/"actors/trial/default/battle.mss",name=text)


def field(image,left,top,text,preview="",*,scale=2):
    # The same pen is used for each confirmed character and the following
    # selection. Check the full field, including unused space and color.
    black,blue=(8,8,8),(0,0,255)
    pen=0
    expected=set()
    for group,color in ((text,black),(preview,blue)):
        for c in group:
            pts,advance=latin.letter(c,batch.FONT)
            expected.update((pen+x,scale*y+j,color) for x,y in pts for j in range(scale))
            pen+=advance
    actual={(x,y,ink) for y in range(16*scale) for x in range(128)
            if (ink:=image.getpixel((left+x,top+y))) in (black,blue)}
    check(expected==actual,f"Incorrect Bold lettering for {text!r} + {preview!r} at {left},{top}")


def compare(before,after,diff,left,top,text,scale=2):
    from . import creation_cedar
    for i,c in enumerate(text):
        creation_cedar.fixed(before,left+16*i,top,c,True,scale)
    field(after,left,top,text,scale=scale)
    diff.paste(0,(left,top,left+128,top+16*scale))


def normalize(before,after,text):
    from PIL import ImageChops
    diff=ImageChops.difference(before,after)
    compare(before,after,diff,112,46,text)
    result=before.copy()
    box=(112,46,240,78)
    result.paste(after.crop(box),box)
    return result


def screen(old,new,shot,actor,*,grid=False,default=False,custom="",position=(112,46)):
    from PIL import ImageChops
    from . import creation_grove, party_names, status_panel
    a,b=(status_panel.screenshot(folder,str(shot)) for folder in (old,new))
    diff=ImageChops.difference(a,b)
    if default or grid:
        if default:
            field(b,112,46,party_names.NAMES[actor])
        elif custom:
            preview=custom[-1:] if len(custom)<8 else ""
            field(b,112,46,custom[:-1] if preview else custom,preview)
        elif (actor,shot) in ((0,770),(2,650)):
            field(b,112,46,"","A")
        else:
            # Partially erased kana must be preserved exactly, with no blue insertion.
            count={650:3,680:3,710:2,740:1,620:1}[shot]
            end=112+count*16
            check(diff.crop((112,46,end,78)).getbbox() is None,"Changed native prefix")
            check(not any(c in ((0,0,255),(8,8,8)) for c in b.crop((end,46,240,78)).getdata()),
                  "Stray cursor after partial erase")
        diff.paste(0,(112,46,240,78))
    elif custom:
        compare(a,b,diff,*position,custom)
    elif shot in ("profile","no"):
        compare(a,b,diff,112,30,party_names.NAMES[actor])
    creation_grove.check_pose(a,b,diff,actor,str(shot))
    check(diff.getbbox() is None,f"Unexpected pixels on {new.name}/{shot} at {diff.getbbox()}")


def creation(root,base,image):
    from . import party_maple, creation_cedar, creation_maple
    check(party_maple.apply(creation_maple.apply(base))==image,"Unexpected setup changes")
    return creation_cedar.verify_routes(root,base,image,screen=screen,compare=compare)


def typed(root,hero,text,base,image):
    from PIL import ImageChops
    from . import creation_grove, status_panel
    old,new=(root/side/hero/text for side in ("control","trial"))
    for folder,cart in ((old,base),(new,image)):
        check((folder/"sha256.txt").read_text()==r.sha(cart) and
              (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong name trial")
    trace=r.read_trace(new)
    encoded=name_entry.encode(text.ljust(8)).hex().upper()
    actor=0 if hero=="Julian" else 2
    at=570+30*len(keys(text,4 if actor==0 else 2))
    check(trace==r.read_trace(old) and trace[-1]==(at+(200 if actor==0 else 1400),"done",encoded),
          "Name entry or startup changed for "+hero+"/"+text)
    screen(old,new,"initial",actor,grid=True,default=True)
    rows=[("typed",-10,112,46),("stars",20,368,46),("weapons",80,368,46),("profile",110,112,30)]
    if text=="JulianA":
        rows.append(("preview",-40,112,46))
    for shot,delay,x,y in rows:
        name=text[:-1] if shot=="preview" else text
        preview=text[-1] if delay<0 and len(name)<8 else ""
        check((at+delay,shot,name_entry.encode(name.ljust(8)).hex().upper()) in trace,"Unexpected name bytes")
        a,b=(status_panel.screenshot(folder,shot) for folder in (old,new))
        field(b,x,y,name,preview)
        diff=ImageChops.difference(a,b)
        diff.paste(0,(x,y,x+128,y+32))
        creation_grove.check_pose(a,b,diff,actor,shot)
        check(diff.getbbox() is None,f"Changed {shot} outside {text} at {diff.getbbox()}")
    if actor==2:
        check([v for _,k,v in trace if k=="lookup"]==[encoded],"Wrong name lookup")
        for folder in (old,new):
            name_entry.check_row(folder/"dialogue.png",text,16,135)
            name_entry.check_row(folder/"dialogue.png","cute as a puppy!",16,151)


def files(root,text,base,image,*,version="maple"):
    import json
    from PIL import Image,ImageChops
    from . import player_check,slot_check
    old,new=(root/"samples"/side/"files"/text for side in ("control","trial"))
    for folder,cart in ((old,base),(new,image)):
        check((folder/"sha256.txt").read_text()==r.sha(cart) and
              (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Unexpected save source")
    name=name_entry.encode(text.ljust(8))
    data=(new/"final.srm").read_bytes()
    game=json.loads((new/"core.json").read_text())
    check(len(data)==8192 and data[250:258]==name and data==(old/"final.srm").read_bytes()
          and game==json.loads((old/"core.json").read_text()) and game["route"]=="save"
          and game["sram"][str(game["frames"])]==r.sha(data),"Changed saved game "+text)
    for shot in ("before","menu","slots","saved"):
        a,b=(Image.open(side/(shot+".png")).convert("RGB") for side in (old,new))
        diff=ImageChops.difference(a,b)
        for x,y in slot_check.name_fields(shot):
            if version=="maple":
                compare(a,b,diff,x,y,text,scale=1)
            else:
                field(b,x,y,text,scale=1)
        check(diff.getbbox() is None,"Unexpected save change in "+shot)
    for core in r.LIBRETRO:
        folder=new/("load" if core=="snes9x" else core)
        check((folder/"image.sha256").read_text()==r.sha(image)
              and (folder/"initial.srm").read_bytes()==data==(folder/"final.srm").read_bytes(),
              "Restart changed save data")
        ref=root/"saves"/f"{core}-load-{core}-{version}-{version}"
        expected=json.loads((ref/"core.json").read_text())
        for state in expected["state"].values():
            state["name"]=name.hex()
        check(json.loads((folder/"core.json").read_text())==expected,"Wrong restored game "+text)
        for shot in expected["captures"].values():
            if shot!="load":
                check((folder/(shot+".png")).read_bytes()==(ref/(shot+".png")).read_bytes(),
                      "Changed gameplay on reload")
        player_check.letters(folder/"load.png",96,87,text,core,proportional=True)
        a,b=(Image.open(side/"load.png").convert("RGB") for side in (ref,folder))
        diff=ImageChops.difference(a,b)
        diff.paste(0,(96,87,224,103))
        check(diff.getbbox() is None,"Unrelated load pixels changed")


def verify(root,base,image,*,version="maple"):
    from . import ability,battle_names
    verify_palette(root/"samples",image)
    for text in NAMES:
        for hero in ("Julian","Sarah"):
            typed(root/"samples",hero,text,base,image)
        files(root,text,base,image,version=version)
        folder=root/"samples/fights"/text
        trace=r.read_trace(folder)
        check((folder/"sha256.txt").read_text().strip()==r.sha(image) and
              trace[0]==(10400,"name",name_entry.encode(text.ljust(8)).hex()) and
              trace[-1]==(12365,"done","0"),"Wrong assisted battle")
        ability.verify_combat(trace)
        battle_names.verify_headers(folder,root/"actors/trial/default",text)
        ink,outline,_,cells=battle_names.layout(text)
        actual=battle_names.opaque(folder/"longsword.png")
        check({(x-32,y-7):v for (x,y),v in actual.items() if 32<=x<32+16*cells and 7<=y<23}
              =={p:v for pts,v in ((ink,1),(outline,2)) for p in pts},"Changed combat pixels "+text)
    return dict(keyboards=2*len(NAMES),speeches=len(NAMES),fights=len(NAMES),files=len(NAMES),
                restarts=len(NAMES)*len(r.LIBRETRO))


def palette(root,image):
    folder=root/"palette"
    folder.mkdir()
    seed=(root/"trial/files/Iiiiiiii/final.srm").read_bytes()
    (folder/"initial.srm").write_bytes(seed)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        cart=Path(tmp)/"test.sfc"
        cart.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_POWER=str(r.POWER),
                   RS_BUSINESS=str(r.TEST/"maple-palette.lua"))
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=30",cart,r.TEST/"opening.lua"],
                           cwd=tmp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=40,check=True)
    (folder/"sha256.txt").write_text(r.sha(image))


def verify_palette(root,image):
    folder=root/"palette"
    check((folder/"sha256.txt").read_text()==r.sha(image) and
          (folder/"initial.srm").read_bytes()==(root/"trial/files/Iiiiiiii/final.srm").read_bytes(),
          "Unexpected narrow-name interrupt test")
    colors="10BF00DE6BC6180000FF76F5553F535F429E2158623F035041987EF47D0E658848FF"
    check(r.read_trace(folder)==[(0,"sram","8192"),(257,"queue","FF"+"00"*34),
          (258,"queue","FF"+colors[:44]+"00"*12),(259,"queue","90"+colors),
          (260,"queue","FF"+colors),(265,"done","265")],"Interrupted file palette update")
