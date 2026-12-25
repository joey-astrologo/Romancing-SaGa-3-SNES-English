"""Additional Archanoid actions on the combined Anise controller tapes."""
import ctypes
from pathlib import Path
from unittest.mock import patch
from . import anise, anise_combat as c
from .remaster import check

r,n,a=anise.r,c.n,c.a
ROOT=r.WORK/"saffron-actions"
CART=ROOT/"test.sfc"
BASE="d1104c962a63f461bef0598c8a0b4dd0806dca080640fcc3dfa5d63bc9734822"
h=bytes.fromhex
TURNS={"thomas":[43095,47798,48236],"khalid":[53369,55653,55838,56927],"monika":[36188]}
FRAMES={"thomas":tuple(range(43080,44060))+tuple(range(47780,49950)),
        "khalid":tuple(range(53350,57300)),
        "monika":tuple(range(36170,37000))}


def parent():
    image=anise.menu.apply(anise.read("no-roster"),clean=True)
    check(r.sha(image)==BASE,"Changed Anise base")
    return image


def worker(digest,route):
    check(r.sha(Path("test.sfc").read_bytes())==digest,"Bad image")
    core=n.th.core
    run=core.run
    def watch(*args,**kwargs):
        lib=n.th.loanne_gate.a.library()
        press=core.button
        def button(t,hero):
            j=t-1
            if j+6 in TURNS[route]:
                packet=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(packet,len(packet)),"Could not sample CPU phase")
                Path(f"cpu{j}.bin").write_bytes(packet.raw)
            return press(t,hero)
        with patch.object(core,"button",button):
            run(*args,**kwargs)
    with patch.object(core,"run",watch),patch.object(n,"RANGE",FRAMES[route]),patch.object(n,"STREET",FRAMES[route]):
        if route=="monika":
            n.worker(digest,route)
        elif route=="thomas":
            with patch.object(n.th,"tape",return_value=c.buttons()):
                n.worker(digest,route)
        else:
            n.worker(digest,"street")


if __name__=="__main__":
    import sys
    worker(*sys.argv[1:])


def record(root,image,route):
    n.th.loanne_gate.h._capture(root/route,image,r.sha(image),route,module="tools.saffron_actions")


def probe(root,image,key):
    d=root/key
    d.mkdir(exist_ok=True,parents=True)
    (d/"case.txt").write_text(key)
    n.ogre.q._mesen(d,image,"saffron_actions.lua")


def recipe(image,params):
    spider,bite=params
    body=a.b.birch.name_entry.assemble("saffron_actions")
    entry=body[:80].rstrip(b"\0").replace(h("a2eeee"),c.q.wait(spider))
    check(len(entry)<=80 and body[80:84]==h("684c09a1"),"Unknown Spiderweb branch")
    draw=image[0x5ea130:0x5ea169].replace(h("a220a3"),h("a200d6"))
    tail=image[0x19bfbe:0x19bfee]+c.q.wait(bite)+image[0x3a5820:0x3a5825]+h("88fa68286b")
    return [(0x19bfba,h("5c00d45e")),(0x3a5e42,h("38")),(0x5ea104,h("6a")),(0x5ea16f,h("4c00d3")),
            (0x5ed300,entry),(0x5ed350,body[80:84]),(0x5ed360,draw),(0x5ed400,body[256:]),
            (0x5ed440,tail),(0x5ed600,a.pack("Spiderweb",120,(35,35)))]


PARAMS=(48224,65274)
SHA="6fba1481448bf7bf4ea5a6e33cdc28b79a9471994679768a1c32b6101b39c619"
RECORDS=((16,0x3d3260,"牙","Bite"),(140,0x3d3738,"スパイダーネット","Spiderweb"))
CASES=("match","edge","reject")
SIDES=("control","trial")


