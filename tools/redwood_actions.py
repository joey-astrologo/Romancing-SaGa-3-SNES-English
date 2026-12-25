"""Peck and Crossbolt in the opening, isolated from lower enemy labels."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil

from . import hemlock_kick as k, redwood, redwood_boss as boss
from .remaster import check

r,b=k.r,k.b
ROOT=r.WORK/"redwood-actions"
CART=redwood.ROOT/"test.sfc"
BASE=redwood.SHA
SHA="82cc423467790ed4d8a57b65075f69aef78d5c933704e5201e802da5a703c0c8"
META={0x3350:("Peck",0x1597,4,64,0x5ea200),0x3c92:("Crossbolt",0x1588,8,120,0x5ea320)}
MARGINS={0x3350:(20,21),0x3c92:(36,36)}


def strip(ptr):
    name,_,_,width,_=META[ptr]
    return pack(name,width,MARGINS[ptr])


def pack(name,width,expected):
    margins,ink=b.layout(name,width)
    outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}
    check(margins==expected and all(0<=x<width and 0<=y<16 for x,y in outline),"Changed action layout")
    stride=16+width*2
    data=bytearray(2*stride)
    for row in (0,1):
        start=row*stride
        data[start:start+16]=bytes.fromhex("fc85fc86")*4
        for y in range(8):
            for x in range(width):
                point=x,y+8*row
                value=1 if point in ink else 3 if point in outline else 2*((x+y)&1)
                off=start+16+x//8*16+2*y
                data[off]|=(value&1)<<(7-x%8)
                data[off+1]|=(value>>1)<<(7-x%8)
    return bytes(data)


def edits(image):
    check(r.sha(image)==BASE,"Expected Redwood")
    k.records(image)
    for p,v in ((0x3a5e5a,"e0cc34b01b"),(0x5e6b80,"e09237f00ae06438f005f0034c1062"),
                (0x5e6c80,"f00ae08a35b009285cdaaafe5c7d5eedd07ec9fdd0f1"),
                (0x19e176,"a2b32a5c2058fa"),(0x2cc72,"6885acfa86aa22205efa")):
        check(image[p:p+len(v)//2]==bytes.fromhex(v),f"Changed action reader at {p:06X}")
    original=r.rom_bytes()
    for start,end,digest in ((0x5e6c0e,0x5e6c20,"f18b4b21d71ca9665264e89608d2350d101cd67ab7a61bea754586d68f7c4b82"),
            (0x5ea000,0x5ea800,"6b0249b66f883386732edaaad3fd25c0e9ed7f38f88ca131ace6184d2445db01")):
        a=start-0x400000
        z=end-0x400000
        check(image[start:end]==image[a:z]==original[a:z]and r.sha(image[start:end])==digest,
              "Occupied action mirror")
    for ptr in (*range(0x5e6c10,0x5e6c1e),0x5ea000,0x5ea100,0x5ea180,0x5ea200,0x5ea320):
        check(ptr.to_bytes(3,"little")not in image,"Unexpected reference to spare space")
    peck=b.birch.name_entry.assemble("redwood_actions")
    cross=b.birch.name_entry.assemble("redwood_actions",defines=("CROSS",))
    check((len(peck),len(cross))==(112,111),"Unexpected command length")
    # CPX 3350 selects Peck at equality. The original comparison at
    # 358A still handles the exact same upper range. Check 34CC on
    # the way back down. The Feint trampoline and loop compensate.
    h=bytes.fromhex
    return [(0x19e177,h("af")),(0x3a5e5b,h("5033")),(0x5e6b8d,h("00a1")),
            (0x5e6c10,h("4c00a0")),(0x5e6c19,h("285cdaaafe")),
            (0x5e6c81,h("8e")),(0x5e6c87,h("e0cc34 d08d 5c80a15e")),(0x5e6c95,h("83")),
            (0x5ea000,peck),(0x5ea100,cross),(0x5ea180,h("ea5c7d5eed")),
            *((row[4],strip(ptr))for ptr,row in META.items())]


def apply(image):
    trial=k.h.yew.join(image,image,edits(image))
    check(r.sha(trial)==SHA,"Unexpected Peck and Crossbolt image")
    return trial


def khalid(digest):
    """Observe the opening of the same palace route from power-on."""
    import ctypes
    from unittest.mock import patch
    core=boss.gate.a.CORE
    lib=boss.gate.a.library()
    original=core.run
    def record(*args,**kwargs):
        shots={22000:"end"}
        button=core.button
        with open("actions.tsv","w")as log:
            def press(t,hero):
                if t>8000:
                    raw=ctypes.string_at(lib.retro_get_memory_data(2),0x10000)
                    def word(p):
                        return int.from_bytes(raw[p:p+2],"little")
                    ptr=int.from_bytes(raw[0x9aa:0x9ad],"little")
                    if raw[0x91b]&15==10 and 0xfd3000<=ptr<=0xfd4000:
                        print(t-1,f"{ptr:06X} {word(0x99e):04X} {word(0x97e):04X} {word(0x980):04X}",file=log)
                        if ptr==0xfd3350 and "peck"not in shots.values():
                            shots[t+21]="peck"
                return button(t,hero)
            with patch.object(core,"natural_shots",return_value=shots),patch.object(core,"button",press):
                original(*args,**kwargs)
    with patch.object(core,"run",record):
        boss.gate.f.worker(digest)


def observe(folder,image):
    boss.gate.h._capture(folder,image,r.sha(image),module="tools.redwood_actions")


if __name__=="__main__":
    import sys
    khalid(*sys.argv[1:])


CAMP=k.c.WALKS
MONIKA=("monika",k.c.WIDE)
TURNS={("sarah","Luna"):[],("monika","Luna"):[19514],("sarah",k.c.WIDE):[23156],
       MONIKA:[16784,24013,24650],("ellen",k.c.WIDE):[22451],("ellen","Luna"):[22281]}
LOGS={("sarah",k.c.WIDE):"1878f4f1a4a8bf5c22af4b1bbc406cf7f44d2893809c94f64281089404a10fe3",
      MONIKA:"e702b90386e8d294ce32b354fb08a1ffa9c6b6c99e73e319606bbe661149c423",
      ("ellen","Luna"):"bab665ecb32c12d1abee22a009b6805fe100a6cfea60dbf6b294d2832d568b9e"}
COLD=boss.ROOT.parent/"kick/final"
SAME=k.s.f._same


def pair_images(base=None,candidate=None):
    reference=CART.read_bytes()
    if base is None and candidate is None:
        return reference,apply(reference)
    check(base is not None and candidate is not None,"Expected two images")
    k.records(base)
    for a,z in ((0x2cc72,0x2cc7c),(0x3a5e16,0x3a5e80),(0x5e6200,0x5e7000),(0x5ea000,0x5ea800),
                (0x19e150,0x19e17d),(0x2d5e7d,0x2d5ec6)):
        check(base[a:z]==reference[a:z],"Changed command code or storage")
    check(k.h.yew.join(base,reference,edits(reference))==candidate,"Unrelated trial change")
    return base,candidate


def capture(root,base=None,candidate=None,*,workers=1):
    images=pair_images(base,candidate)
    check(workers in (1,2),"Unexpected worker count")
    def take(item):
        label,image=item
        d=root.resolve()/label
        d.mkdir(parents=True)
        (d/"test.sfc").write_bytes(image)
        for folder,name in ((d,"actions"),(d/"reject","reject")):
            folder.mkdir(exist_ok=True)
            shutil.copy(b.shortcuts.center.CONTROL/"start.mss",folder/"start.mss")
            b.shortcuts.spell_menu.capture(folder/"defend",image,script=f"redwood_{name}.lua",
                                           last=13300,tavern_hold=5850)
        observe(d/"khalid",image)
        if label=="trial"or base is not None:
            for hero,text in CAMP:
                k.route(d,image,hero,text)
            boss.gate.f.capture(d/"palace",image,candidate=r.sha(image))
            for i in range(8):
                k.s.forest.capture(root,label,image,i,follow=True)
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(take,zip(("control","trial"),images)))


def scene(dirs,name,ptr):
    from PIL import Image,ImageChops
    left,right,_=k.EDGES[ptr]
    title,_,_,width,_=META[ptr]
    first,last=[Image.open(d/name).convert("RGB")for d in dirs]
    box=(32,7,84,21)if ptr==0x3350 else (120,7,227,22)
    check(first.size==last.size==(256,224) and ImageChops.difference(first,last).getbbox()==box,
          "Unexpected picture change near "+title)
    gaps,ink=b.layout(title,width)
    outline={(u+i,v+j)for u,v in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for color,points in ((222,ink),(24,outline)):
        visible={(x-left-2,y-7)for x in range(left,right+1)for y in range(7,23)
                 if last.getpixel((x,y))==(color,)*3}
        check(visible==points,"Bad visible "+title)
    return dict(name=title,margins=list(gaps),ink=len(ink),outline=len(outline))


# The two ancillary pictures can return recently presented canopy phases.
# The paired timing study below pins each complete frame, never a region.
LIGHT={10591:"ded86efafac2ec5068f894163801a26f68bf313cd2d9afdfcca059886af3dcee",
       10592:"e6522ee83fea1d535def3ededd8a71f7add9edcaf8a7d51534fac2ae868d85a4",
       10593:"ce494ede5104a09a8a6a3e357965d5669a472d79706ad6fa587d38b4c5870540",
       10594:"57bb861a2b7df658dcda64b7d1fd2cfa914406ca205efeb738616771a2c6117a",
       13197:"1d5d996ba4b64931d201f6ccb1f83d294ffdaafbd3aec0b756350bcb1682e0c9",
       13198:"00bbeeff36d67f4f6dcc5a334d6a4d1f6b97b9edc8fdc63a8842df1148937eca",
       13199:"9fe2ab78151e1be35c7e089aee5ad5e62286838e1afb3811a13064b976c5d9e3",
       13200:"4c601b9fb744304b39902c654cb759a978e6a06e853e8f05614ec56ff9bc8a18"}


def light_shots(dirs,*,extra_end=()):
    for shot,t in (("01.png",10594),("end.png",13200)):
        allowed={LIGHT[j]for j in range(t-3,t+1)}
        if shot=="end.png":
            allowed.update(extra_end)
        check(all(r.sha((d/shot).read_bytes())in allowed for d in dirs),"Unverified moving light")


def capture_light(root,base,candidate):
    for label,image in zip(("control","trial"),pair_images(base,candidate)):
        for mode in ("match","reject"):
            for sub in (root,root/"shift"):
                d=sub/label/mode
                d.mkdir(parents=True)
                shutil.copy(b.shortcuts.center.CONTROL/"start.mss",d/"start.mss")
                b.shortcuts.spell_menu.capture(d/"defend",image,script="redwood_light.lua",
                                               last=13300,tavern_hold=5850)


def verify_light(root,base,candidate):
    images=pair_images(base,candidate)
    times=[*range(10584,10600),*range(13190,13201)]
    folders=[]
    for mode in ("match","reject"):
        for sub in (root,root/"shift"):
            pair=[sub/label/mode for label in ("control","trial")]
            _probe([p.parent for p in pair] if mode=="reject" else pair,images,mode=="reject")
            dirs=[d/"defend"for d in pair]
            folders.extend(dirs)
            data=b"".join(SAME(dirs,f"{t}.bin",66592)for t in times)
            check(r.sha(data)=="a45cb40e7be0d65be0ea320991d792f35fcce582d528e17c69def8cf8e14ac90",
                  "Changed canopy VRAM, sprites or palette")
    for t,digest in LIGHT.items():
        for side in (0,1):
            check(any(r.sha((d/f"{t}.png").read_bytes())==digest for d in folders[side::2]),
                  f"Missing canopy sample {t}")
    return dict(samples=len(times),phases=len(LIGHT),runs=len(folders))


def _probe(pair,images,reject=False):
    roots=[d/"reject"if reject else d for d in pair]
    check(SAME(roots,"start.mss")== (b.shortcuts.center.CONTROL/"start.mss").read_bytes(),"Changed start")
    dirs=[p/"defend"for p in roots]
    for d,image in zip(dirs,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(image),"Wrong Mesen image")
    for key in ("video.bin","layer.tsv","light.tsv","01-C23C48.bin","01-C23C4C.bin","92.png"):
        SAME(dirs,key)
    check(r.sha(SAME(dirs,"state.bin",2800*2308))=="04118e29823be148040388c630538871eb8dcffd90cf15e10c1f1ce1b9ae1269",
          "Changed Defend battle")
    light_shots(dirs)
    logs=[(d/"turn.tsv").read_bytes()for d in dirs]
    check(r.sha(logs[0])==("a222773a7d96f6356b7a748c9df35a8237ddcbb57f46403e45ce659dd2f5d9d0"if reject else
                          "722923b020a328b025885a02938429cfc975111cefd01bf7b1f53248abe7e04e"),"Unexpected probe")
    delays=[384,0,388]if reject else [4,0,-10]
    rows=[[v.split()for v in data.decode().splitlines()]for data in logs]
    check([len(x)for x in rows]==[9,9],"Incomplete command timestamps")
    for i,(old,new)in enumerate(zip(*rows)):
        delay=delays[i//3]if i%3 else 0
        check(old[:12]==new[:12]and old[13:]==new[13:]and int(new[12])-int(old[12])==delay,
              "Changed registers, frame, clock or scanline")
    for n,ptr in enumerate((0x3350,None,0x3c92),1):
        initial=SAME(dirs,f"{n}-C2CC78.bin",12288)
        SAME(dirs,f"{n}-C2CC78.dp",256)
        if ptr and not reject:
            scene(dirs,f"9{n}.png",ptr)
        else:
            SAME(dirs,f"9{n}.png")
        for gate in ("7C","A4"):
            file=f"{n}-C2CC{gate}"
            before,after=[(d/(file+".dp")).read_bytes()for d in dirs]
            expected=bytearray(before)
            if ptr:
                # Only the interrupt return address changes at 09FA.
                expected[250:253]=bytes.fromhex(({1:"41b0fe",3:"28b0fe"}if reject else
                                                 {1:"32a05e",3:"abb3fe"})[n])
            check(expected==after and len(before)==256,"Unexpected scratch change")
            if ptr and not reject:
                title=strip(ptr)
                stride=len(title)//2
                expected=bytearray(initial)
                for j in (0,1):
                    off=0x430+j*512
                    expected[off:off+stride]=title[stride*j:stride*(j+1)]
                check((dirs[1]/(file+".bin")).read_bytes()==expected,"Changed panel transfer")
            else:
                SAME(dirs,file+".bin",12288)
    return dict(frames=2800,master_delta=delays)


def _camp_state(pair,images,key):
    hero,text=key
    paths=[d/"camp"/hero/text for d in pair]
    for d,rom in zip(paths,images):
        check((d/"test.sfc").read_bytes()==rom,"Unexpected route cartridge")
    meta=json.loads(SAME(paths,"core.json"))
    trace=[line.split()for line in SAME(paths,"trace.tsv").decode().splitlines()]
    check([int(line[0])for line in trace]==list(range(k.FIRST[key],37000)),"Incomplete route")
    k.c.map_path(trace,k.c.names.OUTCOME[hero])
    check(len(k.zlib.decompress(SAME(paths,"states.z")))==1283*len(trace),"Changed inventory, RNG or inputs")
    compressed=SAME(paths,"fight.z")
    decoder=k.zlib.decompressobj()
    total=0
    while compressed:
        total+=len(decoder.decompress(compressed,1<<20))
        compressed=decoder.unconsumed_tail
    check(decoder.eof and not decoder.unused_data and total==29000*sum(n for _,n in k.SLICES),"Incomplete combat record")
    return paths,meta,trace


def _camp(pair,images,key):
    hero,text=key
    paths,meta,trace=_camp_state(pair,images,key)
    logs=[(d/"battle.tsv").read_text().splitlines()for d in paths]
    diffs=[]
    for log in logs:
        active=[]
        for i,line in enumerate(log):
            t,source,actor,origin,width,_,status,_=line.split()
            check(int(t)==i+8000,"Skipped battle sample")
            if status=="0a"and ("fd3350"<=source<"fd358a"or "fd3792"<=source<"fe"):
                ptr=int(source[2:],16)
                check(ptr in META and (int(actor,16),int(origin,16),int(width,16))==
                      (META[ptr][1],0x105,META[ptr][2]),"Unreviewed action path")
                active.append(int(t))
        check(len(log)==29000 and active==TURNS[key],"Changed fight timing")
    for old,new in zip(*logs):
        if old==new:
            continue
        a,c=old.split(),new.split()
        check(a[0]==c[0]and a[2]==c[2]and a[4:7]==c[4:7],"Unrelated battle change")
        diffs.append((a[0],a[1:],c[1:]))
    check(r.sha(repr(diffs).encode())==LOGS.get(key,r.sha(b"[]")),"Changed temporary command state")
    shots=set(meta["captures"].values())
    if key==MONIKA:
        for ptr in META:
            shot=k.RECORDS[ptr][-1]
            shots.remove(shot)
            scene(paths,shot+".png",ptr)
    for label in shots:
        SAME(paths,label+".png")
    return dict(hero=hero,name=text,observations=len(trace),commands=len(logs[0]),temporary=len(diffs),actions=active)


def _palace(pair,images,joined,*,panel=scene):
    paths=[p/"khalid"for p in pair]
    campaign=[pair[0]/"palace"if joined else boss.ROOT/"trial",pair[1]/"palace"]
    for dirs in (paths,campaign):
        for p,image in zip(dirs,images):
            check((p/"sha256.txt").read_text().strip()==r.sha(image),"Unexpected Khalid image")
    check(SAME(paths,"actions.tsv").decode().splitlines()==[
        f"{t} FD{ptr} 1597 0105 000{width}"for t,ptr,width in
        ((10733,"35B2",3),(12173,"35B2",3),(14861,"3350",4),(18113,"3350",4),
         (19271,"3350",4),(20471,"35B2",3),(21671,"35B2",3))],"Wrong Khalid actions")
    check(json.loads(SAME(paths,"core.json"))["captures"]=={"14883":"peck","22000":"end"},"Missing Peck picture")
    panel(paths,"peck.png",0x3350)
    SAME(paths,"end.png")
    info=json.loads(SAME(campaign,"core.json"))
    for name in info["captures"].values():
        SAME(campaign,name+".png")
    for key in ("boss.z","entry.bin","address.bin","points.tsv"):
        SAME(campaign,key)
    for key,length in (("trace",49129),("battle",19699),("field",24851),("boss",6684)):
        check(len(SAME(campaign,key+".tsv").splitlines())==length,"Incomplete "+key)
    return dict(frames=info["frames"],actions=[14861,18113,19271],boss=6684,unchanged=len(info["captures"]))


def _forest(pair,images,i):
    dirs=[d/str(i)for d in pair]
    for path,image in zip(dirs,images):
        check((path/"image.sha256").read_text().strip()==r.sha(image),"Unexpected item image")
    total=k.s.forest.EVENTS[i][2]+2571-k.s.forest.FIRST
    check(len(k.zlib.decompress(SAME(dirs,"party.z")))==total*k.s.forest.STRIDE,"Incomplete item record")
    for offset in (95,1180,1220,1280,1470):
        SAME(dirs,f"{offset}.bin",131072)
    for name in k.s.forest.frames(i,True,None).values():
        SAME(dirs,name+".png")
    return total


def verify(root=ROOT,base=None,candidate=None):
    images=pair_images(base,candidate)
    pair=root/"control",root/"trial"
    for p,image in zip(pair,images):
        check((p/"test.sfc").read_bytes()==image,"Unexpected action image")
    references=pair if base is not None else (COLD,pair[1])
    panels=[p/"camp"/MONIKA[0]/MONIKA[1]for p in references]
    return dict(parent=r.sha(images[0]),candidate=r.sha(images[1]),
                panels=[scene(panels,k.RECORDS[ptr][-1]+".png",ptr)for ptr in META],
                matched=_probe(pair,images),rejected=_probe(pair,images,True),
                khalid=_palace(pair,images,base is not None),
                routes=[_camp(references,images,key)for key in CAMP],
                forest=sum(_forest(references,images,n)for n in range(8)),snapshots=40)


def gallery(root=ROOT,base=None,candidate=None):
    from base64 import b64encode
    result=verify(root,base,candidate)
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Peck and Crossbolt · Battle review</title><style>
body{font:17px/1.5 system-ui,sans-serif;background:#15212c;color:#f4f5f8;max-width:1060px;margin:auto;padding:24px}
h1,h2{line-height:1.2;color:#f9d49c;margin-top:1.4em}figcaption,a{color:#94ded9}p{max-width:80ch}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:18px}figure{margin:0}
figcaption{padding:.5em 0}img{display:block;image-rendering:pixelated;width:512px;max-width:100%}
</style><h1>Peck and Crossbolt</h1>
<p>On the left, the game displays the Japanese action. On the right, a private trial uses the English
name from Steam. Snes9x recorded both sides with the same controller input from power-on. The
lower enemy name stays Japanese.</p>"""
    sides=root/"control",root/"trial"
    paired=sides if base is not None else (COLD,sides[1])
    for hero,shot,tick,ptr in (("Monika","peck1",16806,0x3350),("Monika","crossbolt",24672,0x3c92),
                              ("Khalid","peck",14883,0x3350)):
        group,slot,ja,en,*_=k.RECORDS[ptr]
        margins=MARGINS[ptr]
        paths=[p/"camp"/MONIKA[0]/MONIKA[1]for p in paired]if hero=="Monika"else [p/"khalid"for p in sides]
        html+=f"""<h2>{en} · {hero} · Frame {tick:,}</h2><p>Steam {group} record {slot} · FD:{ptr:04X} ·
{margins[0]} pixels on the left and {margins[1]} on the right</p><section>"""
        for caption,path in zip((f"Control · {ja}",f"Trial · {en}"),paths):
            data=b64encode((path/(shot+".png")).read_bytes()).decode("ascii")
            html+=f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" src="data:image/png;base64,{data}"></figure>'
        html+="</section>"
    html+="""<h2>Timing and coverage</h2>
<p>Nine natural Peck selections and one Crossbolt selection appeared on the recorded controller routes.
Only the upper titles change in the three examples. The 76,480-frame Khalid replay matches the
original field and battle logs, including both uses of Kick at the palace.</p>
<p>Two assisted Mesen fixtures also checked incorrect actors. Those calls keep their original Japanese artwork.
The extra checks cost time within the same scanline. No recorded fight, inventory, RNG or map outcome changed.</p>
<a href="results.json">Frame counts, spacing and timing measurements</a>"""
    (root/"index.html").write_text(html,encoding="utf-8")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
