"""Five lower attacker names, with controller replays and targeted Mesen checks."""
import ctypes
import sys
from pathlib import Path
from unittest.mock import patch
import zlib

from . import thomas_pidona as th, nutmeg_ogre as ogre
from .remaster import check

a,r,z=ogre.a,ogre.r,ogre.q.z
ROOT=r.WORK/"clove-actions"
CART=ogre.CART
BASE=ogre.BASE
RANGE=tuple(t for lo,hi in ((42800,44060),(44800,45320),(45910,47220),(47770,48860),(49930,50420),
                              (51430,51960),(56760,57760),(64190,65290),(90950,92500))
            for t in range(lo,hi))


SHOTS=(36999,37560,39112,53560,54360,55990,68525,69072,69650,70620,71050,71640,
       72140,72420,72870,73140,73755,73879,73962,74125,74230,74391,74519,74605,
       75176,75352,75482,75669)
STREET=(*range(52500,57220),*range(66020,71160))


def worker(digest,route="thomas"):
    if route=="monika":
        check(r.sha(Path("test.sfc").read_bytes())==digest,"Unexpected Monika image")
        with patch.dict(a.k.SHOTS,{36203:"upper",36666:"lower"}):
            a.k.worker(*a.MONIKA)
        return
    frameset=set(RANGE if route=="thomas"else STREET)
    run=th.core.run
    def observed(*args,**kwargs):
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
                    if ptr and self.tick in frameset:
                        raw=ctypes.string_at(ptr,pitch*h)
                        shot=b"".join(raw[y*pitch:y*pitch+2*w]for y in range(h))
                        print(self.tick,w,h,r.sha(shot),file=frames)
                        pictures.write(video.compress(shot))
                self.receive=receive
                lib.retro_set_video_refresh(receive)
            def retro_run(self):
                self.tick+=1
                lib.retro_run()
                if self.tick>=8000:
                    raw=ctypes.string_at(lib.retro_get_memory_data(2),131072)
                    def field(addr,n=2):
                        return raw[addr:addr+n][::-1].hex()
                    print(self.tick,field(0x9aa,3),field(0x99e),field(0x97e),field(0x980),
                          field(0x914),field(0x91b,1),field(0x1f63),file=turns)
                    if self.tick in frameset:
                        states.write(memory.compress(raw))
        with open("screens.z","wb")as pictures,open("memory.z","wb")as states,open("frames.tsv","w")as frames, \
                open("turns.tsv","w")as turns,patch.object(ctypes,"CDLL",return_value=Observer()):
            run(*args,**kwargs)
            pictures.write(video.flush())
            states.write(memory.flush())
    with patch.object(th.core,"run",observed):
        if route=="thomas":
            check(r.sha(th.tape()[:SHOTS[-1]])=="91756be3a295c6b6cc28d69ad9944ac304985487148265ff3f093a29c3b10913","Thomas prefix changed")
            with patch.dict(th.IMAGES,{"actions":(digest,None)}):
                th.worker(digest)
        else:
            check(route=="street","Unexpected opening")
            z.gate.f.worker(digest)


