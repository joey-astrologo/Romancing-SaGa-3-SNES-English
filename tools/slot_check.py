"""Save-label captures, controller-only overwrites and three-core compatibility."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops

from . import batch, latin, player_check, regression as r, save_labels, savegame, slot_session
from .remaster import check


ROSTER = ("names","roster")


def matrix(versions=ROSTER):
    for core in r.LIBRETRO:
        for key in ("japanese",*versions):
            yield f"{core}-save-{key}",key,core,None
    for reader,writer,src,dst in savegame.combined_loads(versions[1],versions[0]):
        yield f"{reader}-load-{writer}-{src}-{dst}",dst,reader,f"{writer}-save-{src}"


def multiple(folder,image,*,custom=False,english=False):
    folder.mkdir()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)
        (path/"test.sfc").write_bytes(image)
        with (folder/"run.log").open("w") as log:
            subprocess.run([sys.executable,"-m","tools.slot_session",r.CORES/"snes9x_libretro.dylib",
                            *(["--custom"] if custom else []),*(["--english"] if english else [])],
                           cwd=tmp,env=dict(os.environ,HOME=tmp,PYTHONPATH=str(r.ROOT)),
                           stdout=log,stderr=subprocess.STDOUT,timeout=180,check=True)
        check((path/"test.sfc").read_bytes()==image,"Changed test cartridge")
        for file in [path/"core.json",path/"final.srm",*path.glob("*.png")]:
            file.replace(folder/file.name)
    (folder/"image.sha256").write_text(r.sha(image))


def launch(folder,image,core,seed=None):
    folder.mkdir()
    initial = savegame.BLANK if seed is None else seed
    (folder/"initial.srm").write_bytes(initial)
    r.launch_core(folder,image,core,initial,"save" if seed is None else "load")
    (folder/"image.sha256").write_text(r.sha(image))


def images(parent,trial,versions=ROSTER):
    return {"japanese":trial[0],versions[0]:parent[1],versions[1]:trial[1]}


def capture(root,parent,trial,jobs,versions=ROSTER):
    root.mkdir()
    carts = images(parent,trial,versions)
    with ThreadPoolExecutor(jobs) as pool:
        stages = [pool.submit(multiple,root/key,carts[key]) for key in versions]
        for loading in (False,True):
            group = []
            for label,key,core,source in matrix(versions):
                if bool(source)==loading:
                    seed = (root/source/"final.srm").read_bytes() if source else None
                    group.append(pool.submit(launch,root/label,carts[key],core,seed))
            for job in group:
                job.result()
        for job in stages:
            job.result()
        all_slots = (root/versions[1]/"final.srm").read_bytes()
        # The byte at 6001 selects the last slot. Keep each file intact.
        jobs = [pool.submit(launch,root/f"slot-{i+1}",trial[1],"snes9x",
                            all_slots[:1]+bytes([i])+all_slots[2:]) for i in range(3)]
        for job in jobs:
            job.result()


def mixed_seed(root,version="roster"):
    # Reuse each intact game-written file at its original SRAM address.
    return b"".join((root/"saves"/key/"final.srm").read_bytes()[start:end]
                    for key,start,end in ((version,0,2732),("abc",2732,5462),("kana",5462,8192)))


def mixed(root,image,commands,version="roster"):
    multiple(root/"saves/abc",image,custom=True,english=version in player_check.ENGLISH_DELETE)
    multiple(root/"saves/kana",commands,custom=True)
    seed = mixed_seed(root,version)
    for i in range(3):
        launch(root/"saves"/f"file-{i+1}",image,"snes9x",seed[:1]+bytes([i])+seed[2:])


def proportional_reference(folder,core,expected):
    # Only use a changed screen after proving the old global hash, both
    # spellings, and every pixel outside the corresponding name fields.
    source = folder.parent/(f"{core}-save-cedar" if "-save-" in folder.name else
                            f"{core}-load-{core}-maple-cedar")
    for shot in ("menu","slots","saved") if "-save-" in folder.name else ("load",):
        old,new = (side/(shot+".png") for side in (source,folder))
        a,b = (Image.open(path).convert("RGB") for path in (old,new))
        check(a.size==b.size==(512,224) and expected[shot]=="512x224 "+r.sha(a.tobytes()),
              "Wrong Cedar save screen")
        diff = ImageChops.difference(a,b)
        for x,y in name_fields(shot):
            player_check.letters(old,x,y,"Katarina",core)
            player_check.letters(new,x,y,"Katarina",core,proportional=True)
            diff.paste(0,(x,y,x+128,y+16))
        check(diff.getbbox() is None,"Changed save pixels outside name on "+shot)
        expected[shot]="512x224 "+r.sha(b.tobytes())


def verify_matrix(root,carts,versions=ROSTER,*,compact=None):
    refs = json.loads((r.TEST/"savegame.json").read_text())
    labels = json.loads((r.TEST/"roster-slots.json").read_text())
    screens = writes = loads = 0
    for label,key,core,source in matrix(versions):
        folder = root/label
        route = "load" if source else "save"
        writer = source.split("-")[0] if source else core
        game = json.loads((folder/"core.json").read_text())
        initial,final = [(folder/(v+".srm")).read_bytes() for v in ("initial","final")]
        check((folder/"image.sha256").read_text()==r.sha(carts[key]),"Wrong save image")
        if source:
            check(initial==(root/source/"final.srm").read_bytes(),"Wrong transferred save")
            loads += 1
        else:
            writes += 1
        jp = key=="japanese"
        savegame.verify_state(game,core,"japanese" if jp else "english",route)
        savegame.verify_bytes(initial,final,route,refs[writer]["save"]["sram"],
                              game["sram"] if not source and core!="bsnes" else None)
        expected = refs[core][route].copy()
        if key=="roster" or key in player_check.FIELD_VERSIONS:
            check(set(labels[core])=={"menu","slots","saved","load"},"Wrong slot references")
            expected.update(labels[core])
        if key in player_check.FIELD_VERSIONS and route=="save":
            expected["menu"] = json.loads((r.TEST/"field-slots.json").read_text())[core]
        if key in player_check.PROPORTIONAL:
            if versions==("cedar","maple"):
                proportional_reference(folder,core,expected)
            else:
                expected.update(json.loads((r.TEST/"maple-slots.json").read_text())[core])
                for shot in game["captures"].values():
                    if shot in ("menu","slots","saved","load"):
                        for x,y in name_fields(shot):
                            player_check.letters(folder/(shot+".png"),x,y,"Katarina",core,proportional=True)
        if compact and key==versions[1] and route=="save":
            expected["menu"]=compact(folder,"menu",core,expected["menu"])
        screens += savegame.verify_screens(folder,game["captures"],expected,"japanese" if jp else "bold")
    check((writes,loads,screens)==(9,27,171),"Missing save tests")
    return dict(writes=writes,reloads=loads,screens=screens)


def label_pixels(image,x0,y0,field,selected=False):
    text,cells,center = field
    points,width = latin.compose(text,batch.FONT)
    shift = (16*cells-width)//2-1 if center else 0
    ink = (8,8,8)
    blue = (0,0,255)
    expected = {(x+shift,y,blue if selected else ink) for x,y in points}
    region = image.crop((x0,y0,x0+16*cells,y0+16))
    actual = {(i%region.width,i//region.width,color)
              for i,color in enumerate(region.getdata()) if color in (ink,blue)}
    check(expected==actual,f"Changed label {text} at {x0},{y0}")


COUNTS = dict(slots=0,saved=1,confirm=1,no=1,canceled=1,again=1,overwritten=1,
              second=1,saved2=2,third=2,saved3=3,all=3)


def name_fields(shot):
    if shot=="before":
        return []
    if shot=="menu":
        return [(112,23)]
    if shot=="load":
        return [(96,87)]
    return [(96,39+48*i) for i in range(COUNTS[shot]+1)]


def verify_fields(root):
    files = {k:v for k,v in COUNTS.items() if k!="saved"}
    for key,count in files.items():
        path = root/(key+".png")
        with Image.open(path) as shot:
            image = shot.convert("RGB")
        label_pixels(image,64,15,("Save",3,True))
        prompt = key in ("confirm","no","again")
        notice = key in ("overwritten","saved2","saved3")
        for row,y in enumerate((39,87,135,183)):
            if row>count:
                label_pixels(image,224,y+8,save_labels.FIELDS[1])
                continue
            player_check.letters(path,96,y,"Katarina",proportional=root.name in player_check.PROPORTIONAL)
            if row==count and (prompt or notice):
                continue  # The prompt replaces the time and location on this row.
            label_pixels(image,256,y,save_labels.FIELDS[0])
            label_pixels(image,256,y+16,save_labels.FIELDS[3])
            label_pixels(image,320,y+16,(save_labels.PALACE,10,False))
        if prompt:
            for i,(x,y) in enumerate(((288,87),(304,103),(368,103))):
                label_pixels(image,x,y,save_labels.OVERWRITE[i],i==(2 if key=="no" else 1))
        if notice:
            label_pixels(image,304,47+48*count,("Saved.",9,True),True)


def verify_transitions(samples,final,name="8791a99650505050"):
    groups = ((9740,),(9850,10060,10150,10285,10385),(10500,10790),(10890,11165),(11260,11490))
    check(samples.keys()=={str(i) for g in groups for i in g},"Incomplete SRAM sampling")
    stages = [samples[str(g[0])] for g in groups]
    check(len(set(stages))==5 and stages[0]==r.sha(savegame.BLANK) and stages[-1]==r.sha(final)
          and all(samples[str(i)]==s for s,g in zip(stages,groups) for i in g),
          "Incorrect save or overwrite timing")
    check(len(final)==8192 and final[:2]==b"\xff\x02"
          and len({final[i:i+2730] for i in (2,2732,5462)})==3
          and all(final[i+248:i+256].hex()==name for i in (2,2732,5462)),
          "Wrong final save slots")


def verify_multiple(root,carts,versions=ROSTER,*,compact=None):
    before,after = (root/key for key in versions)
    for folder in (before,after):
        check((folder/"image.sha256").read_text()==r.sha(carts[folder.name]),"Wrong multi-slot ROM")
    game = json.loads((after/"core.json").read_text())
    final = (after/"final.srm").read_bytes()
    check(game==json.loads((before/"core.json").read_text()) and final==(before/"final.srm").read_bytes()
          and game["frames"]==11490 and game["captures"]=={**savegame.WRITE,**{
              str(f):v for f,v in slot_session.EXTRA.items()}},"Changed three-file run")
    verify_transitions(game["sram"],final)
    verify_fields(after)
    for key in game["captures"].values():
        with Image.open(before/(key+".png")) as a, Image.open(after/(key+".png")) as b:
            diff = ImageChops.difference(a.convert("RGB"),b.convert("RGB"))
        if compact and key in ("menu","saved"):
            compact(after,key,"snes9x",None)
            boxes=[(128,40,240,47)]
        elif versions[1]=="maple":
            boxes=[]
            for x,y in name_fields("menu" if key=="saved" else key):
                player_check.letters(after/(key+".png"),x,y,"Katarina",proportional=True)
                boxes.append((x,y,x+128,y+16))
        elif all(name in player_check.FIELD_VERSIONS for name in versions):
            boxes = []
        elif key in ("menu","saved"):
            if versions==ROSTER:
                boxes = [(112,23,240,39),(352,175,512,191)]
            else:
                boxes = [(288,23,352,151),(272,159,336,207),(352,159,512,175)]
        elif versions==("roster","field") or key=="before":
            boxes = []
        else:
            boxes = [(64,15,112,31)]
            for y in (39,87,135,183):
                boxes += [(96,y,224,y+16),(256,y,336,y+16),(256,y+16,320,y+32),
                          (320,y+16,480,y+32)]
                if y!=39:
                    boxes.append((224,y+8,272,y+24))
            if key in ("again","no","confirm"):
                boxes.append((256,87,480,119))
            if key in ("overwritten","saved2","saved3"):
                y = {"overwritten":95,"saved2":143,"saved3":191}[key]
                boxes.append((256,y,448,y+16))
        for box in boxes:
            diff.paste((0,0,0),box)
        check(diff.getbbox() is None,f"Unexpected change in {key} at {diff.getbbox()}")
    return final


def verify_restarts(root,image,commands,final,version="roster"):
    for key,cart,name in (("abc",image,player_check.ABC),("kana",commands,player_check.KANA)):
        folder = root/"saves"/key
        check((folder/"image.sha256").read_text()==r.sha(cart),"Wrong custom writer")
        game = json.loads((folder/"core.json").read_text())
        verify_transitions(game["sram"],(folder/"final.srm").read_bytes(),name)
        writer = root/("names" if key=="abc" else "legacy")
        check(game["sram"]["9850"]==r.sha((writer/"save/final.srm").read_bytes()),
              "Wrong first custom write")
    control = root/"saves"/f"snes9x-load-snes9x-{version}-{version}"
    with Image.open(root/"legacy/load/load.png") as jp:
        kana = player_check.pixels(jp.convert("RGB"),96,87,"snes9x")
    combined = mixed_seed(root,version)
    for i in range(3):
        original = root/"saves"/f"slot-{i+1}"
        for prefix,seed in (("slot",final),("file",combined)):
            folder = root/"saves"/f"{prefix}-{i+1}"
            selected = seed[:1]+bytes([i])+seed[2:]
            check((folder/"image.sha256").read_text()==r.sha(image)
                  and (folder/"initial.srm").read_bytes()==selected==(folder/"final.srm").read_bytes(),
                  "Wrong three-file reload")
            game = json.loads((folder/"core.json").read_text())
            expected = json.loads((control/"core.json").read_text())
            if prefix=="file" and i:
                for state in expected["state"].values():
                    state["name"] = (player_check.ABC,player_check.KANA)[i-1]
            check(game==expected,"Wrong file restored")
            for shot in ("hall","prompt","options","restored"):
                check((folder/(shot+".png")).read_bytes()==(control/(shot+".png")).read_bytes(),
                      "Changed room after Continue")
            path = folder/"load.png"
            with Image.open(path) as im:
                screen = im.convert("RGB")
            label_pixels(screen,64,31,save_labels.FIELDS[2])
            player_check.letters(path,96,87,"Katarina",proportional=version in player_check.PROPORTIONAL)
            for j in range(3):
                check((screen.getpixel((16,105+48*j))==(49,48,49))==(j==i),"Wrong file cursor")
            if prefix=="slot":
                for y in (135,183):
                    player_check.letters(path,96,y,"Katarina",proportional=version in player_check.PROPORTIONAL)
            else:
                player_check.letters(path,96,135,"ABC",proportional=version in player_check.PROPORTIONAL)
                check(player_check.pixels(screen,96,183,"snes9x")==kana,"Wrong Japanese slot name")
                with Image.open(original/"load.png") as base:
                    diff = ImageChops.difference(screen,base.convert("RGB"))
                for y in (135,183):
                    diff.paste((0,0,0),(96,y,224,y+16))
                check(diff.getbbox() is None,"Mixed names changed other fields")


def verify(root,parent,trial,commands,versions=ROSTER,*,compact=None):
    carts = images(parent,trial,versions)
    result = verify_matrix(root/"saves",carts,versions,compact=compact)
    final = verify_multiple(root/"saves",carts,versions,compact=compact)
    verify_restarts(root,trial[1],commands,final,versions[1])
    return dict(result,overwrite_pairs=1,three_file_restarts=6)
