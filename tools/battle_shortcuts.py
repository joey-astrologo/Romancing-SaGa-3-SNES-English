"""Defend and Flee shortcuts on the protected, centered spell trial."""
from contextlib import closing
import sqlite3
from . import magnolia_center as center, battle_brook as brook, battle_techniques, spell_menu
from .remaster import check

r=center.r
ROOT=r.WORK/"catalpa-battle"
CART=center.ROOT/"trial/test.sfc"
BASE=center.SHA
CODE=0x5e6800
CASES=("defend","flee","bow","spear","balm","punch","squall","second","party","skills")
LABELS={0x9b16:(0x25,242,258,"防御","Defend","21a221aa"),
        0x9a00:(0,243,259,"退却","Flee","21ad21e0")}


def record(folder,image,cases=CASES):
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    folder.mkdir(parents=True)
    (folder/"test.sfc").write_bytes(image)
    shutil.copyfile(center.CONTROL/"start.mss",folder/"start.mss")
    def run(name):
        spell_menu.capture(folder/name,image,script="battle_shortcuts.lua",last=13300,tavern_hold=5850)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(run,[k for k in cases if k!="skills"]))
    if "skills" in cases:
        run("skills")


def masks(name):
    """Five interior tiles plus the native left border, in both rows."""
    src=brook.tiles(name,3,False)
    return src[:96]+src[112:208]


def edits(image):
    check(r.sha(image)==BASE,"Expected centered parent")
    check(image[CODE:0x5e7000]==image[0x1e6800:0x1e7000],"Occupied shortcut mirror")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for addr,(index,system,skill,ja,en,src)in LABELS.items():
            ptr=0x3d9800+index*2
            check(0x9a00+int.from_bytes(image[ptr:ptr+2],"little")==addr and
                  image[0x3d0000+addr:0x3d0004+addr]==bytes.fromhex(src),"Unexpected SFC source")
            for record in (("system",system),("skills",skill)):
                check(db.execute("SELECT ja,en FROM strings WHERE category=? AND id=?",record).fetchall()==
                      [(ja,en)],"Changed Steam text")
    check(image[0x3fe172:0x3fe17a]==bytes.fromhex("22daaafe08c22048") and
          image[0x23813:0x23817]==bytes.fromhex("2260405d"),"Changed command chains")
    code=brook.name_entry.assemble("battle_shortcuts")
    check(len(code)<=512 and code[:3]==code[128:131]==bytes.fromhex("200069"),"Wrong entry points")
    chunks=[(CODE,code),(CODE+512,masks("Defend")+masks("Flee"))]
    for pos,target in ((0x23c48,CODE),(0x23c79,CODE),(0x23d1a,CODE+128)):
        check(image[pos:pos+10]==bytes.fromhex("22daaafea51e29ef851e"),"Unexpected shortcut")
        chunks.append((pos,b"\x22"+target.to_bytes(3,"little")))
    return sorted(chunks)


def apply(image):
    return center.m.yew.join(image,image,edits(image))


SHA="edea8c38bcf82ea50ba1006414d4894b927cdf61a4e8ab039d50094c27cf0d0a"
PAIR=ROOT/"final"
RESTORE={0x0a78:("Khamsin",5),0x02c0:("Longsword",4),0x0370:("Hand Axe",4),
         0x0498:("Hunting Bow",4),0x0448:("Long Spear",6),0x0288:("Quality Balm",5),
         0x9a0d:("Punch",3),0x2f36:("Squall",4),0x2c0c:("Sweep",6),
         0x2856:("Parry",4),0x286a:("Artful Slash",5),0x28ec:("Demilune",5)}
FOLLOW={0x3792:("enemy_skills",149,"パワーセーブ","Conserve Strength"),
        0x3864:("enemy_skills",170,"ウインドダート","Wind Dart"),
        0x2cde:("skills",131,"でたらめ矢","Rapid Volley")}


def replay(folder):
    image=CART.read_bytes()
    trial=apply(image)
    check(r.sha(trial)==SHA,"Different build")
    record(folder/"control",image)
    record(folder/"trial",trial)


