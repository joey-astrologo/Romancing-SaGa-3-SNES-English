"""Evil Ogre under the two independent action panels on Nutmeg."""
from . import cinnamon_actions as q
from .remaster import check

a,r=q.a,q.r
ROOT=r.WORK/"nutmeg-ogre"
CART=r.WORK/"nutmeg/trial/test.sfc"
BASE="29177d3b9a8d536f281cc149c95b8f63bf1a64194089a5bad0903467d98932a6"


def pixels(wide=False):
    # The original 44-pixel well has half-cell margins on its left.
    width=60 if wide else 52
    points=a.b.birch.latin.compose("Evil Ogre",a.b.birch.batch.FONT)[0]
    gap=(width-1-max(x for x,y in points)+min(x for x,y in points))//2
    start=4+gap-min(x for x,y in points)
    ink={(x+start,y)for x,y in points}
    outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    margins=min(x for x,y in ink)-4,3+width-max(x for x,y in ink)
    check(margins==((6,7)if wide else (2,3))and all(4<=x<width+4 and 0<=y<16 for x,y in outline),"Unexpected lettering")
    return width,margins,ink,outline


def tiles(wide=False):
    width,_,ink,outline=pixels(wide)
    cells=9 if wide else 8
    out=bytearray(32*cells)
    for y in range(16):
        for x in range(cells*8):
            val=1 if (x,y)in ink else 3 if (x,y)in outline else 2*((x+y)&1)
            if x<4:
                val=3 if x==3 else 1
            if x>=width+4:
                val=(3,1,1,1,1,3,0,0)[x-4-width]
            k=16*(cells*(y//8)+x//8)+2*(y%8)
            out[k]|=(val&1)<<(7-x%8)
            out[k+1]|=(val>>1)<<(7-x%8)
    h=bytes.fromhex
    n=2 if wide else 1
    return (bytes(out)+h("0000000000000000ffffff00ff00ffff")*n+h("0000000000000000c0c0f030f808fc04")+
            h("ffffFF00ff00ffff0000000000000000")*n+h("fc04f808f030c0c00000000000000000"))


def edits(image,*,wide=False):
    check(r.sha(image)==BASE,"Expected Nutmeg")
    q.z.identities(image)
    check(image[0x5eb000:0x5eb300]==image[0x1eb000:0x1eb300]==r.rom_bytes()[0x1eb000:0x1eb300]and
          r.sha(image[0x5eb000:0x5eb300])=="ffe2acd9b2d2ef1e095615adc35a877e4391c13bf228b8f7603565c04237fd7a","Occupied mirror")
    for pc in (0x5eb030,0x5eb100):
        check(pc.to_bytes(3,"little")not in image,"Referenced enemy name storage")
    check(image[0x3fecc0:0x3fecc4]==bytes.fromhex("da48a51d"),"Unexpected lower name reader")
    code=a.b.birch.name_entry.assemble("nutmeg_ogre",defines=("WIDE",)if wide else ())
    check(len(code)<=208,"Long lower name reader")
    guard=a.b.birch.name_entry.assemble("nutmeg_faye")
    h=bytes.fromhex
    check(image[0x5ea5b0:0x5ea5e0]==image[0x1ea5b0:0x1ea5e0]==r.rom_bytes()[0x1ea5b0:0x1ea5e0]and
          h("b0a55e")not in image and len(guard)<=48 and
          r.sha(image[0x5ea540:0x5ea600])=="62dd04d01fed32129ebfc3240519c5a6739adc2b045d6880ddb09a626db9efa1"and
          r.sha(image[0x3fecb6:0x3fed00])=="f1577894c667e50fcb264ee526b94cd719c418f69844d8600d285b4f48c06d96",
          "Unexpected Faye source")
    return [(0x3fecbc,h("810b90")),(0x3fecd7,h("800bf0")),(0x3fecdb,h("5c30b05e")),(0x5ea547,h("8067")),
            (0x5ea5b0,guard),(0x5eb030,code),(0x5eb100,tiles(wide))]


def scene(paths,file,wide):
    from PIL import Image,ImageChops
    old,new=[Image.open(p/file).convert("RGB")for p in paths]
    box=(41,147,102,171)if wide else (37,147,94,171)
    check(old.size==new.size==(256,224)and ImageChops.difference(old,new).getbbox()==box,"Wrong lower box")
    width,gaps,ink,outline=pixels(wide)
    for value,points in ((222,ink),(24,outline)):
        visible={(x-32,y-151)for x in range(36,36+width)for y in range(151,167)
                 if new.getpixel((x,y))==(value,)*3}
        check(visible==points,"Altered Evil Ogre pixels")
    for picture,right in ((old,80),(new,36+width)):
        check([picture.getpixel((x,158))for x in (34,35,right,right+1)]==
              [(222,)*3,(24,)*3,(24,)*3,(222,)*3],"Broken side borders")
    return dict(width=width,margins=list(gaps),ink=len(ink),outline=len(outline))


def review(root=ROOT,*,preview=False):
    from base64 import b64encode
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Evil Ogre · Palace fight</title><style>
body{background:#122331;color:#fafbfc;max-width:1410px;margin:auto;padding:24px;font:17px/1.5 system-ui,sans-serif}
h1,h2{color:#ffda9d;line-height:1.1;margin-top:1.4em}figcaption{color:#99e5df;margin-bottom:.7em}
p{max-width:84ch}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:20px}
figure{margin:0}img{image-rendering:pixelated;display:block;width:100%}
.zoom{aspect-ratio:120/40;overflow:hidden;margin-bottom:16px}.zoom img{width:213.333333%;transform:translateY(-62.5%)}
</style><h1>Evil Ogre · Lower name panel</h1>
<p>Both trials keep the Bold lettering, word space and left border. The name occupies 47 pixels plus its outline.
A extends the box by one tile to the right. B extends it by two. Each image comes from Snes9x running the cartridge.</p>"""
    if preview:
        html+="<p>Visual comparison from the same controller checkpoints. Full battle verification is still running.</p>"
    labels=("Nutmeg · 悪鬼","A · +8 px · 2 left, 3 right","B · +16 px · 6 left, 7 right")
    dirs=[root/d for d in (("control","a1","b1")if preview else ("control","slim","roomy"))]
    events=(("Headbutt",66078,66052),("Impale",68671,68649))
    if not preview:
        html+="<p>Five appearances in paired controller recordings from power-on. Only the lower panel changes, for 32 frames each time.</p>"
        events+=tuple((name,frame,None)for _,_,_,frame,name in TURNS[2:])
    for title,t,entry in events:
        file=f"after{entry}.png"if preview else f"{t}.png"
        for i in (1,2):
            scene((dirs[0],dirs[i]),file,i==2)
        html+=f"<h2>{title} · Frame {t:,}</h2><section>"
        for label,d in zip(labels,dirs):
            data=b64encode((d/file).read_bytes()).decode("ascii")
            img=f'<img alt="{label}" src="data:image/png;base64,{data}">'
            html+=f'<figure><figcaption>{label}</figcaption><div class="zoom">{img}</div>{img}</figure>'
        html+="</section>"
    (root/"index.html").write_text(html)


NARROW="9b139f37a34c7fd915251f22d891f72156b877ce182f07523fdc0001011114eb"
WIDE="245520aa4085b5acc49240c4e76edcd5ed43d37d7e46168eec785c914ac87e2b"
CONTROL=CART.parent/"battle"/"wide"
TURNS=((66057,66064,66502,66078,"Headbutt"),(68653,68658,68908,68671,"Impale"),
       (69328,69334,69473,69349,"Kick"),(70168,70174,70395,70191,"Kick"),(70688,70693,70927,70706,"Bite"))


def apply(image,*,wide=False):
    out=a.k.h.yew.join(image,image,edits(image,wide=wide))
    check(r.sha(out)==(WIDE if wide else NARROW),"Incorrect Evil Ogre image")
    return out


def take(d,image,*,control=False):
    d.mkdir(parents=True,exist_ok=True)
    (d/"test.sfc").write_bytes(image)
    for mode in ("probe","native","third","wrong"):
        path=d if control and mode=="probe"else d/mode
        q._mesen(path,image,"dogwood_faye.lua"if mode=="third"else "nutmeg_ogre.lua")


def routes(folder,image):
    q.palace(folder/"palace",image)
    for i in range(8):
        a.k.s.forest.capture(folder.parent,folder.name,image,i,follow=True)
    for key in a.CAMP:
        a.k.route(folder,image,*key)


def capture(root):
    source=CART.read_bytes()
    take(root/"control",source,control=True)
    for name in ("slim","roomy"):
        image=apply(source,wide=name=="roomy")
        take(root/name,image)
        routes(root/name,image)


def transfer(buffer,wide):
    data=tiles(wide)
    result=bytearray(buffer)
    middle=144 if wide else 128
    cap=48 if wide else 32
    index=0
    for dest,size in ((0xa840,middle),(0xaa40,middle),(0xa6a0,cap),(0xaca0,cap)):
        off=dest-0x8200
        result[off:off+size]=data[index:index+size]
        index+=size
    check(index==len(data),"Invalid transfer length")
    return bytes(result)


def probes(pair,images,wide):
    bird=q.scratch.bird
    for mode in ("native","third"):
        bird._probe(pair,images,mode)
    actor_hashes={"probe":"930537b302b0abc7bbd8c4105074711787192427a390ac388296afd67b7cdab8",
                  "wrong":"ded5fd9eb35ad78bbb9d04592e2c7399f0f9deeea7ac255d233ee19ea1457fc5"}
    for mode,digest in actor_hashes.items():
        paths=pair[0]/("wrong"if mode=="wrong"else ""),pair[1]/mode
        check(a.SAME(paths,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes(),"Changed start")
        dirs=[p/"defend"for p in paths]
        for d,rom in zip(dirs,images):
            check((d/"sha256.txt").read_text().strip()==r.sha(rom),"Unverified actor test")
            check(r.sha((d/"01.png").read_bytes())in {a.LIGHT[t]for t in range(10591,10595)}
                  and r.sha((d/"end.png").read_bytes())in bird.NATIVE_END.values(),"Unverified forest lighting")
        check(r.sha(a.SAME(dirs,"state.bin",2800*2308))=="aa40af8100e3def3f4d30e55dcfef820291470f4f2b40ea3d0bb813924e497a1",
              "Changed battle state")
        for file in ("video.bin","layer.tsv","light.tsv","01-C23C48.bin","01-C23C4C.bin","92.png","93.png"):
            a.SAME(dirs,file)
        logs=[(d/"actors.tsv").read_bytes()for d in dirs]
        check(r.sha(logs[0])==digest,"Changed name fixture")
        for row in logs[0].decode().splitlines():
            k=row.split()[0]
            if k!="1-C2C9E6":
                a.SAME(dirs,k+".bin",0x3800)
                a.SAME(dirs,k+".dp",256)
        if mode=="probe":
            a.SAME(dirs,"draw.tsv")
            check(logs[0]==logs[1],"Changed registers, scanlines or clocks")
            old,new=[(d/"1-C2C9E6.dp").read_bytes()for d in dirs]
            check(q.z.changes(old,new)=={250:(7,33)},"Changed interrupt point")
            initial=a.SAME(dirs,"1-C2C9E2.bin",0x3800)
            check((dirs[1]/"1-C2C9E6.bin").read_bytes()==transfer(initial,wide),"Unmatched name transfer")
            scene(dirs,"91.png",wide)
        else:
            a.SAME(dirs,"91.png")
            a.SAME(dirs,"1-C2C9E6.bin",0x3800)
            old,new=[(d/"1-C2C9E6.dp").read_bytes()for d in dirs]
            check(q.z.changes(old,new)=={250:(7,235),251:(178,177)}and
                  logs[1]==logs[0].replace(b"3817767288",b"3817767696"),"Unexpected wrong-actor return")
            left,right=[(d/"draw.tsv").read_bytes()for d in dirs]
            check(r.sha(left)=="4b585bb4ed673866aabdd582daddbca510121b1f5b3d7659bb164a4027cbd9ce"and
                  right==left.replace(b"3818139972",b"3818140334"),"Unexpected fallback draw")
    return dict(frames=4*2800,master_delta=[0,0,0],reject=[408,362])


MASKS=(("434347efff859a787faf6930ca717cbc80a0d9b72ca0900e3be26cf87559e98d",
        "69615d1fd34032579eaf4f0e1fcf91b4dae0cf4c7d1d082c7da89d037dd3453c"),
       ("7b91a0d7ee8857e98c01296fa4c32bed9b0f2be151655201c77b589d511d6d09",
        "33184d9ff93bdefa496bd877094cc5a19b07730704e191d1e2b1b6013621e3af"))


def palace(root,pair,images,wide,write=False):
    from itertools import zip_longest
    import json
    from PIL import Image
    dirs=[p/"palace"for p in pair]
    pictures=root/"control",pair[1]
    for d,image in zip(dirs,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(image),"Incorrect palace capture")
    for name in ("trace.tsv","battle.tsv","entry.bin","address.bin","points.tsv"):
        a.SAME(dirs,name)
    info=json.loads(a.SAME(dirs,"core.json"))
    check(info["frames"]==76480 and len(info["captures"])==54,"Incomplete controller opening")
    for name in info["captures"].values():
        a.SAME(dirs,name+".png")
    rows=[[x.split()for x in (d/"field.tsv").read_text().splitlines()]for d in dirs]
    check(list(map(len,rows))==[24851,24851],"Short palace route")
    temporary={t for first,_,last,_,_ in TURNS for t in range(first,last+1)}
    for t,(x,y)in enumerate(zip(*rows),51629):
        check(int(x[0])==t and len(x)==len(y)==14 and x[:12]==y[:12]and x[13:]==y[13:]and
              (x[12]!=y[12])==(t in temporary),f"Changed event, party, RNG or field at {t}")
    raw={}
    for (t,x),(u,y)in zip_longest(*(q.z.stream(d/"memory.z",131072,q.z.OVERLAP)for d in dirs)):
        check(t==u and all(r.sha(buf)==log[t-51629][12]for buf,log in zip((x,y),rows)),"Mismatched post-frame RAM")
        if x!=y:
            raw[t]=q.z.changes(x,y)
            check(all(0x900<=loc<0xb00 or 0x1f2d<=loc<0x1f60 or
                      any(off<=loc<off+size for off,size in ((0xa6a0,48),(0xa840,144),(0xaa40,144),(0xaca0,48)))
                      for loc in raw[t]),"Unrelated palace write")
        if any(t==first-1 for first,*_ in TURNS):
            check(x[0x9aa:0x9ad]==bytes.fromhex("780bfd")and x[0x97e:0x982]==bytes.fromhex("07130300")and
                  x[0x99e:0x9a0]==bytes.fromhex("9715"),"Unexpected lower actor")
    check(set(raw)==temporary and r.sha(repr(raw).encode())==MASKS[wide][0],"Unverified temporary RAM")
    panels={}
    digest={}
    for (x,old),(y,new)in zip_longest(*(q.z.lp.frames(d)for d in dirs)):
        t=int(x[0])
        check(x[:3]==y[:3]and x[5]==y[5]and old[0x9000:]==new[0x9000:],"Changed combat state")
        digest[t]=x[3],y[3]
        if old!=new:
            panels[t]=q.z.changes(old,new)
    check(list(digest)==list(q.BAND)and set(panels)=={
        t for first,visible,*_ in TURNS for t in range(first,visible+31)}
          and r.sha(repr(panels).encode())==MASKS[wide][1],"Unexpected battle transfer")
    visible={t:still for _,show,_,still,_ in TURNS for t in range(show,show+32)}
    shots=[]
    right=102 if wide else 94
    # The lower four border rows arrive on the second visible frame.
    starts={show for _,show,*_ in TURNS}
    phases=(("af2f605ec01859cfe3ae578b1a0553eac31ee23e29cb7e0405d482d48bddd597",
             "959a3248d941f46d4b919f587c4254ae26a1129a309d6cca30ee3528ccf0a7a9"),
            ("1e6b396482450800e39f598628e2f7ba412f17ac4324a258fe278c00764f61d3",
             "9fc747462cf1066db1e9791249fb9d1c36ff92911ee06e2f296bea77f210b43f"),
            ("db460289284bd218749d6c0dd9d8cc84390513882b7185dacfc82e8df92e1e34",
             "f7be2ade75bd0f27ebcdf02abec8d5fab544b6642b964a86baf334517186ba9c"))
    for (t,x),(u,y)in zip_longest(*(q.z.stream(d/"screens.z",256*224*2,q.BAND)for d in dirs)):
        check(t==u and (r.sha(x),r.sha(y))==digest[t],"Wrong screen buffer")
        if t not in visible:
            check(x==y,f"Unrelated visible difference at {t}")
            continue
        check(x!=y and all(30<=j%512//2<right and 147<=j//512<171 for j in q.z.changes(x,y)),
              f"Changed upper title, actor, floor or other panel at {t}")
        crops=tuple(b"".join(buf[512*j+60:512*j+end*2]for j in range(147,171))
                    for buf,end in zip((x,y),(86,right)))
        for crop,index in zip(crops,(0,1+wide)):
            check(r.sha(crop)==phases[index][t not in starts],"Changing lower title or border phase")
        if t==visible[t]:
            name=f"{t}.png"
            for p,buf in zip(pictures,(x,y)):
                if write:
                    q.z.gate.a.CORE.png(p/name,buf,256,224,512,2)
                actual=bytes(n for v in memoryview(buf).cast("H")for n in
                             (((v>>11)&31)*255//31,((v>>5)&63)*255//63,(v&31)*255//31))
                check(Image.open(p/name).convert("RGB").tobytes()==actual,"Incorrect gallery screenshot")
            scene(pictures,name,wide)
            shots.append(t)
    check(shots==[t for _,_,_,t,_ in TURNS],"Missing lower name picture")
    return dict(fields=len(rows[0]),temporary=len(raw),transfers=len(panels),frames=len(digest),
                visible=len(visible),pictures=shots)


def verify(root=ROOT,*,wide=False,write=False,reference=CONTROL):
    source=CART.read_bytes()
    images=source,apply(source,wide=wide)
    d=root/("roomy"if wide else "slim")
    pair=reference,d
    check((root/"control/test.sfc").read_bytes()==source and (d/"test.sfc").read_bytes()==images[1],
          "Incorrect lower name pair")
    result=dict(parent=BASE,trial=r.sha(images[1]),probes=probes((root/"control",d),images,wide),
                palace=palace(root,pair,images,wide,write),
                panel=scene((root/"control",d),"66078.png",wide),
                forest=sum(a._forest(pair,images,n)for n in range(8)))
    observations=commands=0
    for key in a.CAMP:
        paths,info,trace=a._camp_state(pair,images,key)
        for label in info["captures"].values():
            a.SAME(paths,label+".png")
        samples=a.SAME(paths,"battle.tsv").splitlines()
        check(len(samples)==29000,"Incomplete encounter")
        observations+=len(trace)
        commands+=len(samples)
    return dict(result,observations=observations,commands=commands)


def gallery(root=ROOT):
    import json
    results=[verify(root,wide=wide,write=True)for wide in (False,True)]
    review(root)
    (root/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    return results
