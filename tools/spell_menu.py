"""Render Thomas's first spell and description on the Field build."""
import base64
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops
from . import batch, latin, menu_cells, name_entry, regression as r, shop_prompts
from .remaster import check

RECORDS = 0x52FD1
DATA = 0x17F3A8
NAME = (0x2F36,10,"Squall")
HELP = (0x6E68,8,"Rain strikes all foes.")


def pack():
    table = bytearray(36)
    records = bytearray()
    used = {}
    offset = 0
    for ptr,count,text in (NAME,HELP):
        records.extend(struct.pack("<HBHH",ptr,count,DATA-menu_cells.TABLE+offset,0))
        tiles = shop_prompts.cell_data(text,count,1)
        for j in range(count):
            tile = bytes(tiles[j*32:j*32+32])
            if tile not in used:
                used[tile] = (DATA&65535)+len(table)
                table.extend(tile)
            struct.pack_into("<H",table,offset,used[tile])
            offset += 2
    check(offset==36 and len(table)<=360 and len(records)==14,"Spell tile overflow")
    return bytes(records),bytes(table)


def edits(image):
    check(image[0x3D2F36:0x3D2F40]==bytes.fromhex("8E 8B E5 AA 50 50 50 50 50 50"),"Changed Squall name")
    check(image[0x3E9582]==136 and struct.unpack_from("<HH",image,0x3D6110)==(0xC68,0xC76)
          and image[0x3D6E68:0x3D6E76]==bytes.fromhex("22 FA C5 20 E1 21 A1 20 F1 7C 21 A0 21 9D"),
          "Changed Squall description")
    check(r.sha(image[0x52F22:0x52F51])=="a1e16b088ebae3023fd2430ab2f8abfb0f8d49a063c2120b106af46f6ad14aba"
          and r.sha(image[0x5FFA3:0x5FFFE])=="78c40db789632b82024e594fd953357f4d23852267d6aad72bdb55f624b0acab",
          "Changed Field menu reader")
    code = name_entry.assemble("spell_menu")
    check(len(code)==33 and code[:2]==code[15:17]==b"\x08\xda","Changed spell dispatch")
    records,table = pack()
    spans = [(RECORDS,records+code),(DATA,table)]
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xFF"*len(data),"Occupied spell storage")
    for pos,old,new in ((0x5D7A3,0x2F00,0x2FDF),(0x5DDA0,0x2F10,0x2FEE)):
        check(image[pos:pos+3]==struct.pack("<BH",0x20,old),"Changed spell entry")
        spans.append((pos,struct.pack("<BH",0x20,new)))
    return sorted(spans)


def apply(image):
    out = bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)] = data
    checksum = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,checksum^65535,checksum)
    return bytes(out)


def capture(folder,image,*,script="spell_menu.lua",last=15330,watch_ranges=None,tavern_hold=None,
            arrival_hold=None):
    folder = folder.resolve()
    folder.mkdir(parents=True)
    if watch_ranges:
        (folder/"ranges.tsv").write_text("".join(f"{a:06X} {b:06X}\n" for a,b in watch_ranges))
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"spells.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed reset fixture")
        (folder/"initial.srm").write_bytes(r.fills()["FF"])
        env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_POWER=str(r.POWER),
                   RS_OPENING=str(r.TEST/"opening.lua"),RS_BATTLE="1",RS_SYNC_OPENING="1",
                   RS_ABILITY="1",RS_LAST=str(last))
        if tavern_hold is not None:
            env["RS_TAVERN_HOLD"]=str(tavern_hold)
        if arrival_hold is not None:
            env["RS_ARRIVAL_HOLD"]=str(arrival_hold)
        with (folder/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=230",target,r.TEST/script],
                                    cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=255)
        check(result.returncode==0 and target.read_bytes()==image,f"Spell replay failed in {folder}")
    (folder/"sha256.txt").write_text(r.sha(image)+"\n")
    from . import trace_space
    trace_space.completed(folder)


