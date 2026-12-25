"""Party battle panels in the recorded Thomas and Khalid opening routes."""
from unittest.mock import patch
from functools import lru_cache
from . import basil_actions as b
from .remaster import check

r,n,s,a=b.r,b.n,b.s,b.a
ROOT=r.WORK/"thyme-actions"
BASE="7207fcf81dca9d0ee08c0ca7975b14c381a9eb5ea42168809e8474e30194d890"
SRC=r.WORK/"basil/synced/test.sfc"
TURNS={"thomas":(13992,15545,52491),"khalid":(57593,67115)}
FRAMES={"thomas":(*range(13980,17020),*range(52480,53590)),
        "khalid":(*range(57580,59470),*range(67100,68680))}
h=bytes.fromhex


def parent():
    img=SRC.read_bytes()
    check(r.sha(img)==BASE,"Expected synchronized Basil")
    return img


def tape(image):
    pc=0x410000+0x84b*5
    data=b.joint_tape("english")
    if image[pc:pc+3]!=h("008453"):
        return data
    from . import thyme_kitchen as kitchen
    expected=bytearray(data)
    expected[6899:7173]=bytes([255])*274
    for t in (6899,6939,6989,7019,7035,7060,7085,7109,7169):
        expected[t:t+4]=bytes([n.th.core.A])*4
    check(kitchen.tape()==expected,"Changed Thyme kitchen inputs")
    return bytes(expected)


def worker(digest,route):
    from pathlib import Path
    inputs=tape(Path("test.sfc").read_bytes())
    # Clove checks its frozen opening prefix before handing off the
    # emulator. Install the separately guarded kitchen tape at that handoff.
    run=n.th.worker
    def adjusted(sha):
        with patch.object(n.th,"tape",return_value=inputs):
            run(sha)
    with patch.object(n.th,"worker",adjusted),patch.object(b,"FRAMES",FRAMES),patch.object(b,"TURNS",TURNS):
        b.worker(digest,"english"if route=="thomas"else route)


if __name__=="__main__":
    import sys
    worker(*sys.argv[1:])


def capture(root,image,route):
    n.th.loanne_gate.h._capture(root/route,image,r.sha(image),route,module="tools.thyme_actions")


CASES=("slice","slash","feint","blunt","knee","id","reject")


def probe(root,image,key):
    d=root/key
    d.mkdir(parents=True,exist_ok=True)
    (d/"case.txt").write_text(key)
    n.ogre.q._mesen(d,image,"thyme_actions.lua")


META={
    "slice":(0x2874,0x155b,3,80,"Brusque Slice",(3,8),0xe000,1),
    "slash":(0x286a,0x155b,5,80,"Artful Slash",(9,10),0xe200,15),
    "feint":(0x2b62,0x154c,5,80,"Feint",(28,28),0xe400,15),
    "blunt":(0x2950,0x155b,4,80,"Blunt Strike",(9,10),0xe600,15),
    "id":(0x2ce8,0x153d,7,104,"Id Break",(30,31),0xe800,1)}


@lru_cache(None)
def program():
    return a.b.birch.name_entry.assemble("thyme_actions")


def word(v):
    return v.to_bytes(2,"little")


def transfer(addr,dest,size,bank):
    return b"\xa2"+word(addr)+b"\xa0"+word(dest)+b"\xa9"+word(size-1)+h("547e")+bytes([bank])


def recipe(img,params):
    body=program()
    edits=[(0x3a5e1c,h("5c00db5e")),(0x3a5e6a,h("e9")),(0x5e62df,h("01db")),
           (0x3a57e8,h("33")),(0x3a581c,h("5c80db5e")),
           (0x5edb00,body[:128].rstrip(b"\0")),(0x5edb80,body[128:])]
    for j,(src,actor,old,width,name,margins,rom,y)in enumerate(META.values()):
        art=a.pack(name,width,margins)
        if width>old*16:
            art=art[16:16+2*width]+h("fc84")*8+art[32+2*width:]+h("fc84")*8
        if src==0x2ce8:
            # Seven nominal cells, but the native final half-cell holds
            # the right edge. Keep its graphics and transfer duration.
            art=art[:224]+h("fc84")*8+art[224:]+h("fc84")*8
        size=len(art)//2
        code=h("da5a8b")
        dst=0x8440 if width>old*16 else 0x8430
        for row in range(2):
            code+=transfer(rom+row*size,dst+row*512,size,0x5e)
        if width>old*16:
            for row in range(2):
                code+=transfer(0x2f70+row*0x18c0,0x82a0+row*0x600,80,0xef)
        code+=s.c.q.wait(params[j])+h("cad0fd ab7a a0")+word(y)+h("fa68286b")
        check(len(code)<=128,"Delay overflow")
        edits.extend(((0x5edc00+j*128,code),(0x5e0000+rom,art)))
    return sorted(edits)


