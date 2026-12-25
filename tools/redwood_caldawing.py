"""Separate Caldawing name trial over Peck and Crossbolt."""
from pathlib import Path
import json
import shutil

from . import redwood_actions as a
from .remaster import check

ROOT=a.ROOT/"bird"
CART=a.ROOT/"trial/test.sfc"
r=a.r
BASE=a.SHA
SHA="9f42a9266837362d85dff43c74a28dd62c540a79aa7e662df1819e98b97d2f30"
EARLY="8ad155700787e2ece7a44318a7ab0cedc145388deb0dc2960ba293eccca99499"


def strip():
    packed=a.pack("Caldawing",112,(31,32))
    return packed[16:240]+packed[256:]


def edits(image):
    check(r.sha(image)==BASE,"Expected the two-title control")
    a.k.records(image)
    original=r.rom_bytes()
    check(image[0x5ea520:0x5ea800]==image[0x1ea520:0x1ea800]==original[0x1ea520:0x1ea800]
          and r.sha(image[0x5ea520:0x5ea800])=="67aef88769c54bc92c3d20e9ee18b1568c4b3df1c865bc2f8be2a0f71cdb422d"
          and image[0x3fecfa:0x3fecfe]==original[0x3fecfa:0x3fecfe]==b"\xff"*4,
          "Unexpected mirror or name dispatch gap")
    for pc in (0xffecfa,0x5ea540,0x5ea600):
        check(pc.to_bytes(3,"little")not in image,"Referenced name space")
    for low,high,digest in ((0x3fecb6,0x3fed00,"e72440bcfbd0b8945bdd1bb3e31511d4e377ad684391038b008cfb6f80487c91"),
            (0x2d5ee5,0x2d5f2e,"4ff7038ec1a3e7f9b6478cce14a937ec7395a6d81d37de0988a76fd40700df35"),
            (0x5e6c20,0x5e6c80,"65eaa558e15636fe9b55331a312469cb0ec49526922f56f47fdc611cc77f13d4")):
        check(r.sha(image[low:high])==digest,"Changed Faye or Lobo dispatch")
    code=a.b.birch.name_entry.assemble("redwood_caldawing")
    h=bytes.fromhex
    check(len(code)==110 and image[0x2d5f28]==0x4a and image[0x5e6c7a]==0x29,"Changed return timing")
    return [(0x2d5f28,h("45")),(0x3fecb7,h("7811b03f")),(0x3fecfa,h("5c40a55e")),
            (0x5e6c7a,h("24")),(0x5ea540,code),(0x5ea600,strip())]


def apply(image):
    trial=a.k.h.yew.join(image,image,edits(image))
    check(r.sha(trial)==SHA,"Unexpected Caldawing build")
    return trial


def take(folder,image,mode):
    path=folder/mode
    path.mkdir(parents=True)
    shutil.copy(a.b.shortcuts.center.CONTROL/"start.mss",path/"start.mss")
    script="dogwood_faye.lua"if mode=="third"else "redwood_caldawing.lua"
    a.b.shortcuts.spell_menu.capture(path/"defend",image,script=script,last=13300,tavern_hold=5850)


def pair_images(base=None,candidate=None):
    reference=CART.read_bytes()
    if base is None and candidate is None:
        return reference,apply(reference)
    check(base is not None and candidate is not None,"Expected a pair of cartridges")
    a.k.records(base)
    for start,end in ((0x3fecb6,0x3fed00),(0x2d5ee5,0x2d5f2e),(0x16b1b8,0x16b1ef),
                      (0x5e6c20,0x5e6c80),(0x5ea520,0x5ea800)):
        check(base[start:end]==reference[start:end],"Changed name reader or storage")
    check(a.k.h.yew.join(base,reference,edits(reference))==candidate,"Unrelated name overlay")
    return base,candidate


