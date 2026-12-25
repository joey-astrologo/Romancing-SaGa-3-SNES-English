"""Party skill panels on Julian’s opening route."""
import ctypes
import json
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch
import zlib

from . import thyme_aligned as v, thyme_julian as j
from .remaster import check

q,t,r=v.q,v.t,v.r
ROOT=r.WORK/"sage-actions"
BASE=v.SHA
START=(21083,23165)
STEPS=tuple(range(21074,25100))
SIDES=("control","trial")


def parent():
    image=t.read(t.ALIGNED)
    check(r.sha(image)==BASE,"Wrong aligned base")
    return image


def worker(digest):
    core=j.f.field.core
    check(r.sha(Path("test.sfc").read_bytes())==digest,"Bad Julian image")
    lib=ctypes.CDLL(str(r.CORES/"snes9x_libretro.dylib"))
    pictures=zlib.compressobj(1)
    memory=zlib.compressobj(1)
    run=core.run
    def instrument(*args,**kwargs):
        press=core.button
        def button(frame,route):
            key=press(frame,route)
            tape.append(255 if key is None else key)
            return key
        with patch.object(core,"button",button):
            run(*args,**kwargs)
    class Observer:
        tick=0
        def __getattr__(self,name):
            return getattr(lib,name)
        def retro_set_video_refresh(self,callback):
            @type(callback)
            def collect(ptr,w,h,pitch):
                callback(ptr,w,h,pitch)
                if ptr and self.tick>=3300:
                    pixels=ctypes.string_at(ptr,pitch*h)
                    raw=pixels if pitch==2*w else b"".join(pixels[y*pitch:y*pitch+2*w]for y in range(h))
                    print(self.tick,w,h,r.sha(raw),file=video)
                    if STEPS[0]<=self.tick<=STEPS[-1]:
                        views.write(pictures.compress(raw))
            self.collect=collect
            lib.retro_set_video_refresh(collect)
        def retro_run(self):
            self.tick+=1
            lib.retro_run()
            stamp=self.tick
            if stamp>=3300:
                ram=ctypes.string_at(lib.retro_get_memory_data(2),131072)
                def field(addr,n=2):
                    return ram[addr:addr+n][::-1].hex()
                print(stamp,field(0x9aa,3),field(0x99e),field(0x97e),field(0x980),
                      field(0x914),field(0x91b,1),r.sha(ram),file=trace)
                if STEPS[0]<=stamp<=STEPS[-1]:
                    packets.write(memory.compress(ram))
                if any(start-6<=stamp<start+20 for start in START):
                    p=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(p,len(p)),"CPU capture failed")
                    full=stamp+6 in START
                    Path(f"cpu{stamp}.bin").write_bytes(p.raw if full else p.raw[:300])
    tape=bytearray()
    with open("visual.tsv","w")as video,open("ram.tsv","w")as trace,open("memory.z","wb")as packets, \
         open("screens.z","wb")as views,patch.object(ctypes,"CDLL",return_value=Observer()),patch.object(core,"run",instrument):
        j.forest.worker("julian","Luna",digest)
        packets.write(memory.flush())
        views.write(pictures.flush())
        Path("keys.bin").write_bytes(tape)


if __name__=="__main__":
    import sys
    worker(sys.argv[1])


def capture(d,image):
    q.n.th.loanne_gate.h._capture(d,image,r.sha(image),module="tools.sage_actions")


CASES=("slice","head","old","reject","spare")


def probe(d,image,key):
    check(key in CASES,"Unknown Sage case")
    p=d/key
    p.mkdir(parents=True,exist_ok=True)
    (p/"case.txt").write_text(key)
    q.n.ogre.q._mesen(p,image,"sage_actions.lua")


h=bytes.fromhex


@lru_cache(None)
def reader():
    return q.a.b.birch.name_entry.assemble("sage_actions")


