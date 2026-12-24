"""Khalid's spear and unarmed panels, plus alternate sword attacks."""
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from . import batch, latin, name_entry, regression as r
from .remaster import check

REPLACEMENTS = {}
CODE=0x19E394
PANEL=0x2A04C0
BUBBLE=0x19E700
# Name source, native panel cells, panel row, bubble name cells, action.
ROWS={
    "spear":(0x0448,6,0,0,"Long Spear"),
    "sweep":(0x2C0C,6,1,4,"Sweep"),
    "punch":(0x9A0D,3,0,0,"Punch"),
    "cross":(0x287E,5,2,5,"Cross Slash"),
    "riptide":(0x2888,5,2,4,"Riptide"),
    "backstab":(0x2892,7,2,7,"Backstab"),
    "monsoon":(0x28C4,5,2,5,"Monsoon Slash"),
}


def tiles(text,cells,speech):
    ink,width=latin.compose(text,batch.FONT)
    span=16*cells
    check(width<=span,"Clipped battle name")
    if speech:
        ink={(x+(span-width)//2,y) for x,y in ink}
    outline={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}
    check(all(0<=x<span and 0<=y<16 for x,y in outline),"Clipped battle outline")
    data=bytearray(span*4)
    for y in range(16):
        for x in range(span):
            value=1 if (x,y) in ink else 2 if speech else 3 if (x,y) in outline else 2*((x+y)&1)
            pos=y//8*span*2+x//8*16+y%8*2
            for i in (0,1):
                data[pos+i]|=((value>>i)&1)<<(7-x%8)
    if speech:
        return bytes(data)
    edge=bytes.fromhex("fc 85 fc 86")*4
    return edge+data[:2*span]+edge+data[2*span:]


def edits(image):
    # The timing adjustment for Cross Slash skips its first two-byte
    # glyph. Keep every source field and both previous hook targets fixed.
    sources=("acaecd8ee0825050","2144c776525050505050","dfae92","2235220c233c21eb7750",
             "222b21ae221f61505050","dab7898e91b7dc505050","237e21d922fa21eb7750")
    for (ptr,*_),raw in zip(ROWS.values(),sources):
        start=0x3D0000+ptr
        check(image[start:start+len(raw)//2]==bytes.fromhex(raw),"Changed battle source")
    code=name_entry.assemble("battle_brook")
    panel=b"".join(tiles(text,n,False) for _,n,_,_,text in ROWS.values())
    speech=b"".join(tiles(text,k,True) for _,_,_,k,text in ROWS.values() if k)
    check(len(code)<=BUBBLE-CODE and BUBBLE+len(speech)<=0x19F000 and PANEL+len(panel)<=0x2A1000,
          "Battle code or data overflow")
    spans=[(CODE,code),(PANEL,panel),(BUBBLE,speech)]
    for pos,data in spans:
        check(image[pos:pos+len(data)]==b"\xff"*len(data),"Occupied battle storage")
    for pos,old,new in ((0x23813,"22 00 e6 ff","22 94 e3 d9"),(0x2CC1A,"22 00 f0 ff","22 40 e5 d9")):
        check(image[pos:pos+4]==bytes.fromhex(old),"Unexpected battle hook")
        spans.append((pos,bytes.fromhex(new)))
    return sorted(spans)


def apply(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    crc=sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,crc^65535,crc)
    return bytes(out)


def capture(root,image,case):
    folder = root/case
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp)/"techniques.sfc"
        target.write_bytes(image)
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=tmp,RS_OUT=str(folder.resolve()),RS_CASE=case)
        if case=="boot":
            check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed reset fixture")
            (folder/"initial.srm").write_bytes(r.fills()["FF"])
            env.update(RS_POWER=str(r.POWER),RS_OPENING=str(r.TEST/"opening.lua"),RS_BATTLE="1",
                       RS_SYNC_OPENING="1",RS_ABILITY="1",RS_LAST="10402")
        else:
            env["RS_STATE"] = str(root.resolve()/"boot"/"10400.mss")
        with (folder/"run.log").open("w") as log:
            result = subprocess.run([r.MESEN,"--testrunner","--timeout=230",target,r.TEST/"battle_brook.lua"],
                                    cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=255)
        check(result.returncode==0 and target.read_bytes()==image,f"Technique replay failed in {folder}")
    (folder/"sha256.txt").write_text(r.sha(image)+"\n")


CASES = ("boot","sweep","punch","cross","riptide","backstab","monsoon")


def replay(root,base,img):
    from concurrent.futures import ThreadPoolExecutor
    def side(name,image):
        for case in CASES:
            capture(root/name,image,case)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(side,name,image) for name,image in (("control",base),("trial",img))]
        for job in jobs:
            job.result()


# Action, remaining WP, wolf and fairy HP, speech draw and return.
RESULTS={
    "sweep":(110,26,0,47,11383,11384),
    "punch":(0,26,0,88,None,None),
    "cross":(19,22,0,0,11369,11369),
    "riptide":(20,22,0,88,11341,11341),
    "backstab":(21,19,0,88,11434,11435),
    "monsoon":(26,16,0,18,11021,11022),
}


def verify_panel(a,b,case):
    white,black=(222,222,222),(24,24,24)
    palette={white:1,black:2}
    check(a.size==b.size==(256,224),"Unexpected command resolution")
    replaced=set()
    hits={}
    for name in (("spear","sweep") if case=="sweep" else (case,)):
        _,cells,row,_,text=ROWS[name]
        top=31+16*row
        right=32+cells*16-(8 if cells>=6 else 0)
        points=latin.compose(text,batch.FONT)[0]
        outline={(x+u,y+v) for x,y in points for u,v in ((1,0),(-1,0),(0,1),(0,-1))}-points
        field={(x,y) for x in range(30,right) for y in range(top,top+16)}
        for color,wanted in ((white,points),(black,outline)):
            actual={(x-32,y-top) for x,y in field if b.getpixel((x,y))==color}
            check(actual==wanted,f"Changed ink or outline for {text}")
        hits[text]=len(points)
        replaced.update(field)
    # Scenery animates under the translucent checkerboard. Compare the
    # opaque frame, labels, costs and WP across both panels.
    for y in range(100):
        for x in range(256):
            if (x,y) not in replaced:
                check(palette.get(a.getpixel((x,y)))==palette.get(b.getpixel((x,y))),
                      f"Changed {case} frame or other label")
    return hits


def verify_bubble(a,b,case):
    from PIL import ImageChops
    _,_,_,cells,text=ROWS[case]
    check(a.size==b.size==(256,224),"Unexpected speech resolution")
    left=80 if cells==7 else 96
    ink,width=latin.compose(text,batch.FONT)
    expected={(left+(16*cells-width)//2+x,103+y) for x,y in ink}
    # The separate exclamation mark occupies the end of the seven-cell
    # slot. Include it in the unchanged pixels, even within the label box.
    right=left+16*cells-(8 if cells==7 else 0)
    actual={(x,y) for x in range(left,right) for y in range(103,119) if b.getpixel((x,y))==(24,24,24)}
    check(expected==actual,f"Changed {text} speech ink")
    diff=ImageChops.difference(a,b)
    diff.paste(0,(left,103,right,119))
    check(diff.getbbox() is None,f"Changed {text} punctuation or scenery")
    return len(expected)


def verify_tiles(control,trial,case,rows):
    # Each field is a pair of 8-pixel tile rows in a 1 KiB buffer.
    names={f"FD{ptr:04X}":key for key,(ptr,*_) in ROWS.items()}
    index=0
    changed=[]
    for line in rows:
        fields=line.split()
        if fields[1]!="C23817":
            continue
        index+=1
        key=names.get(fields[2])
        a,b=[(d/f"{index}-after.bin").read_bytes() for d in (control,trial)]
        check(len(a)==len(b)==1024,"Incomplete command staging")
        expected=bytearray(a)
        if key:
            changed.append(key)
            _,cells,row,_,text=ROWS[key]
            check(fields[3:]==[f"{0x0404+row*0x200:04X}",f"{cells:04X}",f"{row:02X}"],
                  f"Changed {text} command position")
            label=tiles(text,cells,False)
            stride=len(label)//2
            n=stride-(16 if cells>=6 else 0)
            for src,dst in ((0,48),(stride,560)):
                expected[dst:dst+n]=label[src:src+n]
        check(expected==b,f"Changed command transfer {case}/{index}")
    check(changed==(["spear","sweep"] if case=="sweep" else [case]),f"Unexpected commands in {case}")
    check(index==4+(2 if case=="sweep" else 1 if case=="punch" else 0),"Unexpected panel size")
    _,_,_,cells,text=ROWS[case]
    if cells:
        a,b=[(d/"after.bin").read_bytes() for d in (control,trial)]
        check(len(a)==len(b)==1024,"Incomplete speech staging")
        expected=bytearray(a)
        label=tiles(text,cells,True)
        offset=160 if cells==7 else 192
        stride=32*cells
        for start in (0,1):
            pos=offset+512*start
            expected[pos:pos+stride]=label[start*stride:(start+1)*stride]
        check(expected==b,f"Changed speech transfer for {text}")
    return index


def verify(root,base,image,*,restore=apply):
    from PIL import Image
    check(restore(base)==image,"Expected a battle-only comparison")
    result=dict(commands={},spoken={},rows=0,samples=0)
    control,trial=root/"control",root/"trial"
    for side,cart in ((control,base),(trial,image)):
        for case in CASES:
            check((side/case/"sha256.txt").read_text().strip()==r.sha(cart),"Changed battle cartridge")
    a,b=[r.read_trace(folder/"boot") for folder in (control,trial)]
    check(a==b and a[-1]==(10402,"done","0"),"Changed route to first battle")
    for case,(skill,wp,wolf,fairy,first,last) in RESULTS.items():
        folders=control/case,trial/case
        rows,other=[(d/"rows.tsv").read_text().splitlines() for d in folders]
        check(rows==other,f"Changed {case} combat or timing")
        samples=[line.split() for line in rows if " status " in line]
        check([int(line[0]) for line in samples]==list(range(10550,12001,10)),f"Incomplete {case} status")
        check(samples[0][2:]==["04",f"{skill:02X}","FF","26","74","88"]
              and samples[-1][2:4]==["04",f"{skill:02X}"]
              and samples[-1][5:]==list(map(str,(wp,wolf,fairy))),f"Unexpected {case} outcome")
        result["samples"]+=len(samples)
        for name in ("start","end"):
            a,b=[(d/f"{name}.bin").read_bytes() for d in folders]
            check(a==b and len(a)==128,f"Changed {case} combat record")
            if name=="start":
                check(a[0x37:0x3A]==bytes((15,17 if case in ("sweep","punch") else skill,110)),
                      f"Wrong {case} setup")
        result["rows"]+=verify_tiles(*folders,case,rows)
        def pair(key):
            return [Image.open(d/f"{key}.png").convert("RGB") for d in folders]
        result["commands"].update(verify_panel(*pair("command"),case))
        calls=[line for line in rows if " C2CC" in line]
        ptr,_,_,cells,text=ROWS[case]
        expected=[]
        if first:
            expected=[f"{tick} {pc} FD{ptr:04X} 0D{19-cells:02X} {cells+2:04X} 00"
                      for tick,pc in ((first,"C2CC1A"),(last,"C2CC1E"))]
            result["spoken"][text]=verify_bubble(*pair("speech"),case)
        check(calls==expected,f"Unexpected {case} announcement")
    return result


def gallery(root,target):
    from base64 import b64encode
    html=['<!doctype html><meta charset=utf-8><title>First battle · Khalid</title>',
          '<style>body{background:#18212d;color:#f3ead7;font:16px system-ui;max-width:1060px;margin:auto}'
          'img{width:49%;image-rendering:pixelated} h2{color:#ffdb8c;margin-top:2em}</style>',
          '<h1>Khalid’s first turn</h1><p>Control on the left, English trial on the right. '
          'The command and speech frames keep their original sizes. The actor header is separate.</p>']
    for case,(skill,wp,wolf,fairy,first,last) in RESULTS.items():
        title=ROWS[case][-1]
        if case=="sweep":
            title="Long Spear and Sweep"
        setup=("Controller only" if case in ("sweep","punch") else
               f"Assisted test replacing Artful Slash with skill {skill} in battle RAM")
        html.append(f'<h2>{title}</h2><p>{setup}. Khalid starts at 26 WP and ends the turn at {wp} WP.</p>')
        for key,tick in (("command",10550),("speech",last+16 if last else None)):
            if tick is None:
                continue
            html.append(f'<h3>{key.capitalize()} · frame {tick}</h3>')
            for side in ("control","trial"):
                data=b64encode((root/side/case/f"{key}.png").read_bytes()).decode()
                html.append(f'<img alt="{title} {key}, {side}" src="data:image/png;base64,{data}">')
    target.write_text("".join(html))


def replay_previous(root,base,image):
    """Retest the older handlers downstream of Brook's two hooks."""
    from concurrent.futures import ThreadPoolExecutor
    from . import technique_help, tomahawk
    def side(key,cart):
        folder = root/key
        check((folder/"boot/sha256.txt").read_text().strip()==r.sha(cart),"Wrong first-turn state")
        for case in ("parry","slash","moon"):
            technique_help.capture(folder,cart,case,checkpoint=folder/"boot/10400.mss")
        tomahawk.capture(folder/"axe",cart)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(side,key,cart) for key,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


def verify_previous(root,base,image):
    from PIL import Image
    from . import ability, technique_help as earlier, tomahawk

    def pair(case):
        for key,cart in (("control",base),("trial",image)):
            folder = root/key/case
            check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong combat image")
            yield folder

    def mask(folder,name):
        # Background scenery moves under the checkerboard between captures.
        with Image.open(folder/(name+".png")) as src:
            check(src.size==(256,224),"Wrong battle screenshot size")
            return bytes({(222,222,222):1,(24,24,24):2}.get(c,0)
                         for c in src.convert("RGB").crop((23,0,256,100)).getdata())

    samples = 0
    bubbles = {}
    for case in ("parry","slash","moon"):
        a,b = pair(case)
        rows = (b/"rows.tsv").read_text().splitlines()
        check(rows==(a/"rows.tsv").read_text().splitlines(),"Changed prior combat trace "+case)
        samples += earlier.verify_combat(rows,case)
        panel = mask(b,"selected")
        check(panel==mask(a,"selected") and 1 in panel,"Changed prior command or cost "+case)
        if case in earlier.SPOKEN:
            label = earlier.SPOKEN[case][1][2]
            screens = [Image.open(d/"speech.png").convert("RGB") for d in (a,b)]
            check(screens[0].tobytes()==screens[1].tobytes(),"Changed speech frame "+label)
            bubbles[label] = earlier.verify_bubble(*screens,label)
            for folder in (a,b):
                staged = bytearray((folder/"before.bin").read_bytes())
                tiles = earlier.speech(label)
                staged[0xc0:0x160],staged[0x2c0:0x360] = tiles[:160],tiles[160:]
                check(len(staged)==1024 and staged==(folder/"after.bin").read_bytes(),"Changed "+label)
    a,b = pair("axe")
    trace = r.read_trace(b)
    check(trace==r.read_trace(a) and trace[-1]==(13760,"done","0"),"Changed Tomahawk trace")
    ability.verify_combat(trace)
    for folder in (a,b):
        check((folder/"tomahawk.tsv").read_text().splitlines()==tomahawk.TRACE,"Changed Tomahawk timing")
        tomahawk.verify_buffers(folder)
    for key in ("hand_axe","tomahawk","remaining"):
        check(mask(a,key)==mask(b,key),"Changed Tomahawk panel "+key)
    calls = [Image.open(d/"call.png").convert("RGB") for d in (a,b)]
    bubbles["Tomahawk"] = tomahawk.compare(*calls,"call")[0]
    return dict(samples=samples+len(ability.COMBAT),bubbles=bubbles)
