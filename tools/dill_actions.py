"""Spoken party skills from Khalid's two Loanne encounters."""
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

from . import sage as s, ash_actions as art, magnolia_center as center
from .remaster import check

a=s.battle
q,r=a.q,a.r
ROOT=r.WORK/"dill-actions"
BASE=s.SHA
START=(59455,65788,67247,66270,66501,67466,68202,68421,69108,69469,69948,70468,70988)
STEPS=(*range(59440,61200),*range(65772,71861))
SIDES=("control","trial")


def parent():
    image=s.read()
    check(r.sha(image)==BASE,"Expected aligned Sage")
    return image


def worker(digest):
    with patch.object(q,"TURNS",{"khalid":START+tuple(k+23 for k in START)}),patch.object(q,"FRAMES",{"khalid":STEPS}):
        q.worker(digest,"khalid")


if __name__=="__main__":
    import sys
    worker(sys.argv[1])


def capture(folder,image):
    q.n.th.loanne_gate.h._capture(folder,image,r.sha(image),module="tools.dill_actions")


h=bytes.fromhex
# FD source, actor, origin, width, Steam title and slot, original !, new !,
# first tile, bytes per row, WRAM start, source strip in 5E.
META=(
    (0x28ec,0x153d,0x0912,7,"Demilune",30,204,194,144,128,0x9520,0xfb20),
    (0x2bd0,0x155b,0x1310,9,"Alarm",104,218,186,144,160,0xa920,0xfc40),
    (0x2b6c,0x154c,0x070e,11,"Lightspeed",94,232,193,128,144,0x9100,0xfd80),
    (0x28ec,0x153d,0x0d12,7,"Demilune",30,204,194,144,128,0x9d20,0xfb20),
)


@lru_cache(None)
def reader():
    return q.a.b.birch.name_entry.assemble("dill_actions")


def points(name,mark):
    letters=art.letters(name)
    dx=mark-4-max(x for x,y in letters)
    return {(x+dx,y)for x,y in letters}|{(mark,y)for y in center.MARK}