def pattern(ptr):
    if ptr in LABELS:
        name=LABELS[ptr][4]
        return name,masks(name)
    name,cells=RESTORE[ptr]
    data=battle_techniques.bow()if name=="Hunting Bow"else brook.tiles(name,cells,False)
    if ptr in (0x0448,0x2c0c,0x2f36):
        n=len(data)//2
        data=data[:n-16]+data[n:-16]
    return name,data


def staged(left,right,i,a,b):
    def load(folder,row):
        return (folder/f"{i:02d}-{row[1]}.bin").read_bytes()
    ptr=int(a[2][-4:],16)
    row=int(a[6],16)
    check(a[2:8]==b[2:8]and a[2][:2]=="FD"and 0<=row<4 and int(a[3],16)==0x404+row*512,
          "Changed shortcut pointer or row")
    name,data=pattern(ptr)
    n=len(data)//2
    check(n<=16+32*int(a[4],16),"Overflow")
    before=bytearray(load(right,a))
    direct=load(right,b)
    old=load(left,b)
    base=0xa30+row*1024
    for j in range(2):
        p=base+j*512
        before[p:p+n]=data[j*n:j*n+n]
    check(len(old)==len(direct)==12288 and before==direct,"Unexpected staging for "+name)
    return name,row,old,direct


def visible(left,right,i,row,name,width):
    pics=[center.m.art.picture(d/f"{i:02d}.png") for d in (left,right)]
    points=brook.latin.compose(name,brook.batch.FONT)[0]
    if name=="Hunting Bow":
        points=brook.latin.compose("Hunting",brook.batch.FONT)[0]|battle_techniques.bow_points()
    edge={(x+i,y+j)for x,y in points for i,j in ((-1,0),(1,0),(0,1),(0,-1))}-points
    y0=31+16*row
    for tone,mask in ((222,points),(24,edge)):
        ink=[{(x,y)for x in range(6,254)for y in range(2,99)if p.getpixel((x,y))==(tone,)*3} for p in pics]
        inside={(x,y)for x in range(30,32+min(width,88))for y in range(y0,y0+16)}
        check({(x-32,y-y0)for x,y in ink[1]&inside}==mask,"Wrong pixels "+name)
        check({q for q in ink[0]-inside if q[1]<47}=={q for q in ink[1]-inside if q[1]<47},
              "Wrong header, cursor, cost or frame")


def state(left,right,case,*,parent=BASE,candidate=SHA):
    from . import magnolia_slots_matrix as matrix
    matrix.sw.captured(left,parent)
    matrix.sw.captured(right,candidate)
    draw=[[(line.split())for line in (d/"draw.tsv").read_text().splitlines()]for d in (left,right)]
    a,b=draw
    check([q[:-2]for q in a]==[q[:-2]for q in b] and a,"Changed draw frame or registers")
    check((left/"layer.tsv").read_bytes()==(right/"layer.tsv").read_bytes(),"Changed PPU")
    raw=(left/"state.bin").read_bytes()
    check(len(raw)>0 and len(raw)%2308==0 and raw==(right/"state.bin").read_bytes(),"Changed game state")
    if case=="party":
        check((left/"trace.tsv").read_bytes()==(right/"trace.tsv").read_bytes(),"Changed opening")
    light=matrix.timing(left,right).get("light.tsv",[])
    events=[q for q in a if q[1].startswith(("C23C","C23D"))]
    return dict(frames=len(raw)//2308,draws=len(a),vblank_changes=len(light),
                vblank_max=max([abs(q[1])for q in light]+[0]),
                max_clock=max(abs(int(x[-2])-int(y[-2]))for x,y in zip(a,b))),events