def guard(image):
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for slot,pc,jp,label in RECORDS:
            row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                           "WHERE category='enemy_skills' AND slot=?",(slot,)).fetchone()
            check(row==(pc,jp,jp,label,image[pc:pc+10]),"Changed Steam action "+label)
    for p,end,digest in (
        (0x5ea100,0x5ea180,"8f726a4ae7b2929b5846988116885b1407a55d377b7e19d3a7725362af6ee352"),
        (0x3a5e16,0x3a5e7a,"49b03ccb694e028a4459a4fa0c3e1231bb7690ea2885369918da4612075420bc"),
        (0x19bfb0,0x19bff5,"bd9d17e4d17e9f7d08e2c2bc600f03922948b6f04cacba8497c0095307caca96"),
        (0x2d5e7d,0x2d5ec5,"c30c2bb430f6be1b75c9bbf6685e31274a8a3e71657cb4992c9565b439fe3d1c"),
        (0x3a5820,0x3a5829,"7d10981c1f89ca05c15342ce8c62656448278222f85a992f2837023625ab134e"),
        (0x5ed300,0x5ed800,"8cbb1f610eed1492e606364b82932a1d03b2f0ed9943da392a8835005d14a018")):
        check(r.sha(image[p:end])==digest,"Changed reader or storage at "+hex(p))
    for p,data in zip((0x196cb0,0x23fab0,0x2f2f40,0x2f4800),
                      (*a.b.birch.strips("Bite",32),a.b.birch.TOP,a.b.birch.BOTTOM)):
        check(image[p:p+len(data)]==data,"Changed Bite strip")
    original=r.rom_bytes()
    for p,end in ((0x5ea16f,0x5ea172),(0x5ed300,0x5ed800)):
        lo=p-0x400000
        hi=end-0x400000
        check(original[lo:hi]==image[lo:hi]==image[p:end],"Occupied action mirror")
    for dst in (0x5ea16f,0x5ed300,0x5ed360,0x5ed400,0x5ed440,0x5ed600):
        check(dst.to_bytes(3,"little")not in image,"Existing action reference")


def edits(image):
    check(r.sha(image)==BASE,"Expected clean-reader Anise")
    guard(image)
    result=recipe(image,PARAMS)
    check(r.sha(anise.join(image,image,result))==SHA,"Changed Saffron actions")
    return result


def apply(image):
    return anise.join(image,image,edits(image))


WEB={43095,47798,53369}
ACTOR={43095:0x1597,47798:0x1597,48236:0x15a6,53369:0x15a6,
       55653:0x15b5,55838:0x15a6,56927:0x15b5,36188:0x15a6}
DIGESTS={
    "thomas":("30a6597600095004f2752566bb1568cc316a0b6d2a41156aab38bf009f5eacb8",
              "2e12356bc2a908656f17a7d354a9e374877f5749254282424d09a3840e789b87"),
    "khalid":("75e9dbf28cbbcaf352b59a8f487247d9eb73f781422134f4d20958e8690bf075",
              "8943eb715b0f26d726ca297b8b66b77933a645d6d9a3ba8ca0cc58ec4bdc4af0")}
PROBES={
    "match":("9573eac422cfe8d1b709aa55c63a26f2d1ed80f7d23dde96da0f3731c8dfaf2c",
             "2cc1e93c544a1a3d8933750c877d6dcf9a1f5fb5d4ad60a977fb0179a3c76077",
             "51bb14a0bbce580cffa3f87ba3f36a88506a8a7a4fb2cdb3e5a70b687425ead0",
             (-56,-50,0)),
    "edge":("8afe840482cb8e81bab9fc2dd9ef4b34430588a2d84b1748b757ad994d9e85a2",
            "d55df20b63344e8d5bab7884a290f016baf30cc373848cce243cd52d56abfb8a",
            "e2f47453df37b29e12190793878905e351370dfaf8d413399e39aa46c7c75744",
            (0,0,798)),
    "reject":("fbec18ffebd2bd75d9ba1b072bf4a8005c57be0469b2f036cd6b90256b58cd90",
              "e2c5d6a80dfb98f0b3cf36a3d3c12bdda8ee43b0de209a033b7aec2eff740056",
              "ce9f41b460e2124c33748d610e5dd76f06a1190d28084fa8d6e8475821410e5a",
              (158,0,774))}
WEB_TILES=((0x5ed600,0x430,256),(0x5ed700,0x630,256))
BITE_TILES=((0x196cb0,0x440,80),(0x23fab0,0x640,80),(0x2f2f90,0x260,48),(0x2f4850,0x860,48))


def _pair(control,trial):
    source=parent()
    guard(control)
    check(anise.join(control,source,edits(source))==trial,"Unrelated action changes")
    return control,trial


def replay(root,control,trial):
    from concurrent.futures import ThreadPoolExecutor
    images=_pair(control,trial)
    def run(item):
        side,image=item
        for key in TURNS:
            record(root/side,image,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(run,zip(SIDES,images)))
    for side,image in zip(SIDES,images):
        for key in CASES:
            probe(root/side,image,key)