def tiles(row):
    _,_,_,_,title,_,_,mark,first,n,*_=row
    pixels=bytearray(b"\0\xff"*n)
    for x,y in points(title,mark):
        x-=first
        check(0<=x<n//2 and 0<=y<16,"Clipped speech")
        p=center.at(x,y,n)
        bit=128>>(x%8)
        pixels[p]|=bit
        pixels[p+1]^=bit
    return bytes(pixels)


def recipe(image,params):
    native=image[0x2cc1e:0x2cc22]+image[0x20707:0x20726]+image[0x2cc25:0x2cc37]
    check(native==image[0x5bd980:0x5bd9b5],"Unexpected mark")
    data=[(0x2a0fc1,h("c220 a5aa 5c00f95e")),(0x5ef900,reader()),
          (0x5ef9c0,native+h("c220830360"))]
    for i,(row,delay)in enumerate(zip(META,params)):
        _,_,_,_,_,_,old,_,first,n,dst,src=row
        code=h("da5a8b")
        for j in range(2):
            code+=q.transfer(src+j*n,dst+j*512,n,0x5e)
        if i==2:
            code+=h("a90afe")+b"".join(b"\x8f"+(0x7e9000+center.at(old,y,512)).to_bytes(3,"little")for y in center.MARK)
        code+=q.s.c.q.wait(delay)+h("cad0fd ab7afa68286b")
        check(len(code)<=(128 if i==2 else 96),"Delay overflow")
        data.append((0x5efa00+96*i if i!=3 else 0x5efea0,code))
        if i!=3:
            data.append((0x5e0000+src,tiles(row)))
    return sorted(data)


PARAMS=(300030,410004,519994,300046)
SHA="f0a1a9990e5f9d4dad492fd93a9b98853356d3ca0d99510ae10d28d67bfb65e1"
JAPANESE=("デミルーン","ウェイクアップ","アクセルスナイパー")
MARKS=((0x5ef900,0x600,"6bdfc4edb5482f4a668312660f82e34ce2f85f953f6ef6d68c09c8d7c4623242"),
       (0x2a0f80,0x49,"375ee95dd4ecb028f953472480136dea8a03ac2fd08eed17648286d1bfb8e44e"),
       (0x19e540,0x150,"c760f9951d54f30cbf7985f24c8c2326a3a371b841f38390d720976cbeff787d"),
       (0x2cbff,0x40,"29395913958866c8e2aae9d3db29b8eb6b6b9ca03510d3c76b00c44ac33d0ad4"))


def guard(image):
    import re
    from contextlib import closing
    import sqlite3
    for pos,n,digest in MARKS:
        check(r.sha(image[pos:pos+n])==digest,"Changed battle source at "+hex(pos))
    original=r.rom_bytes()
    reference=parent()
    check(image[0x5ef900:0x5eff00]==image[0x1ef900:0x1eff00]==original[0x1ef900:0x1eff00],
          "Occupied speech mirror")
    # Look for both long control transfers and newly installed data pointers.
    for m in re.finditer(rb"[\xf9-\xfe]\x5e",image):
        i=m.start()-2
        check(i>=0 and image[i]not in (0x22,0x5c) and image[i:i+4]==reference[i:i+4],
              "Unexpected speech reference at "+hex(i))
    for pos in (0x5ef900,0x5ef9c0,0x5efa00,0x5efa60,0x5efac0,0x5efea0,0x5efb20,
                0x5efba0,0x5efc40,0x5efce0,0x5efd80,0x5efe10):
        check(pos.to_bytes(3,"little")not in image,"Occupied title address")
    check(image[0x3d9850:0x3d9854]==h("25012601")and image[0x3d9b25]==0xea and
          image[0x5bd980:0x5bd9b5]==reference[0x5bd980:0x5bd9b5],"Changed mark")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for row,jp in zip(META,JAPANESE):
            pc=0x3d0000+row[0]
            actual=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                              "WHERE category='skills' AND slot=?",(row[5],)).fetchone()
            check(actual==(pc,jp,jp,row[4],image[pc:pc+10]),"Changed Steam name "+row[4])


def edits(image):
    check(r.sha(image)==BASE,"Expected aligned Sage")
    guard(image)
    chunks=recipe(image,PARAMS)
    check(all(p+len(data)<=end for (p,data),(end,_)in zip(chunks,chunks[1:]))and
          chunks[-1][0]+len(chunks[-1][1])<=0x5eff00,"Overlapping speech transfer")
    check(r.sha(q.s.anise.join(image,image,chunks))==SHA,"Changed spoken title overlay")
    return chunks


def apply(image):
    source=parent()
    guard(image)
    return q.s.anise.join(image,source,edits(source))


def pair_images(control,trial):
    check(apply(control)==trial,"Unrelated battle changes")
    return control,trial


def replay(root,control,trial):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(capture,[root/k for k in SIDES],pair_images(control,trial)))


# start -> index in META. Each title starts one frame before the
# destination becomes visible in the direct-page coordinates.
SLOTS=dict(zip(START,(0,1,2,3,2,3,2,3,2,3,2,2,2)))
PAPER=((120,222),(106,236),(92,236),(120,222))
GAPS=((26,27),(48,49),(42,42),(26,27))
RESIDUE=((59460,59896),(65794,66055),(66275,66502),(66508,66795),(67254,67467),
         (67471,67748),(68209,68423),(68426,68651),(69115,69326),(69474,69750),
         (69955,70166),(70475,70686),(70995,71150))
VISIBLE={tick:start for start,index in SLOTS.items()
         for tick in range(start+(9,11,11,9)[index],start+(42,43,44,42)[index])}