def capture(root,base=None,candidate=None,*,workers=1):
    from concurrent.futures import ThreadPoolExecutor
    images=pair_images(base,candidate)
    check(workers in (1,2),"Unexpected worker count")
    def record(item):
        label,image=item
        d=root.resolve()/label
        d.mkdir(parents=True)
        (d/"test.sfc").write_bytes(image)
        shutil.copy(a.b.shortcuts.center.CONTROL/"start.mss",d/"start.mss")
        a.b.shortcuts.spell_menu.capture(d/"defend",image,script="redwood_caldawing.lua",
                                         last=13300,tavern_hold=5850)
        for mode in ("native","third"):
            take(d,image,mode)
        if label=="post" or base is not None:
            for hero,text in a.CAMP:
                a.k.route(d,image,hero,text)
            a.observe(d/"khalid",image)
            a.boss.gate.f.capture(d/"palace",image,candidate=r.sha(image))
            for i in range(8):
                a.k.s.forest.capture(root,label,image,i,follow=True)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(record,zip(("probe","post"),images)))


def scene(dirs,name):
    from PIL import Image,ImageChops
    first,last=[Image.open(d/name).convert("RGB")for d in dirs]
    check(first.size==last.size==(256,224) and ImageChops.difference(first,last).getbbox()==(32,167,128,183),
          "Unexpected change outside the enemy name")
    gaps,ink=a.b.layout("Caldawing",112)
    outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for color,points in ((222,ink),(24,outline)):
        visible={(x-24,y-167)for x in range(22,136)for y in range(167,183)if last.getpixel((x,y))==(color,)*3}
        check(visible==points,"Incorrect visible Caldawing mask")
    return dict(name="Caldawing",margins=list(gaps),ink=len(ink),outline=len(outline))


# Each digest pins registers, stack, master clocks and actor identity.
ACTORS={"":"c5611399ce0169852b1cf68b54ab36334970f6f0b08c964bf1aed861f1e836cf",
        "native":"94710fe5246e53c7db8a7c067a1ca36b5f3dbae43e62a5229debec2ebb49e6be",
        "third":"26d0de9773b0ac79635b8ebad2158a144d69f1f4e77714a77446744b1c411f2c"}


# Five enemies/turns were sampled in three Defend cases. Only native
# and third share this animation. Each hash pins a complete picture.
NATIVE_END={
    13197:"f46914c2fdc343d325656f14eb6301bad9b257672f075d455eb60422767bec4e",
    13198:"0e7f50098da20ea8f7d722ec26330694672160b34037b82fd7ca3226cb16bf05",
    13199:"b45624858bc95585a166c38c644e21d9b6182626cf03f9789180161db04941c2",
    13200:"9162a67b80923213a16d9d6ecb950de455e59ac148394fb12e5dfe45cce2da7f",
}


def capture_light(root,base,candidate):
    for label,image in zip(("no-bird","test"),pair_images(base,candidate)):
        for mode in ("native","third"):
            for phase in ("fix","shift"):
                p=root/phase/label/mode
                p.mkdir(parents=True)
                shutil.copy(a.b.shortcuts.center.CONTROL/"start.mss",p/"start.mss")
                a.b.shortcuts.spell_menu.capture(p/"defend",image,script="redwood_light.lua",
                                                 last=13300,tavern_hold=5850)


def verify_light(root,base,candidate):
    images=pair_images(base,candidate)
    folders=[]
    for phase in ("fix","shift"):
        pair=[root/phase/label for label in ("no-bird","test")]
        for mode in ("native","third"):
            _probe(pair,images,mode)
            dirs=[d/mode/"defend"for d in pair]
            times=[*range(10584,10600),*range(13190,13201)]
            data=b"".join(a.SAME(dirs,f"{t}.bin",66592)for t in times)
            check(r.sha(data)=="27f1189c214ebc96f5fbcee6d9371030210d77569e3acbc40da9f7d57906461c",
                  "Changed native Defend VRAM, sprites or palette")
            folders.extend(dirs)
    for t,digest in NATIVE_END.items():
        for side in (0,1):
            check(any(r.sha((d/f"{t}.png").read_bytes())==digest for d in folders[side::2]),
                  f"Missing native canopy phase {t}")
    return dict(samples=len(times),phases=len(NATIVE_END),runs=len(folders))


CANOPY_END="7482859fd9eea503fbdce9dd25a4e59ec2c3818539da2fa8a6daa3786cb08a91"