def scene(pair,file,web):
    from PIL import Image,ImageChops
    first,last=[Image.open(d/file).convert("RGB")for d in pair]
    box=(32,7,139,23)if web else (30,3,70,27)
    check(first.size==last.size==(256,224) and ImageChops.difference(first,last).getbbox()==box,
          "Changed action window")
    name,width=("Spiderweb",120)if web else("Bite",32)
    gaps,ink=a.b.layout(name,width)
    check(gaps==((35,35)if web else (3,10)),"Unexpected "+name+" margins")
    outline={(x+u,y+v)for x,y in ink for u,v in ((-1,0),(1,0),(0,1),(0,-1))}-ink
    for color,expected in ((222,ink),(24,outline)):
        visible={(x-32,y-7)for x in range(30,32+width)for y in range(7,23)
                 if last.getpixel((x,y))==(color,)*3}
        check(visible==expected,"Unexpected rendered "+name)


def _fields(pair,key,images):
    import json
    from itertools import zip_longest
    if key=="khalid":
        return n._fields(pair,key,images)
    info=json.loads(a.SAME(pair,"core.json"))
    check(info["route"]=="field-thomas"and info["frames"]==n.th.STOP and
          info["captures"]=={str(t):f"t{t}"for t in n.th.SHOTS},"Changed Thomas controls")
    for name in info["captures"].values():
        a.SAME(pair,name+".png")
    tape=c.buttons()
    rows={}
    altered=set()
    amounts=[]
    outcomes=[]
    with (pair[0]/"field.tsv").open()as old,(pair[1]/"field.tsv").open()as new:
        for t,(v,w)in enumerate(zip_longest(old,new)):
            x,y=v.split(),w.split()
            check(len(x)==len(y)==16 and int(x[0])==t and x[:14]==y[:14]and
                  int(x[-1])==int(y[-1])==tape[t],"Changed Thomas field sample at "+str(t))
            if t>=36999:
                if x[1]=="B45":
                    outcomes.append(t)
                if not amounts or amounts[-1][1]!=int(x[11]):
                    amounts.append((t,int(x[11])))
            rows[t]=x[14],y[14]
            if x[14]!=y[14]:
                altered.add(t)
    check(len(rows)==n.th.STOP and x[1:5]==["531","000","216","168"]and x[7:9]==["0","0"]and
          tuple(outcomes)==n.th.RESULTS and tuple(amounts)==n.th.PURSE,"Changed fights or payment")
    for t in n.th.RAM:
        ram=a.SAME(pair,f"w{t}.bin",131072)
        n.th.check_ram(t,ram)
        check(r.sha(ram)==rows[t][0],"Changed Thomas checkpoint")
    return rows,altered


def _turns(pair,key):
    if key=="monika":
        log=a.SAME(pair,"battle.tsv").decode().splitlines()
        check(len(log)==29000 and all(int(s.split()[0])==j for j,s in enumerate(log,8000)),
              "Changed Monika combat length")
    else:
        check(n._events(pair,key)==[v+2 for v in TURNS[key]if v in WEB],"Changed battle draws")
        log=(pair[0]/"turns.tsv").read_text().splitlines()
    for t in TURNS[key]:
        source,actor,origin,width,rng,status=log[t-8000].split()[1:7]
        check((source,int(actor,16),origin,int(width,16),int(status,16)&15)==
              ("fd3738"if t in WEB else"fd3260",ACTOR[t],"0105",8 if t in WEB else 1,10),
              "Changed upper action at "+str(t))
        packets=[(d/f"cpu{t-6}.bin").read_bytes()for d in pair]
        check(len(packets[0])==len(packets[1])>300 and packets[0][:300]==packets[1][:300],
              "Changed incoming CPU phase")