def recipe(params):
    code=reader()
    parts=[(0x5edb25,h("4d")),(0x5edb36,h("3f")),(0x5edba7,h("21")),
           (0x5edb73,h("4c00ea4c20ea")),(0x5edbc9,h("4c40ea")),
           (0x5eea00,code),(0x5eec00,q.a.pack("Headsplitter",120,(29,29)))]
    for j,(start,dst,width,y) in enumerate(((0xe000,0x8440,176,1),(0xec00,0x8430,256,15))):
        data=h("da5a8b")
        for row in range(2):
            data+=q.transfer(start+row*width,dst+row*512,width,0x5e)
        if not j:
            for row in range(2):
                data+=q.transfer(0x2f70+row*0x18c0,0x82a0+row*0x600,80,0xef)
        data+=q.s.c.q.wait(params[j])+h("cad0fd ab7a a0")+q.word(y)+h("fa68286b")
        check(len(data)<=128,"Sage timing overflow")
        parts.append((0x5eeb00+j*128,data))
    return sorted(parts)


PARAMS=(189738,486208)
SHA="7ed82050e455663b94cee5282ed3757fdd2134cc922853f73b3cab3b4a3d1a65"
META={"slice":(0x2874,0x153d,3,80,"Brusque Slice",(3,8),0xe000,1),
      "head":(0x29fa,0x155b,8,120,"Headsplitter",(29,29),0xec00,15)}
PANEL={21083:("slice",21086,(160,3,241,27)),23165:("head",23170,(120,7,227,23))}
MARKS=((0x5eea00,0x400,"415057490d100c76a916322e58e935ca77b5f8bfe84442be9bea66b3782b22ab"),
       (0x5edb00,0xe0,"a77818b5436b56463933ae25443776eb24834a90378b2902d3a6bdd9987fd660"),
       (0x5ee000,0x160,"6b5019f063f02351a5ff43eeadfc56774fecb2dc209e7ea6b03f475200ef7357"),
       (0x3a5e16,0x64,"8a3944544b131439cc9d84ae1327d9ef3683a6809c5c6da6f20f4b9fb976f689"))


def guard(image):
    from contextlib import closing
    import sqlite3
    for pc,length,digest in MARKS:
        check(r.sha(image[pc:pc+length])==digest,"Changed party reader or tiles at "+hex(pc))
    original=r.rom_bytes()
    for pc,n in ((0x5edb73,6),(0x5edbc9,3),(0x5eea00,0x400)):
        low=pc-0x400000
        check(original[low:low+n]==image[low:low+n]==image[pc:pc+n],"Occupied Sage mirror")
    for pc in (0x5edb73,0x5edb76,0x5edbc9,0x5eea00,0x5eea20,0x5eea40,0x5eeb00,0x5eeb80,0x5eec00,0x5eed00):
        check(pc.to_bytes(3,"little")not in image,"Existing Sage reference at "+hex(pc))
    check(image[0x2f2f40:0x2f2fc0]==q.a.b.birch.TOP and image[0x2f4800:0x2f4880]==q.a.b.birch.BOTTOM,
          "Changed extended action borders")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for key,slot,jp in (("slice",18,"失礼剣"),("head",57,"スカルクラッシュ")):
            pc=0x3d0000+META[key][0]
            data=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                            "WHERE category='skills' AND slot=?",(slot,)).fetchone()
            check(data==(pc,jp,jp,META[key][4],image[pc:pc+10]),"Changed Steam skill "+key)


def edits(image):
    check(r.sha(image)==BASE,"Expected aligned Thyme")
    guard(image)
    data=recipe(PARAMS)
    check(r.sha(q.s.anise.join(image,image,data))==SHA,"Changed Sage actions")
    return data


def apply(image):
    return q.s.anise.join(image,image,edits(image))


def pair_images(control,trial):
    source=parent()
    guard(control)
    check(q.s.anise.join(control,source,edits(source))==trial,"Unrelated Sage image edits")
    return control,trial


def replay(root,control,trial,*,prior=False):
    from concurrent.futures import ThreadPoolExecutor
    def one(item):
        label,image=item
        capture(root/label/"julian",image)
        if prior:
            # Both historical routes use the candidate. Their matching
            # aligned Thyme references were recorded separately.
            route="thomas"if label=="trial"else"khalid"
            q.capture(root/"trial",trial,route)
        for key in CASES:
            probe(root/label,image,key)
    with ThreadPoolExecutor(2)as jobs:
        list(jobs.map(one,zip(SIDES,pair_images(control,trial))))


