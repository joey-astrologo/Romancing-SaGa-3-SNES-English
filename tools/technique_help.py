"""Khalid's equipped techniques, descriptions and spoken attacks on Names."""
import base64
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops
from . import ability, batch, latin, regression as r, shop_prompts, sfc, tomahawk
from .remaster import check

NAMES = "fe17eff2683472a4dc5dc26c909220768b09126271082730547e8942428af189"
MENU = 0x52F00
TABLE = 0x16B200
SPEECH = 0x3FF000
LABELS = ((0x2856,10,"Parry"),(0x286A,10,"Artful Slash"),
          (0x28EC,10,"Demilune"),(0x2C0C,10,"Sweep"))
HELP = ((0x62B6,7,"Defend with a sword."),
        (0x62DC,10,"Feint with the first slash,"),(0x62EA,4,"then strike."),
        (0x6843,10,"Trip foes in the front row"),(0x6852,8,"to stop their attacks."))


def assemble():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/"link").write_text("[objects]\nhelp.o\n")
        subprocess.run(["wla-65816","-o","help.o",r.ROOT/"asm/technique_help.asm"],cwd=tmp,check=True)
        subprocess.run(["wlalink","-b","link","help.bin"],cwd=tmp,check=True)
        code = (folder/"help.bin").read_bytes()
    check(code[:2]==code[16:18]==b"\x08\xda" and not any(code[160:0xc100])
          and code[0xc100:0xc104]==bytes.fromhex("08 c2 20 48") and len(code)<=0xc200,
          "Technique hook layout changed")
    return code[:160],code[0xc100:]


def pack():
    records = bytearray()
    data = bytearray(2*sum(count for _,count,_ in LABELS+HELP))
    tile_ptr = {}
    offset = 0
    for group in (LABELS,HELP):
        for ptr,count,label in group:
            records.extend(struct.pack("<HBH",ptr,count,0x0E00+offset))
            tiles = shop_prompts.cell_data(label,count,1)
            for i in range(count):
                tile = bytes(tiles[i*32:(i+1)*32])
                if tile not in tile_ptr:
                    tile_ptr[tile] = 0xB200+len(data)
                    data.extend(tile)
                struct.pack_into("<H",data,offset,tile_ptr[tile])
                offset += 2
        records.extend(b"\0\0")
    check(len(records)<=96 and len(data)<=0x700,"Technique menu storage overflow")
    return bytes(records),bytes(data)


def speech(label):
    pixels,width = latin.compose(label,batch.FONT)
    check(width<=80,"Speech bubble overflow")
    data = bytearray(b"\x00\xff"*160)
    for x,y in pixels:
        x += (80-width)//2
        pos = y//8*160+x//8*16+y%8*2
        bit = 128>>(x%8)
        data[pos] |= bit
        data[pos+1] &= ~bit
    return bytes(data)


def edits(image):
    reader = shop_prompts.assemble()
    check(image[shop_prompts.CODE:shop_prompts.CODE+len(reader)]==reader,"Changed shop cell reader")
    menu,battle = tomahawk.assemble()
    for pos,data in ((tomahawk.MENU,menu),(tomahawk.SPEECH,battle)):
        check(image[pos:pos+len(data)]==data,"Changed original Tomahawk dispatch")
    records = ("df a9 83", "56 5d 6f 21 32 21 ea", "d8 a1 aa e5 ae", "21 44 c7 76 52")
    for (ptr,_,_),slot,original in zip(LABELS,(12,14,255,73),records):
        skill = (ptr-0x27C0)//10
        check(image[0x3D0000+ptr:0x3D0000+ptr+10]==bytes.fromhex(original).ljust(10,b"P"),
              "Changed opening technique name")
        check(image[0x3E94C3+skill]==slot,"Changed technique help lookup")
    for (slot,start,end) in ((12,0xB6,0xC2),(14,0xDC,0xF1),(73,0x643,0x65D)):
        check(struct.unpack_from("<HH",image,0x3D6000+2*slot)==(start,end),"Changed technique range")
    for ptr,count,_ in HELP:
        pos = 0x3D0000+ptr
        end = {0x62B6:0x62C2,0x62DC:0x62E9,0x62EA:0x62F1,0x6843:0x6851,0x6852:0x685D}[ptr]
        check(len(list(sfc.tokenize(image[pos:0x3D0000+end])))==count,"Changed technique cell count")
    check(image[0x3D62E9]==image[0x3D6851]==0x50,"Changed help line boundary")
    menu,code = assemble()
    records,data = pack()
    spans = [(MENU,menu+records),(TABLE,data),(SPEECH,code),
             (SPEECH+256,speech("Artful Slash")+speech("Demilune"))]
    for pos,chunk in spans:
        check(image[pos:pos+len(chunk)]==b"\xff"*len(chunk),"Occupied technique storage")
    for pos,before,after in ((0x5D7A3,"20 c0 2e","20 00 2f"),(0x5DDA0,"20 80 2e","20 10 2f"),
                             (0x2CC1A,"22 40 ee ff","22 00 f0 ff")):
        original = bytes.fromhex(before)
        check(image[pos:pos+len(original)]==original,"Changed Names entry point")
        spans.append((pos,bytes.fromhex(after)))
    return sorted(spans)