def _memory(pair,key,rows,changed):
    from hashlib import sha256
    from itertools import zip_longest
    digest=sha256()
    seen=set()
    general=set(range(0x1f28,0x1f6f))|set(range(0x9fa,0x9fd))|set(range(0xa77,0xaa2))
    for (t,x),(u,y)in zip_longest(*(n.z.stream(d/"memory.z",131072,FRAMES[key])for d in pair)):
        check(t==u and (r.sha(x),r.sha(y))==rows[t],"Stale RAM packet")
        if x==y:
            continue
        seen.add(t)
        limits=general.copy()
        limits.update((0x962,0x963,0x966,0x96a,0x96b,0x96c,0x973,0x974,0x9a8,0x9ad,0x9ae,0x9af))
        for start in TURNS[key]:
            if start in WEB and t==start+2:
                limits.update(range(0x91d,0x9ae))
            if start<=t<=start+40:
                for _,dest,size in WEB_TILES if start in WEB else (*BITE_TILES,(0,0x430,16),(0,0x630,16)):
                    limits.update(range(0x8000+dest,0x8000+dest+size))
        extra=set(n.z.changes(x,y))-limits
        check(not extra,f"Unexpected WRAM at {t} / {sorted(extra)[:3]}")
        digest.update(t.to_bytes(4,"little")+x+y)
    check(seen==changed,"WRAM difference outside the sampled intervals")
    return digest.hexdigest()


def _pictures(pair,key,write):
    from hashlib import sha256
    from itertools import zip_longest
    from tempfile import TemporaryDirectory
    digest=sha256()
    expected={}
    for start in TURNS[key]:
        first=start+(5 if start in WEB else 3)
        expected.update({t:start for t in range(first,first+34)})
    frames=FRAMES[key]
    logs=[[v.split()for v in (d/"frames.tsv").read_text().splitlines()]for d in pair]
    check(all(len(log)==len(frames)for log in logs),"Wrong video length")
    for j,((t,x),(u,y))in enumerate(zip_longest(*(n.z.stream(d/"screens.z",114688,frames)for d in pair))):
        check(t==u and all(log[j]==[str(t),"256","224",r.sha(raw)]for log,raw in zip(logs,(x,y))),
              "Stale image packet")
        check((x!=y)==(t in expected),"Changed visibility at "+str(t))
        if x==y:
            continue
        start=expected[t]
        web=start in WEB
        left,top,right,end=(32,7,139,23)if web else(30,3,70,27)
        check(x[:top*512]==y[:top*512]and x[end*512:]==y[end*512:]and
              all(x[p:p+2*left]==y[p:p+2*left]and x[p+2*right:p+512]==y[p+2*right:p+512]
                  for p in range(top*512,end*512,512)),"Pixels outside action at "+str(t))
        digest.update(t.to_bytes(4,"little")+x+y)
        if t==start+15:
            file=f"{t}.png"
            with TemporaryDirectory()as tmp:
                for d,raw in zip(pair,(x,y)):
                    target=Path(tmp)/file
                    n.z.gate.a.CORE.png(target,raw,256,224,512,2)
                    if write:
                        (d/file).write_bytes(target.read_bytes())
                    check(target.read_bytes()==(d/file).read_bytes(),"Stale action screenshot")
            scene(pair,file,web)
    return digest.hexdigest()