CPU="284189a155705adc9a89a68ed869009a26003298af62b90dfe46b6f277b52721"
VIDEO="dc44fa8c61c037283865900a379ca35b02a240442224342ca4bb77168c84aef0"
DELTA="26094221bcf4aa07203564dae967ebd7d97d91e45b3425df882bd3119d7623c1"
MEMORY="a457eea4ad201ed0da0c7c5bdcab0a4514b0daaeb8fd701fe3d600198b49b875"
STUDY=ROOT/"study"


def _phase(pair):
    # Compare all actor, width, status and RNG records, including the
    # parts of the route that precede the first speech bubble.
    interruptions=[x for x,_ in RESIDUE]
    check(q.n._events(pair,"khalid")==interruptions,"Unexpected battle timing")
    logs=[(d/"turns.tsv").read_text().splitlines()for d in pair]
    for d,rows in zip(pair,logs):
        cpu=bytearray()
        for start,index in SLOTS.items():
            ptr,actor,origin,width,*_=META[index]
            t=rows[start+1-8000].split()
            check(tuple(int(i,16)for i in t[1:5])==(0xfd0000+ptr,actor,origin,width)
                  and int(t[6],16)&15==10,"Changed caster or title origin")
            for tick in (start-6,start+17):
                state=(d/f"cpu{tick}.bin").read_bytes()
                check(len(state)==823407,"Missing CPU snapshot")
                cpu+=state[:300]
        check(r.sha(cpu)==CPU,"Changed incoming or outgoing CPU phase")
    for tick in interruptions:
        x,y=[rows[tick-8000].split()for rows in logs]
        check((x[1],x[3],y[1],y[3]) in
              (("fd9b25","091c","fd9b25","091c"),("fd9b25","0d1c","fd9b25","0d1c"),
               ("fd2bd4","1310","fd9b25","131e"),("fd2b73","070e","fd9b25","0720")),
              "Unexpected redraw during vblank")
    return len(logs[0])