PARAMS=(188988,314868,314754,229846,446178)
SHA="42e580356ee5f0a984a91c2479319afc0a2db498af7338acb07b1a4ca4f91a0e"
JAPANESE=("失礼剣","かすみ二段","フェイント","みね打ち","イド・ブレイク")
SLOTS=(18,17,93,40,132)
MARKS=((0x5e62d0,0x5e62e4,"19b5ea3e6a061b11ba9abc98d4c80c6be73f542697a6daa8ce0b3169816c4bb8"),
       (0x5edb00,0x5eea00,"10a51b969fa6e4d2bf3d903b0782b77a1b67c846ecde50714f34e1d6b604f7ae"),
       (0x3a5e16,0x3a5e7a,"2f3b46b28c4ccd7b35c593529b8b119106537e6cd44d848d5881a20763a35293"),
       (0x3a57e0,0x3a5829,"e7d43e6e30d5a3b21d2739c162b68c6028e289d5d8a3548afe4ca321b1998b0a"),
       (0x3fe0cb,0x3fe100,"d2f7c99e1b3cdaf33c96ed26826fba46c982e1ddc046eb5101cd019fb3b824e2"))


def guard(image):
    from contextlib import closing
    import sqlite3
    for pc,end,digest in MARKS:
        check(r.sha(image[pc:end])==digest,"Unexpected action reader or tiles at "+hex(pc))
    check(image[0x5edb00:0x5eea00]==image[0x1edb00:0x1eea00]==r.rom_bytes()[0x1edb00:0x1eea00],
          "Occupied Thyme action mirror")
    for pc in (0x5edb00,0x5edb01,0x5edb80,0x5edc00,0x5edc80,0x5edd00,0x5edd80,0x5ede00,
               0x5ee000,0x5ee200,0x5ee400,0x5ee600,0x5ee800):
        check(pc.to_bytes(3,"little")not in image,"Existing action reference")
    check(image[0x2f2f40:0x2f2fc0]==a.b.birch.TOP and image[0x2f4800:0x2f4880]==a.b.birch.BOTTOM,
          "Changed panel corners")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for entry,jp,slot in zip(META.values(),JAPANESE,SLOTS):
            pc=0x3d0000+entry[0]
            row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                           "WHERE category='skills' AND slot=?",(slot,)).fetchone()
            check(row==(pc,jp,jp,entry[4],image[pc:pc+10]),"Changed Steam skill "+entry[4])


def edits(image):
    check(r.sha(image)==BASE,"Expected synchronized Basil")
    guard(image)
    data=recipe(image,PARAMS)
    check(r.sha(s.anise.join(image,image,data))==SHA,"Changed party reader")
    return data


def apply(image):
    return s.anise.join(image,image,edits(image))


SIDES=b.SIDES
PANEL={13992:("slice",13995,(160,3,241,27)),15545:("slash",15549,(167,7,239,22)),
       52491:("id",52496,(136,7,230,22)),57593:("feint",57597,(167,7,233,22)),
       67115:("blunt",67119,(160,3,239,27))}
VISIBLE={t:start for start,(_,first,_)in PANEL.items()for t in range(first,first+34)}
CPU={
    13992:"f540326374a06ac5f373a926979689891b528e1ec02486b7057c7434ab6524f2",
    15545:"f320ee06bfe0f31a5408dd470dafa0c5fc3d3d7b1afa0a09f97b46d590332ce6",
    52491:"da7842db41509c64867af0f8c31e2e845aac1a1e0ac4f149ff8b6a9062d14844",
    57593:"3bea5291a606fc3f1afa92301c945051fa67a4e1e1a4b4c7ef3174e3bb32b7c5",
    67115:"27b1807820d88b89c1b306ddb1458e1b5a10eb2276628a7141423c65cb6b65ac"}