def compare(folder,case,*,parent=BASE,candidate=SHA):
    left,right=[folder/s/case for s in ("control","trial")]
    info,events=state(left,right,case,parent=parent,candidate=candidate)
    video=[(p/"video.bin").read_bytes() for p in (left,right)]
    n=0x5000+544+512
    check(events and len(events)%2==0 and len(video[0])==len(video[1])==len(events)*8*n,"Video length")
    records=[]
    current={}
    previous_actor=None
    for i,(a,b)in enumerate(zip(events[::2],events[1::2]),1):
        name,row,old,direct=staged(left,right,i,a,b)
        visible(left,right,i,row,name,int(a[4],16)*16)
        if previous_actor!=a[5]:
            current.clear()
        previous_actor=a[5]
        uploads=[]
        for f in range(16):
            sample=n*((i-1)*16+f)
            before,after=[buf[sample:sample+n]for buf in video]
            expected=bytearray(before)
            for half in range(2):
                if f==1+int(b[0])-int(a[0])+int(2*row+half>=3):
                    src=0xa30+row*1024+half*512
                    dst=0x1830+row*1024+half*512
                    current[dst]=(old[src:src+192],direct[src:src+192])
                    uploads.append(int(a[0])+1+f)
            for pos,(control,trial) in current.items():
                check(before[pos:pos+192]==control,f"Changed original transfer {case}/{i}/{f}")
                expected[pos:pos+192]=trial
            check(after==expected,f"Sprite, palette or upload mismatch {case}/{i}/{f}")
        records.append(dict(uploads=uploads,frame=int(a[0]),returned=int(b[0]),name=name,row=row+1,
                            actor=a[5],cells=int(a[4],16),index=i))
    return dict(info,entries=records)


def follow(folder,image):
    """Catalog the still-native actions selected on the unchanged Defend turn."""
    left,right=[folder/s/"defend"for s in ("control","trial")]
    events=[line.split()for line in (left/"draw.tsv").read_text().splitlines()]
    turns=[q for q in events if q[1]=="C2CC78"]
    check([int(q[2][2:],16)for q in turns]==list(FOLLOW),"Different Defend turn")
    check([q[0] for q in events if q[1]=="C2E09C"]==["11915"],"Changed victory")
    off=(11915-10401)*2308
    data=(right/"state.bin").read_bytes()
    check(data[off+20:off+22]+data[off+148:off+150]==bytes(4),"Opponent still active")
    rows=[]
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for j,((ptr,(kind,slot,ja,name)),q) in enumerate(zip(FOLLOW.items(),turns),91):
            record=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                              "WHERE category=? AND slot=?",(kind,slot)).fetchone()
            pos=0x3d0000+ptr
            check(record==(pos,ja,ja,name,image[pos:pos+10]),"Wrong action source")
            # Compare lettering only. Scenery and sprites can be one frame apart.
            direction=q[5]=="156A"
            marks=[]
            for d in (left,right):
                frame=center.m.art.picture(d/f"{j}.png")
                marks.append({(x,y)for x in (range(110,254) if direction else range(24,160))
                              for y in range(4,26) if frame.getpixel((x,y))==(222,)*3})
            check(marks[0]==marks[1]and len(marks[0])>150,"Different action frame")
            rows.append(dict(source=q[2],actor=q[5],tick=int(q[0]),japanese=ja,name=name,
                             filename=f"trial/defend/{j}.png",width=brook.batch.width(name),cells=int(q[4],16)))
    return rows


def verify(folder=PAIR,*,parent=BASE,candidate=SHA):
    image,trial=[(folder/side/"test.sfc").read_bytes()for side in ("control","trial")]
    check(r.sha(image)==parent and r.sha(trial)==candidate,"Wrong pair")
    source=CART.read_bytes()
    check(image[CODE:CODE+2048]==image[CODE-0x400000:CODE-0x400000+2048]and
          trial==center.m.yew.join(image,source,edits(source)),"Unexpected overlay")
    for side in ("control","trial"):
        check((folder/side/"start.mss").read_bytes()==(center.CONTROL/"start.mss").read_bytes(),
              "Different warm checkpoint")
    cases={k:compare(folder,k,parent=parent,candidate=candidate)for k in CASES}
    actors={"153D":"Khalid","154C":"Julian","155B":"Ellen","156A":"Sarah","1579":"Thomas"}
    entries=[e for case in cases.values()for e in case["entries"]]
    names={e["name"]for e in entries}
    check(names=={"Defend","Flee"}|{q[0]for q in RESTORE.values()}and
          {q["actor"]for q in entries}==set(actors),"Missing actor or restored name")
    for name in ("Defend","Flee"):
        check({q["row"]for q in entries if q["name"]==name}=={1,2,3,4},"Missing row")
    totals={name:sum(case[name]for case in cases.values())for name in ("frames","draws","vblank_changes")}
    totals.update(calls=len(entries),video=16*len(entries),
                  max_clock=max(q["max_clock"]for q in cases.values()),
                  vblank_max=max(q["vblank_max"]for q in cases.values()))
    check((totals["frames"],totals["calls"])==(9460,49),"Unexpected sample count")
    return dict(parent=parent,candidate=candidate,summary=totals,actors=actors,
                cases=cases,remaining=follow(folder,trial))