def scene(pair,name,start):
    key,_,box=PANEL[start]
    ptr,_,_,width,text,gaps,*_=META[key]
    left=168 if key=="slice"else 120
    with patch.dict(q.b.INTERNAL,{ptr:(text,width,left,box)}):
        check(q.b.scene(pair,name,ptr)==gaps,"Changed action margins")


VISIBLE={tick:start for start,(_,first,_)in PANEL.items()for tick in range(first,first+34)}
RESIDUE=((21084,21270),(23166,23744))
SPARSE="8e23f2a650bd46bc1f5dace7add4afc63243c9fcc8717fd758a45a4e83d59661"
MEMORY="eb3c200f1ebc3a23ac0bc92be65d262d1327f77908a8af97eed117c491f9c44f"
VIDEO="c79fef288d5a56891cdefc8c7768a942e6ed0468ceae9effa6c45929012686e0"
FILES={"states.z":"3e123e626cf396e8bc7bc5c8470964f769da156454847518a230516ca0fec89c",
       "keys.bin":"6347a028426de7390abb0c4fdc65f91b71611561d87699ffa03c797089fbb9ee",
       "dialogue.tsv":"b1e38beaa798387eb38e6bc64e04b65ec8a2b50cb2731f6cc70b61ff29804a70",
       "core.json":"e3ce64aa2fb0e8c545a0fcdf55740c4fb1f59e1b27a36d3d852b5148c270646c"}
LEDGERS=(("436c4c1fba12648235914823502b3f8a4499358a392fd5b7c0847dfb83adcf75",
          "35d456c0bbf59a17ad650e24e2f29a7dd922a78116af58422a4a2656ad350568"),
         ("4eb87b9058157dac018c9529b2dfddc1e7edf250fdfa8b5472081706995dc1c3",
          "8380d2d2b0a678024da0df1c0dd675262c948743948dd9a22bd35f6fd3ff1d8a"))


PROBES={
    "slice":(
        "b671d7cbd03d5f7c2d7af078feb007524aed67c9c897432818dfa7fa7668b5f1",
        "df3654663e78427c59ad7d25cec1020aff2dcb7b52167da31c4b1e27e0592fad",
        "e88b3a37b1d932d093c35fc178baa42a9643abb381ab8162ab6159e31f38d708"),
    "head":(
        "cf70031beb326b015bbf6f24bbe152b16b914ba2caee2794c2e3249a4f5574d4",
        "b1fdf42b3e4b09c547dbefe9ad000dfccf22030ee2a8aefd34654dcdc8c0e4d8",
        "19e0c38f4f0370203b10d93803b5967e681be18f6420332a8ec9053f1c7f5a85"),
    "old":(
        "c5d9d47f4803fa99bb912855ce1ac9085f28ce61a2638b01bab9f91e9e77a10f",
        "c5d9d47f4803fa99bb912855ce1ac9085f28ce61a2638b01bab9f91e9e77a10f",
        "e88b3a37b1d932d093c35fc178baa42a9643abb381ab8162ab6159e31f38d708"),
    "reject":(
        "a12f392218c96ba86ae933f185408359aa651e99c76919865caac44990528c7a",
        "675803b3beca718884ae1578540ace8807dde60d47a15e6341cdd8d408e9e0e3",
        "e88b3a37b1d932d093c35fc178baa42a9643abb381ab8162ab6159e31f38d708"),
    "spare":(
        "07a1d578e0e0e7a4cd6b579c8c4865e6982586ebd2a22d532c182212ea380932",
        "75ee4daffcbf49e749e1d722804f5c12e44eb5d55138ea854d69253a88d6f4a6",
        "19e0c38f4f0370203b10d93803b5967e681be18f6420332a8ec9053f1c7f5a85"),
}
SNAPSHOTS=(
    "e3b0ad2acd1f2a50836eaac9d39974561876c135bcfbf1bc49a8ce4ca07f6f34",
    "4425c49f9353694b53a85995b12a82e1e291813d615db2ae8e2463e1535c5b05",
)