TIMES={"thomas":(15546,52492,52493),"khalid":(57594,67116)}
RESIDUE={"thomas":((13993,15052),(15546,15884),(52492,53123)),"khalid":((57594,57786),(67116,68654))}
SPARSE={
    "thomas":"a8c8aa9c951f4250b7c45db0047849ba9d9cd802738507efcf96256949bd06d1",
    "khalid":"1f6f08d815e801052ce535f61c787854402f57c4ee42dc607eecc472dab08969"}
KITCHEN_RAM="4ec51ab7e934a7e7f9dabfb39bd9e48b4501d0cf36e1cbe7c784e789f0ce9695"
PROOF={
    "thomas":("3edbfdc1b9ad30b4547ecd0e24841e23d34017b123e79a2ed4154d580797dc11",
              "bf3952316478f28b91bc24a5e6405e1217e1ce52ead86350ee932455578a0fbb"),
    "khalid":("74840a1c409e643c733e311443e7f47b634aadf8b6024efa4816b02984e8fbfb",
              "3fbc4a94efd33a4e89aad000ac3932402f3a35bfc38860f6793fd2b7aa65b50b")}


def pair_images(control,trial):
    source=parent()
    guard(control)
    check(s.anise.join(control,source,edits(source))==trial,"Unrelated party panel edits")
    check(tape(control)==tape(trial),"Different controller schedules")
    return control,trial


def replay(root,control,trial):
    from concurrent.futures import ThreadPoolExecutor
    images=pair_images(control,trial)
    def run(side):
        label,image=side
        for route in TURNS:
            capture(root/label,image,route)
        for key in CASES:
            probe(root/label,image,key)
    with ThreadPoolExecutor(2)as jobs:
        list(jobs.map(run,zip(SIDES,images)))


def scene(pair,name,start):
    key,_,box=PANEL[start]
    ptr,_,_,width,text,gaps,*_=META[key]
    with patch.dict(b.INTERNAL,{ptr:(text,width,136 if key=="id"else 248-width,box)}):
        check(b.scene(pair,name,ptr)==gaps,"Changed action margins")


def khalid(pair):
    from itertools import zip_longest
    import json
    info=json.loads(a.SAME(pair,"core.json"))
    check(info["frames"]==76480 and len(info["captures"])==54,"Changed palace route")
    for name in info["captures"].values():
        a.SAME(pair,name+".png")
    for file in ("trace.tsv","battle.tsv","entry.bin","address.bin","points.tsv"):
        a.SAME(pair,file)
    rows={}
    with (pair[0]/"field.tsv").open()as old,(pair[1]/"field.tsv").open()as new:
        for t,(v,w)in enumerate(zip_longest(old,new),51629):
            x,y=v.split(),w.split()
            check(len(x)==len(y)==14 and int(x[0])==t and x[:12]==y[:12]and x[-1]==y[-1],
                  f"Changed palace route, party, control or position at {t}")
            rows[t]=x[12],y[12]
    check(t==76479,"Incomplete palace route")
    return rows,{t for t,(x,y)in rows.items()if x!=y}


def _boss(pair):
    # Cross-check the independent, delta-compressed combat trace against
    # the same Snes9x video callback's full WRAM and screenshot records.
    from itertools import zip_longest
    frames=FRAMES["khalid"]
    for d in pair:
        memory=n.z.stream(d/"memory.z",131072,frames)
        hashes={int(line.split()[0]):line.split()[3]for line in (d/"frames.tsv").read_text().splitlines()}
        for m,raw in memory:
            if m>=67100:
                break
        for row,combat in n.z.lp.frames(d):
            t=int(row[0])
            if 67100<=t<=68679:
                check(t==m and row[3]==hashes[t]and row[5]==r.sha(raw[0x10000:])and
                      combat==raw[0x2000:0xb000]+raw[0xf000:0xf500],"Changed boss ledger at "+str(t))
                if t<68679:
                    m,raw=next(memory)
    for x,y in zip_longest(*[(d/"boss.tsv").read_text().splitlines()for d in pair]):
        t=int(x.split()[0])
        check(x.split()[-1]==y.split()[-1]and (67100<=t<=68679 or x==y),"Changed boss outside Blunt Strike")