def record(folder,image,route="thomas"):
    # A cold Thomas run alone logs over 137,000 samples.
    import os
    import subprocess
    import tempfile
    folder=folder.resolve()
    folder.mkdir(parents=True)
    digest=r.sha(image)
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w")as log:
            subprocess.run([sys.executable,"-B","-m","tools.clove_actions",digest,route],cwd=tmp,stdout=log,
                           stderr=subprocess.STDOUT,check=True,timeout=600,env=dict(os.environ,HOME=tmp,
                             RS3_CORES=str(r.CORES),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Changed cartridge")
        for file in path.parent.iterdir():
            if file.suffix in (".tsv",".json",".png",".z",".bin"):
                file.rename(folder/file.name)
    (folder/"sha256.txt").write_text(digest)


if __name__=="__main__":
    worker(*sys.argv[1:])


# source, actor, origin, number of original cells, code, bitmap,
# first row in WRAM, row length in pixels, interior x, interior width
PANELS=(
    (0x0c80,0x1597,0x120b,5,0xb400,0xb820,0xa690,64,64,72),
    (0x0c80,0x15a6,0x1909,5,0xb480,0xb920,0xb470,64,50,72),
    (0x1080,0x1597,0x1104,7,0xb500,0xba20,0xa430,96,22,100),
    (0x1080,0x1597,0x1909,7,0xb580,0xbba0,0xb470,88,50,100),
    (0x0f00,0x1597,0x1105,5,0xb600,0xbd00,0xa430,64,22,72),
    (0x1200,0x15a6,0x0e0b,4,0xb680,0xbe00,0x9e90,48,64,58),
    (0x1080,0x15a6,0x1909,7,0xb710,0xbba0,0xb470,88,50,100),
    (0x1080,0x15b5,0x0a09,7,0xb790,0xbba0,0x9670,88,50,100),
    (0x1080,0x15a6,0x0e09,7,0xcc00,0xbba0,0x9e70,88,50,100),
    (0x0c80,0x1597,0x1105,5,0xcc80,0xce00,0xa430,64,22,72),
    (0x1100,0x15a6,0x1909,7,0xcd00,0xcf00,0xb470,88,50,100),
)
NAMES={0x1100:("ヘルダイバー","Helldiver"),0x0c80:("ゴブリン","Goblin"),0x1080:("アルカノイド","Archanoid"),0x0f00:("ラッパー","Wrapper"),0x1200:("フェイ","Faye")}


def layout(index):
    source,_,_,_,_,_,dest,width,left,opening=PANELS[index]
    name=NAMES[source][1]
    pos=dest%512//2
    shape=a.b.birch.latin.compose(name,a.b.birch.batch.FONT)[0]
    low=min(x for x,y in shape)
    size=max(x for x,y in shape)-low+1
    gap=(opening-size)//2
    x0=left+gap-pos-low
    ink={(x+x0,y)for x,y in shape}
    outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    check(all(0<=x<width and 0<=y<16 for x,y in outline),"Clipped lower name")
    return (gap,opening-size-gap),ink,outline


def tiles(index):
    width=PANELS[index][7]
    _,ink,outline=layout(index)
    data=bytearray(4*width)
    for y in range(16):
        for x in range(width):
            v=1 if (x,y)in ink else 3 if (x,y)in outline else 2*((x+y)&1)
            k=y//8*2*width+x//8*16+y%8*2
            data[k]|=(v&1)<<(7-x%8)
            data[k+1]|=(v>>1)<<(7-x%8)
    return bytes(data)


def word(val):
    return val.to_bytes(2,"little")


def routine(index,template,front,delay):
    _,_,_,_,_,source,dest,width,_,_=PANELS[index]
    pre=b""if not front else b"\xa0"+word(front)+bytes.fromhex("88d0fd")
    _,nop,branch,loops=min((i+j,i,j,(delay-14*i-22*j)//36)
                           for i in range(19)for j in range(19)if (delay-14*i-22*j)%36==0)
    post=b"\xea"*nop+b"\x80\x00"*branch+b"\xa2"+word(loops)
    code=template.replace(b"\xa2\xee\xee",post)
    for value,num in ((0xaaaa,source),(0xbbbb,dest),(0xcccc,width*2-1),(0xdddd,dest+512)):
        code=code.replace(word(value),word(num))
    check(len(pre)+len(code)<=128,"Exceeded blit slot")
    return pre+code


def probe(folder,image,index):
    import shutil
    folder.mkdir(parents=True)
    source,actor,origin,cells,*_=PANELS[index]
    shape=0x200+2*(cells-1)
    (folder/"arguments.txt").write_text(f"{source} {origin} {shape} {cells} {actor}\n")
    shutil.copy(a.b.shortcuts.center.CONTROL/"start.mss",folder/"start.mss")
    a.b.shortcuts.spell_menu.capture(folder/"defend",image,script="clove_actions.lua",last=10740,tavern_hold=5850)


WAITS=((369,13278),(651,23432),(767,27648),(582,20924),(858,30956),(413,14924),(581,20914),(582,20958))
RAW="a2b08827768ee7112236417b61c228de86a42a282ba505ffcf3795cb5a4de38b"
SHA="b5502f7d8eb1d763b9dd13f54a784a2b48863541261b26b8779894bd924a5c1d"
CLOVE="d2172844cc1d7f73d056bee4b4124fe6b2eaeea78a82ce50f8576feb831e6052"


def sources(image):
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for source,(ja,en)in NAMES.items():
            offset=0x3d0000+source
            slot=(source-0x0a80)//8
            row=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                           "WHERE category='enemies' AND slot=?",(slot,)).fetchone()
            check(row==(offset,image[offset:offset+8],ja,ja,en),"Changed paired source for "+en)


def edits(image):
    check(r.sha(image)==BASE,"Expected Nutmeg")
    sources(image)
    check(image[0x5eb300:0x5ec000]==image[0x1eb300:0x1ec000]==r.rom_bytes()[0x1eb300:0x1ec000]
          and r.sha(image[0x5eb300:0x5ec000])=="90514df4165e190029faa123ded5fd6151721e000e788f8e0e78196cdddab88c",
          "Occupied lower name mirror")
    for start,end,digest in ((0x3fecb6,0x3fed00,"f1577894c667e50fcb264ee526b94cd719c418f69844d8600d285b4f48c06d96"),
                             (0x5ea540,0x5ea600,"62dd04d01fed32129ebfc3240519c5a6739adc2b045d6880ddb09a626db9efa1"),
                             (0x5e6c20,0x5e6c80,"34090348331cdb5bbc3a9a2817154cfb2d6ef2a7cfd4764ca9bd8116d25df909")):
        check(r.sha(image[start:end])==digest,"Changed lower name guard")
    assemble=a.b.birch.name_entry.assemble
    dispatch=assemble("clove_actions")
    template=assemble("clove_blit")
    check(len(dispatch)==205 and image[0x3fecc0:0x3fecc4]==bytes.fromhex("da48a51d"),"Changed name fallback")
    blocks={0x5eb300:dispatch}
    for i,(_,_,_,_,start,art,*_)in enumerate(PANELS[:8]):
        blocks[0x5e0000+start]=routine(i,template,*WAITS[i])
        check(blocks.setdefault(0x5e0000+art,tiles(i))==tiles(i),"Mismatched shared art")
    prev=0x5eb300
    for pc,data in sorted(blocks.items()):
        check(prev<=pc<pc+len(data)<=0x5ec000,"Overlapping panels")
        prev=pc+len(data)
    for target in (*blocks,0x5eb3c0):
        check(target.to_bytes(3,"little")not in image,"Referenced panel storage")
    return [(0x3fecc0,bytes.fromhex("5c00b35e")),*sorted(blocks.items())]


def apply(image):
    trial=a.k.h.yew.join(image,image,edits(image))
    check(r.sha(trial)==SHA,"Changed Nutmeg name overlay")
    return trial


MATCHED="a2ad8904af0aa32683b70ef5b1b079c145e412ea90a6d22931fc977d573ad64f"
PARENT=r.WORK/"clove-forest/matched/test.sfc"
EXTRA=((580,20682),(858,30602),(581,20682))


def matched_edits(image):
    check(r.sha(image)in (MATCHED,SNOW),"Expected corrected forest")
    sources(image)
    nutmeg=CART.read_bytes()
    blocks=dict(edits(nutmeg))
    check(image[0x5ecb00:0x5ee000]==image[0x1ecb00:0x1ee000]==r.rom_bytes()[0x1ecb00:0x1ee000]
          and r.sha(image[0x5ecb00:0x5ee000])=="f3cb8a4a28fd5dd9d941235b0b99f3f5942ef8897ca4989c296f1804a28eb1d2",
          "Occupied additional name storage")
    program=blocks[0x5eb300]
    check(program[24:27]==bytes.fromhex("4cc0b3"),"Changed first branch")
    blocks[0x5eb300]=program[:24]+bytes.fromhex("4c00cb")+program[27:]
    blocks[0x5ecb00]=a.b.birch.name_entry.assemble("clove_extra")
    template=a.b.birch.name_entry.assemble("clove_blit")
    for i,(_,_,_,_,start,art,*_)in enumerate(PANELS[8:],8):
        blocks[0x5e0000+start]=routine(i,template,*EXTRA[i-8])
        check(blocks.setdefault(0x5e0000+art,tiles(i))==tiles(i),"Mismatched extra art")
    prev=0
    for pc,data in sorted(blocks.items()):
        end=pc+len(data)
        check(prev<=pc<end and (pc==0x3fecc0 or 0x5eb300<=pc<end<=0x5ec000 or 0x5ecb00<=pc<end<=0x5ee000),
              "Overlapping title blocks")
        check(image[pc:end]==nutmeg[pc:end],"Changed old panel slot")
        if pc!=0x3fecc0:
            check(pc.to_bytes(3,"little")not in image,"Referenced additional name storage")
        prev=end
    return sorted(blocks.items())


TRIAL="d3917cbc80206acc79a1598694a53b35a6b2bb4577920d84c0ef7594b906549d"


def matched(image):
    result=a.k.h.yew.join(image,image,matched_edits(image))
    check(r.sha(result)==TRIAL,"Changed title patch")
    return result


def scene(paths,file,i):
    from PIL import Image,ImageChops
    old,new=[Image.open(d/file).convert("RGB")for d in paths]
    source,_,origin,_,_,_,dest,width,left,opening=PANELS[i]
    x0=dest%512//2
    y0=(origin>>8)*8-1
    rect=ImageChops.difference(old,new).getbbox()
    check(old.size==new.size==(256,224)and rect and x0<=rect[0]<rect[2]<=x0+width and
          y0<=rect[1]<rect[3]<=y0+16,"Unexpected redraw outside the lower title")
    gaps,ink,outline=layout(i)
    for value,points in ((222,ink),(24,outline)):
        visible={(x-x0,y-y0)for x in range(left,left+opening)for y in range(y0,y0+16)
                 if new.getpixel((x,y))==(value,)*3}
        check(visible==points,f"Changed {NAMES[source][1]} pixels at {file}")
    return dict(index=i,english=NAMES[source][1],margins=list(gaps),outline=len(outline),ink=len(ink))


def transfer(data,i):
    *_,dest,width,left,opening=PANELS[i]
    target=bytearray(data)
    strip=tiles(i)
    for j in (0,1):
        off=dest-0x8200+512*j
        target[off:off+width*2]=strip[2*width*j:2*width*(j+1)]
    return bytes(target)


def timing(paths,name,hook):
    sides=[(d/(name+".tsv")).read_text().splitlines()for d in paths]
    check(len(sides[0])==len(sides[1]),"Different draw count")
    measured=[]
    for row,other in zip(*sides):
        v,w=row.split(),other.split()
        if hook in v[:2]:
            check(v[:-2]==w[:-2]and v[-1]==w[-1],"Unexpected scanline or register change")
            measured.append(int(w[-2])-int(v[-2]))
        else:
            check(row==other,"Unrelated draw clock changed")
    check(len(measured)==1 and abs(measured[0])<=12,"Changed draw schedule")
    return measured[0]


STATE={"short":"b8e7b78e245beaf005b7819c1ffc5c92a4c2e3c339718030475b7782a97cc148",
       "long":"b153a27b8f3f7d7070500a2d4345589a15e002c3f651ed9d3f1b7b97c62cf505"}


def probes(pair,images):
    results=[]
    for i,(source,actor,origin,cells,*_)in enumerate(PANELS):
        roots=[p/f"probe{i}"for p in pair]
        paths=[p/"defend"for p in roots]
        check(a.SAME(roots,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes(),"Changed start")
        check(a.SAME(roots,"arguments.txt").decode()==f"{source} {origin} {0x200+2*(cells-1)} {cells} {actor}\n",
              "Unexpected probe case")
        for d,image in zip(paths,images):
            check((d/"sha256.txt").read_text().strip()==r.sha(image),"Wrong probe ROM")
            check(r.sha((d/"01.png").read_bytes())in {a.LIGHT[t]for t in range(10591,10595)},"Changed moving light")
            logs=(d/"actors.tsv").read_text().splitlines()
            check(len(logs)==3 and logs[1].split()[:5]==["1-C2C9E2",*(f"{v:04X}"for v in (source,origin,cells,actor))],
                  "Unexpected probe arguments")
        for file in ("video.bin","layer.tsv","light.tsv","01-C23C48.bin","01-C23C4C.bin","end.png",
                     "1-C2C9D2.bin","1-C2C9D2.dp","1-C2C9E2.dp"):
            a.SAME(paths,file)
        check(r.sha(a.SAME(paths,"state.bin",2308*335))==STATE["long"if cells==7 else"short"],"Changed battle state")
        written=(paths[1]/"1-C2C9E6.bin").read_bytes()
        check(transfer(a.SAME(paths,"1-C2C9E2.bin",0x3800),i)==written,"Changed lower-name transfer")
        direct=z.changes(*[(p/"1-C2C9E6.dp").read_bytes()for p in paths])
        check(set(direct)<={250,251,252},"Changed direct-page return")
        data=scene(paths,"91.png",i)
        results.append(dict(**data,master=timing(paths,"actors","1-C2C9E6"),next=timing(paths,"draw","C2CC78")))
    return results


SNOW="5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b"
SNOW_TRIAL="b8617f91ca33e3e3152d1e0eb6790caea58c8fa3ec1f1bd7b308bffb3e356ef6"
FROZEN=r.WORK/"clove/snow/test.sfc"
REFERENCE=FROZEN.parent/"battle/wide"


def snow(image):
    check(r.sha(image)==SNOW,"Expected Clove Snow")
    source=CART.read_bytes()
    for pc,end in ((0x3fecb6,0x3fed00),(0x5ea540,0x5ea600),(0x5e6c20,0x5e6c80),
                   (0x5eb300,0x5ec000),(0x5ecb00,0x5ee000)):
        check(image[pc:end]==source[pc:end],"Changed name hook or storage")
    trial=a.k.h.yew.join(image,source,matched_edits(image))
    check(r.sha(trial)==SNOW_TRIAL,"Unexpected snow trial")
    return trial


def pair_images():
    image=FROZEN.read_bytes()
    return image,aligned(image)


def capture(root,side,images=None):
    if images is None:
        images=pair_images()
    image=images[side]
    d=root/("control","trial")[side]
    record(d/"thomas",image)
    record(d/"khalid",image,"street")
    record(d/"monika",image,"monika")
    for i in range(len(PANELS)):
        probe(d/f"probe{i}",image,i)


def unrelated(root,image):
    for i in range(8):
        a.k.s.forest.capture(root,"trial",image,i,follow=True)
    for key in a.CAMP:
        a.k.route(root/"trial",image,*key)


# Controller-driven selection frame, panel, first and last affected pictures.
TURNS={
    "thomas":((42815,5,42825,42856),(43090,3,43103,43133),(44825,3,44836,44866),
              (45937,3,45948,45978),(47793,3,47806,47836),(48231,8,48241,48272),
              (49948,3,49959,49989),(51451,3,51462,51492),(56785,9,56793,56824),
              (64207,0,64215,64246),(90969,10,90981,91011)),
    "khalid":((53364,6,53377,53407),(55648,7,55657,55689),(55833,6,55844,55874),(56922,7,56931,56963))
}
LEGACY=((43325,1),(47133,2),(56685,4))


def gallery(root=ROOT,*,study=False):
    from base64 import b64encode
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Five enemy names · Controller comparisons</title>
<style>body{margin:2rem auto;max-width:1050px;background:#121721;color:#eaeef6;font:17px/1.45 system-ui}
h1,h2{color:#fff4cb}section{display:grid;grid-template-columns:1fr 1fr;gap:18px}figure{margin:0}
img{display:block;width:100%;image-rendering:pixelated;margin-top:8px}p{color:#c5d3db}
summary{cursor:pointer;padding:.5em 0}details{padding:1em 0;border-bottom:1px solid #415065}
</style><h1>Enemy names in battle</h1>
<p>The lower panel identifies the attacker. Both sides use the same controller inputs. The English lettering uses the
same Bold font as the other labels. Each pair keeps the existing frame and the original space for the name.</p>"""
    if study:
        html+="<p>Early visual study only. These controller recordings precede the fix to the snow fight and do not certify the later route.</p>"
    else:
        html+="<p>Controller recordings on Clove Snow. The final section checks three placements from the earlier Nutmeg route with assisted Mesen fixtures.</p>"
    def row(paths,file,t,i):
        ja,en=NAMES[PANELS[i][0]]
        data=scene(paths,file,i)
        lft,rgt=data["margins"]
        label=f"frame {t:,}"if t is not None else "assisted position"
        block=f'<details open><summary>{en} · {label} · {lft} px left, {rgt} px right</summary><section>'
        for d,text in zip(paths,(f"Original · {ja}",f"Trial · {en}")):
            inline=b64encode((d/file).read_bytes()).decode("ascii")
            block+=f'<figure><figcaption>{text}</figcaption><img alt="{text}" src="data:image/png;base64,{inline}"></figure>'
        return block+"</section></details>"
    for hero in ("thomas","khalid"):
        if study:
            paths=(ROOT/"matched/thomas",ROOT/"names/thomas")if hero=="thomas"else (ROOT/"control/khalid",ROOT/"t4/khalid")
        else:
            paths=[root/d/hero for d in ("control","trial")]
        html+=f"<h2>{hero.title()} · {len(TURNS[hero])} attacks</h2>"
        seen=set()
        for start,i,_,_ in TURNS[hero]:
            if i not in seen:
                html+=row(paths,f"{start+20}.png",start+20,i)
                seen.add(i)
    if study:
        html+="<h2>Nutmeg study · three more positions</h2><p>These earlier encounters follow a different field route. They include Wrapper, absent from the later tape.</p>"
        for t,i in LEGACY:
            html+=row((ROOT/"control",ROOT/"t4/thomas"),f"legacy{t}.png",t,i)
    else:
        html+="<h2>Monika · after camp</h2><p>With the test name WWWWWWWW, Monika encounters Archanoid twice more.</p>"
        paths=[root/d/"monika"for d in ("control","trial")]
        html+=row(paths,"upper.png",36203,8)+row(paths,"lower.png",36666,3)
        html+="<h2>Three additional positions · assisted</h2><p>These placements first appeared on the earlier Nutmeg route. The Defend test supplies the actor, position and name at draw time. Both pictures show the same test battle.</p>"
        for _,i in LEGACY:
            paths=[root/d/f"probe{i}"/"defend"for d in ("control","trial")]
            html+=row(paths,"91.png",None,i)
    (root/("study.html"if study else "index.html")).write_text(html)


def _events(pair,route):
    from itertools import zip_longest
    end=th.STOP if route=="thomas"else 76480
    observed=[]
    changes=[]
    with (pair[0]/"turns.tsv").open()as old,(pair[1]/"turns.tsv").open()as new:
        for t,(v,w)in enumerate(zip_longest(old,new),8000):
            x,y=v.split(),w.split()
            check(len(x)==len(y)==8 and int(x[0])==t and x[0]==y[0]and x[2]==y[2]and x[4:7]==y[4:7],
                  f"Changed RNG, status, actor or width at {t}")
            src,actor,origin,width=map(lambda s:int(s,16),x[1:5])
            if int(x[6],16)&15==10 and src>>16==0xfd:
                for i,p in enumerate(PANELS):
                    if p[:4]==(src&65535,actor,origin,width):
                        observed.append((t,i))
            if x!=y:
                changes.append(t)
    check(t==end and observed==[record[:2]for record in TURNS[route]],"Different name schedule")
    return changes


def _fields(pair,route,images):
    from itertools import zip_longest
    import json
    info=json.loads(a.SAME(pair,"core.json"))
    for d,image in zip(pair,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(image),"Invalid evidence cartridge")
    for name in info["captures"].values():
        a.SAME(pair,name+".png")
    if route=="thomas":
        start,end,col=0,th.STOP,14
        with patch.dict(th.IMAGES,{"thomas":(SNOW,FROZEN)}):
            th.verify("thomas",pair[0].parent)
        for t in th.RAM:
            a.SAME(pair,f"w{t}.bin",131072)
    else:
        start,end,col=51629,76480,12
        for name in ("trace.tsv","battle.tsv","entry.bin","address.bin","points.tsv","boss.tsv","boss.z"):
            a.SAME(pair,name)
        check(len(info["captures"])==54 and sum(1 for _ in z.lp.frames(pair[1]))==6684,
              "Changed throne battle or opening")
    check(info["frames"]==end,"Incomplete controller route")
    rows={}
    changed=set()
    with (pair[0]/"field.tsv").open()as old,(pair[1]/"field.tsv").open()as new:
        for t,(v,w)in enumerate(zip_longest(old,new),start):
            x,y=v.split(),w.split()
            check(len(x)==len(y)==col+2 and int(x[0])==t and x[:col]==y[:col]and x[-1]==y[-1],
                  f"Changed route, party, control or position at {t}")
            rows[t]=x[col],y[col]
            if x[col]!=y[col]:
                changed.add(t)
    check(t==end-1,"Incomplete route")
    return rows,changed


def _buffers(pair,route,frames,rows,changed):
    from itertools import zip_longest
    from hashlib import sha256
    digest=sha256()
    altered=set()
    valid=set(range(0x1f28,0x1f6f))|set(range(0x9fa,0x9fd))|set(range(0xa77,0xaa2))
    ticker={s+d for s,*_ in TURNS[route]for d in (3,4)}
    thumb={t:idx for s,idx,first,last in TURNS[route]for t in range(s,last+2)}
    for (t,x),(u,y)in zip_longest(*(z.stream(d/"memory.z",131072,frames)for d in pair)):
        check(t==u and (r.sha(x),r.sha(y))==rows[t],"Bad field packet")
        if x==y:
            continue
        altered.add(t)
        limits=valid.copy()
        # One mid-IRQ glyph index during the boss Kick leaves at the
        # next sample. All boss pictures and combat state must also agree.
        if route=="khalid"and t==69329 and (x[0x962],y[0x962])==(103,10):
            limits.add(0x962)
        if t in ticker:
            limits.update(range(0x91d,0x9ae))
        if t in thumb:
            dest,width=PANELS[thumb[t]][6:8]
            for off in (dest,dest+512):
                limits.update(range(off,off+2*width))
        diff=z.changes(x,y)
        extra=sorted(set(diff)-limits)
        check(not extra,f"Changed RAM at {t} / {extra[:8]}")
        digest.update(t.to_bytes(4,"little")+x+y)
    check(changed==altered,"Unexamined work RAM change")
    return digest.hexdigest()


def _screen_delta(x,y,idx):
    source,_,origin,_,_,_,dest,width,*_=PANELS[idx]
    x0=dest%512//2
    y0=(origin>>8)*8-1
    p=y0*512+2*x0
    check(x[:p]==y[:p]and x[p+15*512+2*width:]==y[p+15*512+2*width:]and
          all(x[k+2*width:k+512]==y[k+2*width:k+512]for k in range(p,p+15*512,512)),
          "Video changed outside "+NAMES[source][1])


def _pictures(pair,route,frames,write):
    from itertools import zip_longest
    from hashlib import sha256
    digest=sha256()
    targets={t:i for s,i,first,last in TURNS[route]for t in range(first,last+1)}
    samples={s+20:i for s,i,*_ in TURNS[route]}
    logs=[[v.split()for v in (d/"frames.tsv").read_text().splitlines()]for d in pair]
    check(all(len(log)==len(frames)for log in logs),"Incomplete video")
    delta=set()
    for k,((t,x),(u,y))in enumerate(zip_longest(*(z.stream(d/"screens.z",114688,frames)for d in pair))):
        check(t==u and all(log[k]==[str(t),"256","224",r.sha(frame)]for log,frame in zip(logs,(x,y))),
              "Bad video packet")
        if x==y:
            continue
        check(t in targets,f"Unrelated visual change at {t}")
        _screen_delta(x,y,targets[t])
        digest.update(t.to_bytes(4,"little")+x+y)
        delta.add(t)
        if t in samples:
            file=f"{t}.png"
            for d,frame in zip(pair,(x,y)):
                if write:
                    z.gate.a.CORE.png(d/file,frame,256,224,512,2)
                else:
                    from tempfile import TemporaryDirectory
                    with TemporaryDirectory()as tmp:
                        path=Path(tmp)/file
                        z.gate.a.CORE.png(path,frame,256,224,512,2)
                        check(path.read_bytes()==(d/file).read_bytes(),"Stale capture")
            scene(pair,file,samples[t])
    check(delta==set(targets),"Unexpected visible duration")
    return digest.hexdigest(),len(delta)


def controller(root,route,*,write=False,images=None):
    pair=[root/d/route for d in ("control","trial")]
    frames=RANGE if route=="thomas"else STREET
    if images is None:
        images=pair_images()
    turns=_events(pair,route)
    rows,changed=_fields(pair,route,images)
    buffers=_buffers(pair,route,frames,rows,changed)
    video,total=_pictures(pair,route,frames,write)
    return dict(route=route,samples=len(rows),pictures=len(frames),visible=total,panels=len(TURNS[route]),
                phase=turns,changed=len(changed),buffers=buffers,video=video)


def check_unrelated(root,images,reference=REFERENCE):
    paths=reference,root/"trial"
    forest=sum(a._forest(paths,images,i)for i in range(8))
    camp=0
    for key in a.CAMP:
        dirs,meta,trace=a._camp_state(paths,images,key)
        if key==a.MONIKA:
            # Two more enemy names occur on this tape after camp.
            old,new=[(d/"battle.tsv").read_text().splitlines()for d in dirs]
            check(len(old)==len(new)==29000 and [(x,y)for x,y in zip(old,new)if x!=y]==[
                ("36187 fd1081 15a6 0e09 0007 0036 42 c2c9","36187 fd1082 15a6 0e0b 0007 0036 42 c2c9"),
                ("36650 fd1081 1597 1909 0007 0083 42 c2c9","36650 fd1082 1597 190b 0007 0083 42 c2c9")],
                "Changed post-camp title draws")
            repeats=[root/d/"monika"for d in ("control","trial")]
            for folder,repeat,image in zip(dirs,repeats,images):
                check((repeat/"sha256.txt").read_text()==r.sha(image),"Changed Monika image")
                for file in ("trace.tsv","fight.z","states.z","battle.tsv"):
                    a.SAME((folder,repeat),file)
            scene(repeats,"upper.png",8)
            scene(repeats,"lower.png",3)
        else:
            a.SAME(dirs,"battle.tsv")
        for name in meta["captures"].values():
            a.SAME(dirs,name+".png")
        camp+=len(trace)
    return dict(items=8,forest=forest,openings=len(a.CAMP),camp=camp)


def aligned_edits(image):
    blocks=matched_edits(image)
    code=image[0x3fecc0:0x3fecd0]
    check(code==bytes.fromhex("da48a51d29fb851da67e86725ceeaafe")and
          image[0x3e9fcc:0x3e9fd0]==bytes.fromhex("5cc0ecff"),"Changed Lobo rejection")
    check(image[0x3fee20:0x3fee40]==r.rom_bytes()[0x3fee20:0x3fee40]==b"\xff"*32 and
          r.sha(image[0x3fee00:0x3fee60])=="d7230eee8c49b66da53a69ac6b1a6ad943015d5dd114390d478f37b687f47e89"and
          bytes.fromhex("28eeff")not in image,"Occupied lower-name FastROM gap")
    return sorted(blocks+[(0x3e9fcc,bytes.fromhex("5c28eeff")),(0x3fee28,code)])


def aligned(image):
    check(r.sha(image)==SNOW,"Expected Clove Snow")
    trial=a.k.h.yew.join(image,CART.read_bytes(),aligned_edits(image))
    check(r.sha(trial)==ALIGNED,"Unexpected Lobo-safe image")
    return trial


ALIGNED="88eb2dc36edbd73bc5a2cfab9e143194ff28673ddcde4987621f48925ab5d258"


WINDOWS={
    "thomas":("11ac92365078bb91fed464e33759134089aadbe61590121fd7554d50a21ca5b1",
              "d54092d6f612dd587b05f5dfddbdbd74f7249f40289396c4099a59cff4a98d27",
              [43094,44829,45941,47797,48235,49952,51455,56788,64210,90973]),
    "khalid":("4a0585be2c30b382e4be90d0e1c019471f542a9fb5cf7a8d70ddaf60c1dfeee4",
              "f2535797afda894e39f559c48e6c4b3cc7d9fbf045298410fe11e4a3be31c420",
              [53368,55652,55837,56926,70169])
}
FAST=ROOT/"fast"


def verify(root=FAST,*,write=False):
    import json
    images=pair_images()
    pair=root/"control",root/"trial"
    evidence=probes(pair,images)
    check([v["master"]for v in evidence]==[-6,0,4,0,-12,0,-6,-6,0,-6,0]and
          [v["next"]for v in evidence]==[-6,0,4,0,-12,0,-12,-12,0,0,0],"Changed draw phase")
    data=dict(base=SNOW,trial=ALIGNED,mesen=evidence)
    for route,expected in WINDOWS.items():
        result=controller(root,route,write=write,images=images)
        check((result["buffers"],result["video"],result["phase"])==expected,"Changed "+route+" evidence")
        data[route]=result
    data.update(check_unrelated(root,images))
    if write:
        gallery(root)
        (root/"results.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
    return data