def _probe(root,images,key):
    """Compare one assisted Defend replay. Only the third draw can change."""
    dirs=[root/d/key for d in SIDES]
    same=q.a.SAME
    check(same(dirs,"start.mss")== (q.a.b.shortcuts.center.CONTROL/"start.mss").read_bytes()and
          same(dirs,"case.txt")==key.encode(),"Unexpected Sage actor fixture")
    pair=[d/"defend"for d in dirs]
    before,after,combat=PROBES[key]
    logs=[]
    for d,img,pin in zip(pair,images,(before,after)):
        data=(d/"turn.tsv").read_bytes()
        check((d/"sha256.txt").read_text().strip()==r.sha(img)and r.sha(data)==pin,"Changed Mesen timing")
        logs.append([v.split()for v in data.decode().splitlines()])
    check(r.sha(same(pair,"state.bin",2800*2308))==combat,"Changed Defend combat")
    for file in ("video.bin","layer.tsv","light.tsv","01-C23C48.bin","01-C23C4C.bin"):
        same(pair,file)
    q.a.light_shots(pair,extra_end=q.b.END_PHASES)
    for i in (1,2,3):
        base=same(pair,f"{i}-C2CC78.bin",12288)
        same(pair,f"{i}-C2CC78.dp",256)
        changed=i==3 and key in META
        if changed:
            with patch.object(q,"META",META):
                expected=q.tiles(base,images[1],key)
            scene(pair,f"9{i}.png",START[0 if key=="slice"else 1])
        else:
            same(pair,f"9{i}.png")
        for suffix in ("7C","A4"):
            name=f"{i}-C2CC{suffix}"
            if changed:
                check((pair[1]/(name+".bin")).read_bytes()==expected,"Unexpected "+key+" transfer")
            else:
                same(pair,name+".bin",12288)
            x,y=[(d/(name+".dp")).read_bytes()for d in pair]
            check(len(x)==len(y)==256,"Truncated title scratch")
            diff=q.n.z.changes(x,y)
            if changed:
                check(set(diff)<={0x62,0x63,0x66,0x6a,0x6b,0x6c,0x72,0x73,0x74,0xa8,
                                  0xad,0xae,0xaf,0xfa,0xfb,0xfc},"Unexpected title scratch")
            else:
                # The longer Japanese fallback is sampled at a different
                # native renderer instruction. Only its temporary PC differs.
                check(diff==({0xfa:(0x95,0x22)}if key=="spare"and i==3 else{}),"Unexpected fallback scratch")
    return [int(logs[1][j][-2])-int(logs[0][j][-2])for j in (7,8)]


def _julian(pair,images,write):
    for name,digest in FILES.items():
        check(r.sha(q.a.SAME(pair,name))==digest,"Unexpected Julian "+name)
    for title in json.loads(q.a.SAME(pair,"core.json"))["captures"].values():
        q.a.SAME(pair,title+".png")
    logs=[]
    videos=[]
    for d,img,pins,phase in zip(pair,images,LEDGERS,SNAPSHOTS):
        check((d/"sha256.txt").read_text().strip()==r.sha(img),"Stale Julian trial")
        ram,video=[(d/n).read_bytes()for n in ("ram.tsv","visual.tsv")]
        check((r.sha(ram),r.sha(video))==pins,"Changed Julian records")
        logs.append(ram.splitlines())
        videos.append(video.splitlines())
        check(len(logs[-1])==len(videos[-1])==25301,"Missing video samples")
        frames=b"".join(v+b"\n"for i,v in enumerate(videos[-1],3300)if STEPS[0]<=i<=STEPS[-1])
        if write:
            (d/"frames.tsv").write_bytes(frames)
        check((d/"frames.tsv").read_bytes()==frames,"Wrong video index")
        cpu=b"".join((d/f"cpu{tick}.bin").read_bytes()[:300]for start in START for tick in range(start-6,start+20))
        check(len(cpu)==300*52 and r.sha(cpu)==phase,"Unexpected CPU phase")
    check([i for i,(x,y)in enumerate(zip(*videos),3300)if x!=y]==sorted(VISIBLE),"Other changed picture")
    for start in START:
        ptr,actor,native,*_=META[PANEL[start][0]]
        row=logs[0][start-3300].split()
        check(tuple(int(i,16)for i in row[1:5])==(0xfd0000+ptr,actor,0x105,native) and int(row[6],16)&15==10,
              "Wrong controller slot")
        for tick in range(start-6,start+20):
            x,y=[(d/f"cpu{tick}.bin").read_bytes()[:300] for d in pair]
            check((x!=y)==(tick in (23166,23167)),"Unexpected CPU change")
    rows={}
    for i,(u,w)in enumerate(zip(*logs),3300):
        x,y=u.split(),w.split()
        check(x[:1]==y[:1]and x[2:7]==y[2:7]and
              (x[1]==y[1]or(i,x[1],y[1])==(23167,b"fd29ff",b"fd29fa")),"Changed action or RNG")
        rows[i]=(x[7].decode(),y[7].decode())
    changed={i for i,(x,y)in rows.items()if x!=y}
    with patch.multiple(q,TURNS={"julian":START},FRAMES={"julian":STEPS},RESIDUE={"julian":RESIDUE},
                        PANEL=PANEL,META=META,SPARSE={"julian":SPARSE},VISIBLE=VISIBLE,scene=scene):
        memory=q._memory(pair,"julian",rows,changed)
        video=q._pictures(pair,"julian",write)
    check((memory,video)==(MEMORY,VIDEO),"Changed Julian transfer or picture")
    return dict(field=len(rows)-1,video=len(rows),temporary=len(changed),visible=len(VISIBLE),
                packets=len(STEPS),ram=memory,pictures=video)


