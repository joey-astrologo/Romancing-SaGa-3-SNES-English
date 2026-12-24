"""Isolated Thomas spell commands and announcements on the Ash follow-up."""
from contextlib import closing
import sqlite3

from . import ash_spells
from .remaster import check

spells=ash_spells.spells
r=spells.r
art=spells.art
font=art.battle_brook
ROOT=r.WORK/"ash-actions"
CART=ash_spells.ROOT/"both/test.sfc"
COMMAND=0x5b5800
ROWS={
    0xaa:(0x2e64,"ウインドダート","Wind Dart",7,1),
    0xb1:(0x2eaa,"エアスラッシュ","Air Slash",7,1),
    0xc1:(0x2f4a,"神秘の水","Libation",4,3),
}


def letters(name):
    return font.latin.compose(name,font.batch.FONT)[0]


def label(name,cells):
    """Keep the rail at the left and preserve the original final tile."""
    data=font.tiles(name,cells,False)
    row=32*cells
    return data[:row]+data[row+16:-16]


def bubble(name,cells):
    """The native renderer still places the exclamation mark."""
    first,mark,n=(128,218,192) if cells==7 else (136,204,144)
    ink=letters(name)
    dx=mark-4-max(x for x,y in ink)-first
    data=bytearray(b"\x00\xff"*n)
    for x,y in ink:
        x+=dx
        check(0<=x<n//2 and 0<=y<16,"Bubble clipped")
        j=(y//8)*n+(x//8)*16+y%8*2
        mask=128>>(x%8)
        data[j]|=mask
        data[j+1]^=mask
    return bytes(data)


def edits(image):
    check(r.sha(image)==ash_spells.TRIAL,"Expected Ash spell follow-up")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for key,(pointer,ja,name,_,_) in ROWS.items():
            row=db.execute("SELECT s.offset,s.raw,s.decoded,t.ja,t.en FROM slots s JOIN strings t "
                           "ON t.category=s.category AND t.id=s.slot+1 "
                           "WHERE s.category='skills' AND s.slot=?",(key,)).fetchall()
            addr=0x3d0000+pointer
            check(row==[(addr,image[addr:addr+10],ja,ja,name)],f"Changed {name} source")
    code=art.name_entry.assemble("ash_actions")
    check(len(code)<=512,"Action reader too large")
    data=code.ljust(512,b"\0")+b"".join(render(name,width) for render in (label,bubble)
                                         for _,_,name,width,_ in ROWS.values())
    check(len(data)==0xaa0 and image[COMMAND:COMMAND+len(data)]==
          image[COMMAND-0x400000:COMMAND-0x400000+len(data)],"Action space occupied")
    changes=[(COMMAND,data)]
    for pc,old,new in ((0x5b5384,"c9402fd036a59ec9","c9642e90364c0058"),
                       (0x5b5086,"c9362fd049a57ec9","c9642e90494c0059")):
        check(image[pc:pc+8]==bytes.fromhex(old),"Changed parent command or announcement")
        changes.append((pc,bytes.fromhex(new)))
    return sorted(changes)


def apply(image):
    result=bytearray(image)
    for p,chunk in edits(image):
        result[p:p+len(chunk)]=chunk
    return spells.parent.pine.join.banner.checksum(result)


SHA="76fb1c2e42a34870fd80ed3ff95d553b765c27875c540869861bb0fef71e07e9"
# Control call order and 2,800 sampled battle frames, including all eight
# actors, event inventory and the two bytes at 7E:0914.
PINS={
    0xaa:("cda25ed8553ecf4ac6ace21a0f4896d047baae441d7c05ed0c0927c652662d04",
          "e19df5301a2d0cd341325f0fc7c0147322748f556c7d4b1073046d5c0c9e410b"),
    0xb1:("8792abe79df3a6a694f75b708ceb1a9d28c3ae54a0ed70563125582b6ad7cf46",
          "579dcf6630bde49f116a628341e00f947dbcd5e3b41dbda0923d11f6a9577380"),
    0xc1:("c294bbdbc28461d6399ee1c38d72914160b13e7d74432623e864cefa38454f71",
          "adf4e60eea2407f8a5c7ef37e79fa4e1ef03c6f6ee5324e5fac92c7588553e8d"),
    0xc0:("765d3bf68943b4805c9765d3a6e08b756d5ba724388a9f597c3cc69fa79df755",
          "cdf64a95c86652236257a5b49065e15818ab1108f1d7e900b5c99de4f57da6f8"),
}


YEW_CONTROL="0b47da61ffa7455eefa2486ad84fd3aaec9229a214c3601f0da8691d8242534a"


def yew_pair():
    """Revert just the three action edits. Keep joined attributes and items."""
    from . import yew
    prior,image,_=yew.images()
    check(r.sha(prior)==yew.BASE and r.sha(image)==yew.SHA and image==(yew.ROOT/"trial/test.sfc").read_bytes(),
          "Wrong joined Yew image")
    source=CART.read_bytes()
    groups=edits(source)
    reverse=[(pc,source[pc:pc+len(chunk)]) for pc,chunk in groups]
    control=yew.join(image,apply(source),reverse)
    check(r.sha(control)==YEW_CONTROL and yew.join(control,source,groups)==image,"Wrong Yew spell rollback")
    return control,image


def _pair(base,image,yew):
    if yew:
        check((base,image)==yew_pair(),"Wrong Yew action pair")
    else:
        check(image==apply(base) and r.sha(image)==SHA,"Wrong spell trial")


def replay(root,base,image,*,yew=False):
    _pair(base,image,yew)
    for side,rom in (("control",base),("trial",image)):
        dest=root/side
        art.capture(dest,rom)
        for key in PINS:
            art.spell_menu.capture(dest/f"{key:02x}",rom,script="ash_actions.lua")


def command(before,after,name,cells):
    ink=letters(name)
    edge={(x+dx,y+dy) for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for tone,want in ((222,ink),(24,edge)):
        color=(tone,)*3
        # Animated scenery can differ beneath the translucent menu. Compare all
        # opaque lettering, shadows, costs, borders, glove and actor heading.
        marks=[{(x,y) for x in range(8,248) for y in range(2,52) if pic.getpixel((x,y))==color}
               for pic in (before,after)]
        area={(x,y) for x in range(30,24+cells*16) for y in range(31,47)}
        check(marks[0]-area==marks[1]-area and any(x>=184 for x,y in marks[0]),
              "Changed name, frame, MP or cost")
        check({(x-32,y-31) for x,y in marks[1]&area}==want,"Clipped or stray command pixels")
    return len(ink)


def announcement(before,after,name,cells):
    start,stop,old,new=(128,234,232,218) if cells==7 else (136,208,204,204)
    ink=letters(name)
    dx=new-4-max(x for x,y in ink)
    punctuation={y for y in range(151,167) if before.getpixel((old,y))==(24,)*3}
    check(len(punctuation)==9,"Missing native exclamation mark")
    expected=before.copy()
    for x in range(start,stop):
        for y in range(151,167):
            black=(x-dx,y-151) in ink or (x==new and y in punctuation)
            expected.putpixel((x,y),(24,)*3 if black else (123,107,90))
    check(expected.tobytes()==after.tobytes(),"Unexpected announcement spacing or scenery change")


def buffers(left,right,name,cells):
    # Replace only the two observed tile rows, retaining every adjacent byte.
    for start,stop,offset,data in (("C2380F","C23817",0xa30,label(name,cells)),
                                   ("C2CC1A","C2CC1E",0x2900 if cells==7 else 0x2910,bubble(name,cells))):
        for phase in (start,stop):
            files=list(left.glob("*-"+phase+".bin"))
            check(len(files)==1,"Missing or repeated draw")
            old=bytearray(files[0].read_bytes())
            n=len(data)//2
            if phase==stop:
                for y in (0,1):
                    p=offset+512*y
                    old[p:p+n]=data[n*y:n*y+n]
            check(len(old)==12288 and old==(right/files[0].name).read_bytes(),"Changed staging outside name")


def actions(left,right,key):
    for d in (left,right):
        check(r.sha((d/"battle.bin").read_bytes())==PINS[key][1],"Changed first battle or inventory")
    lines=(left/"actions.tsv").read_bytes()
    check(r.sha(lines)==PINS[key][0],"Unrecognized action control")
    expected=lines.decode().splitlines()
    if key in (0xaa,0xb1):
        # One 14-pixel cursor step earlier. Scratch survives the next damage draw.
        for i,line in enumerate(expected):
            row=line.split()
            shift={("11387","C2CC1E"):"1310",("11387","C2CC37"):"131E",
                   ("11652","C1B6FF"):"131E"}.get(tuple(row[:2]))
            if shift:
                row[3]=shift
                expected[i]=" ".join(row)
    check(expected==(right/"actions.tsv").read_text().splitlines(),"Changed time, cost, actor or target")
    if key==0xc0:
        check((left/"speech.png").read_bytes()==(right/"speech.png").read_bytes(),"Changed Water of Life")
        return
    _,_,name,cells,cost=ROWS[key]
    buffers(left,right,name,cells)
    shots=lambda file:[art.picture(d/(file+".png")) for d in (left,right)]
    count=command(*shots("command"),name,cells)
    announcement(*shots("speech"),name,cells)
    trace=[line.split() for line in expected]
    cast=next(row for row in trace if row[1]=="C2CC1A")
    victory=next(row for row in trace if row[1]=="C2E09C")
    check(cast[2]==f"FD{ROWS[key][0]:04X}" and int(cast[9],16)==6-cost and
          victory[10:12]==["0000","0000"],"Unexpected MP use or victory")
    return dict(name=name,pixels=count,mp=cost,announcement=int(cast[0]),victory=int(victory[0]))


PRIOR={
    "Squall":(4,"11181-C2CC1E.bin",
              "b0bb7b4fd5ef2b283559e63f5a4c42582cdf2b80bbc98ebeb2c56627241d40d5",
              "fe89a40c81466dd92c61abbc4aea9f1c731ca4c48e78fa2463ecf36108836838",
              ("3197a061898542ec08a3659ebd67bfd47bc5abd0e754fd67a1db6e9c3f228912",
               "960d4d1d15c3cd11427be208dd049d86ddb9aeb28c5c5bc4bd77c03f80755a93")),
    "Water of Life":(5,"11559-C2CC1E.bin",
                     "e179061c076380891cfdc84e6d8965850302885b596e69ced81ffa90254d2f15",
                     "b44c99c1a85f3024d3efefcdc70f3426316393d8ff0fd92f0cebb631095f1df1",
                     ("cc830e45aba45b212223a8a455228b25cf60a46d909658ca67265a1dbdeb16e7",
                      "817b06b0da950bbc8274286008435e733d4d741149e056b01e43ec6a2d54d141")),
}


def prior(left,right,name,*,yew):
    # The Yew captures have two observed animation phases. Pin both complete
    # images and require identical active staging, borders, cost and letters.
    cells,filename,menu,speech,frames=PRIOR[name]
    pics=[art.picture(d/"command.png") for d in (left,right)]
    for folder,pic in zip((left,right),pics):
        check(r.sha(pic.tobytes()) in (frames if yew else frames[:1]),"Unrecognized prior command frame")
        check(r.sha((folder/"10572-C23817.bin").read_bytes())==menu and
              r.sha((folder/filename).read_bytes())==speech,"Changed prior spell staging")
    command(*pics,name,cells)


def verify(root,base,image,*,yew=False):
    _pair(base,image,yew)
    left,right=root/"control",root/"trial"
    for d,digest in ((left,r.sha(base)),(right,r.sha(image))):
        for folder in [d]+[d/f"{key:02x}" for key in PINS]:
            check((folder/"sha256.txt").read_text().strip()==digest,"Wrong action image")
    prior(left,right,"Squall",yew=yew)
    prior(left/"c0",right/"c0","Water of Life",yew=yew)
    check(r.sha((left/"combat.bin").read_bytes())==
          "7d293902bf37004bacb8ea9d1c54c5a88efae3a8d01dad58df7bade09d07e446","Changed Squall route")
    for name in ("combat.bin","use.tsv","trace.tsv","labels.tsv","state.bin","11199-label.png"):
        check((left/name).read_bytes()==(right/name).read_bytes(),"Changed Squall "+name)
    reports=[]
    for key in PINS:
        code=f"{key:02x}"
        report=actions(left/code,right/code,key)
        if report:
            reports.append(report)
    return dict(sha256=r.sha(image),gap=3,spells=reports,battle_frames=2800*(1+len(PINS)))


def follow(root,image):
    """Additional Snes9x checks relative to the joined two-spell experiment."""
    import shutil
    from . import army_next
    check(r.sha(image)==SHA,"Unexpected action candidate")
    d=root/"army"
    d.mkdir(parents=True)
    shutil.copytree(ash_spells.ROOT/"both/control",d/"control")
    army_next.capture(d/"trial",image,candidate=SHA)
    spells.follow(root,image)


def verify_follow(root):
    from . import army_next, forest_outcome as fo
    army=army_next.verify_pair(root/"army",candidate=SHA)
    for file in ("trace.tsv","battle.tsv"):
        check((ash_spells.ROOT/"both/trial"/file).read_bytes()==(root/"army/trial"/file).read_bytes(),
              "Changed army replay")
    frames=screens=0
    for i in range(8):
        left,right=[d/"forest"/str(i) for d in (ash_spells.ROOT,root)]
        before,after=fo.record(left,ash_spells.TRIAL,i),fo.record(right,SHA,i)
        check(before==after,f"Changed item replay {i}")
        frames+=len(before)//fo.forest.STRIDE
        for shot in fo.forest.frames(i,True,None).values():
            check((left/(shot+".png")).read_bytes()==(right/(shot+".png")).read_bytes(),
                  f"Changed item {i} {shot}")
            screens+=1
    return dict(army=army["battle_frames"],items=frames,item_screens=screens)


def gallery(root,base,image,*,yew=False):
    report=verify(root,base,image,yew=yew)
    html=['''<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thomas · Three more spell commands</title>
<style>
body{margin:0 auto;padding:20px;max-width:1160px;color:#eff6ff;background:#131f2f;font:17px/1.5 system-ui}
h1,h2,h3{line-height:1.2;color:#ffe3a2}p{max-width:75ch}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
section{background:#1b3242;border-radius:12px;padding:0 14px 14px}
img{width:100%;display:block;image-rendering:pixelated}
.crop{aspect-ratio:144/48;overflow:hidden;position:relative;margin:0 0 14px}
.crop img{position:absolute;width:177.777778%}
@media(max-width:720px){.grid{grid-template-columns:1fr}}
</style>
<h1>Thomas · Three more spells</h1>
<p>Assisted first turns in Mesen. The test places one spell in Thomas’s temporary list.
The game handles selection, casting and MP. Both sides keep the same window size.
The enlarged detail and full frame are from the same screenshot. Select either to view the original.</p>''']
    if yew:
        html.append("<p>Yew comparison. Both sides include the battle items and compact character attributes.</p>")
    for code,info in zip(ROWS,report["spells"]):
        name=info["name"]
        html.append(f'<h2>{name} · {info["mp"]} MP</h2><div class="grid">')
        for file,label,t,x,y in (("command","Command",10597,0,8),
                                  ("speech","Announcement",11387+18 if code!=0xc1 else 11559+18,112,136)):
            for side,title in (("control","Before"),("trial","After")):
                href=f"{side}/{code:02x}/{file}.png"
                html.append(f'<section><h3>{title} · {label} · {t}</h3><a href="{href}">'
                            f'<div class="crop"><img src="{href}" style="left:{-100*x/144}%;top:{-100*y/48}%" '
                            f'alt="{name} {label} detail"></div><img src="{href}" alt="{name} {label}"></a></section>')
        html.append("</div>")
    if yew:
        html.append('''<h2>Already in English</h2>
<p>Squall uses normal controller input. Water of Life uses the assisted list.
The labels, MP costs, speech and combat samples agree. The forest behind the commands
appears in two previously observed animation poses.</p><div class="grid">''')
        for name,path,bubble in (("Squall","","11199-label"),("Water of Life","c0/","speech")):
            for side,title in (("control","Control"),("trial","Yew")):
                html.append(f'<section><h3>{name} · {title}</h3>')
                for stem in ("command",bubble):
                    src=f"{side}/{path}{stem}.png"
                    html.append(f'<a href="{src}"><img src="{src}" alt="{name} {stem}"></a>')
                html.append("</section>")
        html.append("</div>")
    html.append('''<p>Each announcement has three clear columns before the native exclamation mark.
Controls include an ordinary Squall cast from power-on and an assisted Water of Life cast.
Across all five routes the 14,000 paired battle samples matched.</p></html>''')
    (root/"index.html").write_text("\n".join(html)+"\n")
    return report
