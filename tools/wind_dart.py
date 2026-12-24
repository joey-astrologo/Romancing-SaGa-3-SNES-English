"""Trace the difference between a school spell and an injected skill ID."""
import os
from pathlib import Path
import subprocess
import tempfile
from . import regression as r
from .remaster import check

LAST=15240


def capture(root,image):
    root=root.resolve()
    root.mkdir(parents=True)
    digest=r.sha(image)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        path=Path(tmp)/"spells.sfc"
        path.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        check(r.sha(r.POWER.read_bytes())==r.POWER_SHA,"Changed reset fixture")
        (root/"initial.srm").write_bytes(r.fills()["FF"])
        env.update(HOME=tmp,RS_OUT=str(root),RS_POWER=str(r.POWER),RS_OPENING=str(r.TEST/"opening.lua"),
                   RS_BATTLE="1",RS_SYNC_OPENING="0" if digest==r.HASHES["japanese"] else "1",
                   RS_ABILITY="1",RS_LAST=str(LAST))
        with (root/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=300",path,r.TEST/"wind_dart.lua"],
                           cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=330,check=True)
        check(path.read_bytes()==image,"Changed spell cartridge")
    (root/"sha256.txt").write_text(digest+"\n")

SCHOOLS=(170,177,184,191,198,205)
HAZEL="7f8519160b46c53e261a2330c3ee82c51740fded3985702172083ea6f76ad705"
ROWAN="8f3339f39e014a994b900ffd7bb7f6bd70d3c9b8557c8d34c32f18ec145b8732"
INTERMEDIATE="30cd4df8977704e473a51350dc3637f0130151964c224461d1d6bc4bd0300f5c"
INITIAL="e31bb88b42a2d6a0b337583ca1123a3c65d8899919b9d3595b9876785a880de2"
# Left 48 pixels include the cursor. Right 32 cover both digits.
FIELDS={
    "170":(0,"f3ec064d4b86c364","d163349a9abf1a7e"),
    "school":(0,"9d67fec3143a1d96","529f918ff79aad7a"),
    "squall":(0,"b6ad8780a3356a2b","529f918ff79aad7a"),
    "shift":(1,"d8b1c8e8c5c28564","016d535a33e7ea32"),
    "intermediate":(0,"23d0b2ea130ecb42","f8402f72b511aabf"),
}


def lookup(image,key):
    """C5:46C5, including the sixteenth category's long scan."""
    p=0x3e3800
    for group in range(16):
        size=image[p]
        check(size>0 and p+size<0x3e39a5,"Invalid category bounds")
        pos=image.find(bytes([key]),p+1,p+1+size)
        if pos!=-1:
            kind=image[0x546a5+group]
            icon=image[0x546b5+kind]
            raw=image[0x3e0f0d+key*14]
            return pos,group,icon,255 if raw&64 else raw&31
        p+=size+2
    check(p==0x3e39a6,"Changed end of skill lookup")
    return None


def check_school(image):
    reference=r.rom_bytes()
    for start,end in ((0x546a5,0x54957),(0x5530e,0x55435),(0x554cd,0x55558),
                      (0x5de48,0x5de62),(0x3e3800,0x3e39a5),(0x3e184c,0x3e1a98)):
        check(image[start:end]==reference[start:end],f"Changed spell data at {start:06X}")
    check(image[0x5530e:0x55314]==bytes(SCHOOLS),"Changed school starters")
    for key in SCHOOLS:
        check(lookup(image,key) is None and image[0x3e0f0d+14*key]&31==1,"Changed basic spell")
    check(lookup(image,171)==(0x3e3879,8,5,3),"Changed Snooze record")


def records(initial):
    check(r.sha(initial)==INITIAL and initial[42:48]==bytes((0,0,0,2,0,0))
          and initial[63:71]==b"\xff"*8,"Wrong original Thomas")
    def state(level,ids):
        data=bytearray(initial)
        data[42:48]=bytes([level])+bytes(5)
        data[63:63+len(ids)]=bytes(ids)
        return data
    return {"170":state(0,range(170,177)),"school":state(2,()),"squall":initial,
            "shift":state(0,(171,170)),"restore":initial}


def check_field(path,key):
    from PIL import Image
    with Image.open(path) as shot:
        im=shot.convert("RGB")
    row,icon,cost=FIELDS[key]
    check(im.size==(512,448),"Wrong Spells resolution")
    y=94+32*row
    for left,right,digest in ((0,48,icon),(208,240,cost)):
        check(r.sha(im.crop((left,y,right,y+32)).tobytes())[:16]==digest,
              f"Unexpected {key} icon or cost at {left}")
    return im


