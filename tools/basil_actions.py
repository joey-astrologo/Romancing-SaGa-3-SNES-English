"""Additional enemy and party action positions on Saffron."""
from . import saffron_actions as s,saffron_trial as q
from .remaster import check
from pathlib import Path
from unittest.mock import patch
from functools import lru_cache
from . import action_willow as w

r,n,c,a=s.r,s.n,s.c,s.a
ROOT=r.WORK/"basil-actions"
BASE=q.DIGESTS["A"]
TURNS={"thomas":(13992,15545,16936,17161,24148,52491,102241),
       "khalid":(12519,15075,57593,59456,65789,66271,66502,67115)}
FRAMES={key:tuple(sorted({j for t in turns for j in range(t-8,t+82)}))for key,turns in TURNS.items()}
FRAMES["thomas"]=tuple(sorted(set(FRAMES["thomas"])|set(range(16920,19470))|set(range(24138,28245))|set(range(102232,103085))))


def parent():
    return q.read(q.TIMED/"A","A")


def joint_tape(mode="joint"):
    from . import basil_sinon
    check(mode in ("joint","english"),"Unknown route controls")
    data=basil_sinon.tape(mode)
    expected=bytearray(c.anise.road.readable(n.th.tape()))
    for t in (113323,113347):
        expected[t:t+3]=bytes([n.th.core.A])*3
    if mode=="english":
        expected[113339:113342]=bytes([255])*3
    check(data==expected,"Changed Sinon controls")
    return data


def worker(digest,route):
    with patch.object(s,"FRAMES",FRAMES),patch.object(s,"TURNS",TURNS):
        if route in ("joint","english"):
            with patch.object(c,"buttons",return_value=joint_tape(route)):
                s.worker(digest,"thomas")
        else:
            s.worker(digest,route)


if __name__=="__main__":
    import sys
    worker(*sys.argv[1:])


def record(root,image,route,*,joint=False):
    worker_route=route
    if joint and route=="thomas":
        worker_route="english"if joint=="english"else"joint"
    n.th.loanne_gate.h._capture(root/route,image,r.sha(image),worker_route,module="tools.basil_actions")


CASES=("match","bow","knee","legacy")


def probe(root,image,key):
    folder=root/key
    folder.mkdir(exist_ok=True,parents=True)
    (folder/"case.txt").write_text(key)
    n.ogre.q._mesen(folder,image,"basil_actions.lua")


h=bytes.fromhex


@lru_cache(None)
def assembly():
    return a.b.birch.name_entry.assemble("basil_actions")


def centered():
    # The centered word fits four adjacent tiles, starting 24 pixels into
    # the frame. The window has already drawn the border and background.
    shape=a.pack("Feint",80,(28,28))
    return shape[64:128]+shape[240:304]


def recipe(img,params,*,new=True,old=False):
    # Reuse the existing guarded transfer instructions, with new timing
    # per actor. Shadow Weave's two border rows live in a second bank.
    shadow=img[0x3902ae:0x3902ea]+img[0x2d5ec6:0x2d5ede]
    knee=img[0xeffbe:0xeffe8]
    feint=img[0x19e15e:0x19e176]
    if new:
        feint=h("a280da a07084 a93f00 547e5e a2c0da a07086 a93f00 547e5e")
    body=assembly()
    def draw(data,delay,y):
        # Restore the original Y result measured at C2:CC7C, then X/A/P.
        return data+c.q.wait(delay)+h("cad0fd ab7a a0")+n.word(y)+h("fa68286b")
    readers=[(0x5ed820,draw(shadow,params[0],1)),(0x5ed8a0,draw(shadow,params[1],1)),
             (0x5ed940,draw(knee,params[2],15)),(0x5ed9c0,draw(feint,params[3],15))]
    check(all(len(data)<=limit for (_,data),limit in zip(readers,(128,128,96,64))),"Too much reader code")
    chunks=[(0x3902aa,h("5c00d85e")),(0xeffba,h("5c20d95e")),(0x19e15a,h("5ca0d95e")),
            (0x3a57ef,h("20")),(0x3a5810,h("c97915 f0db c94c15 d0f2 80d4")),
            (0x5ed800,body[:32].rstrip(b"\0")),(0x5ed920,body[0x120:0x140].rstrip(b"\0")),
            (0x5ed9a0,body[0x1a0:]),*readers]
    if new:
        chunks.append((0x5eda80,centered()))
    if old:
        chunks.extend([(0x19e162,h("70")),(0x19e16e,h("70")),(0x26cb5f,centered()[:64]),
                       (0x2be4a4,centered()[64:])])
    return sorted(chunks)