def replay(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(capture,root/name,image) for name,image in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


SHOTS = ((13616,"Julian"),(13796,"Ellen"),(13976,"Sarah"),(14156,"Thomas"),
         (14216,"wrapped"),(14296,"confirm"),(14516,"Khalid"),(14726,"Monika"),
         (15206,"skills"),(15296,"sweep"))
SPELL_SCREENS = ("Thomas","wrapped","confirm")


def expected():
    from . import technique_help as skills
    rows = [(frame,f"screen {shot} 6 6") for frame,shot in SHOTS]
    calls = []
    for frame,entry,offset in ((14104,NAME,0),(14110,HELP,0),(14190,HELP,0),
                               (15153,skills.LABELS[3],0),(15241,skills.HELP[3],0),
                               (15241,skills.HELP[4],640)):
        ptr,count,text = entry
        name = ptr<0x6000
        pc = 0xC5D7A3 if name else 0xC5DDA0
        if not name and not offset:
            rows.append((frame,"help BF" if entry==HELP else "help 6E"))
        calls.append((offset,count,text))
        rows.append((frame,f"{pc:06X} FD{ptr:04X} {count:02d} {offset:04X}"))
        rows.append((frame,f"{pc+3:06X} {len(calls)}"))
    return [f"{frame} {row}" for frame,row in sorted(rows,key=lambda x:x[0])],calls


def verify_screen(a,b,shot,*,forest_poses=False):
    check(a.size==b.size==(512,448),"Wrong spell screen resolution")
    diff = ImageChops.difference(a,b)
    if shot in SPELL_SCREENS:
        for (ptr,count,text),left,top,colors in ((NAME,48,94,{(0,0,255)}),
                                                (HELP,272,350,{(8,8,8),(8,8,132)})):
            right = left+16*count
            expected = {(left+x,top+2*y+j) for x,y in latin.compose(text,batch.FONT)[0] for j in (0,1)}
            actual = {(x,y) for x in range(left,right) for y in range(top,top+32)
                      if b.getpixel((x,y)) in colors}
            check(actual==expected,f"Wrong {text} pixels in {shot}")
            diff.paste(0,(left,top,right,top+32))
        check(r.sha(b.crop((224,94,240,126)).tobytes())[:16]=="99adb9b0df37701f","Wrong 1 JP cost")
        check(r.sha(b.crop((0,94,48,126)).tobytes())[:16]=="b6ad8780a3356a2b","Wrong Squall cursor")
        # Thomas can be a single pose ahead at the first capture. Require
        # both complete sprite regions to match known control captures.
        portrait = (40,22,88,86)
        if diff.crop(portrait).getbbox() and (shot=="Thomas" or forest_poses):
            poses = {"1a4c02bdb82eb906","a95e058b3a3ce2f6"}
            if forest_poses and shot=="confirm":
                # The third pose is also in both Relay confirmation shots.
                poses = {"a95e058b3a3ce2f6","068c06fb4f7286ee"}
            check({r.sha(im.crop(portrait).tobytes())[:16] for im in (a,b)}==poses,
                  "Unrecognized Thomas portrait")
            diff.paste(0,portrait)
    check(diff.getbbox() is None,f"Unexpected spell screen change in {shot}")


def verify(root,base,image):
    from . import technique_help as skills
    check(apply(base)==image,"Expected the two images to differ by Squall alone")
    rows,calls = expected()
    control,trial = root/"control",root/"trial"
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong spell cartridge")
        check((folder/"spells.tsv").read_text().splitlines()==rows,"Changed spell menu calls")
    skills.verify_staging(trial,calls)
    for n in (4,5,6):
        for stage in ("before","after"):
            name = f"{n}-{stage}.bin"
            check((control/name).read_bytes()==(trial/name).read_bytes(),"Changed Sweep rendering")
    for _,shot in SHOTS:
        a,b = [(folder/f"{shot}.bin").read_bytes() for folder in (control,trial)]
        check(a==b and len(a)==1024 and b[0x19C:0x19E]==b"\x06\x06",f"Changed party data in {shot}")
        a,b = [Image.open(folder/f"{shot}.png").convert("RGB") for folder in (control,trial)]
        verify_screen(a,b,shot)
    return dict(screens=len(SHOTS),members=6,spell=NAME[2],cost=1,remaining_jp=6,
                redraws=2,fallback="Sweep")


def gallery(root,target):
    html = ['<!doctype html><meta charset=utf-8><title>Thomas and Squall</title>',
            '<style>body{background:#201f24;color:#f3ead7;font:16px system-ui;max-width:1050px;margin:auto}'
            'img{width:49%;image-rendering:pixelated}</style><h1>Thomas and Squall</h1>',
            '<p>Control at left and English trial at right. Thomas keeps all 6 JP throughout.</p>']
    for shot,title in (("Thomas","Opening the Spells menu"),("wrapped","After pressing Down"),
                       ("confirm","After pressing A"),("sweep","Returning to Skills")):
        html.append(f"<h2>{title}</h2>")
        for side in ("control","trial"):
            data = base64.b64encode((root/side/f"{shot}.png").read_bytes()).decode()
            html.append(f'<img alt="{side} {shot}" src="data:image/png;base64,{data}">')
    target.write_text("".join(html))