def check_trace(folder):
    raw=(folder/"cost.tsv").read_text()
    # The new name reader advances the graphics pointer in EB. Its
    # stores to $0606..0607 leave the same bytes as the C5 reader.
    if (folder/"sha256.txt").read_text().strip()==ROWAN:
        check(raw.count("EBF379 EBF379")==20,"Changed name reader writes")
        raw=raw.replace("EBF379 EBF379","C5DE5A C5DE5A")
    rows=raw.splitlines()
    check((folder/"trace.tsv").read_text().splitlines()[-1]==f"{LAST}\tdone\t0","Incomplete replay")
    pages={}
    for row in rows:
        tick,op,*fields=row.split()
        if op=="page":
            key,=fields
            pages[key]=[]
        elif op=="screen":
            check(fields==[key,"0"],"Unexpected selected spell")
        else:
            pages[key].append((op,*fields))
    check(list(pages)==["170","school","squall","shift","restore"],"Wrong spell pages")
    for key,expected in zip(pages,("00AA","00AA","00BF","00AB","00BF")):
        check([v[4] for v in pages[key] if v[0]=="C542A1"]==[expected],"Wrong selected help")
    for key in ("school","squall","restore"):
        check(len(pages[key])==1,"Basic row used equipped spell lookup")
    for key,row,icon,cost,writer in (("170","00","02","16","C55362"),("shift","01","05","00","C5F75F")):
        calls=[v for v in pages[key] if v[2]=="AA" and v[1]==row]
        check([v[0] for v in calls]==["C54839","C546EE","C5483C","C5485E","C548CE","C548D1"],
              "Expected equipped Wind Dart to miss")
        check(calls[1][4:6]==("0010","01A6") and calls[3][6]==icon and calls[4][3]==cost
              and all(v[7:9]==(icon,cost) and v[10:]==("C5DE5A",writer) for v in calls[:3]),
              "Unexpected stale fields")
    check([int(v[3],16) for v in pages["170"] if v[0]=="C548CE"]==[22,3,5,4,5,8,18],
          "Unexpected costs for injected page")
    check(r.sha(raw.encode())=="a5c0795a8dba62b5b5577e08286486fe79e5ae8b1ec4c42f9768396c99ec6bb0",
          "Changed replay timing or registers")
    return rows


def verify(root,references=r.WORK):
    from PIL import ImageChops
    baseline=root/"japanese"
    initial=(baseline/"initial.bin").read_bytes()
    expected=records(initial)
    traces=[]
    carts={key:(references/key/"test.sfc").read_bytes() for key in ("hazel2","rowan3","rowan4")}
    for key,digest in (("hazel2",HAZEL),("rowan3",INTERMEDIATE),("rowan4",ROWAN)):
        image=carts[key]
        folder=references/key/"spells"
        check(r.sha(image)==digest==(folder/"sha256.txt").read_text().strip(),"Wrong assisted evidence")
        check((folder/"170.bin").read_bytes()==expected["170"],"Different assisted Thomas")
        check_field(folder/"170.png","intermediate" if key=="rowan3" else "170")
    check(lookup(carts["rowan3"],170)==(0x3e38ff,15,31,1),"Expected the historical false match")
    check_school(carts["hazel2"])
    for folder,image in ((baseline,r.rom_bytes()),(root/"rowan",carts["rowan4"])):
        check_school(image)
        check((folder/"sha256.txt").read_text().strip()==r.sha(image) and
              (folder/"initial.bin").read_bytes()==initial,"Wrong cartridge or party record")
        traces.append(check_trace(folder))
        for key,raw in expected.items():
            check((folder/(key+".bin")).read_bytes()==raw,"Changed Thomas record on "+key)
            check_field(folder/(key+".png"),"squall" if key=="restore" else key)
    check(traces[0]==traces[1],"Changed menu trace")
    paired=check_field(root/"rowan/170.png","170")
    for key,boxes in (("rowan4",()),("hazel2",((40,22,88,86),)),
                      ("rowan3",((0,94,48,126),(208,94,240,126)))):
        shot=check_field(references/key/"spells/170.png","intermediate" if key=="rowan3" else "170")
        diff=ImageChops.difference(paired,shot)
        for box in boxes:
            diff.paste(0,box)
        check(diff.getbbox() is None,"Changed reference screen "+key)
    for side,digest in (("control",HAZEL),("trial",ROWAN)):
        folder=references/"rowan4"/"natural"/side
        check((folder/"sha256.txt").read_text().strip()==digest and
              (folder/"Thomas.bin").read_bytes()[384:512]==initial,"Unexpected natural Thomas")
        check_field(folder/"Thomas.png","squall")
    for key in ("170","school","shift","squall"):
        first=check_field(baseline/(key+".png"),key)
        second=check_field(root/"rowan"/(key+".png"),key)
        diff=ImageChops.difference(first,second)
        n={"170":7,"school":1,"shift":2,"squall":1}[key]
        for box in ((36,22,92,88),(112,48,172,74),(48,94,208,94+32*n),(272,350,512,382)):
            diff.paste(0,box)
        check(diff.getbbox() is None,"Changed surrounding pixels on "+key)
    return dict(trace_rows=len(traces[0]),forced_cost=22,second_row_cost=0,school_cost=1,
                natural_squall_cost=1,trial=ROWAN)


