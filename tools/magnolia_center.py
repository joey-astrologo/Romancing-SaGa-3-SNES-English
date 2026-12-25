"""Private 10-pixel threshold trial for the 42 protected Magnolia announcements."""
from . import magnolia_slots_matrix as matrix, magnolia_slots as m
from .remaster import check

r=m.r
ROOT=m.ROOT/"center"
BASE=matrix.SHA
CONTROL=matrix.ROOT/"trial"
CART=CONTROL/"test.sfc"
FIRST=0x5bf540
STEP=196
MARK=(3,4,5,6,7,8,9,11,12)
# Existing strip, first x, stride, first copy instruction, previous and approved mark.
LABELS={
    0xaa:(0x5b5e80,128,192,0x5b595f,218,211),
    0xac:(0x5ba880,112,240,0x5ba0a3,218,212),
    0xad:(0x5b80c0,128,208,0x5b7b64,218,225),
    0xb1:(0x5b6000,128,192,0x5b5975,218,209),
    0xb3:(0x5bbe40,112,240,0x5ba21d,218,211),
    0xb6:(0x5bc220,112,240,0x5ba25c,218,202),
    0xb7:(0x5b90e0,128,176,0x5b7c9f,204,196),
    0xb8:(0x5bc600,112,240,0x5ba29b,218,204),
    0xba:(0x5b7740,136,144,0x5b655f,204,197),
    0xbb:(0x5b6b00,128,192,0x5b6463,218,211),
    0xc2:(0x5bc9e0,112,240,0x5ba2da,218,207),
    0xc4:(0x5bcdc0,112,240,0x5ba319,218,203),
    0xc8:(0x5bd1a0,112,240,0x5ba358,218,198),
    0xd3:(0x5bb160,112,256,0x5ba121,232,220),
}


def selection(rows):
    return {k:e["mark"]+(e["right"]-e["left"])//2 for k,e in rows.items()
            if abs(e["right"]-e["left"])>=10}


def entry(k):
    return FIRST+STEP*list(LABELS).index(k)


def at(x,y,stride):
    return y//8*stride+x//8*16+2*(y%8)