def spacing(root=ROOT):
    from base64 import b64encode
    from PIL import Image,ImageChops
    dirs=[root/side/"match"/"defend" for side in ("left","cleanboth")]
    a.SAME(dirs,"state.bin",2800*2308)
    html="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Feint · Placement comparison</title>
<style>body{font:17px/1.5 system-ui;margin:2rem auto;max-width:1040px;background:#121a29;color:#e6eefb}
h1,h2{color:#ffe1a8}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0}
img{display:block;width:100%;image-rendering:pixelated}div{aspect-ratio:4/1;overflow:hidden;margin:.5rem 0}
div img{width:200%;margin-left:-6%}figcaption{font-weight:bold}</style>
<h1>Feint · Same action, two positions</h1>
<p>The older position already had an English label aligned to the left. The third enemy position still uses Japanese on Saffron.
Both A and B are real Mesen captures. The assisted test supplies each actor and action number during a name draw.
The underlying forest scene stays the same for each pair.</p>
<p>B moves Feint 25 pixels right inside the original frame. The change leaves room for the letters and outline on both sides.</p>"""
    for file,title in (("92.png","Existing English position · 15A6"),("91.png","New position · 15B5")):
        old,new=[Image.open(d/file).convert("RGB")for d in dirs]
        box=ImageChops.difference(old,new).getbbox()
        check(30<=box[0]and box[2]<=112 and 7<=box[1]and box[3]<=23,"Outside Feint title")
        check([min(x for x in range(30,112)for y in range(7,23)if img.getpixel((x,y))==(222,)*3)for img in
               (old,new)]==[33,58],"Wrong Feint margins")
        html+=f'<h2>{title}</h2><section>'
        for d,caption in zip(dirs,("A · Left · 3 px left and 53 right","B · Centered · 28 px on both sides")):
            src=b64encode((d/file).read_bytes()).decode()
            img=f'<img src="data:image/png;base64,{src}" alt="{caption}">'
            html+=f'<figure><figcaption>{caption}</figcaption><div>{img}</div>{img}</figure>'
        html+='</section>'
    (root/"feint.html").write_text(html,encoding="utf-8")


PARAMS=(190220,190144,246150,327188)
SHA="34160506531f41c21a0b1666f202f9d9fc8cea68129b40fe3aeed3b28f749e87"
BOTH="35180d3e91c725b4d7a0a3ff1ce4f5ff5ecb50b3ec09c7e85fce26a2370f08c1"
PRIOR=(0x26cb5f,0x2be4a4)
ACTIONS={16936:(0x2860,0x155b),17161:(0x2cd4,0x1579),24148:(0x2cd4,0x154c),102241:(0x34cc,0x15b5)}
EXPECTED=("e0db504fee471850151d7b8d686751ad78efbee24735bb0445c23a8ae039cc44",
          "6ac07ecc4e6c65fbc4ba79bab21fad75aa57bfd8f3495013ec07f1cb9dc048f7",
          "bc5c7f075b1ed7be0fbef4c2595d048b6db9a52443ead04b2e65cfc6d08af7b5",
          "fa4c9366131f7c395519ed431aeaa21251acba2e5b8c6d167de8ae7cd69672c8",
          "a98a0c07f1aaa7c240bfe075cede8da32114a33114a9cb37198d1f7837b9cb42",
          "4c63af3a31af981a2c07c45a5f54404755e4d17f1810d91e2c5de2689e1da242")


def guard(img):
    from contextlib import closing
    import sqlite3
    from .action_linden import ACTIONS as installed
    for (pc,end),sha in zip(((0x19e150,0x19e17d),(0xeffb0,0xeffef),(0x3902a0,0x3902ee),
                             (0x3a57e0,0x3a5829),(0x2d5e7d,0x2d5ee5),(0x5ed800,0x5ee000)),EXPECTED):
        check(r.sha(img[pc:end])==sha,"Changed action code or data at "+hex(pc))
    check(img[0x5ed800:0x5ee000]==img[0x1ed800:0x1ee000]==r.rom_bytes()[0x1ed800:0x1ee000],
          "Occupied Basil mirror")
    for target in (0x5ed800,0x5ed920,0x5ed9a0,0x5ed820,0x5ed8a0,0x5ed940,0x5ed9c0,0x5eda80,0x5edac0):
        check(target.to_bytes(3,"little")not in img,"Existing action reference")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for src in (0x2860,0x2cd4,0x34cc):
            name,jp,slot,old,new,_,addresses=installed[src]
            pc=0x3d0000+src
            kind="enemy_skills"if src==0x34cc else"skills"
            row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                           "WHERE category=? AND slot=?",(kind,slot)).fetchone()
            check(row==(pc,jp,jp,name,img[pc:pc+10]),"Changed Steam skill "+name)
            rows=w.strips(name,new)if old==new else a.b.birch.strips(name,new*16)
            pieces=[row[j:j+64]for row in rows for j in range(0,len(row),64)]
            if src==0x34cc:
                addresses=PRIOR  # Rowan moved both strips out of the sprite stream.
            check(len(pieces)==len(addresses)and all(img[p:p+len(data)]==data for p,data in zip(addresses,pieces)),
                  "Changed "+name+" art")
    check(img[0x2f2f40:0x2f2fc0]==a.b.birch.TOP and img[0x2f4800:0x2f4880]==a.b.birch.BOTTOM,
          "Changed extended action borders")


def edits(img,*,both=False):
    check(r.sha(img)==BASE,"Expected timed Saffron A")
    guard(img)
    blocks=recipe(img,PARAMS,old=both)
    check(r.sha(s.anise.join(img,img,blocks))==(BOTH if both else SHA),"Changed Basil actions")
    return blocks


def apply(img,*,both=False):
    return s.anise.join(img,img,edits(img,both=both))


PROBES={
    "match":(
        "3b062e7f758ef272e2f2797241832f4bce119eb052273f583d7311dedffe3101",
        "3e9a0968759a35c93302db51bb3e9164e857f79c5a9e286c1f71e472d7718478",
        "ab67eaa1bacce0d706a25a49476f0f5032bf7735b173f5c595fce9b69a5d304a",
    ),
    "bow":(
        "ee83eb8cf7ecd6371d47856370375f3d56b51abe067c6aef828b17dc21983529",
        "3bb61ab5212d57d884d9cd0c8f6166c8bf39d66828485801c0dc999761cd91c7",
        "ab67eaa1bacce0d706a25a49476f0f5032bf7735b173f5c595fce9b69a5d304a",
    ),
    "knee":(
        "081ad75955c2371a26e980473b149bfc4610cdee29b7b819bf844eb06be1198d",
        "706b412cafe0a4599a876dd25d261f139b8d275161df1510498ea549d2b57905",
        "d85380be0065490f02feff1257c09f19f7af78697d22fdaa6d44bb1077973e96",
    ),
    "legacy":(
        "8470c765cd00df9de97ad4cbbf395adf009397d47e59291c3495f6c99e19b804",
        "07b5f10abdcad5dd4f109ef3ac813b0b3696a58b661cb5afd7c813b7709210ae",
        "ab67eaa1bacce0d706a25a49476f0f5032bf7735b173f5c595fce9b69a5d304a",
    ),
}
END_PHASES=(
    "39d598535e9f9d44a7da651a728bf16e29e975634f18dace60ddd85e7a43340a",
    "3c8590a83f6037d5e1d084476d6da9eaa306b2f6dae2094f9c756766ed0516bd",
    "ee483ae35b44f0ccf95c10314dbfef708017b50584fcdbc00ddcb6cbaac8b802",
    "102884ae11f0ea2877ec7515595e81157746f9fc8a287ff18d59356d343c03f1",
)


INTERNAL={0x2860:("Knee Split",64,184,(183,7,239,23)),
          0x2cd4:("Shadow Weave",80,168,(160,3,245,27)),
          0x34cc:("Feint",80,32,(31,7,97,22))}
SIDES=("control","trial")
INTERVALS={16936:16940,17161:17164,24148:24151,102241:102245}
VISIBLE={t:start for start,j in INTERVALS.items()for t in range(j,j+34)}
MEMORY="5a3c12f599eb7073b0923f79a163a6eee5bec7acd2ea68f23a0fce3200227f75"
PICTURES="a8a07a4f2a1b16a025c1e339af00b9f2bf106b5e00a195456bb22f6a5f7c46a5"


def pair_images(control,trial,both=False):
    source=parent()
    guard(control)
    check(s.anise.join(control,source,edits(source,both=both))==trial,"Unrelated battle changes")
    return control,trial


def replay(root,control,trial,*,both=False,joint=False):
    from concurrent.futures import ThreadPoolExecutor
    images=pair_images(control,trial,both)
    def capture(side):
        label,image=side
        for route in TURNS:
            record(root/label,image,route,joint=joint)
    with ThreadPoolExecutor(2)as jobs:
        list(jobs.map(capture,zip(SIDES,images)))
    for label,image in zip(SIDES,images):
        for key in CASES:
            probe(root/label,image,key)


def scene(pair,name,ptr,*,previous=False):
    from PIL import Image,ImageChops
    old,new=[Image.open(d/name).convert("RGB")for d in pair]
    title,width,left,expected=INTERNAL[ptr]
    actual=ImageChops.difference(old,new).getbbox()
    if previous:
        check(ptr==0x34cc and 30<=actual[0]and actual[2]<=112 and 7<=actual[1]and actual[3]<=23,
              "Changed shared Feint frame")
    else:
        check(actual==expected,"Outside action rectangle for "+title)
    check(new.size==old.size==(256,224),"Wrong screenshot size")
    gaps,ink=a.b.layout(title,width)
    outline={(x+u,y+v)for x,y in ink for u,v in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for value,mask in ((222,ink),(24,outline)):
        visible={(x-left,y-7)for x in range(left,left+width)for y in range(7,23)
                 if new.getpixel((x,y))==(value,)*3}
        check(visible==mask,"Clipped or altered "+title)
    return gaps


def _memory(pair,rows,altered):
    from hashlib import sha256
    from itertools import zip_longest
    digest=sha256()
    seen=set()
    common={0x91d,0x962,0x966,0x96a,0x96b,0x96c,0x972,0x973,0x974,0x9a8,0x9aa,0x9ad,0x9ae,0x9af}
    common.update(range(0x9fa,0x9fd))
    common.update(range(0xa77,0xa95))
    common.update(range(0x1f3a,0x1f66))
    samples=FRAMES["thomas"]
    for (t,x),(u,y)in zip_longest(*(n.z.stream(d/"memory.z",131072,samples)for d in pair)):
        check(t==u and (r.sha(x),r.sha(y))==rows[t],"Stale RAM sample")
        if x==y:
            continue
        seen.add(t)
        allowed=common.copy()
        for start,(ptr,actor)in ACTIONS.items():
            if start<=t<=start+39:
                width=INTERNAL[ptr][1]
                for off in (0x8430,0x8630):
                    allowed.update(range(off,off+32+width*2))
                if ptr==0x2cd4:
                    for off in (0x82a0,0x88a0):
                        allowed.update(range(off,off+80))
        if 17162<=t<=19464 or 24149<=t<=28239:
            for p in (0x1920,*range(0x2580,0x25b6,2)):
                if (x[p],y[p])==(0x58,0x78):
                    allowed.add(p)
        extra=set(n.z.changes(x,y))-allowed
        check(not extra,f"Unexpected RAM at {t} / {sorted(extra)[:3]}")
        digest.update(t.to_bytes(4,"little")+x+y)
    check(seen==altered,"Unexamined changed RAM sample")
    return digest.hexdigest()


def _pictures(pair,write):
    from hashlib import sha256
    from itertools import zip_longest
    from tempfile import TemporaryDirectory
    digest=sha256()
    samples=FRAMES["thomas"]
    logs=[(d/"frames.tsv").read_text().splitlines()for d in pair]
    check(all(len(log)==len(samples)for log in logs),"Changed video count")
    for j,((t,x),(u,y))in enumerate(zip_longest(*(n.z.stream(d/"screens.z",114688,samples)for d in pair))):
        check(t==u and all(log[j].split()==[str(t),"256","224",r.sha(raw)]for log,raw in zip(logs,(x,y))),
              "Stale screen capture")
        check((x!=y)==(t in VISIBLE),"Unexpected video change at "+str(t))
        if t not in VISIBLE:
            continue
        start=VISIBLE[t]
        ptr,actor=ACTIONS[start]
        left,top,right,bottom=INTERNAL[ptr][3]
        check(x[:512*top]==y[:512*top]and x[512*bottom:]==y[512*bottom:]and
              all(x[p:p+2*left]==y[p:p+2*left]and x[p+2*right:p+512]==y[p+2*right:p+512]
                  for p in range(top*512,bottom*512,512)),"Unrelated pixels at "+str(t))
        digest.update(t.to_bytes(4,"little")+x+y)
        if t==start+15:
            name=f"{t}.png"
            with TemporaryDirectory()as tmp:
                for d,raw in zip(pair,(x,y)):
                    p=Path(tmp)/name
                    n.z.gate.a.CORE.png(p,raw,256,224,512,2)
                    if write:
                        (d/name).write_bytes(p.read_bytes())
                    check(p.read_bytes()==(d/name).read_bytes(),"Stale controller screenshot")
            scene(pair,name,ptr)
    return digest.hexdigest()


def _mesen(root,images,key,both,*,sides=SIDES):
    from . import linden_cases
    roots=[root/d/key for d in sides]
    check(a.SAME(roots,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes()and
          a.SAME(roots,"case.txt")==key.encode(),"Wrong actor check")
    pair=[d/"defend"for d in roots]
    before,after,combat=PROBES[key]
    for d,img,trace in zip(pair,images,(before,after)):
        check((d/"sha256.txt").read_text().strip()==r.sha(img),"Wrong Mesen cartridge")
        check(r.sha((d/"turn.tsv").read_bytes())==trace,"Changed action schedule")
    check(r.sha(a.SAME(pair,"state.bin",2800*2308))==combat,"Changed Defend combat")
    for file in ("video.bin","layer.tsv","light.tsv","01-C23C48.bin","01-C23C4C.bin"):
        a.SAME(pair,file)
    a.light_shots(pair,extra_end=END_PHASES if key!="knee"else())
    reported=[]
    for i in (1,2,3):
        args=[]
        for d in pair:
            log=(d/"turn.tsv").read_text().splitlines()
            args.append(log[3*i-2].split())
        reported.append(int(args[1][-2])-int(args[0][-2]))
        base=a.SAME(pair,f"{i}-C2CC78.bin",12288)
        x,y=[(d/f"{i}-C2CC78.dp").read_bytes()for d in pair]
        # One glyph scratch byte survives Feint into the next draw.
        direct={0x6c:(0x2a,0x2e)}if key=="bow"and i==3 else{}
        check(len(x)==len(y)==256 and n.z.changes(x,y)==direct,"Unexpected incoming scratch")
        record=(pair[0]/"turn.tsv").read_text().splitlines()[3*i-3].split()
        ptr,actor=int(record[2][2:],16),int(record[5],16)
        previous=(ptr,actor)==(0x34cc,0x15a6)
        changed=(ptr,actor)in ACTIONS.values()or (both and previous)
        if changed:
            expected=bytearray(base)
            if ptr==0x34cc:
                for row in range(2):
                    off=0x470+row*512
                    expected[off:off+64]=centered()[64*row:64*(row+1)]
            else:
                expected[512:2560]=linden_cases.panel(base[512:2560],ptr)
            scene(pair,f"9{i}.png",ptr,previous=previous)
        else:
            a.SAME(pair,f"9{i}.png")
        for suffix in ("7C","A4"):
            name=f"{i}-C2CC{suffix}"
            if changed:
                check((pair[1]/(name+".bin")).read_bytes()==expected,"Unexpected action transfer")
            else:
                a.SAME(pair,name+".bin",12288)
            x,y=[(d/(name+".dp")).read_bytes()for d in pair]
            allowed={0xfa,0xfb,0xfc}
            if changed:
                allowed.update((0x62,0x66,0x6a,0x6b,0x6c,0x72,0x73,0x74,0xa8,0xad,0xae,0xaf))
            check(len(x)==len(y)==256 and set(n.z.changes(x,y))<=allowed,"Unrelated scratch change")
    return reported


def verify(root,control,trial,*,both=False,write=False,joint=False):
    images=pair_images(control,trial,both)
    stats={}
    for route in TURNS:
        pair=[root/d/route for d in SIDES]
        for d,img in zip(pair,images):
            check((d/"sha256.txt").read_text().strip()==r.sha(img),"Wrong route image")
        if route=="thomas"and joint:
            with patch.object(c,"buttons",return_value=joint_tape("english"if joint=="english"else"joint")):
                rows,changed=s._fields(pair,route,images)
        else:
            rows,changed=s._fields(pair,route,images)
        samples=n._events(pair,route)
        if route=="khalid":
            check(not samples and not changed,"Changed Khalid state")
            for file in ("screens.z","memory.z","frames.tsv","turns.tsv"):
                a.SAME(pair,file)
            stats[route]=dict(field=len(rows),samples=len(FRAMES[route]),temporary=0,visible=0)
            continue
        check(samples==[16937,102242],"Moved display interrupts")
        calls=(pair[0]/"turns.tsv").read_text().splitlines()
        for t,(source,actor)in ACTIONS.items():
            row=calls[t-8000].split()
            check((int(row[1],16),int(row[2],16),row[3],int(row[6],16)&15)==
                  (0xfd0000+source,actor,"0105",10),"Wrong actor or source")
        memory=_memory(pair,rows,changed)
        video=_pictures(pair,write)
        check((memory,video)==(MEMORY,PICTURES),"Changed Thomas display evidence")
        stats[route]=dict(field=len(rows),samples=len(FRAMES[route]),temporary=len(changed),visible=len(VISIBLE),
                          memory=memory,video=video)
    stats["mesen"]={key:_mesen(root,images,key,both)for key in CASES}
    if write:
        gallery(root)
    return stats


def gallery(root=ROOT):
    from base64 import b64encode
    html="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Basil · Thomas’s battle actions</title><style>
body{background:#121a29;color:#f1f6fa;max-width:1040px;margin:2rem auto;font:17px/1.5 system-ui}
h1,h2{color:#ffe1a8}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0}img{display:block;image-rendering:pixelated;width:100%;margin-top:.4rem}
</style><h1>Thomas’s opening battles</h1>
<p>Four real action panels recorded on the same controller route. The two forest archers share the Steam title Shadow Weave.
Each title lasts 34 frames. No extra commands, combat actions or text were injected.</p>"""
    captions={16936:"なぎ払い",17161:"影ぬい",24148:"影ぬい",102241:"フェイント"}
    for t,(source,actor) in ACTIONS.items():
        title,width,_,_=INTERNAL[source]
        l,r=a.b.layout(title,width)[0]
        html+=f"<h2>{title}</h2><p>Frame {t+15:,} · position {actor:04X} · {l} px left and {r} right</p><section>"
        for key,label in zip(SIDES,(captions[t],title)):
            data=b64encode((root/key/"thomas"/f"{t+15}.png").read_bytes()).decode()
            html+=f'<figure><figcaption>{label}</figcaption><img alt="{label}" src="data:image/png;base64,{data}"></figure>'
        html+="</section>"
    (root/"index.html").write_text(html,encoding="utf-8")


def formation(root=ROOT):
    """Optional alternate placement. No action or source is forced."""
    from . import aspen_cases
    checkpoint=r.WORK/"linden1/cases/forest/start.mss"
    check(r.sha(checkpoint.read_bytes())=="4506912af1c09a34e5671166f0161dd8ee6124c230151114dc8425e77aa33ebf",
          "Wrong formation checkpoint")
    for side,image in (("control",parent()),("cleanboth",apply(parent(),both=True))):
        aspen_cases.run(root/side/"formation",image,"linden_actions.lua",RS_TEST=str(r.TEST),
                        RS_CASE="10",RS_STATE=str(checkpoint))


def verify_alternate(root=ROOT):
    sides=("control","cleanboth")
    images=(parent(),apply(parent(),both=True))
    results={k:_mesen(root,images,k,True,sides=sides)for k in CASES}
    pair=[root/key/"formation"for key in sides]
    for d,img in zip(pair,images):
        check((d/"image.sha256").read_text()==r.sha(img),"Wrong Feint cartridge")
    for filename,expected in (("actions.tsv","f9c171caa903f12bf3e488cf102aafd7bdc7eb988e642e2d2440aeac0caa6dcf"),
                              ("cases.tsv","cc1424f77f011c2acea6728af3c9bde60451c1646e4e28d55a4c1298668d3345")):
        check(r.sha(a.SAME(pair,filename))==expected,"Changed Desert Lance schedule")
    for filename in ("before.bin","after.bin","10560-oam.bin","10560-vram.bin","10680-oam.bin",
                     "10680-vram.bin","10980-oam.bin","11340-oam.bin","1-C2CC78.bin"):
        a.SAME(pair,filename)
    for tick in (11112,11120,11340,11350):
        a.SAME(pair,f"{tick}.png")
        a.SAME(pair,f"{tick}-vram.bin",65536)
    for j in (2,3):
        for gate in ("78","7C","A4"):
            a.SAME(pair,f"{j}-C2CC{gate}.bin",2048)
    expected=bytearray(a.SAME(pair,"1-C2CC78.bin",2048))
    for i in (0,1):
        off=624+512*i
        expected[off:off+64]=centered()[i*64:i*64+64]
    for name in ("1-C2CC7C.bin","1-C2CCA4.bin"):
        check((pair[1]/name).read_bytes()==expected,"Changed older Feint transfer")
    for tick in (10980,10990):
        old,new=[(d/f"{tick}-vram.bin").read_bytes()for d in pair]
        check(new==old[:0x4000]+expected+old[0x4800:],"Unexpected Feint VRAM change")
        scene(pair,f"{tick}.png",0x34cc,previous=True)
    return results
