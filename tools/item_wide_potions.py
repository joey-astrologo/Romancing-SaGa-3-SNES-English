"""Private Quality Balm and Supreme Balm command and action widths."""
import struct
from . import item_potions as p
from .remaster import check

r=p.r
ROOT=r.WORK/"item-wide-potions"
CODE=0x5d0800
HOOKS=((0x2384b,0x00,0xd9faa2),(0x2cc41,0x10,0xfeb585),(0x23813,0x40,0x5d0000),(0x2cc78,0x60,0x5d0020))
NAMES={1:"Quality Balm",2:"Supreme Balm"}


def edits(image):
    check(r.sha(image)==p.TRIAL,"Expected 141d5635")
    check(image[CODE:CODE+1024]==image[0x1d0800:0x1d0c00],"Occupied wide potion mirror")
    code=p.battle_brook.name_entry.assemble("item_wide_potions")
    check(len(code)<=256,"Wide potion code overflow")
    result=[(CODE,code)]
    for pos,index,target in HOOKS:
        check(image[pos:pos+4]==code[index:index+4]==b'\x22'+target.to_bytes(3,"little"),"Unexpected panel call")
        result.append((pos,b'\x22'+(CODE+index).to_bytes(3,"little")))
    rows=p.records(image)
    for item,name in NAMES.items():
        row=rows[item]
        check(row["name"]==name and row["cells"]==4 and 64<row["width"]<=80,"Changed wide name")
        result.append((CODE+256+(item-1)*352,p.battle_brook.tiles(name,5,False)))
    return sorted(result)