def _mesen(root,images,key):
    from PIL import Image,ImageChops
    dirs=[root/side/key for side in SIDES]
    check(a.SAME(dirs,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes()
          and a.SAME(dirs,"case.txt")==key.encode(),"Changed input fixture")
    pair=[d/"defend"for d in dirs]
    for d,image in zip(pair,images):
        check((d/"sha256.txt").read_text().strip()==r.sha(image),"Wrong Mesen cartridge")
    for file in ("video.bin","layer.tsv","light.tsv","01-C23C48.bin","01-C23C4C.bin"):
        a.SAME(pair,file)
    from .redwood_caldawing import NATIVE_END
    a.light_shots(pair,extra_end=NATIVE_END.values()if key=="reject"else())
    control,trial,state,clocks=PROBES[key]
    check(r.sha(a.SAME(pair,"state.bin",2800*2308))==state,"Changed Defend battle")
    logs=[(d/"turn.tsv").read_bytes()for d in pair]
    check([r.sha(x)for x in logs]==[control,trial],"Changed registers, frames or clock samples")
    for i in (1,2,3):
        initial=a.SAME(pair,f"{i}-C2CC78.bin",12288)
        a.SAME(pair,f"{i}-C2CC78.dp",256)
        web=key=="match"and i<=2
        bite=(key,i)in (("match",3),("edge",1))
        if web or bite:
            expected=bytearray(initial)
            for pc,address,size in WEB_TILES if web else BITE_TILES:
                expected[address:address+size]=images[1][pc:pc+size]
        for gate in ("7C","A4"):
            path=f"{i}-C2CC{gate}"
            x,y=[(d/(path+".dp")).read_bytes()for d in pair]
            allowed={0x62,0x63,0x66,0x6a,0x6b,0x6c,0x73,0x74,0xa8,0xad,0xae,0xaf}if bite else{0xfa,0xfb}
            check(len(x)==len(y)==256 and set(n.z.changes(x,y))<=allowed,"Unexpected scratch registers")
            if web or bite:
                check((pair[1]/(path+".bin")).read_bytes()==expected,"Wrong panel transfer")
            else:
                a.SAME(pair,path+".bin",12288)
        shot=f"9{i}.png"
        if key=="match"and i==3:
            # The fixture restores a right-hand party member after the call.
            # Only a transfer check, never used as evidence of enemy placement.
            photos=[Image.open(d/shot).convert("RGB")for d in pair]
            check(ImageChops.difference(*photos).getbbox()==(230,7,255,22),"Unexpected right-side fixture")
        elif web or bite:
            scene(pair,shot,web)
        else:
            a.SAME(pair,shot)
    return clocks


def _monika(pair):
    import json
    info=json.loads(a.SAME(pair,"core.json"))
    check(info["frames"]==37000 and info["captures"]["36203"]=="upper","Missing Monika")
    for name in info["captures"].values():
        if name!="upper":
            a.SAME(pair,name+".png")
    for file in ("trace.tsv","states.z","fight.z"):
        a.SAME(pair,file)
    scene(pair,"upper.png",False)


def verify(root,control,trial,*,write=False):
    images=_pair(control,trial)
    results={}
    for key in TURNS:
        pair=[root/side/key for side in SIDES]
        for d,image in zip(pair,images):
            check((d/"sha256.txt").read_text().strip()==r.sha(image),"Bad controller cartridge")
        _turns(pair,key)
        if key=="monika":
            _monika(pair)
            results[key]=dict(frames=37000,combat=29000,labels=1)
            continue
        rows,changed=_fields(pair,key,images)
        buffers=_memory(pair,key,rows,changed)
        pictures=_pictures(pair,key,write)
        if r.sha(trial)==SHA:
            check((buffers,pictures)==DIGESTS[key],"Changed standalone evidence")
        results[key]=dict(field=len(rows),temporary=len(changed),video=len(FRAMES[key]),
                          visible=34*len(TURNS[key]),labels=len(TURNS[key]),buffers=buffers,pictures=pictures)
    results["mesen"]={key:_mesen(root,images,key)for key in CASES}
    if write:
        gallery(root)
    return results


def gallery(root):
    from base64 import b64encode
    html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Archanoid · Spiderweb and Bite</title>
<style>body{font:17px/1.45 system-ui;margin:2rem auto;max-width:1060px;color:#eef2ff;background:#101828}
h1,h2,summary{color:#ffde99}summary{cursor:pointer;padding:.5rem 0}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0}img{width:100%;display:block;image-rendering:pixelated;margin:.4rem 0 .8rem}</style>
<h1>Archanoid · Spiderweb and Bite</h1>
<p>Eight unassisted sightings on three Snes9x controller routes. The top panel uses the Steam action name.
The enemy name at the bottom is identical in each pair.</p>
<p>Spiderweb has 35 pixels free on each side. Bite reuses the earlier graphic, with 3 pixels left and 10 right.
Each changed Thomas and Khalid panel stays visible for 34 frames.</p>"""
    for key,turns in TURNS.items():
        html+=f"<h2>{key.title()}</h2>"
        if key=="monika":
            html+="<p>Post-camp battle using the eight-letter test name WWWWWWWW. This route checks one picture and the full combat record.</p>"
        for start in turns:
            file="upper.png"if key=="monika"else f"{start+15}.png"
            title="Spiderweb"if start in WEB else"Bite"
            html+=f'<details open><summary>{title} · frame {start+15:,} · actor {ACTOR[start]:04X}</summary><section>'
            for side,label in zip(SIDES,("Control","Trial")):
                data=b64encode((root/side/key/file).read_bytes()).decode()
                html+=f'<figure><figcaption>{label}</figcaption><img alt="{label} · {title}" src="data:image/png;base64,{data}"></figure>'
            html+="</section></details>"
    (root/"index.html").write_text(html,encoding="utf-8")