def previous(root,trial,reference=t.ALIGNED/"combat/trial"):
    """The same controller schedule must reproduce both prior party routes."""
    result={}
    for route in q.TURNS:
        paths=reference/route,root/"trial"/route
        for d,pin in zip(paths,(BASE,r.sha(trial))):
            check((d/"sha256.txt").read_text().strip()==pin,"Wrong prior action image")
        files={"core.json","turns.tsv","frames.tsv","screens.z","memory.z","field.tsv"}
        files.update(f"cpu{tick-6}.bin"for tick in q.TURNS[route])
        if route=="thomas":
            files.update(f"w{tick}.bin"for tick in q.n.th.RAM)
        if route=="khalid":
            files.update(("entry.bin","address.bin","points.tsv","trace.tsv","battle.tsv","boss.z","boss.tsv"))
        files.update(name+".png"for name in json.loads((paths[0]/"core.json").read_text())["captures"].values())
        for file in sorted(files):
            q.a.SAME(paths,file)
        result[route]=len(q.FRAMES[route])
    return result


def verify(root,control,trial,*,write=False,prior=False):
    images=pair_images(control,trial)
    result=dict(julian=_julian([root/d/"julian"for d in SIDES],images,write),
                mesen={key:_probe(root,images,key)for key in CASES})
    if prior:
        result["prior"]=previous(root,trial)
    if write:
        gallery(root)
        (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def gallery(root):
    from base64 import b64encode
    page="""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Julian · party actions</title>
<style>
body{background:#14251f;color:#eaf3dc;font:17px/1.5 system-ui;margin:3vw auto;padding:1rem;max-width:1080px}
h2{color:#ffd88b;margin:2rem 0 0}p,figcaption{color:#c8d8d0}p{max-width:76ch}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0}figcaption{margin-bottom:.5rem}
img{display:block;width:100%;image-rendering:pixelated}
@media(max-width:690px){section{grid-template-columns:1fr}}
</style><h1>Julian’s forest battle</h1>
<p>Two action titles on the same controller route from reset. Each title lasts 34 frames.
Only these panels differ across the 25,301 paired pictures. Both English titles use the
Steam spelling and Bold lettering.</p>"""
    for stamp,jp in zip(START,("失礼剣","スカルクラッシュ")):
        key,first,box=PANEL[stamp]
        ptr,actor,native,width,name,(left,right),*_=META[key]
        page+=f"<h2>{name}</h2><p>Frame {stamp+15:,} · Visible {first:,}–{first+33:,} · {width} px inside · {left} left / {right} right</p><section>"
        for label,text in zip(SIDES,(jp,name)):
            data=b64encode((root/label/f"julian/{stamp+15}.png").read_bytes()).decode()
            page+=f'<figure><figcaption>{text}</figcaption><img alt="{text}" src="data:image/png;base64,{data}"></figure>'
        page+="</section>"
    page+="<p>Brusque Slice uses the same letters and spacing as on Thomas’s route. Headsplitter keeps the original window, with 29 pixels on either side of the lettering.</p></html>"
    (root/"index.html").write_text(page,encoding="utf-8")
