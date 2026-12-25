"""Palace action titles in corrected Cinnamon, independent of Scratch."""
import ctypes
import json
import shutil
import sys
from unittest.mock import patch
import zlib

from . import cinnamon as c, sequoia_actions as scratch
from .remaster import check

a=scratch.a
r=a.r
z=a.boss
ROOT=r.WORK/"cinnamon-actions"
CART=c.FIXED/"test.sfc"
BASE=c.REPAIR
BAND=range(z.lp.FIGHT,z.lp.RESULT+1)


def worker(digest):
    """Record the actual video buffer and compare post-frame RAM separately."""
    run=z.gate.a.CORE.run
    def record(*args,**kwargs):
        lib=ctypes.CDLL(str(r.CORES/"snes9x_libretro.dylib"))
        video=zlib.compressobj(1)
        memory=zlib.compressobj(1)
        class Observer:
            tick=0
            def __getattr__(self,name):
                return getattr(lib,name)
            def retro_set_video_refresh(self,callback):
                @type(callback)
                def receive(ptr,w,h,pitch):
                    callback(ptr,w,h,pitch)
                    if ptr and self.tick in BAND:
                        raw=ctypes.string_at(ptr,pitch*h)
                        pictures.write(video.compress(b"".join(raw[y*pitch:y*pitch+2*w]for y in range(h))))
                self.receive=receive
                lib.retro_set_video_refresh(receive)
            def retro_run(self):
                self.tick+=1
                lib.retro_run()
                if self.tick in z.OVERLAP:
                    buf=ctypes.string_at(lib.retro_get_memory_data(2),131072)
                    states.write(memory.compress(buf))
        with open("screens.z","wb")as pictures,open("memory.z","wb")as states,patch.object(ctypes,"CDLL",return_value=Observer()):
            run(*args,**kwargs)
            pictures.write(video.flush())
            states.write(memory.flush())
    with patch.object(z.gate.a.CORE,"run",record):
        z.gate.f.worker(digest)


def palace(folder,image):
    z.gate.h._capture(folder,image,r.sha(image),module="tools.cinnamon_actions")


if __name__=="__main__":
    worker(*sys.argv[1:])


def strip():
    return a.pack("Headbutt",80,(17,18))


def edits(image):
    check(r.sha(image)==BASE,"Expected corrected Cinnamon")
    z.identities(image)
    original=r.rom_bytes()
    for start,end,digest in ((0x5e6f0e,0x5e6f11,"230b812c32bc7a02ebcf1f005341c342e139fd682c8586651e1e8d5f4a58d06d"),
            (0x5eaa00,0x5eb000,"3dfb8cf173a07bfdd3230e995837e776fd3bbd547d9c122a8d8b93e3b8a0c4f3")):
        p,q=start-0x400000,end-0x400000
        check(image[start:end]==image[p:q]==original[p:q]and r.sha(image[start:end])==digest,
              "Occupied palace title storage")
    for pc in (0x5e6f0e,0x5eaa00,0x5eab00):
        check(pc.to_bytes(3,"little")not in image,"Referenced palace title storage")
    check(r.sha(image[0x5e6ea0:0x5e7000])=="d8378508ce43d28c470e8b566f958b874fa6866b309c71cdf6d154d429952d1d"
          and r.sha(image[0x5e6c80:0x5e6ea0])=="85e25b91d3eda172f5f085e9a8a4450317ae316bca08e33e92de5c6651fc9380",
          "Changed Kick or Sylvan Dart")
    code=a.b.birch.name_entry.assemble("cinnamon_actions")
    return [(0x5e6ea4,b"\x69"),(0x5e6f0e,bytes.fromhex("4c00aa")),(0x5eaa00,code),(0x5eab00,strip())]


HEAD="ce82a79b866f8aea324e8af530bb70f381768ab42e6c5a291aa42b24c4e3c33d"
SHA="f6556db204d04020a863b76c7e54103d7a1a2d1364ff15f725c310eda499151f"


def impale_strip():
    tiles=a.pack("Impale",48,(8,9))
    return b"".join(tiles[n+16:n+112]+bytes.fromhex("fc84")*8 for n in (0,112))