def strip(k,name,mark,*,punctuation=False):
    _,first,n,*_=LABELS[k]
    ink=m.magic.a.letters(name)
    dx=mark-4-max(x for x,y in ink)
    points={(x+dx,y)for x,y in ink}
    if punctuation:
        points.update((mark,y)for y in MARK)
    pixels=bytearray(b"\0\xff"*n)
    for x,y in points:
        x-=first
        check(0<=x<n//2 and 0<=y<16,"Clipped title")
        p=at(x,y,n)
        bit=128>>(x%8)
        pixels[p]|=bit
        pixels[p+1]^=bit
    return bytes(pixels)


def tail(image,k,name):
    """Use Holly's two-stack-return guard and inlined, relocated native mark call."""
    _,first,n,_,old,new=LABELS[k]
    head=image[0x5bd940:0x5bd962]
    check(head==bytes.fromhex("a306c97fe5d018a308c9d91dd011a30ac9ccc2d00aa9d97f8308a9d95b830a4cc259"),
          "Unexpected nested return")
    target=entry(k)+len(head)-1
    head=head[:23]+bytes([target&255])+head[24:27]+bytes([(target>>8)&255])+head[28:]
    native=image[0x2cc1e:0x2cc22]+image[0x20707:0x20726]+image[0x2cc25:0x2cc37]
    check(native==image[0x5bd980:0x5bd9b5],"Changed native mark")
    # PHP / REP #$20 / PHA. Repaint the two affected tile columns, preserving
    # lettering under both positions. The rightward move crosses the final s.
    code=bytearray(head+native+bytes.fromhex("08c22048"))
    final=strip(k,name,new,punctuation=True)
    writes={}
    for mark in (old,new):
        for y in MARK:
            p=at(mark-first,y,n)
            writes.setdefault(final[p:p+2],[]).append(0x7ea800+at(mark,y,512))
    for word,addresses in writes.items():
        code+=b"\xa9"+word                            # LDA #word
        for address in addresses:
            code+=b"\x8f"+address.to_bytes(3,"little") # STA long
    code+=bytes.fromhex("68285c37ccc2")                # PLA / PLP / JML
    check(len(code)<=STEP,"Overlapping routines")
    return bytes(code)


def jump(k):
    return b"\x4c"+(entry(k)&65535).to_bytes(2,"little")


def edits(image):
    check(r.sha(image)==BASE,"Expected protected slot build")
    check(image[FIRST:0x5c0000]==image[FIRST-0x400000:0x1c0000] and
          FIRST+STEP*len(LABELS)<=0x5c0000,"Occupied upper mirror")
    names=matrix.sw.SOURCE.names(matrix.sw.SOURCE.CART.read_bytes())
    check(image[0x5b5989:0x5b598f]==bytes.fromhex("c67ec67e8033") and
          image[0x5b59d0:0x5b59dd]==bytes(13),"Changed wind spell exits")
    # Wind Dart and Air Slash share the final transfer exit. Repeat the
    # original FD source pointer test and dispatch on the existing path.
    changes=[(0x5b598d,b"\x80\x41"),
             (0x5b59d0,bytes.fromhex("a5aac9642ed003")+jump(0xaa)+jump(0xb1))]
    for k,(src,x,n,pc,old,new)in LABELS.items():
        name=names[k]["name"]
        check(image[src:src+2*n]==strip(k,name,old) and
              image[pc:pc+4]==b"\xbf"+src.to_bytes(3,"little"),f"Unexpected strip {k:02X}")
        changes.extend([(src,strip(k,name,new)),(entry(k),tail(image,k,name))])
        if k not in (0xaa,0xb1):
            exit_pc=pc+(20 if k==0xba else 24)
            check(image[exit_pc:exit_pc+3]==bytes.fromhex("4cc259"),f"Unexpected exit {k:02X}")
            changes.append((exit_pc,jump(k)))
    return sorted(changes)


def apply(image):
    return m.yew.join(image,image,edits(image))


SHA="0536c02479e6b7963f48f6f4a0c1d969d21df6b23f41dea6d0c4c029d575db22"


def jobs():
    return [(path,int(path[-2:],16))for side,path,_ in matrix.sw.jobs()
            if side=="trial" and int(path[-2:],16)in LABELS]


def capture(folder=ROOT,workers=3):
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    check(1<=workers<=3,"Unexpected concurrency")
    base=CART.read_bytes()
    trial=apply(base)
    check(r.sha(trial)==SHA,"Unexpected trial")
    todo=[]
    for side,image in (("control",base),("trial",trial)):
        d=folder/side
        d.mkdir(parents=True)
        (d/"test.sfc").write_bytes(image)
        shutil.copyfile(CONTROL/"start.mss",d/"start.mss")
        todo.extend((d/path,image)for path,k in jobs())
    def record(pair):
        matrix.sw.h.levels.costs.spell_menu.capture(*pair,script="magnolia_center.lua")
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(record,todo[::-1]))


def geometry(left,right,k,name):
    original,shifted=[m.measure(d/"speech.png",name)for d in (left,right)]
    old,new=LABELS[k][-2:]
    check(original["mark"]==old and shifted["mark"]==new and selection({k:original})=={k:new}
          and 0<=shifted["right"]-shifted["left"]<=1,"Unexpected margin")
    start,end=original["start"],original["end"]
    check(start==shifted["start"] and end==shifted["end"],"Changed paper")
    a,b=[m.art.picture(d/"speech.png")for d in (left,right)]
    # Match the unscaled RGB frame, including the scene outside the paper.
    for y in range(a.height):
        for x in range(a.width):
            src=x
            if 151<=y<167 and start<=x<=end:
                src-=new-old
                if not start<=src<=end:
                    check(b.getpixel((x,y))==(123,107,90),"Unexpected paper color")
                    continue
            check(a.getpixel((src,y))==b.getpixel((x,y)),"Changed exterior or announcement pixels")
    return dict(before=[original["left"],original["right"]],after=[shifted["left"],shifted["right"]],
                shift=new-old)


def stage(left,right,k,name):
    traces=[[s.split()for s in (p/"route.tsv").read_text().splitlines()]for p in (left,right)]
    a,b=traces
    check([q[1]for q in a]==["C2CC1E","C2CC37"] and
          [q[1]for q in b]==[f"{entry(k):06X}",f"{entry(k)+34:06X}","C2CC37"] and
          b[0][2]=="1F5D" and b[0][6:9]==["E57F","1DD9","C2CC"],"Wrong stack guard")
    tick=int(a[0][0])
    check([int(q[0])for q in a+b]==[tick,tick+(k==0xba),tick,tick,tick+(k==0xba)] and
          all(x[2:9]==y[2:9] for x,y in zip(a,b[1:])),"Different return frame or CPU state")
    prefix=f"{tick}-"if k in (0xaa,0xb1)else ""
    _,x,n,_,old,new=LABELS[k]
    for pc,punct in (("C2CC1E",False),("C2CC37",True)):
        data=[(d/(prefix+pc+".bin")).read_bytes()for d in (left,right)]
        expected=bytearray(data[0])
        for raw,mark in zip(data,(old,new)):
            mask=strip(k,name,mark,punctuation=punct)
            for row in (0,1):
                p=0x2800+512*row+2*x
                check(raw[p:p+n]==mask[n*row:n*(row+1)],f"Unexpected strip {pc} {name}")
                expected[p:p+n]=raw[p:p+n]
        check(len(data[1])==12288 and expected==data[1],"Outside speech transfer")
    return dict(frame=tick,clock_delta=[int(v[9])-int(u[9])for u,v in zip(a,b[1:])],
                scanlines=[[int(u[10]),int(v[10])]for u,v in zip(a,b[1:])])