def apply(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    total=sum(out)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",out,pos,total^65535,total)
    check(r.sha(out)==TRIAL and sum(out)&65535==total,"Unexpected wide potion cartridge")
    return bytes(out)


TRIAL="f1e1457c77b3163c6e76d89bbb8aded426ac83ec3c0973587fc2c69e8a5bcc2a"
TRACES={1:"33d67e57a7e6fc58aba1b9f8a6784e947133a81f5e58b87078473b4c73ee51ef",
        2:"5b791e6ddf518c5fb419d20bb4702b3e905aabd5d0e5cda3bb7d4c81b35f9d94"}
# Command measurement / action draw, presentation frame, checked screenshot.
PANELS={1:[(8290,8297,240),(8464,8471,420),(8853,8857,"action8868")]}
PANELS[2]=PANELS[1]+[(9278,9285,1230),(9473,9477,"action9488")]


def parent():
    return p.apply(p.weapon.apply(p.weapon.CART.read_bytes()))


def replay(root,image):
    with p.ThreadPoolExecutor(2) as pool:
        jobs=[]
        cart=apply(image)
        for sub,rom in (("control",image),("trial",cart),("retained",cart)):
            d=root.resolve()/sub
            d.mkdir(parents=True,exist_ok=True)
            if sub=="retained":
                cases=p.CASES
                driver="item_potions.lua"
            else:
                cases={"quality":1,"supreme":2}
                driver="item_wide_potions.lua"
            for case,mode in cases.items():
                jobs.append(pool.submit(p.weapon.creation_cedar.capture,d/case,rom,mode,driver=driver))
        for job in jobs:
            job.result()


def trace(folder,item,digest):
    check((folder/"image.sha256").read_text().strip()==digest and (folder/"initial.srm").read_bytes()==r.fills()["FF"],
          "Unexpected initial condition")
    check(r.sha((folder/"trace.tsv").read_bytes())==TRACES[item],"Changed battle timeline")
    seq=p.use.samples(r.read_trace(folder),"combat",8099,10147,10)
    hp=p.use.changes(seq,1)
    check(hp[:3]==[(8099,999),(8711,693),(8896,999)],"Unexpected damage or recovery")
    check(p.use.changes(seq,7)==[(8099,item),(8852,255)] and
          p.use.changes(seq,9)==[(8099,item)]+([(9472,255)] if item==2 else []),"Unexpected consumption")
    return hp


def calls(old,new,item):
    target=f"FD{0x280+item*8:04X}"
    a,b=([s.split() for s in (d/"draw.tsv").read_text().splitlines()] for d in (old,new))
    check(len(a)==len(b)==(77 if item==1 else 99),"Unexpected draw count")
    widths=0
    for prev,now in zip(a,b):
        if prev[4]!=now[4]:
            check((prev[4],now[4])==("0004","0005"),"Unexpected panel size")
            prev[4]=now[4]
        if prev[2]==target and prev[1] in ("C2384F","C2CC45"):
            check((prev[8],now[8])==("0204","0205"),"Wrong measured width")
            widths+=1
            prev[8]=now[8]
        check(prev==now,"Changed call, frame, source or owner")
    check(widths==len(PANELS[item]),"Missing width override")
    return len(a)


def vram(old,new,item):
    # Compare every byte of every sampled frame. Only the next two tiles of
    # native top and bottom rail and the widened lettering may change.
    tiles=p.battle_brook.tiles(NAMES[item],5,False)
    rail=bytes.fromhex("ffffff00ff00ffff")
    edge=bytes.fromhex("fc84")*8
    frames=0
    for start,upload,shot in PANELS[item]:
        action=isinstance(shot,str)
        base=0x4200 if action else 0x4800
        for f in range(start+1,start+13):
            x,y=[(folder/f"{f}.vram").read_bytes() for folder in (old,new)]
            check(len(x)==len(y)==65536,"Incomplete VRAM evidence")
            expected=bytearray(x)
            if f>=upload:
                for j in (0,1):
                    left=base+512*j+48
                    check(x[left+144:left+160]==edge,"Missing original frame edge")
                    expected[left:left+192]=tiles[j*176:(j+1)*176]+edge
                for suffix in (-0x200+8,0x400):
                    end=base+suffix+0xc0
                    expected[end:end+8]=expected[end+16:end+24]=rail
                    expected[end+32:end+40]=x[end:end+8]
            check(expected==y,f"Unexpected VRAM difference on frame {f}")
            frames+=1
    return frames


def screen(old,new,item,key):
    action=isinstance(key,str)
    a,b=(p.use.shot(d,key) for d in (old,new))
    # Only the stretched panel and its native border are excluded from the outside comparison.
    check(a.size==b.size==(256,224),"Wrong resolution")
    left,top=(168,7) if action else (32,31)
    ink,width=p.battle_brook.latin.compose(NAMES[item],p.battle_brook.batch.FONT)
    outline={(x+i,y+j) for x,y in ink for i,j in ((-1,0),(1,0),(0,1),(0,-1))}-ink
    for color,points in (((222,222,222),ink),((24,24,24),outline)):
        actual={(x,y)for x in range(-2,80)for y in range(16) if b.getpixel((left+x,top+y))==color}
        check(actual==points,"Changed label pixels")
    diff=p.ImageChops.difference(a,b)
    diff.paste(0,(160,3,248,27) if action else (30,27,118,51))
    check(not diff.getbbox(),"Changed surrounding screen")
    return len(ink)


def verify(root=ROOT,retained=p.ROOT):
    check(r.sha(apply(parent()))==TRIAL,"Changed wide trial")
    report={}
    for item,name in NAMES.items():
        key=name.split()[0].lower()
        old,new=[root/sub/key for sub in ("control","trial")]
        hp=trace(old,item,p.TRIAL)
        check(hp==trace(new,item,TRIAL),"Changed HP")
        samples=p.use.snapshots(old,new,key)
        count=calls(old,new,item)
        frames=vram(old,new,item)
        points=[screen(old,new,item,k) for _,_,k in PANELS[item]]
        for keyframe in (330,510,1140):
            check(p.use.shot(old,keyframe).tobytes()==p.use.shot(new,keyframe).tobytes(),"Changed target or next command")
        report[key]=dict(name=name,hp=hp,draws=count,vram=frames,ink=points,snapshots=samples)
    for key in p.CASES:
        old,new=retained/"trial"/key,root/"retained"/key
        hp=p.trace(new,key,TRIAL)
        check((old/"draw.tsv").read_bytes()==(new/"draw.tsv").read_bytes(),"Changed retained draw path")
        samples=p.use.snapshots(old,new,key)
        for f in (240,330,420,510,780 if key=="depetrifier" else "action580"):
            check(p.use.shot(old,f).tobytes()==p.use.shot(new,f).tobytes(),"Changed retained panel")
        if key=="balm":
            check(all((old/f"{f}.vram").read_bytes()==(new/f"{f}.vram").read_bytes()
                      for start in (8462,9186) for f in range(start,start+19)),"Changed Balm transfer timing")
        report[key]=dict(hp=hp,snapshots=samples)
    return report


def gallery(root,report):
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>Quality Balm and Supreme Balm</title>
<style>body{max-width:1100px;margin:2rem auto;padding:0 1.25rem;background:#121926;color:#f6f3ee;font:17px/1.55 system-ui}
h1,h2{color:#ffe1a8;margin-bottom:.4rem}p{max-width:75ch}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0}figcaption{color:#d7e2ec;margin-bottom:.5rem}img{image-rendering:pixelated;width:100%;height:auto}
@media(max-width:660px){section{grid-template-columns:1fr}}</style>
<h1>Longer potion names</h1><p>The 64-pixel panel gains one 16-pixel cell. Both Steam names fit in Bold.
The lower command expands right. The action expands left to preserve its right edge.
Select a Mesen image to view the original.</p>''']
    for item,name in NAMES.items():
        case=name.split()[0].lower()
        html.append(f"<h2>{name}</h2><p>{p.battle_brook.batch.width(name)} of 80 pixels used. "
                    "Canceling leaves the equipped dose intact. After Gwayne attacks, the dose restores HP from 693 to 999.</p>")
        for tag,key in (("Command after canceling",420),("Action","action8868")):
            html.append("<section>")
            for side,title in (("control","Before"),("trial","After")):
                src=f"{side}/{case}/{key}.png"
                html.append(f'<figure><figcaption>{tag} · {title}</figcaption>'
                            f'<a href="{src}"><img src="{src}" alt="{name} {tag} {title}"></a></figure>')
            html.append("</section>")
    html.append('''<p>Private comparison with assisted encounter setup and normal player input.
The three earlier potion labels were checked again. The other battle items remain outside this trial.</p></html>''')
    (root/"index.html").write_text("".join(html))
    (root/"report.json").write_text(p.json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    gallery(ROOT,verify())