def impale_edits(image,*,with_scratch=False):
    from contextlib import closing
    import sqlite3
    from . import action_birch
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        row=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                       "WHERE category='enemy_skills' AND slot=18").fetchone()
        check(row==(0x3d3274,image[0x3d3274:0x3d327e],"角","角","Impale"),"Wrong Impale source")
    check(image[0x2f2f70:0x2f2fc0]==action_birch.TOP[-80:]and image[0x2f4830:0x2f4880]==action_birch.BOTTOM[-80:],
          "Changed upper or lower border")
    original=r.rom_bytes()
    h=bytes.fromhex
    check(image[0x5eac60:0x5eae00]==image[0x1eac60:0x1eae00]==original[0x1eac60:0x1eae00]and
          r.sha(image[0x5eac60:0x5eae00])=="a08c76a7a64e7d8fd04fe8da90ceef4aa7c27deefd48f8f715290e1cff9f9052",
          "Occupied Impale mirror")
    check(image[0x3a5e5f:0x3a5e72]==h("e06032f00ee0d42c90ade0"+("5732"if with_scratch else "df2c")+"b0d85cd0625e")
          and image[0x5e62d0:0x5e62e4]==h("e0d42cd0045c7d5eede0de2cf0034c"+("00a8"if with_scratch else "1062")+"4c1562"),
          "Changed earlier Bite, bow or Scratch comparisons")
    for pc in (0x5eac60,0x5ead00):
        check(pc.to_bytes(3,"little")not in image,"Referenced Impale storage")
    code=a.b.birch.name_entry.assemble("cinnamon_impale",defines=("SCRATCH",)if with_scratch else ())
    check(len(code)<=160,"Impale code overflow")
    # Both sides of the threshold now continue into the two original
    # bow checks. The carry branch timing matters on the higher sources.
    bridge=[(0x5e62df,h("60ac"))]
    if with_scratch:
        title=a.b.birch.name_entry.assemble("sequoia_actions")
        check(len(title)==116 and image[0x5ea800:0x5ea874]==title and
              image[0x5ea874:0x5ea877]==original[0x1ea874:0x1ea877]and h("74a85e")not in image,
              "Unexpected Scratch guard or storage")
        bridge=[(0x5ea804,h("6f")),(0x5ea874,h("4c60ac"))]
    return [(0x3a5e6d,b"\0"),*bridge,(0x5eac60,code),(0x5ead00,impale_strip())]


def apply(image,*,impale=True,with_scratch=False):
    source=CART.read_bytes()
    if with_scratch:
        prior=scratch.parent()
        choices=[a.k.h.yew.join(source,prior,scratch.edits(prior,shift=shift))for shift in (False,True)]
        check(image in choices,"Expected one of the reviewed Scratch variants")
    else:
        check(image==source,"Expected Cinnamon")
    head=a.k.h.yew.join(image,source,edits(source))
    check(with_scratch or r.sha(head)==HEAD,"Wrong Headbutt image")
    if not impale:
        return head
    both=a.k.h.yew.join(head,head,impale_edits(head,with_scratch=with_scratch))
    check(with_scratch or r.sha(both)==SHA,"Unexpected two-title prototype")
    return both


TITLES={"Headbutt":(66078,80,(30,7,98,21)), "Impale":(68671,48,(31,3,86,27))}
WINDOWS={"Headbutt":range(66062,66096),"Impale":range(68656,68690)}
PHASES={
    13197:"3008151793830b32b1681f67794987a9e585f8d3ebb0336ee523c720c5f80f4a",
    13198:"6d1d17e7204cd81c43fb42e07999c9004af96854d5d4b6ccaecb787877579488",
    13199:"19319a6a245aabf91b4b77db5fd1225ed5c80c8a37df7cd2e0addd2c789e0fca",
    13200:"0111064b6e2cfd382a6f0eafa6c01a28007309f89399d5e6dba2a0dbfd9d82cd",
}


def scene(paths,file,name):
    from PIL import Image,ImageChops
    _,width,box=TITLES[name]
    old,new=[Image.open(p/file).convert("RGB")for p in paths]
    check(old.size==new.size==(256,224)and ImageChops.difference(old,new).getbbox()==box,
          "Unexpected changes around "+name)
    margins,ink=a.b.layout(name,width)
    outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for color,points in ((222,ink),(24,outline)):
        visible={(x-32,y-7)for x in range(30,32+width)for y in range(7,23)if new.getpixel((x,y))==(color,)*3}
        check(visible==points,"Bad visible mask for "+name)
    for image,right in ((old,57 if name=="Impale"else 113),(new,width+33)):
        check([image.getpixel((i,13))for i in (28,29,right-1,right)]==
              [(222,)*3,(24,)*3,(24,)*3,(222,)*3],"Bad border on "+name)
    return dict(margins=list(margins),ink=len(ink),outline=len(outline))