def gallery(folder=PAIR,*,parent=BASE,candidate=SHA):
    import json
    from html import escape
    report=verify(folder,parent=parent,candidate=candidate)
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Defend, Flee and Cancel · Opening battle</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1170px;color:#f2f5f9;background:#10171f;font:16px/1.5 system-ui,sans-serif;padding:20px}
h1,h2,h3{color:#ffdc95;margin:.25em 0}p{max-width:940px}a{color:#a8ddff}small{color:#bfd3ea}strong{color:#abebcb}
article,details{padding:15px;background:#1b2835;border:1px solid #394e63;border-radius:9px;margin:16px 0}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}figure{margin:0}
img{image-rendering:pixelated;width:100%;height:auto;margin-top:5px;border-radius:4px}summary{cursor:pointer}
nav{display:flex;gap:20px;flex-wrap:wrap}kbd{padding:0 4px;border:1px solid #aaccdf;border-radius:3px}
@media(max-width:670px){section{grid-template-columns:1fr}body{padding:8px}h1{font-size:1.55rem}}
</style>
<h1>Defend, Flee and Cancel</h1><p>On a battle command, <kbd>L</kbd> shows <strong>Defend</strong> and <kbd>R</kbd> shows <strong>Flee</strong>. Press <kbd>A</kbd> to confirm or <kbd>B</kbd> to restore the selected command. In the earlier build canceling could replace an English name with Japanese.</p>
<p>All examples use controller input. The party route starts from power-on. Other examples resume ordinary battle checkpoints, with no changes to the party, enemies or available skills. Open a screenshot for its original size.</p>
<nav><a href="#restore">Cancel and restore</a><a href="#remaining">Three remaining actions</a><a href="#all">All 49 draws</a><a href="results.json">Recorded checks</a></nav>''']
    def card(k,v):
        title=escape(v["name"])
        actor=report["actors"][v["actor"]]
        button={"Defend":"L","Flee":"R"}.get(title,"B")
        caption=f'{actor} · Row {v["row"]} · {v["cells"]} cells · Frame {v["frame"]+34}'
        out.append(f'<article><h3><kbd>{button}</kbd> {title}</h3><small>{caption}</small><section>')
        for side,display in (("control","Before"),("trial","English trial")):
            path=f'{side}/{k}/{v["index"]:02d}.png'
            out.append(f'<figure>{display}<a href="{path}"><img loading="lazy" src="{path}" alt="{display}, {title}"></a></figure>')
        out.append('</section></article>')
    for k in ("defend","flee"):
        card(k,report["cases"][k]["entries"][0])
    out.append('''<h2 id="restore">Cancel and restore</h2>
<p>Canceling now restores the same English row, including the action’s cost, the cursor and the surrounding list. These 12 names span all four command positions tested.</p>''')
    seen={"Defend","Flee"}
    for k in ("second","party","skills","spear","balm","punch","squall"):
        for v in report["cases"][k]["entries"]:
            if v["name"]not in seen:
                card(k,v)
                seen.add(v["name"])
    out.append('''<h2 id="remaining">Three remaining actions</h2>
<p>Thomas defends. Lobo, Faye and Sarah then use these moves in the same encounter. The captions give the verified Steam names. These action panels are still Japanese on both builds.</p><section>''')
    for rec in report["remaining"]:
        name=escape(rec["name"])
        path=rec["filename"]
        speaker={"1597":"Lobo","15A6":"Faye","156A":"Sarah"}[rec["actor"]]
        out.append(f'<figure><b>{speaker} · {name}</b><br><small>{rec["source"]} · Frame {rec["tick"]+20}</small><a href="{path}"><img loading="lazy" src="{path}" alt="{name}, still Japanese"></a></figure>')
    out.append('</section><h2 id="all">All 49 shortcut and cancel draws</h2>')
    for k,route in report["cases"].items():
        out.append(f'<details><summary>{k.capitalize()} · {route["frames"]:,} combat samples</summary>')
        for v in route["entries"]:
            card(k,v)
        out.append("</details>")
    out.append("</html>")
    (folder/"results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    (folder/"index.html").write_text("\n".join(out))
    return report