def layers(left,right,cast):
    n=0x5000+544+512
    a,b=[(d/"layer.bin").read_bytes()for d in (left,right)]
    expected=bytearray(a)
    check(len(a)==len(b)==n*(27+18*cast),"Unexpected video length")
    if cast:
        old,new=[(d/"C2CC37.bin").read_bytes()[0x2800:0x2c00]for d in (left,right)]
        for sample in range(31+int(left.name=="ba"),45):
            p=n*sample+0x3600
            check(a[p:p+1024]==old,"Changed control upload")
            expected[p:p+1024]=new
    check(expected==b,"Changed upload frame, sprite, palette or VRAM")
    return len(a)//n


def compare(folder,path,k):
    left,right=[folder/side/path for side in ("control","trial")]
    prior=CONTROL/path
    for d,sha in ((prior,BASE),(left,BASE),(right,SHA)):
        matrix.sw.captured(d,sha)
    def files(d):
        return {p.name for p in d.iterdir()if p.suffix in (".bin",".tsv")}
    corpus=files(left)
    check(corpus==files(right) and files(prior)<=corpus,"Different probe files")
    for f in files(prior):
        check((prior/f).read_bytes()==(left/f).read_bytes(),"Control mismatch "+path+"/"+f)
    action=k in (0xaa,0xb1)
    cast=(left/"speech.png").exists()
    check(cast==(right/"speech.png").exists(),"Missing speech frame")
    for f in corpus:
        if f in ("route.tsv","layer.bin","light.tsv","clocks.tsv")or (
                cast and f.endswith(("C2CC1E.bin","C2CC37.bin"))):
            continue
        check((left/f).read_bytes()==(right/f).read_bytes(),"Changed state "+path+"/"+f)
    raw=(right/("battle.bin"if action else "frames.bin")).read_bytes()
    stride=2306 if action else 1282
    check(raw and len(raw)%stride==0,"Invalid state record")
    timings=matrix.timing(left,right)
    light=timings.pop("light.tsv",[])
    check(set(timings)<=({"clocks.tsv"} if action else set()) and
          all(c[1]in ("C2CC1E","C2CC37")for c in timings.get("clocks.tsv",[])),"Changed command timings")
    if action:
        name,width=matrix.sw.wide.a.ROWS[k][2:4]
        matrix.sw.wide.a.command(*(m.art.picture(p/"command.png")for p in (left,right)),name,width)
    else:
        name,width,cost=matrix.sw.SPELLS[k]
        start=matrix.sw.wide.parent.short.yew.MP[path.split("/")[0]]
        matrix.sw.wide._picture(left,right,name,width,start>=cost,False)
    info=dict(path=path,slot=f"{k:02X}",name=name,cast=cast,frames=len(raw)//stride,
              video=0 if action else layers(left,right,cast),blank_changes=len(light),
              max_blank=max([abs(v[1])for v in light]+[0]))
    if cast:
        info.update(stage(left,right,k,name),**geometry(left,right,k,name))
    else:
        check(not (right/"route.tsv").read_bytes() and not light,"Inactive title redirect")
    return info


RESULT="e566a6a10f47fa1c37576d547b0be6afa66412fa1ed7206c97092e1e62996418"