def review(root=ROOT):
    from base64 import b64encode
    paths=root/"control",root/"wide"
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Palace actions · Headbutt and Impale</title><style>
body{font:17px/1.5 system-ui,sans-serif;background:#132330;color:#eff5f7;max-width:1060px;margin:auto;padding:24px}
h1,h2{line-height:1.2;color:#f9d49c;margin-top:1.4em}figcaption,a{color:#94ded9}p{max-width:80ch}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:18px}figure{margin:0}
figcaption{padding:.5em 0}img{display:block;image-rendering:pixelated;width:100%}
.zoom{overflow:hidden;aspect-ratio:128/32;margin-bottom:1em}.zoom img{width:200%}
</style><h1>Headbutt and Impale</h1>
<p>Khalid’s palace fight, recorded from power-on in Snes9x using the same controller inputs.
The top row enlarges the actual title on each side. The lower Japanese enemy name is unchanged.</p>"""
    for label,ja,desc in (("Headbutt","ぶちかまし","The original five-cell panel leaves 17 pixels on the left and 18 on the right."),
                          ("Impale","角","The title grows 24 pixels to the right, stopping at column 85. It leaves 8 pixels on the left and 9 on the right.")):
        t=TITLES[label][0]
        scene(paths,f"{t}.png",label)
        html+=f"<h2>{label} · Frame {t:,}</h2><p>{desc}</p><section>"
        for caption,d in zip((f"Cinnamon · {ja}",f"Private trial · {label}"),paths):
            data=b64encode((d/f"{t}.png").read_bytes()).decode("ascii")
            im=f'<img alt="{caption}" src="data:image/png;base64,{data}">'
            html+=f'<figure><figcaption>{caption}</figcaption><div class="zoom">{im}</div>{im}</figure>'
        html+="</section>"
    html+="""<p>In both cases Steam supplies the English name. Each title stays visible for 34 frames.
The two panels change at separate times with no overlap.</p>"""
    (root/"index.html").write_text(html,encoding="utf-8")


def _mesen(folder,image,script):
    folder.mkdir(parents=True,exist_ok=True)
    shutil.copy(a.b.shortcuts.center.CONTROL/"start.mss",folder/"start.mss")
    a.b.shortcuts.spell_menu.capture(folder/"defend",image,script=script,last=13300,tavern_hold=5850)


def capture(root):
    """Reproduce both new titles in isolation and together, serially."""
    source=CART.read_bytes()
    head=apply(source,impale=False)
    for label,image in (("control",source),("headbutt",head),("impale-base",head),("wide",apply(source))):
        d=root/label
        d.mkdir(parents=True)
        (d/"test.sfc").write_bytes(image)
        _mesen(d,image,"cinnamon_actions.lua"if label in ("control","headbutt")else "cinnamon_impale.lua")
        if label!="impale-base":
            palace(d/"palace",image)
        if label in ("control","wide"):
            for n in range(8):
                a.k.s.forest.capture(root,label,image,n,follow=True)
            for key in a.CAMP:
                a.k.route(d,image,*key)
    prior=scratch.parent()
    for shift in (False,True):
        base=a.k.h.yew.join(source,prior,scratch.edits(prior,shift=shift))
        image=apply(base,with_scratch=True)
        d=root/("B"if shift else "A")
        _mesen(d,image,"cinnamon_impale.lua")
        (d/"test.sfc").write_bytes(image)
    for phase in ("fix","shift"):
        for side in ("impale-base","wide"):
            d=root/"phase"/phase/side
            image=(root/side/"test.sfc").read_bytes()
            _mesen(d,image,"cinnamon_light.lua")
            (d/"test.sfc").write_bytes(image)


def _probe(pair,images,name,bridge=False,*,matched=False):
    check(a.SAME(pair,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes(),"Changed start")
    head=name=="Headbutt"
    dirs=[p/"defend"for p in pair]
    for p,folder,image in zip(pair,dirs,images):
        check((p/"test.sfc").read_bytes()==image and (folder/"sha256.txt").read_text().strip()==r.sha(image),
              "Unexpected name test image")
        check(r.sha((folder/"01.png").read_bytes())in {a.LIGHT[t]for t in range(10591,10595)}and
              r.sha((folder/"end.png").read_bytes())in (a.k.FOREST_LIGHT["end.png"]if head else PHASES.values()),
              "Changed forest lighting")
    expected=("ab67eaa1bacce0d706a25a49476f0f5032bf7735b173f5c595fce9b69a5d304a"if head else
              "f2d2045a644dc98bf52af4f43560ae9295268aa26db1e2b28b0b7adb48d18102")
    check(r.sha(a.SAME(dirs,"state.bin",2800*2308))==expected,"Unrelated battle state")
    for file in ("end.bin","light.tsv","layer.tsv","video.bin","draw.tsv","01-C23C48.bin","01-C23C4C.bin",
                 "92.png","93.png"):
        a.SAME(dirs,file)
    logs=[(p/"turn.tsv").read_bytes()for p in dirs]
    check(r.sha(logs[0])==("6bcb7fc9ed01f9f5d138b496de60937da380b30ec77660929ce8799c0fa1a4e9"if head else
                           "a9304df373c2bb09beeaa3eeb167c9fa9b2c14b500f703941f42e80741fec930"),
          "Unexpected draw calls")
    rows=[[x.split()for x in data.decode().splitlines()]for data in logs]
    delays=[6,256,0]if head else [0,492 if bridge else 422,0]
    check(list(map(len,rows))==[9,9],"Incomplete timings")
    expected_clocks=[d for delay in delays for d in (0,delay,delay)]
    if matched:
        from . import clove
        check(not bridge and not head and r.sha(images[1])==clove.RESTORED,'Unexpected Impale revision')
        # The deliberately invalid actor still falls back to native. The
        # return and subsequent observation cross different refresh phases.
        expected_clocks=[0,0,0,0,228,268,0,0,0]
        delays=[0,228,0]
    for i,(x,y)in enumerate(zip(*rows)):
        check(x[:12]==y[:12]and x[13:]==y[13:]and int(y[12])-int(x[12])==expected_clocks[i],
              "Changed call, registers, clock or scanline")
    scene(dirs,"91.png",name)
    for n in range(1,4):
        initial=bytearray(a.SAME(dirs,f"{n}-C2CC78.bin",12288))
        a.SAME(dirs,f"{n}-C2CC78.dp",256)
        if n==1:
            if head:
                data=strip()
                for j in (0,1):
                    k=0x430+512*j
                    initial[k:k+176]=data[j*176:j*176+176]
            else:
                data=impale_strip()
                initial[0x260:0x2b0]=images[0][0x2f2f70:0x2f2fc0]
                initial[0x860:0x8b0]=images[0][0x2f4830:0x2f4880]
                for j in (0,1):
                    k=0x440+j*512
                    initial[k:k+112]=data[j*112:j*112+112]
        for stage in ("7C","A4"):
            key=f"{n}-C2CC{stage}"
            old,new=[(d/(key+".dp")).read_bytes()for d in dirs]
            expected=bytearray(old)
            if head and n!=3:
                expected[250:253]=bytes.fromhex("7cb1fe"if n==1 else "01b1fe")
            check(len(new)==256 and expected==new,"Unexpected scratch state")
            if n==1:
                check((dirs[1]/(key+".bin")).read_bytes()==initial,"Changed panel transfer")
            else:
                a.SAME(dirs,key+".bin",12288)
    result=dict(title=name,frames=2800,master_delta=delays)
    if matched:
        result['probe_clocks']=expected_clocks
    return result


def _fields(pair,wide):
    for file in ("trace.tsv","battle.tsv","entry.bin","address.bin","points.tsv"):
        a.SAME(pair,file)
    info=json.loads(a.SAME(pair,"core.json"))
    check(info["frames"]==76480 and len(info["captures"])==54,"Incomplete controller playthrough")
    for name in info["captures"].values():
        a.SAME(pair,name+".png")
    logs=[[line.split()for line in (d/"field.tsv").read_text().splitlines()]for d in pair]
    check([len(side)for side in logs]==[24851,24851],"Incomplete field data")
    expected=list(range(66059,66273))+(list(range(68654,68907))if wide else [])
    changed=[]
    for t,(x,y)in enumerate(zip(*logs),51629):
        check(len(x)==len(y)==14 and t==int(x[0])and x[:12]==y[:12]and x[13:]==y[13:],
              f"Changed event, party, position or RNG at {t}")
        if x[12]!=y[12]:
            changed.append(t)
    check(expected==changed,"Unrelated RAM changes")
    changes={}
    for (t,x),(u,y)in zip(*(z.stream(p/"memory.z",131072,z.OVERLAP)for p in pair)):
        check(t==u and all(r.sha(buf)==side[t-51629][12]for buf,side in zip((x,y),logs)),
              "Wrong end-of-frame RAM")
        if x!=y:
            changes[t]=z.changes(x,y)
            for loc in changes[t]:
                check((0x1f2f<=loc<=0x1f63 or 0xa77<=loc<=0xa96 or 0x9fa<=loc<=0x9fc or
                       (t==66059 and 0x91d<=loc<=0x9ad) or
                       (66059<=t<=66094 and (0x8430<=loc<0x84e0 or 0x8630<=loc<0x86e0)) or
                       (68654<=t<=68688 and any(p<=loc<p+n for p,n in
                           ((0x8260,80),(0x8430,144),(0x8630,144),(0x8860,80))))),
                      f"Unexpected RAM at {t} / {loc:04X}")
    digest=("584290c4a33e646af8275433426a87153cf2d3916ce980af8f4c13d2280ee5ae"if wide else
            "74a8fade2fa2f9e608cdbeeb98191d5a3566e2df519a3a418e200937972eb710")
    check(list(changes)==expected and r.sha(repr(changes).encode())==digest,"Changed temporary writes")
    return dict(samples=len(logs[0]),changed=len(changes),last=expected[-1],pictures=len(info["captures"]))


def _video(pair,wide,write):
    from PIL import Image
    from itertools import zip_longest
    names=list(TITLES)if wide else ["Headbutt"]
    targets={t:name for name in names for t in WINDOWS[name]}
    changes={}
    panels={}
    screens={}
    expected=set(range(66059,66095))
    if wide:
        expected.update(range(68654,68689))
    for (left,x),(right,y)in zip_longest(*(z.lp.frames(p)for p in pair)):
        t=int(left[0])
        check(left[:3]==right[:3]and left[5]==right[5]and x[0x9000:]==y[0x9000:],"Changed party or bank 7F")
        screens[t]=(left[3],right[3])
        if x!=y:
            changes[t]=z.changes(x,y)
    digest=("1d4ce2e62ec65b5deb47feac1c4f3c65a42aa6054068d3828a834f73a7ce6b36"if wide else
            "9d0d3882d0ed1538fbc348761e5a3638c63353a3458f0016683ca19710181f96")
    check(set(changes)==expected and r.sha(repr(changes).encode())==digest,"Unexpected title transfer")
    check(list(screens)==list(BAND),"Missing boss samples")
    masks={}
    for (t,x),(u,y)in zip_longest(*(z.stream(p/"screens.z",256*224*2,BAND)for p in pair)):
        check(t==u and (r.sha(x),r.sha(y))==screens[t],"Wrong video buffer")
        if t not in targets:
            check(x==y,f"Unexpected visual change at {t}")
            continue
        name=targets[t]
        still,_,(l,top,right,bottom)=TITLES[name]
        check(x!=y and all(l<=j%512//2<right and top<=j//512<bottom for j in z.changes(x,y)),
              "Unexpected pixels beyond title")
        ends=(118,118)if name=="Headbutt"else (62,86)
        contents=tuple(b"".join(raw[row*512+48:row*512+stop*2]for row in range(3,27))
                       for raw,stop in zip((x,y),ends))
        check(contents==panels.setdefault(name,contents),"Title changed mid-draw")
        if t==still:
            path=f"{t}.png"
            for p,raw in zip(pair,(x,y)):
                if write:
                    z.gate.a.CORE.png(p.parent/path,raw,256,224,512,2)
                rgb=bytes(n for v in memoryview(raw).cast("H")for n in
                          (((v>>11)&31)*255//31,((v>>5)&63)*255//63,(v&31)*255//31))
                check(Image.open(p.parent/path).convert("RGB").tobytes()==rgb,"Unmatched capture")
            masks[name]=scene([p.parent for p in pair],path,name)
    return dict(frames=len(screens),visible=len(targets),transfers=len(changes),titles=masks)


def verify_palace(root,source,image,*,wide=True,write=False):
    pair=root/"control/palace",root/("wide"if wide else "headbutt")/"palace"
    for d,rom in zip(pair,(source,image)):
        check((d/"sha256.txt").read_text().strip()==r.sha(rom),"Incorrect palace image")
    return dict(field=_fields(pair,wide),video=_video(pair,wide,write))


def _camp(pair,images,key,*,matched=False):
    paths,meta,trace=a._camp_state(pair,images,key)
    for name in meta["captures"].values():
        a.SAME(paths,name+".png")
    logs=[(d/"battle.tsv").read_text().splitlines()for d in paths]
    check(list(map(len,logs))==[29000,29000],"Incomplete title record")
    actions=[]
    diffs=[]
    for t,(old,new)in enumerate(zip(*logs),8000):
        x,y=old.split(),new.split()
        check(int(x[0])==t and x[0]==y[0]and x[2:7]==y[2:7],"Changed battle state")
        if x[6]=="0a" and "fd2cdf"<=x[1]<"fd3350":
            check(x[1:5]==["fd3256","1597","0105","0003"],"Unreviewed action source")
            actions.append(t)
        if old!=new:
            check(x[1]==y[1] or (key==("sarah","Luna")and t==16823 and
                  (x[1],y[1])==("fe9da6","fe9daa")),"Unrelated text read")
            diffs.append((x[0],x[1:],y[1:]))
    if matched:
        from . import clove
        check(r.sha(images[1])==clove.RESTORED and not diffs,'Unexpected change on the restored Scratch path')
    else:
        check(r.sha(repr(diffs).encode())==scratch.TEMPORARY.get(key,r.sha(b"[]")),"Changed renderer progress")
    check(actions==scratch.TURNS[key],"Unexpected Scratch selection")
    return dict(hero=key[0],name=key[1],scratch=actions,temporary=len(diffs),
                observations=len(trace),commands=len(logs[0]))


def _lighting(root,images):
    # Defend animates. Check all raw PPU states even if the presentation
    # callback duplicates alternate screenshots on this host.
    seen=[set(),set()]
    for phase in ("fix","shift"):
        dirs=[root/"phase"/phase/side for side in ("impale-base","wide")]
        _probe(dirs,images,"Impale")
        paths=[d/"defend"for d in dirs]
        samples=b"".join(a.SAME(paths,str(t)+".bin",66592)for t in range(13190,13201))
        check(r.sha(samples)=="37930c543592182e6e2e40d862b3a35970cbd583538a2be03c6326ea4ff647a6",
              "Unverified final lighting")
        for found,path in zip(seen,paths):
            for t in (13198,13200):
                digest=r.sha((path/f"{t}.png").read_bytes())
                check(digest in (PHASES[t-1],PHASES[t]),"Changed Defend picture")
                found.add(digest)
    check(all(found==set(PHASES.values())for found in seen),"Incomplete Defend lighting coverage")
    return 11


BRIDGES={"A":"53f1ef213d9682eb73013323175ddb8bb32f00335949ab530ad2afbfe19c99dd",
         "B":"a06632b542b6d7305fc34c569eafad1f9e6c1b3472360e96e742418ea5c214a8"}


def verify(root=ROOT,*,write=False):
    source=CART.read_bytes()
    head=apply(source,impale=False)
    both=apply(source)
    pair=root/"control",root/"wide"
    images=source,both
    probes={"Headbutt":_probe((pair[0],root/"headbutt"),(source,head),"Headbutt"),
            "Impale":_probe((root/"impale-base",pair[1]),(head,both),"Impale")}
    prior=scratch.parent()
    for letter,digest in BRIDGES.items():
        base=a.k.h.yew.join(source,prior,scratch.edits(prior,shift=letter=="B"))
        candidate=apply(base,with_scratch=True)
        check(r.sha(candidate)==digest,"Unexpected Scratch join")
        probes[letter]=_probe((root/"impale-base",root/letter),(head,candidate),"Impale",True)
    return dict(control=BASE,head=HEAD,trial=SHA,assisted=probes,lighting=_lighting(root,(head,both)),
                forest=sum(a._forest(pair,images,n)for n in range(8)),
                camp=[_camp(pair,images,key)for key in a.CAMP],
                single=verify_palace(root,source,head,wide=False,write=write),
                both=verify_palace(root,source,both,write=write))


def gallery(root=ROOT):
    result=verify(root,write=True)
    review(root)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
