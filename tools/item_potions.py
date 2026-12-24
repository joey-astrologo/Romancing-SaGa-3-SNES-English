"""Private exact-size potion panels in the combined battle trial."""
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
import json
import sqlite3
from PIL import ImageChops
import struct
from . import battle_brook, item_help_use as use, weapon_skill_audit as weapon
from .remaster import check

r=use.r
ROOT=r.WORK/"item-potions"
PARENT=weapon.TRIAL
TRIAL="141d56353e469f5c42691acaae3d5bc97a8be972420f41de1b72ddd4e00af8d0"
CODE=0x5d0000
HOOKS=((0x23813,"2294e3d9","2200005d"),(0x2cc78,"22205efa","2220005d"))
NAMES={0:("Balm",2),3:("Panacea",3),4:("Depetrifier",4)}
CASES={"balm":1,"panacea":2,"depetrifier":4}


def records(image):
    rows={}
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for i in range(8):
            row=db.execute("""SELECT s.offset,s.raw,s.decoded,s.archive_ja,s.archive_en,s.unity_en
                           FROM slots s JOIN strings t ON s.category=t.category AND s.slot+1=t.id
                           AND s.archive_en=t.en AND s.archive_ja=t.ja WHERE s.category='items' AND s.slot=?""",
                           (i,)).fetchone()
            check(row is not None,"Missing potion source")
            pos,raw,orig,ja,en,unity=row
            check(pos==0x3d0280+8*i and image[pos:pos+8]==raw and orig==ja and en==unity,
                  "Unexpected potion name")
            size=len(orig)
            width=battle_brook.latin.compose(en,battle_brook.batch.FONT)[1]
            rows[i]=dict(name=en,source=ja,cells=size,width=width,record=i+1)
    check({i:(row["name"],row["cells"]) for i,row in rows.items() if row["width"]<=16*row["cells"]}==NAMES,
          "Changed set of fitting names")
    return rows


def edits(image):
    check(r.sha(image)==PARENT,"Expected 61525b1d")
    records(image)
    check(image[CODE:CODE+0x700]==image[0x1d0000:0x1d0700],"Occupied potion mirror")
    code=battle_brook.name_entry.assemble("item_potions")
    check(len(code)<=512,"Potion hooks too large")
    result=[(CODE,code)]
    for pos,old,new in HOOKS:
        start=bytes.fromhex(new)[1]
        check(image[pos:pos+4]==bytes.fromhex(old)==code[start:start+4],
              "Changed command hook")
        result.append((pos,bytes.fromhex(new)))
    for address,(name,cells) in zip((0x200,0x2a0,0x380),NAMES.values()):
        tiles=battle_brook.tiles(name,cells,False)
        check(len(tiles)==32+cells*64,"Unexpected potion tile size")
        result.append((CODE+address,tiles))
    return sorted(result)