def _turns(pair,route):
    check(tuple(n._events(pair,route))==TIMES[route],"Changed battle interrupts")
    logs=[(d/"turns.tsv").read_text().splitlines()for d in pair]
    for t in TURNS[route]:
        ptr,actor,width,*_=META[PANEL[t][0]]
        row=logs[0][t-8000].split()
        check(tuple(int(v,16)for v in row[1:5])==(0xfd0000+ptr,actor,0x105,width)and int(row[6],16)&15==10,
              "Unexpected action or actor")
        saved=[(d/f"cpu{t-6}.bin").read_bytes()for d in pair]
        check(len(saved[0])==len(saved[1])>300 and saved[0][:300]==saved[1][:300]
              and r.sha(saved[0][:300])==CPU[t],"Changed incoming CPU phase")
    for t in TIMES[route]:
        x,y=[log[t-8000].split()for log in logs]
        check(x[2:7]==y[2:7],"Unexpected battle state change")


def _memory(pair,route,rows,changed):
    from hashlib import sha256
    from itertools import zip_longest
    expected={t for start,end in RESIDUE[route]for t in range(start,end+1)}
    check(changed==expected,"Unexpected frame of temporary WRAM differences")
    common={0x91d,0x962,0x963,0x966,0x967,0x96a,0x96b,0x96c,0x972,0x973,0x974,0x975,
            0x9a8,0x9a9,0x9aa,0x9ad,0x9ae,0x9af}
    for lo,hi in ((0x9fa,0x9fd),(0xa77,0xa97),(0x1f32,0x1f66)):
        common.update(range(lo,hi))
    digest=sha256()
    from struct import pack
    delta=sha256()
    seen=set()
    for (t,x),(u,y)in zip_longest(*(n.z.stream(d/"memory.z",131072,FRAMES[route])for d in pair)):
        check(t==u and (r.sha(x),r.sha(y))==rows[t],"Stale WRAM")
        if x==y:
            continue
        seen.add(t)
        allowed=common.copy()
        for start in TURNS[route]:
            key=PANEL[start][0]
            _,_,native,width,*_=META[key]
            if start<=t<=start+39:
                for pos in (0x8430,0x8630):
                    allowed.update(range(pos,pos+32+2*width))
                if width>16*native:
                    for pos in (0x82a0,0x88a0):
                        allowed.update(range(pos,pos+80))
            if width>16*native and start<=t:
                for pos in (0x1920,*range(0x2580,0x25b6,2)):
                    if (x[pos],y[pos])==(0x28+native*16,0x78):
                        allowed.add(pos)
        diff=n.z.changes(x,y)
        extra=set(diff)-allowed
        for p,(v,w)in sorted(diff.items()):
            delta.update(pack("<IIBB",t,p,v,w))
        check(not extra,f"Unexpected WRAM at {t} / {sorted(extra)[:3]}")
        digest.update(t.to_bytes(4,"little")+x+y)
    check(seen==changed,"Missing changed WRAM")
    # Compare the actual changed addresses and values against the
    # standalone pair even when the kitchen event has left new scratch.
    check(delta.hexdigest()==SPARSE[route],"Changed party panel RAM delta")
    return digest.hexdigest()


def _pictures(pair,route,write):
    from hashlib import sha256
    from itertools import zip_longest
    from tempfile import TemporaryDirectory
    from pathlib import Path
    digest=sha256()
    samples=FRAMES[route]
    logs=[(d/"frames.tsv").read_text().splitlines()for d in pair]
    check(all(len(log)==len(samples)for log in logs),"Changed video count")
    for j,((t,x),(u,y))in enumerate(zip_longest(*(n.z.stream(d/"screens.z",114688,samples)for d in pair))):
        check(t==u and all(log[j].split()==[str(t),"256","224",r.sha(raw)]for log,raw in zip(logs,(x,y))),
              "Stale screen capture")
        check((x!=y)==(t in VISIBLE),"Unexpected video change at "+str(t))
        if t not in VISIBLE:
            continue
        start=VISIBLE[t]
        left,top,right,bottom=PANEL[start][2]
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
            scene(pair,name,start)
    return digest.hexdigest()