def apply(image):
    out = bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)] = data
    digest = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,digest^65535,digest)
    return bytes(out)


def capture(root,image,case,*,checkpoint=None):
    folder = root/case
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"techniques.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_CASE=case)
        if case=="menu":
            check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed reset fixture")
            (folder/"initial.srm").write_bytes(r.fills()["FF"])
            env.update(RS_POWER=str(r.POWER),RS_OPENING=str(r.TEST/"opening.lua"),RS_BATTLE="1",
                       RS_SYNC_OPENING="1",RS_ABILITY="1",RS_LAST="14075")
        else:
            state = checkpoint or root.resolve()/"menu"/("13600.mss" if case=="seed" else "10400.mss")
            env["RS_STATE"] = str(state)
        with (folder/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=230",target,r.TEST/"technique_help.lua"],
                                    cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=255)
        check(result.returncode==0 and target.read_bytes()==image,f"Technique replay failed in {folder}")
    (folder/"sha256.txt").write_text(r.sha(image)+"\n")


CASES = ("menu","seed","parry","slash","moon")


def replay(root,base,img):
    from concurrent.futures import ThreadPoolExecutor
    def side(name,image):
        for case in CASES:
            capture(root/name,image,case)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(side,name,image) for name,image in (("control",base),("trial",img))]
        for job in jobs:
            job.result()


def expected_menu(seed):
    """Menu call sequence, including the return to Parry after the last row."""
    rows = ["13610 slot F239 6E 1E"] if seed else []
    calls = []

    def draw(t,entry,offset,listing=False):
        ptr,count,text = entry
        calls.append((offset,count,text))
        pc = 0xC5D7A3 if listing else 0xC5DDA0
        rows.append(f"{t} {pc:06X} FD{ptr:04X} {count:02d} {offset:04X}")
        rows.append(f"{t} {pc+3:06X} {len(calls)}")

    for i,entry in enumerate((LABELS[0],LABELS[1],LABELS[2 if seed else 3])):
        draw(13623,entry,i*640,True)
    for tick,skill,fields in ((13741,15,HELP[:1]),(13830,17,HELP[1:3]),
                              (13920,30 if seed else 110,() if seed else HELP[3:]),
                              (14010,15,HELP[:1])):
        rows.append(f"{tick} skill {skill:02X}")
        for i,entry in enumerate(fields):
            draw(tick,entry,640*i)
    return rows,calls


def verify_staging(folder,calls):
    for i,(offset,count,text) in enumerate(calls,1):
        before,after = [(folder/f"{i}-{phase}.bin").read_bytes() for phase in ("before","after")]
        check(len(before)==len(after)==1920,"Incomplete technique staging buffer")
        expected = bytearray(before)
        expected[offset:offset+64*count:2] = shop_prompts.cell_data(text,count,1)
        check(expected==after,f"Wrong tiles or neighboring writes for {text}")