def gallery(root,references=r.WORK):
    from base64 import b64encode
    import json
    report=verify(root,references)
    (root/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wind Dart · Spell menu evidence</title>
<style>
body{font:17px/1.5 system-ui;color:#f1efe8;background:#161921;margin:2rem auto;padding:0 1rem;max-width:1050px}
h1,h2{line-height:1.18;color:#ffe39b}h2{margin:2rem 0 .6rem}
p{max-width:78ch}strong{color:#a6e5ca}figure{margin:0}figcaption{margin:.6rem 0}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
img{width:100%;image-rendering:pixelated;display:block}
small{color:#bbbfd0}@media(max-width:720px){section{grid-template-columns:1fr}}
</style><body><h1>Wind Dart costs 1 JP</h1>
<p>The school grants Wind Dart automatically. Its blue row shows <strong>1 JP</strong>
with the wind icon in both languages. The crossed swords and 22 appear when a test puts
the spell into the wrong list.</p>''']
    jp=root/"japanese"
    en=root/"rowan"
    def pair(title,description,first,second):
        html.append(f"<h2>{title}</h2><p>{description}</p><section>")
        for caption,path in (first,second):
            image=b64encode(path.read_bytes()).decode()
            html.append(f'<figure><figcaption>{caption}</figcaption>'
                        f'<img alt="{caption}" src="data:image/png;base64,{image}"></figure>')
        html.append("</section>")
    pair("The school grants the spell",
         "For this test Thomas has level 2 in the wind school and eight empty manual slots. "
         "The game supplies the blue row, icon and number. No cost or icon was injected.",
         ("Japanese Rev 1 · Wind Dart, 1 JP",jp/"school.png"),
         ("Rowan · Wind Dart, 1 JP",en/"school.png"))
    pair("Why the seven-name test shows 22",
         "This older layout test clears all school levels and inserts seven IDs manually. "
         "Wind Dart has no entry in that lookup. The game reuses temporary values from drawing the page.",
         ("Japanese Rev 1 · Forced first row",jp/"170.png"),
         ("Rowan · Forced first row",references/"rowan4/spells/170.png"))
    pair("The misleading intermediate result",
         "Hazel matches the Japanese screen. A discarded test build put code inside the lookup table. "
         "One byte matched Wind Dart by accident. The black 1 has a different icon from the blue school row. "
         "Rowan restores the original table.",
         ("Hazel · Forced first row",references/"hazel2/spells/170.png"),
         ("30cd4df8 · Intermediate test only",references/"rowan3/spells/170.png"))
    pair("Move the same ID down one row",
         "Snooze now comes first. Wind Dart inherits 0 from the previous row instead of 22. "
         "Both forced values are artifacts of this test.",
         ("Japanese Rev 1 · Wind Dart second",jp/"shift.png"),
         ("Rowan · Wind Dart second",en/"shift.png"))
    pair("Thomas’s ordinary spell list",
         "These controller-only captures leave the character record untouched. "
         "Thomas starts with Squall at 1 JP and keeps all 6 JP while browsing.",
         ("Hazel · Squall",references/"rowan4/natural/control/Thomas.png"),
         ("Rowan · Squall",references/"rowan4/natural/trial/Thomas.png"))
    html.append("<p><small>Mesen · Menu display only. No spell was cast. "
                "The diagnostic setup changes emulator memory and leaves the ROM and player saves untouched."
                "</small></p></body></html>")
    output=root/"index.html"
    output.write_text("\n".join(html))
    return output


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--capture",action="store_true")
    args=parser.parse_args()
    if args.capture:
        capture(args.root/"japanese",r.rom_bytes())
        capture(args.root/"rowan",(r.WORK/"rowan4/test.sfc").read_bytes())
    print(gallery(args.root))
