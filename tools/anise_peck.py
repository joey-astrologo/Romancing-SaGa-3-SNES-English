"""A second Peck actor and the Lobo 1107 lower title in Thomas's snow fight."""
from unittest.mock import patch
from contextlib import closing
import sqlite3
from . import clove_actions as n
from .remaster import check

r,a=n.r,n.a
ROOT=r.WORK/"anise-peck"
BASE=n.ALIGNED
CART=n.FAST/"test.sfc"
h=bytes.fromhex


def lobo():
    shape=a.b.birch.latin.compose("Lobo",a.b.birch.batch.FONT)[0]
    left=min(x for x,_ in shape)
    ink={(x-left+10,y)for x,y in shape}
    margins=min(x for x,_ in ink),43-max(x for x,_ in ink)
    check(margins==(10,10),"Changed Lobo margins")
    ink={(x-4,y)for x,y in ink}
    outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    check(all(0<=x<40 and 0<=y<16 for x,y in outline),"Clipped Lobo outline")
    data=bytearray(160)
    for y in range(16):
        for x in range(40):
            pixel=1 if (x,y)in ink else 3 if (x,y)in outline else 2*((x+y)&1)
            offset=80*(y//8)+16*(x//8)+2*(y%8)
            for bit in (0,1):
                data[offset+bit]|=(pixel>>bit&1)<<(7-x%8)
    return bytes(data),ink,outline


def wait(clocks):
    _,nop,branch,count=min((i+j,i,j,(clocks-i*14-j*22)//36)
                       for i in range(19)for j in range(19)if (clocks-i*14-j*22)%36==0)
    return b"\xea"*nop+b"\x80\0"*branch+b"\xa2"+n.word(count)


def recipe(params):
    upper,lower=params
    body=a.b.birch.name_entry.assemble("anise_peck")
    first=body[:128].rstrip(b"\0")
    second=body[128:]
    check(first[-3:]==h("4c33a0"),"Changed Peck jump")
    first=first.replace(h("a2eeee"),wait(upper))
    second=second.replace(h("a2eeee"),wait(lower))
    check(max(len(first),len(second))<=128,"Snow title readers overlap")
    return [(0x3e9fcc,h("5c80d15e")),(0x5ea01e,h("55")),(0x5ea025,h("4e")),
            (0x5ea06c,h("c9a615 f009 4c74a0 68285cdaaafe 4c00d1")),
            (0x5ed100,first),(0x5ed180,second),(0x5ed200,lobo()[0])]


PARAMS=(60504,67116)
FRAMES=(*range(90960,91210),*range(95360,101390))


def worker(digest,route):
    check(route=="snow","Unknown route")
    with patch.object(n,"RANGE",FRAMES):
        n.worker(digest)


def capture(folder,image):
    n.th.loanne_gate.h._capture(folder,image,r.sha(image),"snow",module="tools.anise_peck")


if __name__=="__main__":
    import sys
    worker(*sys.argv[1:])


SHA="95e45987ce95ee340414de58eabe7b665179372ea4abfec4d3804694ef3f19cf"


def guard(image):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for kind,index,pc,count,jp,en in (("enemy_skills",40,0x3d3350,10,"クチバシ","Peck"),
                                          ("enemies",32,0x3d0b80,8,"地狼","Lobo")):
            result=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                              "WHERE category=? AND slot=?",(kind,index)).fetchone()
            check(result==(pc,image[pc:pc+count],jp,jp,en),"Unmatched Steam name for "+en)
    for p,end,digest in (
        (0x5ea000,0x5ea080,"ed3c2bf5d99c91084aeb2932465d579e30f5c3ae30fbcfddfcd45faa3c97e5c0"),
        (0x3e9fb9,0x3e9ff1,"738865b2c873e040a62a4ed6993c0bfcd7f0057899c293387f64748d5588ec43"),
        (0x5ed100,0x5ed300,"138f4cc31d797f63a016bd38f826e560e93aa23a43227800ae0abc0c6bab5c16"),
        (0x3fee28,0x3fee38,"af2dd8630528292103e479d75d5605c7344d65255625039bb52cf3657acacbf3")):
        check(r.sha(image[p:end])==digest,"Changed name code or storage at "+hex(p))
    check(image[0x5ea200:0x5ea320]==a.strip(0x3350),"Changed Peck art")
    original=r.rom_bytes()
    for p,end in ((0x5ea077,0x5ea07d),(0x5ed100,0x5ed300)):
        lo=p-0x400000
        hi=end-0x400000
        check(original[lo:hi]==image[lo:hi]==image[p:end],"Occupied snow mirror")
    for target in (0x5ea07a,0x5ed100,0x5ed180,0x5ed200):
        check(target.to_bytes(3,"little")not in image,"Existing snow title reference")


def edits(image):
    check(r.sha(image)==BASE,"Expected Clove name trial")
    guard(image)
    return recipe(PARAMS)


def apply(image):
    candidate=a.k.h.yew.join(image,image,edits(image))
    check(r.sha(candidate)==SHA,"Unexpected snow title trial")
    return candidate


def pair_images():
    base=CART.read_bytes()
    return base,apply(base)


def combined_edits(source):
    parent=n.aligned(source)
    blocks=dict(n.aligned_edits(source))
    check(blocks[0x3e9fcc]==h("5c28eeff"),"Missing Lobo branch")
    for p,v in edits(parent):
        check(p==0x3e9fcc or p not in blocks,"Duplicate name span")
        blocks[p]=v
    result=sorted(blocks.items())
    check(a.k.h.yew.join(source,source,result)==apply(parent),"Incomplete combined overlay")
    return result


def mesen(root,image):
    import shutil
    for key in ("wolf","wrong","peck","oldpeck"):
        folder=root/key
        if key in ("wolf","wrong"):
            actor=0x1597 if key=="wolf"else 0x15a6
            folder.mkdir(parents=True)
            (folder/"arguments.txt").write_text(f"{0xb80} {0x1107} {0x204} 3 {actor}\n")
            shutil.copy(a.b.shortcuts.center.CONTROL/"start.mss",folder/"start.mss")
            a.b.shortcuts.spell_menu.capture(folder/"defend",image,script="clove_actions.lua",last=10740,tavern_hold=5850)
        else:
            n.ogre.q._mesen(folder,image,"redwood_reject.lua"if key=="peck"else "redwood_actions.lua")


def replay(root,base,trial):
    check(trial==apply(base),"Changed trial")
    for side,image in zip(("control","trial"),(base,trial)):
        capture(root/side/"full",image)
        mesen(root/side,image)


def wolf_picture(paths,name):
    from PIL import Image,ImageChops
    old,new=[Image.open(p/name).convert("RGB")for p in paths]
    check(old.size==new.size==(256,224)and ImageChops.difference(old,new).getbbox()==(44,135,72,150),
          "Unexpected Lobo redraw")
    data,ink,outline=lobo()
    for value,points in ((222,ink),(24,outline)):
        actual={(x-40,y-135)for x in range(36,80)for y in range(135,151)if new.getpixel((x,y))==(value,)*3}
        check(actual==points,"Wrong Lobo glyphs")
    return dict(name="Lobo",margins=[10,10],ink=len(ink),outline=len(outline))


def transfer(before,upper):
    data=a.strip(0x3350)if upper else lobo()[0]
    stride=len(data)//2
    out=bytearray(before)
    for j in (0,1):
        pos=(0x430 if upper else 0x2250)+j*512
        out[pos:pos+stride]=data[j*stride:(j+1)*stride]
    return bytes(out)


def probes(pair,images):
    results={}
    for key in ("peck","oldpeck","wolf","wrong"):
        roots=[d/key for d in pair]
        dirs=[p/"defend"for p in roots]
        action=key in ("peck","oldpeck")
        check(a.SAME(roots,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes(),"Wrong start")
        for image,d in zip(images,dirs):
            check((d/"sha256.txt").read_text().strip()==r.sha(image),"Wrong Mesen ROM")
            check(r.sha((d/"01.png").read_bytes())in {a.LIGHT[t]for t in range(10591,10595)},"Wrong canopy frame")
        if action:
            a.light_shots(dirs)
        else:
            a.SAME(dirs,"end.png")
        total=2800 if action else 335
        a.SAME(dirs,"state.bin",total*2308)
        for name in ("video.bin","layer.tsv","light.tsv","01-C23C48.bin","01-C23C4C.bin"):
            a.SAME(dirs,name)
        if action:
            logs=[(d/"turn.tsv").read_text().splitlines()for d in dirs]
            check(len(logs[0])==len(logs[1])==9,"Incomplete action trace")
            for j,(old,new)in enumerate(zip(*logs)):
                x,y=old.split(),new.split()
                delay=-4 if key=="peck"and j in (1,2)else 0
                check(x[:12]==y[:12]and x[13:]==y[13:]and int(y[12])-int(x[12])==delay,"Wrong action clock")
            check(logs[0][0].split()[2:6]==["FD3350","0105","0004","15A6"if key=="peck"else"1597"],
                  "Wrong actor fixture")
            for j in range(1,4):
                before=a.SAME(dirs,f"{j}-C2CC78.bin",12288)
                a.SAME(dirs,f"{j}-C2CC78.dp",256)
                for suffix in ("7C","A4"):
                    stem=f"{j}-C2CC{suffix}"
                    if j==1 and key=="peck":
                        check((dirs[1]/(stem+".bin")).read_bytes()==transfer(before,True),"Unexpected Peck strip")
                        old,new=[(d/(stem+".dp")).read_bytes()for d in dirs]
                        check(old[250:253]==h("41b0fe")and new==old[:250]+h("33a05e")+old[253:],
                              "Changed Peck interrupt")
                    else:
                        a.SAME(dirs,stem+".bin",12288)
                        a.SAME(dirs,stem+".dp",256)
            for picture in ("92.png","93.png"):
                a.SAME(dirs,picture)
            if key=="peck":
                a.scene(dirs,"91.png",0x3350)
            else:
                a.SAME(dirs,"91.png")
            results[key]=dict(samples=total,master=-4 if key=="peck"else 0)
        else:
            for name in ("1-C2C9D2.bin","1-C2C9D2.dp","1-C2C9E2.dp"):
                a.SAME(dirs,name)
            before=a.SAME(dirs,"1-C2C9E2.bin",0x3800)
            prior,after=[(d/"1-C2C9E6.dp").read_bytes()for d in dirs]
            expected=h("d4d15e")if key=="wolf"else h("e8b1fe")
            check(prior[250:253]==h("fcb1fe")and after==prior[:250]+expected+prior[253:],"Unexpected Lobo interrupt")
            expected=-6 if key=="wolf"else 242
            for log,hook in (("actors","1-C2C9E6"),("draw","C2CC78")):
                old,new=[(d/(log+".tsv")).read_text().splitlines()for d in dirs]
                check(len(old)==len(new)and sum(hook in row for row in old)==1,"Missing lower draw")
                for line,other in zip(old,new):
                    v,w=line.split(),other.split()
                    check(v[:-2]==w[:-2]and v[-1]==w[-1]and int(w[-2])-int(v[-2])==(expected if hook in v else 0),
                          "Changed Lobo draw")
            if key=="wolf":
                wolf_picture(dirs,"91.png")
                check((dirs[1]/"1-C2C9E6.bin").read_bytes()==transfer(before,False),"Unexpected Lobo strip")
            else:
                a.SAME(dirs,"1-C2C9E6.bin",0x3800)
                a.SAME(dirs,"91.png")
            results[key]=dict(samples=total,master=expected)
    return results


def gallery(root=ROOT):
    from base64 import b64encode
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thomas in the snow · Peck and Lobo</title>
<style>body{font:17px/1.45 system-ui;color:#e2e9f0;background:#121721;max-width:1050px;margin:2rem auto}
h1,h2{color:#fff4cb}section{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem}figure{margin:0}
img{width:100%;display:block;image-rendering:pixelated;margin-top:.6rem}</style>
<h1>Thomas in the snow</h1><p>These pairs come from matching controller runs from power-on. Both use the same Bold font and the original frames.
The top panel names the action. The lower panel names the attacking enemy.</p>"""
    paths=[root/d/"full"for d in ("control","trial")]
    for t,title,description in (
        (90989,"Helldiver uses Peck","The upper label changes from クチバシ to Peck. It has 20 clear pixels on the left and 21 on the right."),
        (95386,"Lobo uses Bite","The lower label changes from 地狼 to Lobo. It has 10 clear pixels on each side.")):
        name=f"{t}.png"
        if t==90989:
            a.scene(paths,name,0x3350)
        else:
            wolf_picture(paths,name)
        html+=f"<h2>{title} · frame {t:,}</h2><p>{description}</p><section>"
        for d,caption in zip(paths,("Before · five-name trial","After · Anise trial")):
            data=b64encode((d/name).read_bytes()).decode("ascii")
            html+=f'<figure><figcaption>{caption}</figcaption><img alt="{title}, {caption}" src="data:image/png;base64,{data}"></figure>'
        html+="</section>"
    (root/"index.html").write_text(html)


def fields(pair,images):
    from itertools import zip_longest
    import json
    for d,img in zip(pair,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(img),"Unexpected Thomas trial")
    with patch.dict(n.th.IMAGES,{"full":(BASE,CART)}):
        n.th.verify("full",pair[0].parent)
    meta=json.loads(a.SAME(pair,"core.json"))
    for key in meta["captures"].values():
        a.SAME(pair,key+".png")
    for t in n.th.RAM:
        a.SAME(pair,f"w{t}.bin",131072)
    rows={}
    altered=set()
    with (pair[0]/"field.tsv").open()as control,(pair[1]/"field.tsv").open()as trial:
        for t,(x,y)in enumerate(zip_longest(control,trial)):
            v,w=x.split(),y.split()
            check(len(v)==len(w)==16 and int(v[0])==t and v[:14]==w[:14]and v[-1]==w[-1],"Changed field at "+str(t))
            if v[14]!=w[14]:
                altered.add(t)
            rows[t]=v[14],w[14]
    check(t+1==n.th.STOP and altered==set(range(90975,91197))|set(range(95367,101375)),"Changed rendering timeline")
    with (pair[0]/"turns.tsv").open()as control,(pair[1]/"turns.tsv").open()as trial:
        changes=[]
        for t,(x,y)in enumerate(zip_longest(control,trial),8000):
            check(int(x.split()[0])==t and int(y.split()[0])==t,"Missing battle sample")
            if x!=y:
                changes.append((x.strip(),y.strip()))
    check(t==n.th.STOP and changes==[
        ("90975 fd3351 15a6 0105 0004 0010 42 50fd","90975 fd3351 15a6 0107 0004 0010 42 a03f"),
        ("95367 fd0b83 1597 1107 0003 020a 42 c2c9","95367 fd0b80 1597 1107 0003 020a 42 c2c9")],
        "Changed actor, selection, input or RNG")
    return rows,altered


def windows(pair,rows,altered,write):
    from hashlib import sha256
    from itertools import zip_longest
    from tempfile import TemporaryDirectory
    from pathlib import Path
    visible=set(range(90978,91012))|set(range(95372,95404))
    logs=[[v.split()for v in (d/"frames.tsv").read_text().splitlines()]for d in pair]
    check(all(len(log)==len(FRAMES)for log in logs),"Incomplete video")
    labels=[]
    for file,stride,expected,digest in (
        ("memory.z",131072,altered,"4b60a7df629869a175958bc399708899f8e798e4e4778763ae06a0c699858240"),
        ("screens.z",114688,visible,"657d49b03e1510bcac0cd19152fe8285e3dfc8ecd25c5477b8e3b63e1b752ccf")):
        acc=sha256()
        changes=set()
        for k,((t,x),(u,y))in enumerate(zip_longest(*(n.z.stream(d/file,stride,FRAMES)for d in pair))):
            check(t==u,"Missing paired sample")
            if file=="memory.z":
                check((r.sha(x),r.sha(y))==rows[t],"Changed WRAM packet")
            else:
                check(all(log[k]==[str(t),"256","224",r.sha(pic)]for log,pic in zip(logs,(x,y))),"Stale video")
            if x==y:
                continue
            changes.add(t)
            acc.update(t.to_bytes(4,"little")+x+y)
            if file=="memory.z":
                for p in n.z.changes(x,y):
                    check(0x1f31<=p<=0x1f65 or 0x9fa<=p<=0x9fc or 0xa77<=p<=0xa96 or
                          (t in (90975,95367)and 0x91d<=p<=0x9ad)or
                          (90975<=t<=91010 and (0x8430<=p<0x84c0 or 0x8630<=p<0x86c0))or
                          (95367<=t<=95402 and (0xa450<=p<0xa4a0 or 0xa650<=p<0xa6a0)),
                          f"Unrelated WRAM at {t}, {p:04X}")
                continue
            left,top,width=(32,7,64)if t<93000 else(40,135,40)
            start=512*top+2*left
            check(x[:start]==y[:start]and x[start+16*512:]==y[start+16*512:]and
                  all(x[p+2*width:p+512]==y[p+2*width:p+512]for p in range(start,start+16*512,512)),
                  "Changed picture outside the name")
            if t in (90989,95386):
                name=f"{t}.png"
                with TemporaryDirectory()as tmp:
                    for d,shot in zip(pair,(x,y)):
                        source=Path(tmp)/name
                        n.z.gate.a.CORE.png(source,shot,256,224,512,2)
                        if write:
                            (d/name).write_bytes(source.read_bytes())
                        check((d/name).read_bytes()==source.read_bytes(),"Stale title picture")
                labels.append(a.scene(pair,name,0x3350)if t==90989 else wolf_picture(pair,name))
        check(changes==expected and acc.hexdigest()==digest,"Changed snow title evidence")
    return labels


def verify(root=ROOT,base=None,trial=None,*,write=False):
    import json
    if base is None and trial is None:
        base,trial=pair_images()
    check(base is not None and trial==apply(base),"Wrong snow trial")
    pair=[root/d for d in ("control","trial")]
    paths=[d/"full"for d in pair]
    rows,altered=fields(paths,(base,trial))
    report=dict(base=BASE,trial=SHA,total=len(rows),samples=len(FRAMES),temporary=len(altered),
                labels=windows(paths,rows,altered,write),mesen=probes(pair,(base,trial)))
    if write:
        gallery(root)
        (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report