def verify(folder=ROOT):
    import json
    base,image=[(folder/side/"test.sfc").read_bytes()for side in ("control","trial")]
    check(image==apply(base) and r.sha(image)==SHA,"Wrong trial")
    for side in ("control","trial"):
        matrix.sw._match(folder/side,CONTROL,["start.mss"])
    audit=m.audit()
    check(selection(audit)=={k:v[-1]for k,v in LABELS.items()},"Changed threshold")
    rows=[compare(folder,*job)for job in jobs()]
    check({int(v["slot"],16) for v in rows if v["cast"]}==set(LABELS),"Absent cast")
    check(r.sha(json.dumps(rows,sort_keys=True).encode())==RESULT,"Unreviewed timing or geometry")
    summary=dict(comparisons=len(rows),distinct=len(LABELS),casts=sum(v["cast"]for v in rows),
                 frames=sum(v["frames"]for v in rows),video=sum(v["video"]for v in rows),
                 blank_changes=sum(v["blank_changes"]for v in rows),
                 max_blank=max(v["max_blank"]for v in rows),
                 max_delay=max(v["clock_delta"][-1]for v in rows if v["cast"]))
    skipped={f"{k:02X}":dict(name=v["name"],margins=[v["left"],v["right"]])
             for k,v in sorted(audit.items()) if k not in LABELS}
    return dict(parent=BASE,trial=SHA,summary=summary,cases=rows,retained=skipped)


def gallery(folder=ROOT):
    """Write a private side-by-side review from verified Mesen frames only."""
    import json
    from html import escape
    from base64 import b64encode
    data=verify(folder)
    rows=sorted((row for row in data["cases"]if row["cast"] and not row["path"].startswith("list/")),
                key=lambda row:(-abs(row["shift"]),row["name"]))
    check(len(rows)==len(LABELS),"Missing comparison")
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>14 centered spell announcements</title>
<style>
*{box-sizing:border-box}body{max-width:1200px;padding:22px;margin:auto;background:#121a23;color:#edeff2;font:16px/1.5 system-ui,sans-serif}
h1,h2{color:#ffdc95;line-height:1.2;margin:5px 0}p{max-width:890px}a{color:#95d9fb}
article,details{background:#1d2935;border-radius:10px;padding:18px;margin:16px 0;border:1px solid #405363}
h3{font-size:1.05rem;margin:8px 0}strong{color:#abe6c4}small{color:#b2c8d9}figure{margin:0}
svg,img{display:block;image-rendering:pixelated;width:100%;margin:8px 0;border-radius:4px}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}summary{cursor:pointer}
ul{columns:2}nav{line-height:2}nav a{white-space:nowrap;margin-right:1em}
@media(max-width:680px){section{grid-template-columns:1fr}ul{columns:1}body{padding:8px}h1{font-size:1.6rem}}
</style><h1>14 centered spell announcements</h1>
<p>These are real Mesen captures from two private builds. Each pair shows Thomas using the same spell on the same frame. The close-up and full view use the same capture. Open either full view for the original image.</p>
<p>Only the 14 spells with margins differing by at least ten pixels moved. Each keeps <strong>three clear pixels before !</strong>. Any odd pixel goes on the right. Counts use the flat part of the paper, excluding its rounded edges.</p>
<p>The test supplies spells temporarily in battle. Some casts also use boosted MP and enemy HP. The 38 matched runs include 19 successful casts. <a href="results.json">Recorded checks</a></p>''']
    out.append("<nav>"+"".join(f'<a href="#s{v["slot"]}">{escape(v["name"])}</a>'for v in rows)+"</nav>")
    for row in rows:
        name=escape(row["name"])
        distance=abs(row["shift"])
        direction="right"if row["shift"]>0 else "left"
        out.append(f'<article id="s{row["slot"]}"><h2>{name}</h2><small>{row["slot"]} · {distance} pixels {direction} · Frame {row["frame"]+18}</small><section>')
        for title,side,edge in (("A · Before","control","before"),("B · Centered","trial","after")):
            left,right=row[edge]
            path=f'{side}/{row["path"]}/speech.png'
            encoded=b64encode((folder/path).read_bytes()).decode("ascii")
            out.append(f'''<figure><h3>{title} · {left} left / {right} right</h3>
<svg viewBox="74 142 182 34" role="img" aria-label="{title}, enlarged {name}">
<image width="256" height="224" href="data:image/png;base64,{encoded}"/></svg>
<a href="{path}"><img loading="lazy" src="{path}" alt="{title}, {name}"/></a></figure>''')
        out.append("</section></article>")
    out.append('<details><summary>28 unchanged titles, including Sunshine</summary><p>Measured left and right margins in the parent build. These names stay below the ten-pixel threshold.</p><ul>')
    for v in sorted(data["retained"].values(),key=lambda v:v["name"]):
        left,right=v["margins"]
        out.append(f'<li>{escape(v["name"])} · {left} / {right}</li>')
    out.append('</ul></details></html>')
    (folder/"index.html").write_text("\n".join(out))
    (folder/"results.json").write_text(json.dumps(data,indent=2)+"\n")
    return data["summary"]