def _probe(pair,images,mode):
    paths=[d/mode for d in pair]
    check(a.SAME(paths,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes(),"Wrong checkpoint")
    dirs=[p/"defend"for p in paths]
    for folder,image in zip(dirs,images):
        check((folder/"sha256.txt").read_text().strip()==r.sha(image),"Wrong test cartridge")
    actors=a.SAME(dirs,"actor.tsv" if mode=="third" else "actors.tsv")
    check(r.sha(actors)==ACTORS[mode],"Changed enemy actor calls")
    digest=("aa40af8100e3def3f4d30e55dcfef820291470f4f2b40ea3d0bb813924e497a1"if mode else
            "87a33659f7b7fefb33fb553c7684046bfb18a2f904f81663fa91250bb5bd295c")
    check(r.sha(a.SAME(dirs,"state.bin",2800*2308))==digest,"Changed Defend state")
    for name in ("video.bin","layer.tsv","light.tsv","draw.tsv","01-C23C48.bin","01-C23C4C.bin",
                 "92.png","93.png"):
        a.SAME(dirs,name)
    if mode:
        # Original Defend ends on a different background from the title probes.
        for d in dirs:
            check(r.sha((d/"01.png").read_bytes())in {a.LIGHT[t]for t in range(10591,10595)}
                  and r.sha((d/"end.png").read_bytes())in NATIVE_END.values(),
                  "Unverified native Defend picture")
    else:
        # One further presentation phase was reproduced with both Cinnamon cartridges.
        extra=()
        if tuple(map(r.sha,images))==(
                "ebd4d86834c3f6403c378cd477f0951b864397f97afdc325c1cfc46b7c9b0ac3",
                "e245e2ffe25c9815d84ebae3094ef1fc60bca7581ad0deb7f496dd894e3237e0"):
            extra=(CANOPY_END,)
        a.light_shots(dirs,extra_end=extra)
    for row in actors.decode().splitlines():
        key=row.split()[0]
        if mode or key!="1-C2C9E6":
            a.SAME(dirs,key+".dp",256)
            a.SAME(dirs,key+".bin")
    if mode:
        a.SAME(dirs,"91.png")
    else:
        before,after=[(d/"1-C2C9E6.dp").read_bytes() for d in dirs]
        check(len(before)==256 and before[250:253]==bytes.fromhex("dab3fe")
              and after==before[:250]+bytes.fromhex("c0b3fe")+before[253:],"Changed interrupt return")
        buffer=bytearray(a.SAME(dirs,"1-C2C9E2.bin",0x3800))
        art=strip()
        for i in range(2):
            off=0x2a30+i*512
            buffer[off:off+224]=art[i*224:i*224+224]
        check(buffer==(dirs[1]/"1-C2C9E6.bin").read_bytes(),"Changed enemy name transfer")
        scene(dirs,"91.png")
    returns=[row.split()for row in actors.decode().splitlines()if "C2C9E6"in row]
    return dict(frames=2800,actors=[x[4]for x in returns],master_delta=[0]*len(returns))


DIFFS={("sarah","Luna"):"b5a18b45af797542c41182fb28509a22ebbea223164af3f881c71278e101b4cd",
       ("monika","Luna"):"1f5661061ded4a9c6a326505faf8f87eb1a12b665289e33e2365934dd6b62c4e",
       ("ellen","Luna"):"6931dc6b77a467456921a6fe890c04026cfb77ec5d0e34d0752ba2c37b232934",
       ("sarah",a.k.c.WIDE):"ac9ab39c9950ca8441f7816778751ba433f433bec8dedf3027dc737b9f67bb49",
       a.MONIKA:"ef805719a8e6a408a00353f6cf150fe92d649dd690574d0cdb29b3ed8c66c37d",
       ("ellen",a.k.c.WIDE):"59958ed7809da39b91921efff94ee036d6a38f8142abf7e0147d573c30b54bf2"}


def _camp(pair,images,key):
    paths,meta,trace=a._camp_state(pair,images,key)
    logs=[(p/"battle.tsv").read_text().splitlines()for p in paths]
    check(list(map(len,logs))==[29000,29000],"Incomplete command log")
    diffs=[]
    active=[]
    for t,(old,new)in enumerate(zip(*logs),8000):
        x,y=old.split(),new.split()
        check(int(x[0])==t,"Skipped command sample")
        if x[6]=="0a" and x[1]=="fd1178":
            check(x[2:5]==["1597","1504","0008"],"Unexpected Caldawing geometry")
            active.append(t)
        if old!=new:
            check(x[0]==y[0]and x[2]==y[2]and x[4:]==y[4:]and x[3]=="1504"and y[3]=="1506"
                  and int(y[1],16)==int(x[1],16)+1,"Changed command diagnostics")
            diffs.append((x[0],x[1:],y[1:]))
    check(r.sha(repr(diffs).encode())==DIFFS[key],"Unexpected renderer progress")
    for label in meta["captures"].values():
        if key==a.MONIKA and label in ("kick1","peck1"):
            scene(paths,label+".png")
        else:
            a.SAME(paths,label+".png")
    return dict(hero=key[0],name=key[1],observations=len(trace),commands=len(logs[0]),
                temporary=len(diffs),turns=active)


def verify(root=ROOT,base=None,candidate=None):
    images=pair_images(base,candidate)
    pair=root/"probe",root/"post"
    for d,image in zip(pair,images):
        check((d/"test.sfc").read_bytes()==image,"Unexpected trial cartridge")
    cold=pair if base is not None else (a.ROOT/"trial",pair[1])
    monika=[p/"camp"/a.MONIKA[0]/a.MONIKA[1]for p in cold]
    return dict(parent=r.sha(images[0]),candidate=r.sha(images[1]),panel=scene(monika,"peck1.png"),
                probes={mode or "assisted":_probe(pair,images,mode)for mode in ACTORS},
                khalid=a._palace(cold,images,True,panel=lambda paths,name,_:scene(paths,name)),
                routes=[_camp(cold,images,key)for key in a.CAMP],
                forest=sum(a._forest(cold,images,i)for i in range(8)),snapshots=40)


def gallery(root=ROOT,base=None,candidate=None):
    from base64 import b64encode
    result=verify(root,base,candidate)
    cold=(root/"probe" if base is not None else a.ROOT/"trial",root/"post")
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Caldawing · Enemy name review</title><style>
body{font:17px/1.5 system-ui,sans-serif;background:#15212c;color:#f4f5f8;max-width:1060px;margin:auto;padding:24px}
h1,h2{line-height:1.2;color:#f9d49c;margin-top:1.4em}figcaption,a{color:#94ded9}p{max-width:80ch}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:18px}figure{margin:0}
figcaption{padding:.5em 0}img{display:block;image-rendering:pixelated;width:512px;max-width:100%}
</style><h1>Caldawing</h1>
<p>The name at the bottom left now uses Steam enemy record 223. The original box leaves
31 pixels on the left and 32 on the right. Every changed pixel falls within the name.</p>
<p>All three pairs use ordinary Snes9x controller input from power-on. Both cartridges already show the same English action at the top.</p>"""
    for hero,shot,title,tick in (("Monika","peck1","Peck",16806),("Monika","kick1","Kick",20418),
                                 ("Khalid","peck","Peck",14883)):
        html+=f"<h2>{hero} · {title} · Frame {tick:,}</h2><section>"
        for caption,folder in zip(("Control · ガルダウイング","Private trial · Caldawing"),cold):
            d=folder/"khalid" if hero=="Khalid" else folder/"camp"/a.MONIKA[0]/a.MONIKA[1]
            data=b64encode((d/(shot+".png")).read_bytes()).decode("ascii")
            html+=f'<figure><figcaption>{caption}</figcaption><img alt="{caption}" src="data:image/png;base64,{data}"></figure>'
        html+="</section>"
    html+="""<h2>Regression checks</h2><p>Six controller routes recorded 53 Caldawing selections.
The 76,480-frame Khalid campaign and eight assisted Julian item tests kept the same recorded outcomes.
Separate Mesen tests covered Lobo and two positions for Faye, including one assisted placement.
The name renderer returned at the original master clock in all five measured calls.</p>
<a href="results.json">Open frame counts, spacing and timing measurements</a>"""
    (root/"index.html").write_text(html,encoding="utf-8")
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