def verify_menu_screen(a,b,key,seed):
    check(a.size==b.size==(512,448),"Wrong technique menu resolution")
    diff = ImageChops.difference(a,b)
    counts = {}

    def field(entry,left,top,colors):
        _,count,text = entry
        pixels = latin.compose(text,batch.FONT)[0]
        expected = {(left+x,top+2*y+j) for x,y in pixels for j in (0,1)}
        right = left+16*count
        observed = {(x,y) for x in range(left,right) for y in range(top,top+32)
                    if b.getpixel((x,y)) in colors}
        check(expected==observed,f"Changed technique pixels for {text}")
        diff.paste((0,0,0),(left,top,right,top+32))
        counts[text] = len(expected)

    for i,entry in enumerate((LABELS[0],LABELS[1],LABELS[2 if seed else 3])):
        field(entry,48,110+i*32,{(8,8,8)} if i==2 and seed else {(255,0,0)})
    lines = {"list":(),"parry":HELP[:1],"slash":HELP[1:3],"third":() if seed else HELP[3:],
             "wrap":HELP[:1]}[key]
    for i,entry in enumerate(lines):
        field(entry,272,350+32*i,{(8,8,8),(8,8,132)})
    # The first capture falls at a change in Khalid's walking pose. Both
    # reviewed frames also occur on the unmodified Slash and Sweep screens.
    if key=="list":
        box = (40,22,88,88)
        poses = {"587bea833be7ac9d","2987246f8683f57b"}
        check(all(r.sha(im.crop(box).tobytes())[:16] in poses for im in (a,b)),
              "Unknown Khalid portrait phase")
        diff.paste((0,0,0),box)
    check(diff.getbbox() is None,f"Changed unrelated menu pixels on {key}")
    return counts


# First and last WP and HP, plus target and action, for the three input paths.
COMBAT = {"parry":("0F","8B",26,0,88),"slash":("11","80",24,0,10),"moon":("1E","80",25,0,0)}
SPOKEN = {"slash":(11369,LABELS[1]),"moon":(11385,LABELS[2])}


def verify_combat(rows,case):
    action,target,wp,wolf,fairy = COMBAT[case]
    samples = [line.split() for line in rows if " status " in line]
    check([int(row[0]) for row in samples]==list(range(10550,12001,10)),
          f"Incomplete {case} samples")
    check(all(row[2:5]==["04",action,"FF" if int(row[0])<10570 else target] for row in samples),
          f"Changed {case} actor, action or target")
    check(samples[0][5:]==["26","74","88"] and samples[-1][5:]==list(map(str,(wp,wolf,fairy))),
          f"Changed {case} WP or enemy HP")
    calls = []
    if case in SPOKEN:
        tick,(ptr,_,_) = SPOKEN[case]
        calls = [f"{tick+i} {pc} FD{ptr:04X} 0D0E 7" for i,pc in enumerate(("C2CC1A","C2CC1E"))]
    check([line for line in rows if " status " not in line]==calls,f"Changed {case} announcement timing")
    return len(samples)