def _memory(pair,rows,changed):
    from hashlib import sha256
    from struct import pack
    from itertools import zip_longest
    expected={i for start,last in RESIDUE for i in range(start,last+1)}
    check(changed==expected,"Different scratch lifetime")
    seen=set()
    common={0x91d,0x91e,0x962,0x972,0x974,0x97e,0x982,0x9ad}
    for lo,end in ((0x964,0x968),(0x96a,0x96d),(0x9a8,0x9ac),(0x9fa,0x9fd),
                   (0xa78,0xa97),(0x1f2f,0x1f66)):
        common.update(range(lo,end))
    digest,delta=sha256(),sha256()
    sampling=[sha256(),sha256()]
    # Check the independent palace boss record and its own video hashes.
    combat=[iter(q.n.z.lp.frames(d))for d in pair]
    frames=[{int(row.split()[0]):row.split()[3]for row in (d/"frames.tsv").read_text().splitlines()}
            for d in pair]
    while True:
        x,y=[next(z)for z in combat]
        if int(x[0][0])==65772:
            current=(x,y)
            break
        check(x==y,"Earlier palace combat changed")
    for (t,x),(u,y)in zip_longest(*(q.n.z.stream(d/"memory.z",131072,STEPS)for d in pair)):
        check(t==u and (r.sha(x),r.sha(y))==rows[t],"Changed work RAM recording")
        if t>=65772:
            for (record,raw),sample,video,phase in zip(current,(x,y),frames,sampling):
                check(int(record[0])==t and record[3]==video[t] and record[5]==r.sha(sample[0x10000:]),
                      "Changed combat record")
                # The video callback runs slightly before retro_run returns.
                # Both cartridges show the same nine in-progress writes.
                late=sample[0x2000:0xb000]+sample[0xf000:0xf500]
                if raw!=late:
                    for off,(u,v)in sorted(q.n.z.changes(raw,late).items()):
                        phase.update(pack("<IIBB",t,off,u,v))
            check(current[0][0][-1]==current[1][0][-1],"Changed upper work RAM")
            if t<71860:
                current=tuple(next(z)for z in combat)
        if x==y:
            continue
        seen.add(t)
        allowed=common.copy()
        for start,index in SLOTS.items():
            if start<=t<=start+43:
                base=META[index][-2]-META[index][-4]*2
                left,right=PAPER[index]
                for pos in (base,base+512):
                    allowed.update(range(pos+16*(left//8),pos+16*((right+7)//8)))
        changes=q.n.z.changes(x,y)
        extra=set(changes)-allowed
        check(not extra,f"Unrelated memory change at {t} / {sorted(extra)[:4]}")
        for pos,(before,after)in sorted(changes.items()):
            delta.update(pack("<IIBB",t,pos,before,after))
        digest.update(pack("<I",t)+x+y)
    check(all(next(z,None)is None for z in combat),"Trailing boss records")
    check(all(z.hexdigest()=="d566f634a47e2933b8f416da6b75db79b0622c7818b5917cabb7f0958903a252"
              for z in sampling),"Changed sampling offset")
    check(seen==expected and delta.hexdigest()==DELTA,"Changed speech memory delta")
    return digest.hexdigest()


def margins(index):
    row=META[index]
    mark=row[7]
    left,right=PAPER[index]
    ink=points(row[4],mark)
    text={x for x,y in ink if x!=mark}
    result=min(text)-left,right-mark-1
    check(result==GAPS[index]and mark-max(text)==4 and result[1]-result[0]in (0,1),
          "Unexpected margins or punctuation")
    return result


def paint(raw,index,*,half=False):
    # Recompose the complete flat interior. The rest of the picture,
    # including the speech outline, must agree with the control.
    row=META[index]
    top=8*(row[2]>>8)-1
    left,right=PAPER[index]
    pts=points(row[4],row[7])
    # The first palace Demilune frame has only the top tile row.
    check(not half or index==3,"Unexpected partial title")
    out=bytearray(raw)
    for y in range(8 if half else 16):
        for x in range(left,right):
            offset=(top+y)*512+x*2
            check(raw[offset:offset+2]in (b"\x4b\x7b",b"\xc3\x18"),"Unexpected background")
            if x==row[6]:
                check((raw[offset:offset+2]==b"\xc3\x18")== (y in center.MARK),"Changed native mark")
            out[offset:offset+2]=b"\xc3\x18"if (x,y)in pts else b"\x4b\x7b"
    return bytes(out)


def _pictures(pair,write):
    import tempfile
    from hashlib import sha256
    from itertools import zip_longest
    hashes=sha256()
    logs=[(d/"frames.tsv").read_text().splitlines()for d in pair]
    check(all(len(rows)==len(STEPS)for rows in logs),"Unexpected frame count")
    count=0
    for j,((t,x),(u,y))in enumerate(zip_longest(*(q.n.z.stream(d/"screens.z",114688,STEPS)for d in pair))):
        check(t==u and all(rows[j].split()==[str(t),"256","224",r.sha(raw)]for rows,raw in zip(logs,(x,y))),
              "Stale video evidence")
        check((x!=y)==(t in VISIBLE),"Unexpected changed picture "+str(t))
        if t not in VISIBLE:
            continue
        count+=1
        hashes.update(t.to_bytes(4,"little")+x+y)
        start=VISIBLE[t]
        check(paint(x,SLOTS[start],half=SLOTS[start]==3 and t==start+9)==y,"Changed lettering or unrelated graphics at "+str(t))
        if t==start+20 or t==66281:
            name="strike.png"if t==66281 else f"{t}.png"
            with tempfile.TemporaryDirectory()as tmp:
                for d,raw in zip(pair,(x,y)):
                    p=Path(tmp)/name
                    q.n.z.gate.a.CORE.png(p,raw,256,224,512,2)
                    if write and name!="strike.png":
                        (d/name).write_bytes(p.read_bytes())
                    check(p.read_bytes()==(d/name).read_bytes(),"Stale speech picture")
    check(count==428 and hashes.hexdigest()==VIDEO,"Different speech pictures")
    return hashes.hexdigest()


def verify(root,control,trial,*,write=False):
    import json
    pair=[root/side for side in SIDES]
    for d,image in zip(pair,pair_images(control,trial)):
        check((d/"sha256.txt").read_text().strip()==r.sha(image),"Stale image")
    rows,changed=field(pair)
    turns=_phase(pair)
    memory=_memory(pair,rows,changed)
    if r.sha(control)==BASE:
        check(memory==MEMORY,"Standalone memory proof changed")
    video=_pictures(pair,write)
    result=dict(control=r.sha(control),trial=r.sha(trial),field=len(rows),battle=turns,temporary=len(changed),
                samples=len(STEPS),pictures=len(VISIBLE),casts=len(START),memory=memory,delta=DELTA,video=video,
                margins=[list(margins(i))for i in range(len(META))])
    if write:
        gallery(root)
        (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def field(pair):
    from itertools import zip_longest
    import json
    info=json.loads(q.a.SAME(pair,"core.json"))
    check(info["frames"]==76480 and len(info["captures"])==54 and
          info["captures"]["66281"]=="strike","Changed palace route")
    for name in info["captures"].values():
        if name!="strike":  # Covered pixel for pixel in _pictures.
            q.a.SAME(pair,name+".png")
    for file in ("trace.tsv","battle.tsv","entry.bin","address.bin","points.tsv"):
        q.a.SAME(pair,file)
    rows={}
    with (pair[0]/"field.tsv").open()as old,(pair[1]/"field.tsv").open()as new:
        for t,(v,w)in enumerate(zip_longest(old,new),51629):
            x,y=v.split(),w.split()
            check(len(x)==len(y)==14 and int(x[0])==t and x[:12]==y[:12]and x[-1]==y[-1],
                  f"Changed palace route, party, control or position at {t}")
            rows[t]=x[12],y[12]
    check(t==76479,"Incomplete palace route")
    return rows,{t for t,(x,y)in rows.items()if x!=y}


def gallery(root):
    from base64 import b64encode
    html="""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Loanne · Three spoken skills</title>
<style>
body{max-width:1090px;margin:3% auto;background:#11202a;color:#e9f2ed;font:17px/1.45 system-ui;padding:1rem}
h1,h2{color:#ffd187}h2{margin-top:2rem}p,figcaption{color:#bfd1d6}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0}
img{image-rendering:pixelated;display:block;width:100%;margin-top:.6rem}
@media(max-width:620px){section{grid-template-columns:1fr}}
</style><h1>Khalid’s battles in Loanne</h1>
<p>Controller input from reset on Snes9x. Each pair shows the same frame.
Only the lettering and the exclamation mark change. All three Steam names use Bold
with three clear pixels before the mark. The margins include the mark and exclude the curved ends.</p>"""
    for index in (0,3,1,2):
        entry=META[index]
        label=entry[4]
        left,right=margins(index)
        ticks=sorted(t+20 for t,k in SLOTS.items()if k==index)
        label_jp=JAPANESE[index%3]
        scene="Street" if index==0 else "Palace"
        actor={0x153d:"Khalid",0x154c:"Mikhail",0x155b:"Katarina"}[entry[1]]
        html+=f"""<h2>{scene} · {actor} · {label}!</h2>
<p>Steam skill {entry[5]} · Frame {ticks[0]:,} · {left} px left / {right} px right · 3 px before !</p><section>"""
        for side,text in zip(SIDES,(label_jp+"！",label+"!")):
            data=b64encode((root/side/f"{ticks[0]}.png").read_bytes()).decode()
            html+=f'<figure><figcaption>{text}</figcaption><img alt="{text}" src="data:image/png;base64,{data}"></figure>'
        html+="</section>"
        if len(ticks)>1:
            html+="<p>Also checked at frames "+", ".join(f"{t:,}"for t in ticks[1:])+".</p>"
    (root/"index.html").write_text(html+"</html>",encoding="utf-8")


def palace(root,combat,control,trial,*,proof=None):
    """Bind the campaign to its two independently recorded action controls."""
    import json
    if proof is None:
        proof=verify(combat,control,trial)
    check(proof==json.loads((combat/"results.json").read_text())and
          (proof["control"],proof["trial"],proof["video"],proof["delta"])==
          (r.sha(control),r.sha(trial),VIDEO,DELTA),"Wrong palace comparison")
    changed=set()
    for recording,ref,pin,digest in ((combat/"control",s.FINAL/"palace/trial",BASE,r.sha(control)),
                                     (combat/"trial",root/"palace/trial",r.sha(trial),r.sha(trial))):
        check((recording/"sha256.txt").read_text().strip()==digest and
              (ref/"sha256.txt").read_text().strip()==pin,"Stale campaign cartridge")
        files={f.name for f in ref.iterdir()if f.suffix in (".png",".tsv",".bin",".json",".z")}
        check(len(files)==63 and {"strike.png","boss.tsv","boss.z","field.tsv"}<=files,
              "Missing campaign records")
        for name in files:
            data=q.a.SAME((recording,ref),name)
            if data!=(combat/"control"/name).read_bytes():
                changed.add(name)
    check(changed=={"strike.png","boss.tsv","boss.z","field.tsv"},"Unrelated campaign changes")
    return sorted(changed)


SPELLS=("aa","c0","c1","assisted/cb")


def spell_replay(root=STUDY):
    from . import chestnut_spells as c
    image=apply(parent())
    selected=[job for job in c.jobs()if job[0]in SPELLS]
    with patch.object(c,"jobs",return_value=selected):
        c.capture(root/"spells",image,candidate=SHA,workers=1)


def spell_check(root=STUDY):
    from . import chestnut_spells as c
    folder=root/"spells"
    check(r.sha((folder/"test.sfc").read_bytes())==SHA,"Stale Dill spell trial")
    info={}
    with patch.object(c,"PARENT",BASE),patch.object(c,"REFERENCE",s.FINAL/"spells"):
        for args in c.MATRIX.paths():
            if args[-1]in SPELLS:
                item=c.spell(folder,*args,candidate=SHA)
                check(item["cast"]and not item["shifts"],"Changed earlier spell")
                info[item["name"]]=item["frames"]
    check(len(info)==4,"Incomplete spell subset")
    return info


def reunion(root):
    """Cross-check both branches against the recorded street fight before the reunion."""
    from . import dill
    check(root in (dill.FIRST,dill.FINAL),"Unknown Dill trial")
    pins=(BASE,dill.SHA if root==dill.FINAL else dill.REJECTED)
    digests=("c48a905f6b191c57b630b3f886eb967aaaef2807fe8c2b2205272f8c41a6000c",
             "2659788c407ce7290a12c54c4bf1be1ef1252347b3cfab75a76f7d1ecdc54c77")
    rows=[]
    for folder,side,pin,digest in zip((s.FINAL,root),SIDES,pins,digests):
        recorded=folder/"routes/reunion/trial"
        focused=root/"combat"/side
        expected=(root/("no_battle.sfc" if side=="control" else "test.sfc")).read_bytes()
        data=(recorded/"field.tsv").read_bytes()
        check((recorded/"sha256.txt").read_text().strip()==pin and
              (focused/"sha256.txt").read_text().strip()==r.sha(expected) and
              r.sha(data)==digest and (focused/"field.tsv").read_bytes().startswith(data),
              "Changed street evidence")
        rows.append(data.splitlines())
    check(len(rows[0])==len(rows[1])==11734,"Incomplete reunion")
    differences=[]
    for i,(x,y) in enumerate(zip(*rows),51629):
        if x!=y:
            a1,b1=x.split(),y.split()
            check(len(a1)==len(b1)==14 and int(a1[0])==i and a1[:12]==b1[:12] and a1[13]==b1[13],
                  "Unexpected street state")
            differences.append(i)
    check(differences==list(range(59460,59897)),"Wrong Demilune timing")
    return len(differences)