PROBES={
    "slice":(
        "da8d9f97acec6fcde5fa7e3919cf1dee3bfc15f7b5c91a06e47c078422f31ded",
        "c5d9d47f4803fa99bb912855ce1ac9085f28ce61a2638b01bab9f91e9e77a10f",
        "e88b3a37b1d932d093c35fc178baa42a9643abb381ab8162ab6159e31f38d708"),
    "slash":(
        "81e355722587c99089959886b5558cb12159eddf8e194cd7daecf87fe7bf76c6",
        "b7ce0ff9523e905bd4f37c66334504bfd25182bb1ab2d8070af4260de71d8399",
        "ebfd4966b61e29a130f1e202a3999274145d4347536fce4c546ce54dadc81713"),
    "feint":(
        "652898041a7b5a6c74040ceccd3a356a747eff1748aa39b77abdd33e9d21a5ad",
        "b84e49ce4d0eee3e167511281a550bc263648a3fc138a3a838d0af7da301013a",
        "ebfd4966b61e29a130f1e202a3999274145d4347536fce4c546ce54dadc81713"),
    "blunt":(
        "c488fc23bbdb9e7249eee1b14fd1465c0698d71f21984dd56f3d62338a1270f1",
        "c7ea29fb69f06d2546bc0af5b8c9440192f3d2ecce50bae3697e536ddd9f8d26",
        "ebfd4966b61e29a130f1e202a3999274145d4347536fce4c546ce54dadc81713"),
    "knee":(
        "d85106e75846265a6764c717c43f23c4622f2527f59b1cd4c9e5f849e796f244",
        "d85106e75846265a6764c717c43f23c4622f2527f59b1cd4c9e5f849e796f244",
        "ebfd4966b61e29a130f1e202a3999274145d4347536fce4c546ce54dadc81713"),
    "id":(
        "9d3e547948d08a92e59e09e5c6ab6bd58696e7cc543d11fcab285429d105a47b",
        "3f4acc99bd17ff0474d41b0ffc0291670a8b76fedebbbd64e16f8ff8220975c4",
        "19e0c38f4f0370203b10d93803b5967e681be18f6420332a8ec9053f1c7f5a85"),
    "reject":(
        "24502264d547111e02d1d8906c142bf5aa7a867a136b10efa4df61c212422ebe",
        "e4e2123221cf0d54359d1735da259af119b5258d898ccd610fba247a28d189b4",
        "e88b3a37b1d932d093c35fc178baa42a9643abb381ab8162ab6159e31f38d708"),
}


def tiles(base,image,key):
    before=bytearray(base)
    _,_,old,width,title,gaps,*_=META[key]
    art=a.pack(title,width,gaps)
    stride=2*width+16
    for row in (0,1):
        chunk=art[stride*row:stride*(row+1)]
        if width>old*16:
            border=0x2f2f70+row*0x18c0
            dest=0x2a0+row*0x600
            before[dest:dest+80]=image[border:border+80]
            dest=0x440+row*0x200
            before[dest:dest+stride]=chunk[16:]+h("fc84")*8
        else:
            dest=0x430+row*0x200
            before[dest:dest+stride]=chunk
    return before