def verify_bubble(a,b,text):
    check(a.size==b.size==(256,224),"Wrong battle resolution")
    diff = ImageChops.difference(a,b)
    ink,width = latin.compose(text,batch.FONT)
    expected = {(96+(80-width)//2+x,103+y) for x,y in ink}
    seen = {(x,y) for x in range(96,176) for y in range(103,119) if b.getpixel((x,y))==(24,24,24)}
    check(expected==seen,f"Changed {text} speech pixels")
    diff.paste((0,0,0),(96,103,176,119))
    check(diff.getbbox() is None,f"Changed {text} punctuation or surrounding battle")
    return len(seen)


def verify(root,base,img):
    root = Path(root)
    check(apply(base)==img,"Control differs outside the technique edits")
    report = dict(menu_screens=0,rows=0,samples=0,pixels={},spoken={})
    for case in CASES:
        left,right = root/"control"/case,root/"trial"/case
        for d,im in ((left,base),(right,img)):
            check((d/"sha256.txt").read_text().strip()==r.sha(im),"Technique replay image mismatch")
        rows = (left/"rows.tsv").read_text().splitlines()
        check(rows==(right/"rows.tsv").read_text().splitlines(),f"Changed {case} replay state")

        def pair(key):
            result = []
            for d in (left,right):
                with Image.open(d/f"{key}.png") as screen:
                    result.append(screen.convert("RGB"))
            return result

        if case=="menu":
            trace = r.read_trace(left)
            check(trace==r.read_trace(right) and trace[-1]==(14075,"done","0"),"Changed opening or skill trace")
            ability.verify_combat(trace)
        if case in ("menu","seed"):
            expected,calls = expected_menu(case=="seed")
            check(rows==expected,f"Wrong {case} skill order, help source or timing")
            verify_staging(right,calls)
            report["rows"] += len(calls)
            for key in ("list","parry","slash","third","wrap"):
                report["pixels"].update(verify_menu_screen(*pair(key),key,case=="seed"))
                report["menu_screens"] += 1
            continue
        report["samples"] += verify_combat(rows,case)
        def command_mask(screen):
            return bytes({(222,222,222):1,(24,24,24):2}.get(c,0)
                         for c in screen.crop((23,0,256,100)).getdata())
        old,new = map(command_mask,pair("selected"))
        check(old==new and 1 in new and 2 in new,f"Changed {case} command or WP display")
        if case in SPOKEN:
            text = SPOKEN[case][1][2]
            report["spoken"][text] = verify_bubble(*pair("speech"),text)
            before = bytearray((right/"before.bin").read_bytes())
            data = speech(text)
            check(len(before)==1024,"Incomplete speech buffer")
            before[0xC0:0x160],before[0x2C0:0x360] = data[:160],data[160:]
            check(before==(right/"after.bin").read_bytes(),"Speech staging or adjacent bytes changed")
    return report


def gallery(root):
    root = Path(root)
    markup = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Khalid’s techniques</title>
<style>body{background:#101925;color:#ebf3f9;font:16px/1.5 system-ui;max-width:1130px;margin:auto;padding:1rem}
h1,h2{color:#ffda92}img{width:100%;image-rendering:pixelated;display:block}small{color:#b9d6cd}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}@media(max-width:850px){section{display:block}}</style>
<body><small>ROMANCING SaGa 3 · MESEN · JULIAN’S OPENING</small><h1>Khalid’s techniques</h1>
<p>Khalid can use Demilune with Khamsin. His equipped technique menu lists Parry, Artful Slash and Sweep.
The final comparison shows Demilune in a controlled menu test.</p>"""]
    for key,title in (("menu/parry","Parry · 0 WP"),
                      ("menu/slash","Artful Slash · 2 WP"),
                      ("menu/third","Sweep · 0 WP"),
                      ("slash/speech","Artful Slash in battle"),
                      ("moon/speech","Demilune in battle"),
                      ("seed/third","Demilune · controlled menu test")):
        markup.append(f"<h2>{title}</h2>")
        if key=="seed/third":
            markup.append("<p>Both runs replace Sweep with Demilune in a temporary copy of the equipped list. "
                          "The name appears in black and the original game provides no help box.</p>")
        markup.append("<section>")
        for side,label in (("control","Original technique text"),("trial","English technique text")):
            data = base64.b64encode((root/side/f"{key}.png").read_bytes()).decode()
            markup.append(f'<div>{label}<img alt="{label} · {title}" src="data:image/png;base64,{data}"></div>')
        markup.append("</section>")
    markup.append("</body></html>")
    (r.WORK/"technique-help.html").write_text("\n".join(markup),encoding="utf-8")


def run(root,base,img):
    root = Path(root)
    check(apply(base)==img,"Expected only the technique edits")
    replay(root,base,img)
    report = verify(root,base,img)
    gallery(root)
    return report


if __name__=="__main__":
    from . import player_names
    root = Path(tempfile.mkdtemp(dir=r.WORK,prefix="technique-help-"))
    print(root,flush=True)
    base = player_names.build()[1]
    check(r.sha(base)==NAMES,"Changed Names baseline")
    print(json.dumps(run(root,base,apply(base)),indent=2))