def apply(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    total=sum(out)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",out,pos,total^65535,total)
    check(sum(out)&65535==total and r.sha(out)==TRIAL,"Unexpected potion cartridge")
    return bytes(out)


def replay(root,image):
    with ThreadPoolExecutor(2) as pool:
        jobs=[]
        for label,cart in (("control",image),("trial",apply(image))):
            d=root.resolve()/label
            d.mkdir(parents=True,exist_ok=True)
            for case,mode in CASES.items():
                jobs.append(pool.submit(weapon.creation_cedar.capture,d/case,cart,mode,driver="item_potions.lua"))
        for job in jobs:
            job.result()


TRACES={"balm":"2bb31a23e365684d9ae3df237b6eb9ca8ecec602388fa5ff319ee5595a90c97b",
        "panacea":"b77c4fed47dcb3144fbbfdf9965217461197120eefb7d9240364468555f44fcd",
        "depetrifier":"377c460a180b70976248ca17a5829301d07b4c3d98965dd9a3f05bd71c757e2b"}
DRAWS={"balm":"bd9d76793157a4cabb6691de25894fbfa9db834bafe3af0b71ec4f4802c52b0d",
       "panacea":"c6a745f25975aeb712089737d12c396e49273c3241ec8bca5d7b1c6114d1acab",
       "depetrifier":"73569f6ca0a8acf3b746cf57e483ac487efd7957280205c0f187962da612aeb0"}


def trace(folder,case,digest):
    check((folder/"image.sha256").read_text().strip()==digest
          and (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Unexpected battle input")
    check(r.sha((folder/"trace.tsv").read_bytes())==TRACES[case],"Changed setup, item use or battle timing")
    rows=r.read_trace(folder)
    if case!="depetrifier":
        seq=use.combat(rows,case)
    else:
        seq=use.samples(rows,"combat",8099,10147,10)
        check(use.changes(seq,1)==[(8099,999),(8711,693),(8896,893),(9430,819),(9526,760)]
              and use.changes(seq,7)==[(8099,4),(8852,255)] and use.changes(seq,9)==[(8099,4)],
              "Unexpected Depetrifier battle")
    return use.changes(seq,1)


def staging(old,new,case,item):
    check(r.sha((old/"draw.tsv").read_bytes())==DRAWS[case],"Unexpected draw paths")
    expected=(old/"draw.tsv").read_text()
    if case=="balm":
        # Both short windows are independently checked in video RAM below.
        for start in ("8467 FEAADA 7EF301","8467 FEB585 7EF301","9190 FEB585 7EF300"):
            check(expected.count(start)==1,"Unexpected actor-name path")
            expected=expected.replace(start,str(int(start[:4])+1)+start[4:])
    check((new/"draw.tsv").read_text()==expected,"Changed text calls or timing")
    name,cells=NAMES[item]
    target=0xfd0280+8*item
    strips=battle_brook.tiles(name,cells,False)
    half=len(strips)//2
    names=set()
    writes=0
    for line in expected.splitlines():
        f,pc,source,pos,width,*rest=line.split()
        if pc not in ("C2380F","C23817","C2CC78","C2CC7C"):
            continue
        file=f"{f}-{source}-{pc}.bin".lower()
        check(file not in names,"Duplicated draw snapshot")
        names.add(file)
        block=bytearray((old/file).read_bytes())
        if pc in ("C23817","C2CC7C") and int(source,16)==target:
            check(pos==("0404" if pc=="C23817" else "0105") and int(width,16)==cells and
                  rest[:3]==["00","08","153D"],"Unexpected potion position")
            for j,start in enumerate((48,560)):
                block[start:start+half]=strips[j*half:(j+1)*half]
            writes+=1
        check(len(block)==1024 and block==(new/file).read_bytes(),"Changed neighboring tiles on "+file)
    check(writes==(3 if item==4 else 5),"Missing potion draws")
    return writes


def vram(old,new):
    total=0
    for first,upload,stage in ((8462,8470,8465),(9186,9194,9189)):
        for frame in range(first,first+19):
            a,b=[(d/f"{frame}.vram").read_bytes() for d in (old,new)]
            check(len(a)==len(b)==65536,"Incomplete VRAM recording")
            expected=bytearray(a)
            if frame>=upload:
                for pos in (0x4830,0x4a30):
                    offset=pos-0x4800
                    for folder,raw in ((old,a),(new,b)):
                        src=(folder/f"{stage}-fd0280-c23817.bin").read_bytes()
                        check(raw[pos:pos+80]==src[offset:offset+80],"Missed Balm transfer")
                    expected[pos:pos+80]=b[pos:pos+80]
                check(sum(x!=y for x,y in zip(a,b))==98,"Changed Balm glyph bytes")
            check(expected==b,"Changed actor tiles or upload timing")
            total+=1
    return total


def screen(a,b,name,cells,action):
    check(a.size==b.size==(256,224),"Unexpected potion resolution")
    left,top=(248-16*cells,7) if action else (32,31)
    ink,width=battle_brook.latin.compose(name,battle_brook.batch.FONT)
    outline={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,-1),(0,1))}-ink
    for color,wanted in (((222,222,222),ink),((24,24,24),outline)):
        got={(x,y) for x in range(-2,cells*16) for y in range(16) if b.getpixel((x+left,y+top))==color}
        check(got==wanted,"Wrong Bold ink or outline for "+name)
    diff=ImageChops.difference(a,b)
    check(diff.getbbox(),"Expected a Japanese control label")
    diff.paste(0,(left-2,top,left+16*cells,top+16))
    check(not diff.getbbox(),"Changed pixels outside "+name)
    return len(ink)


def verify(root=ROOT):
    parent=weapon.apply(weapon.CART.read_bytes())
    check(r.sha(apply(parent))==TRIAL,"Stale potion cartridge")
    result={}
    for item,(name,cells) in NAMES.items():
        case=name.lower()
        old,new=(root/side/case for side in ("control","trial"))
        hp=trace(old,case,PARENT)
        check(trace(new,case,TRIAL)==hp,"Changed healing")
        snapshots=use.snapshots(old,new,case)
        writes=staging(old,new,case,item)
        commands=[240,420]
        actions=[780] if item==4 else ["action580","action1530"]
        if item!=4:
            commands.append(1140 if item==0 else 1230)
        for f in commands+actions:
            points=screen(use.shot(old,f),use.shot(new,f),name,cells,f in actions)
        for f in [330,510]+([] if item==4 else ([1200,1740,1890] if item==0 else [1290,1800,1890])):
            check(use.shot(old,f).tobytes()==use.shot(new,f).tobytes(),"Changed targeting or resumed command")
        result[case]=dict(hp=hp,calls=writes,screens=len(commands+actions),ink=points,snapshots=snapshots)
        if item==0:
            result[case]["vram"]=vram(old,new)
    return result


def gallery(root,report):
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>Battle items · Elm trial</title>
<style>body{max-width:1130px;margin:2rem auto;padding:0 1.25rem;background:#121926;color:#f6f3ee;font:17px/1.55 system-ui}
h1,h2{color:#ffe1a8;margin-bottom:.4rem}p{max-width:75ch}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0}figcaption{color:#d7e2ec;margin-bottom:.5rem}img{image-rendering:pixelated;width:100%;height:auto}
@media(max-width:660px){section{grid-template-columns:1fr}}</style>
<h1>Battle items</h1><p>Each pair shows the same moment in Mesen before and after the label change.
The command appears on the left after canceling. The action appears on the right when the item is used.
Select any image to see its original size.</p>''']
    for item,(name,cells) in NAMES.items():
        case=name.lower()
        hp=report[case]["hp"]
        i=2 if item==4 else 3
        html.append(f"<h2>{name}</h2><p>Steam item {item+1} · {16*cells} pixels available · "
                    f"HP {hp[i-1][1]} → {hp[i][1]}</p>")
        for key,tag in ((420,"Command"),(780 if item==4 else "action580","Action")):
            html.append("<section>")
            for sub,label in (("control","Before"),("trial","After")):
                path=f"{sub}/{case}/{key}.png"
                html.append(f'<figure><figcaption>{tag} · {label}</figcaption><a href="{path}">'
                            f'<img src="{path}" alt="{name} {tag} {label}"></a></figure>')
            html.append("</section>")
    html.append('''<p>The encounter and equipment are prepared by the test. Damage, targeting, cancellation and healing use
the original combat routines. Balm and Panacea are used twice. The second dose accounts for their shown HP gain.
Depetrifier is used once. This test makes no claim about status cures.</p></html>''')
    (root/"index.html").write_text("".join(html))
    (root/"report.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    gallery(ROOT,verify())