def _mesen(root,images,key):
    dirs=[root/d/key for d in SIDES]
    check(a.SAME(dirs,"start.mss")== (a.b.shortcuts.center.CONTROL/"start.mss").read_bytes()and
          a.SAME(dirs,"case.txt")==key.encode(),"Wrong Mesen case")
    pair=[d/"defend"for d in dirs]
    old,new,combat=PROBES[key]
    logs=[]
    for d,img,digest in zip(pair,images,(old,new)):
        check((d/"sha256.txt").read_text().strip()==r.sha(img),"Wrong Mesen cartridge")
        data=(d/"turn.tsv").read_bytes()
        check(r.sha(data)==digest,"Changed Mesen timing")
        logs.append([v.split()for v in data.decode().splitlines()])
    check(r.sha(a.SAME(pair,"state.bin",2800*2308))==combat,"Changed Defend combat")
    for file in ("video.bin","layer.tsv","light.tsv","01-C23C48.bin","01-C23C4C.bin"):
        a.SAME(pair,file)
    a.light_shots(pair,extra_end=b.END_PHASES)
    for i in (1,2,3):
        base=a.SAME(pair,f"{i}-C2CC78.bin",12288)
        a.SAME(pair,f"{i}-C2CC78.dp",256)
        changed=i==3 and key in META
        if changed:
            expected=tiles(base,images[1],key)
            scene(pair,f"9{i}.png",next(t for t,z in PANEL.items()if z[0]==key))
        else:
            a.SAME(pair,f"9{i}.png")
        for suffix in ("7C","A4"):
            name=f"{i}-C2CC{suffix}"
            if changed:
                check((pair[1]/(name+".bin")).read_bytes()==expected,"Unexpected "+key+" transfer")
            else:
                a.SAME(pair,name+".bin",12288)
            x,y=[(d/(name+".dp")).read_bytes()for d in pair]
            allowed={0x62,0x63,0x66,0x67,0x6a,0x6b,0x6c,0x72,0x73,0x74,0xa8,0xad,0xae,0xaf,
                     0xfa,0xfb,0xfc} if changed else set()
            check(len(x)==len(y)==256 and set(n.z.changes(x,y))<=allowed,"Unrelated scratch change")
    return tuple(int(logs[1][j][-2])-int(logs[0][j][-2])for j in (7,8))


def verify(root,control,trial,*,write=False):
    images=pair_images(control,trial)
    result={}
    for route in TURNS:
        pair=[root/d/route for d in SIDES]
        for d,img in zip(pair,images):
            check((d/"sha256.txt").read_text().strip()==r.sha(img),"Wrong route image")
        if route=="thomas":
            with patch.object(s.c,"buttons",return_value=tape(control)):
                rows,changed=s._fields(pair,route,images)
        else:
            rows,changed=khalid(pair)
            _boss(pair)
        _turns(pair,route)
        memory=_memory(pair,route,rows,changed)
        video=_pictures(pair,route,write)
        expected_memory,expected_video=PROOF[route]
        if route=="thomas"and tape(control)!=b.joint_tape("english"):
            expected_memory=KITCHEN_RAM
        check(memory==expected_memory and video==expected_video,"Changed display evidence on "+route)
        result[route]=dict(field=len(rows),samples=len(FRAMES[route]),temporary=len(changed),
                           visible=len(TURNS[route])*34,memory=memory,video=video)
    result["mesen"]={key:_mesen(root,images,key)for key in CASES}
    if write:
        gallery(root)
    return result


def gallery(root):
    from base64 import b64encode
    html="""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Thyme · Five battle actions</title>
<style>
body{font:16px/1.5 system-ui;background:#111c27;color:#edf4eb;max-width:1100px;margin:3% auto;padding:1rem}
p,figcaption{color:#b9d1d9} h2{margin:2rem 0 0;color:#f9d18d}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0}figcaption{margin-bottom:.5rem}
img{image-rendering:pixelated;width:100%;display:block}
@media(max-width:650px){section{grid-template-columns:1fr}}
</style>
<h1>Five party actions</h1>
<p>Controller replays on Snes9x. Each title lasts 34 frames. The two images show the same frame,
with the original Japanese action beside the Steam wording in Bold. The measurements count
clear pixels to the left and right of the white letters.</p>"""
    for route,turns in TURNS.items():
        for start in turns:
            key,first,_=PANEL[start]
            ptr,actor,_,width,title,(left,right),*_=META[key]
            jp=JAPANESE[tuple(META).index(key)]
            html+=f'<h2>{title} · {route.title()}’s route</h2>'
            html+=f'<p>Frame {start+15:,} · Visible {first:,}–{first+33:,} · {width} px interior · {left} left / {right} right · FD:{ptr:04X} · Slot {actor:04X}</p><section>'
            for side,label in zip(SIDES,(jp,title)):
                data=b64encode((root/side/route/f"{start+15}.png").read_bytes()).decode()
                html+=f'<figure><figcaption>{label}</figcaption><img alt="{label}" src="data:image/png;base64,{data}"></figure>'
            html+='</section>'
    (root/"index.html").write_text(html+"</html>",encoding="utf-8")
