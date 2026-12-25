"""Three action panels triggered by defending in Julian's opening forest."""
from . import battle_shortcuts as shortcuts, action_birch as birch
from .remaster import check

r=shortcuts.r
ROOT=r.WORK/"battle-response"
CART=shortcuts.PAIR/"trial/test.sfc"
BASE=shortcuts.SHA


def record(folder,image):
    import shutil
    folder.mkdir(parents=True)
    (folder/"test.sfc").write_bytes(image)
    shutil.copyfile(shortcuts.center.CONTROL/"start.mss",folder/"start.mss")
    shortcuts.spell_menu.capture(folder/"defend",image,script="battle_response.lua",last=13300,tavern_hold=5850)

CODE=0x5e6200
EXIT=0x3a5e47
PAIR=ROOT/"proof"
META={0x3792:(0x1597,6,104),0x3864:(0x15a6,7,104),0x2cde:(0x156a,5,80)}


def layout(name,width):
    points=birch.latin.compose(name,birch.batch.FONT)[0]
    left=2+min(x for x,_ in points)
    right=width-1-max(x for x,_ in points)
    shift=(right-left)//2 if abs(left-right)>=10 else 0
    ink={(x+shift,y)for x,y in points}
    return (left+shift,right-shift),ink


def strip(ptr):
    name=shortcuts.FOLLOW[ptr][-1]
    width=META[ptr][2]
    _,ink=layout(name,width)
    outline={(x+i,y+j) for x,y in ink for i,j in ((0,1),(0,-1),(1,0),(-1,0))}
    check(all(0<=x<width and 0<=y<16 for x,y in outline),"Clipped action")
    output=bytearray()
    for row in range(2):
        data=bytearray(width*2)
        for y in range(8):
            for x in range(width):
                point=x,row*8+y
                value=1 if point in ink else 3 if point in outline else 2*((x+y)&1)
                off=x//8*16+y*2
                data[off]|=(value&1)<<(7-x%8)
                data[off+1]|=(value>>1)<<(7-x%8)
        output+=bytes.fromhex("fc85fc86")*4+data
        if ptr==0x3792:
            output+=bytes.fromhex("fc84")*8
    return bytes(output)


def edits(image):
    from contextlib import closing
    import sqlite3
    check(r.sha(image)==BASE,"Expected shortcut trial")
    check(image[CODE:CODE+1536]==image[0x1e6200:0x1e6800],"Occupied action mirror")
    check(image[EXIT-1:EXIT+4]==bytes.fromhex("285cdaaafe")and
          image[0x2f2f40:0x2f2fc0]==birch.TOP and image[0x2f4800:0x2f4880]==birch.BOTTOM,
          "Changed action exit or frame")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True))as db:
        for ptr,(cat,k,ja,en)in shortcuts.FOLLOW.items():
            pos=0x3d0000+ptr
            row=db.execute("SELECT offset,raw,decoded,archive_ja,archive_en FROM slots "
                           "WHERE category=? AND slot=?",(cat,k)).fetchone()
            check(row==(pos,image[pos:pos+10],ja,ja,en),"Changed action record")
    code=birch.name_entry.assemble("battle_response")
    rows=[strip(ptr)for ptr in META]
    check(len(code)<=256 and [len(q)for q in rows]==[480,448,352],"Action span mismatch")
    return [(EXIT,bytes.fromhex("5c00625e")),(CODE,code),(CODE+256,b"".join(rows))]


def apply(image):
    return shortcuts.center.m.yew.join(image,image,edits(image))


SHA="a141098194fa1bdc44cd1c4a44a64851d2057573ea54be6f6d9b92b20d7d345e"
INTERRUPTS=(("feaeb7","feaea7"),("feaef7","feaedf"),("feb3bb","feb3ab"))
STATE="aa40af8100e3def3f4d30e55dcfef820291470f4f2b40ea3d0bb813924e497a1"
VIDEO=0x5000+544+512


def join(parent):
    source=CART.read_bytes()
    check(parent[CODE:CODE+1536]==parent[0x1e6200:0x1e6800]and
          parent[EXIT-39:EXIT+48]==source[EXIT-39:EXIT+48]and
          parent[0x2f2f40:0x2f2fc0]==birch.TOP and parent[0x2f4800:0x2f4880]==birch.BOTTOM,
          "Changed action dispatch, storage or border")
    for addr,size in ((0x2cc76,48),(0x3eaada,106),*((0x3d0000+k,10)for k in META)):
        check(parent[addr:addr+size]==source[addr:addr+size],"Changed native action or name")
    return shortcuts.center.m.yew.join(parent,source,edits(source))


def replay(folder,base,image):
    check(image==join(base),"Unexpected overlay")
    for side,cart in (("control",base),("trial",image)):
        record(folder/side,cart)


TIMED="71da7c3866f34a780a213aad2d7af9b98bf5a801260eb83147f97b2c1bfff428"
WIND="a3c5e3d9cc576b31c8566a8c5ffa6bdb221db7afdd333718345450d84cfd803a"
GATE="ab737b8036d33a8e206a87a1de3a90644c030bd69e06dfb83bc0f5e89afbb178"
WIND_INTERRUPTS=(("feaeb7","feadf4"),("feaef7","feaeab"),("feb3bb","feb3b0"))
TIME_INTERRUPTS=(("feaeb7","feadf4"),("feaef7","feaeb1"),("feb3bb","feb3b0"))
GUARD_INTERRUPTS=(("feaeb7","feaea7"),("feaef7","feaedc"),("feb3bb","feb3b0"))


def _stage(left,right,i,ptr,interrupts=INTERRUPTS):
    before,after=(f"{i}-C2CC78",f"{i}-C2CC7C")
    check((left/(before+".bin")).read_bytes()==(right/(before+".bin")).read_bytes()and
          (left/(before+".dp")).read_bytes()==(right/(before+".dp")).read_bytes(),
          "Changed native preparation")
    dp=[(d/(after+".dp")).read_bytes()for d in (left,right)]
    check(len(dp[0])==len(dp[1])==256 and dp[0][:250]+dp[0][253:]==dp[1][:250]+dp[1][253:]and
          tuple(raw[250:253][::-1].hex()for raw in dp)==interrupts[i-1],"Unexpected interrupt return")
    staged=[(d/(after+".bin")).read_bytes()for d in (left,right)]
    original=(left/(before+".bin")).read_bytes()
    expected=bytearray(original)
    data=strip(ptr)
    half=len(data)//2
    for j in (0,1):
        p=0x430+512*j
        expected[p:p+half]=data[j*half:(j+1)*half]
    if i==1:
        expected[0x2f0:0x320]=birch.TOP[-48:]
        expected[0x8f0:0x920]=birch.BOTTOM[-48:]
    check(expected==staged[1]and len(expected)==12288,"Changed staging or frame")
    for pos,d in enumerate((left,right)):
        check((d/f"{i}-C2CCA4.bin").read_bytes()==staged[pos],"Late change before return")
    return [raw[0x200:0xa00]for raw in staged]


def _scene(left,right,i,ptr):
    actor,cells,width=META[ptr]
    name=shortcuts.FOLLOW[ptr][-1]
    margins,ink=layout(name,width)
    x0=168 if actor==0x156a else 32
    old,new=[shortcuts.center.m.art.picture(d/f"{90+i}.png")for d in (left,right)]
    check(old.size==new.size==(256,224),"Wrong screenshot size")
    outline={(x+a,y+b)for x,y in ink for a,b in ((0,-1),(0,1),(-1,0),(1,0))}-ink
    for tone,expected in ((222,ink),(24,outline)):
        found={(x-x0,y-7)for x in range(x0-2,x0+width)for y in range(7,23)
               if new.getpixel((x,y))==(tone,)*3}
        check(found==expected,"Wrong ink or outline for "+name)
    bounds=shortcuts.center.m.art.ImageChops.difference(old,new).getbbox()
    check(bounds and x0-2<=bounds[0]<bounds[2]<=x0+width+6 and
          3<=bounds[1]<bounds[3]<=27,"Changed battlefield or actor label")
    return dict(name=name,cells=cells,source=f"FD{ptr:04X}",actor=f"{actor:04X}",
                margins=list(margins),ink=len(ink),width=width)


def _video(left,right,rows,interrupts=INTERRUPTS):
    check((left/"ppu.tsv").read_bytes()==(right/"ppu.tsv").read_bytes(),"Changed PPU")
    ticks=[int(q.split()[0])for q in (left/"ppu.tsv").read_text().splitlines()]
    check(ticks==[t+j for t in (10684,10851,11324)for j in range(1,48)],"Changed samples")
    a,b=[(d/"turn.bin").read_bytes()for d in (left,right)]
    check(len(a)==len(b)==141*VIDEO,"Incomplete video")
    expected=bytearray(a)
    for i,ptr in enumerate(META,1):
        x,y=_stage(left,right,i,ptr,interrupts)
        for frame in range(3,38):
            p=VIDEO*((i-1)*47+frame)+0x1000
            check(a[p:p+2048]==x,"Wrong native action transfer")
            expected[p:p+2048]=y
        rows[i-1]["visible"]=[ticks[(i-1)*47+f]for f in (3,37)]
    check(expected==b,"Changed palette, sprite or upload")
    blank=[(d/"blank.tsv").read_text().splitlines()for d in (left,right)]
    check(len(blank[0])==len(blank[1])==270,"Incomplete blanking")
    deltas=[]
    for x,y in zip(*blank):
        a,b=x.split(),y.split()
        check(a[:4]+a[5:]==b[:4]+b[5:] and 225<=int(a[3])<=261,"Changed unblank")
        deltas.append(int(b[4])-int(a[4]))
    return dict(video_samples=len(ticks),writes=len(deltas),changed=sum(v!=0 for v in deltas),
                max_shift=max(abs(v)for v in deltas))


def verify(folder=PAIR,*,parent=BASE,candidate=SHA,split=False):
    base,image=[(folder/side/"test.sfc").read_bytes()for side in ("control","trial")]
    build=split_builder(candidate) if split else join
    check(r.sha(base)==parent and r.sha(image)==candidate and image==build(base),"Unexpected cartridge")
    for side in ("control","trial"):
        check((folder/side/"start.mss").read_bytes()==(shortcuts.center.CONTROL/"start.mss").read_bytes(),
              "Changed checkpoint")
    left,right=[folder/side/"defend"for side in ("control","trial")]
    prior=shortcuts.compare(folder,"defend",parent=parent,candidate=candidate)
    raw=(left/"state.bin").read_bytes()
    check(len(raw)==2308*2800 and r.sha(raw)==STATE,"Different outcome")
    check((left/"draw.tsv").read_bytes()==(right/"draw.tsv").read_bytes()and
          "11915 C2E09C "in (left/"draw.tsv").read_text(),"Changed turn or reward timing")
    a,b=[list(map(str.split,(d/"turn.tsv").read_text().splitlines()))for d in (left,right)]
    check(len(a)==len(b)==9 and [q[:-2]for q in a]==[q[:-2]for q in b],"Changed turn registers")
    rows=[]
    for j,(ptr,(owner,cells,_))in enumerate(META.items()):
        control,trial=a[3*j:3*j+3],b[3*j:3*j+3]
        first=control[0]
        check([q[1]for q in control]==["C2CC78","C2CC7C","C2CCA4"] and
              first[2:6]==[f"FD{ptr:04X}","0105",f"{cells:04X}",f"{owner:04X}"] and
              int(first[0])==(10684,10851,11324)[j],"Unexpected action")
        row=_scene(left,right,j+1,ptr)
        row.update(frame=int(first[0]),return_frame=int(control[1][0]),
                   clocks=int(trial[1][-2])-int(control[1][-2]),
                   scanline=[int(control[1][-1]),int(trial[1][-1])])
        rows.append(row)
    interrupts={wind:WIND_INTERRUPTS,timed:TIME_INTERRUPTS,guarded:GUARD_INTERRUPTS,join:INTERRUPTS}
    timing=_video(left,right,rows,interrupts[build])
    if build in (timed,wind):
        check(a[:6]==b[:6] and [row["clocks"]for row in rows]==[0,0,19994],
              "Unexpected action draw timing")
    return dict(parent=parent,candidate=candidate,rows=rows,timing=timing,defend=prior)


# Ordinary Squall plus alternate rows, the distinct spell version of Wind Dart,
# two centered actions at opposite extremes and a wide announcement.
SPELLS={"plain38":"magnolia_slots","sarah38":"magnolia_slots","wind":"magnolia_slots",
        "life":"magnolia_slots","aa":"magnolia_center","assisted/c8":"magnolia_center",
        "assisted/ad":"magnolia_center","assisted/b0":"laurel_wide"}


def record_spells(folder,image):
    for key,script in SPELLS.items():
        shortcuts.spell_menu.capture(folder/key,image,script=script+".lua",last=12601,tavern_hold=5850)


def record_shortcuts(folder,image):
    """Replay the other nine cases on the trial, sharing the Defend recording."""
    for case in shortcuts.CASES:
        if case!="defend":
            shortcuts.spell_menu.capture(folder/case,image,script="battle_shortcuts.lua",
                                         last=13300,tavern_hold=5850)


PHASE={
    "sarah38":"43f90acd0f151773a1a5a44b4b5f2c5b93e67c1324ebd9a4ec39e6fc3babeda8",
    "wind":"6b6555876638dbe9424690cd1817183014273fb7506d7d20e80cce6ac2c842d2",
    "life":"f4650e60a2a94cd44b099b1a064732f13757e4599fae61db519303703f3a1bd5",
    "assisted/c8":"3f6da06fb04b2f6fea7544626bb6c504a03ad1f6c919c17d51620eb5b17edd15",
}


def alignment(left,right,key):
    a,b=[(d/"light.tsv").read_text().splitlines()for d in (left,right)]
    check(len(a)==len(b)>0,"Changed brightness count")
    diff=[(u.split(),v.split())for u,v in zip(a,b)if u!=v]
    check(all(u[:4]+u[5:]==v[:4]+v[5:] and 225<=int(u[3])<=261 for u,v in diff),
          "Changed brightness timing or control")
    check(r.sha(repr(diff).encode())==PHASE[key],"Unexpected brightness phase")
    return dict(changes=len(diff),maximum=max(abs(int(u[4])-int(v[4]))for u,v in diff))


def extras(folder=PAIR,*,parent=BASE,candidate=SHA,prior=shortcuts.PAIR/"trial"):
    """Compare state and rendering with the direct overlay parent."""
    sw=shortcuts.center.matrix.sw
    result={}
    for key in (*shortcuts.CASES,*SPELLS):
        before=prior/key if key in shortcuts.CASES else folder/"control"/key
        after=folder/"trial"/key
        sw.captured(before,parent)
        sw.captured(after,candidate)
        files=[p.name for p in before.iterdir()if p.suffix in (".tsv",".bin")]
        check(len(files)>1 and any(name in files for name in ("state.bin","frames.bin","battle.bin")),
              "Missing checks")
        phase=None
        if key in PHASE:
            phase=alignment(before,after,key)
            files.remove("light.tsv")
        check(all((before/name).read_bytes()==(after/name).read_bytes()for name in files),
              "Changed extra recording "+key)
        result[key]=dict(identical=len(files),blanking=phase)
    return result


def gallery(folder=PAIR,*,parent=BASE,candidate=SHA,additional=False,prior=shortcuts.PAIR/"trial",split=False):
    import json
    from base64 import b64encode
    report=verify(folder,parent=parent,candidate=candidate,split=split)
    if split:
        report["shortcuts"]=shortcut_checks(folder,parent=parent,candidate=candidate)
    if additional:
        report["extras"]=extras(folder,parent=parent,candidate=candidate,prior=prior)
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Three actions after Defend</title>
<style>
*{box-sizing:border-box}body{max-width:1170px;margin:auto;padding:18px;color:#e7eff5;background:#111921;font:16px/1.55 system-ui,sans-serif}
h1,h2,h3{color:#ffdb94;line-height:1.25;margin:5px 0}article{background:#1d2b39;padding:16px;border-radius:10px;margin:16px 0}
p{max-width:870px}section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
img,svg{display:block;image-rendering:pixelated;width:100%;margin:8px 0;border-radius:4px}
a{color:#a3dcff}small{color:#b1d5f2}strong{color:#a7e9ca}figure{margin:0}
@media(max-width:680px){section{grid-template-columns:1fr}body{padding:8px}h1{font-size:1.55rem}}
</style><h1>What happens when Thomas defends?</h1>
<p>Thomas chooses <strong>Defend</strong> with L and A. Lobo, Faye and Sarah then use these three actions in Julian’s opening fight. Both builds start at the same controller checkpoint, with unchanged party data and no forced actions.</p>
<p>These are paired Mesen screenshots. Click a full scene to open the original. Each top panel stays in video memory for the same 35 sampled frames. <a href="results.json">Frame and state checks</a></p>''']
    for index,(speaker,rec)in enumerate(zip(("Lobo","Faye","Sarah"),report["rows"])):
        title=rec["name"]
        left,right=rec["margins"]
        text=("The frame grows 16 pixels to fit the full name. The usual left alignment already meets the ten-pixel rule."
              if index==0 else "The name is centered inside the original frame.")
        start,end=rec["visible"]
        out.append(f'''<article><h2>{speaker} · {title}</h2>
<small>{rec["source"]} · Frames {start}–{end} · Screenshot {rec["frame"]+20}</small>
<p>{text} <strong>{left} left / {right} right</strong>, measured to the letter strokes.</p><section>''')
        for side,label in (("control","A · Previous build"),("trial","B · English trial")):
            path=f"{side}/defend/{91+index}.png"
            encoded=b64encode((folder/path).read_bytes()).decode("ascii")
            out.append(f'''<figure><h3>{label}</h3><svg viewBox="{112 if index==2 else 8} 0 144 32"
role="img" aria-label="{speaker} · {label}">
<image href="data:image/png;base64,{encoded}" width="256" height="224"/></svg>
<a href="{path}"><img src="{path}" alt="{label}, {title}"/></a></figure>''')
        out.append("</section></article>")
    out.append('''<p>Both opponents reach zero HP by the reward check on frame 11915. The two recordings match across 2,800 samples of battle, party, random cursor and encounter state. These labels are action panels. The spoken spell names and their punctuation use separate code.</p></html>''')
    if split:
        out[-1]=out[-1].removesuffix("</html>")
    if split and candidate==GATE:
        from . import battle_response_items
        report["wind"]=battle_response_items.wind(folder,parent=parent,candidate=candidate)
        out.append("""<article><h2>Wind Dart from the third enemy</h2>
<p>In the Faerie Stone test, the third enemy uses Wind Dart instead of the second. The command has the same 27 / 28 spacing. The separate name beneath the fairy remains Japanese in both captures.</p>
<small>Snes9x · Frame 11194 · Assisted equipment · 5,770 matched battle and field samples</small><section>""")
        for side,caption in (("control","Earlier action"),("trial","English action")):
            path=f"{side}/wind/wind.png"
            out.append(f'<figure><h3>{caption}</h3><a href="{path}"><img src="{path}" alt="{caption}"></a></figure>')
        out.append("</section></article>")
    if split:
        actors={"153D":"Khalid","154C":"Julian","155B":"Ellen","156A":"Sarah","1579":"Thomas"}
        out.append("""<h2>Shortcut checks</h2>
<p>All 49 shortcut and cancel commands match the earlier English build. These captures cover five characters and four command rows. The party test starts from power-on. The other nine resume ordinary controller checkpoints.</p>""")
        for key,case in report["shortcuts"]["cases"].items():
            out.append(f'<details><summary>{key.capitalize()} · {case["calls"]} draws · {case["frames"]:,} battle samples</summary><section>')
            for entry in case["entries"]:
                label=f'{actors[entry["actor"]]} · {entry["name"]} · Row {entry["row"]} · Frame {entry["frame"]}'
                path=f'trial/{key}/{entry["index"]:02d}.png'
                out.append(f'<figure><small>{label}</small><a href="{path}"><img loading="lazy" src="{path}" alt="{label}"></a></figure>')
            out.append("</section></details>")
        out.append("</html>")
    (folder/"index.html").write_text("\n".join(out))
    (folder/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


GUARDED="dd163f14b39aa0ef7a5f94f5eafe887dac4467b85f3e55e501c60ce3e23f62c5"
RESTORED="435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a"


def guarded(parent):
    """Split the native fallback without moving the earlier three labels."""
    full=join(parent)
    check(r.sha(parent[0x3a5b10:0x3a5e80])=="c4f8c5991be6b795e4880dc5caed501dadfe84ca1a5a779d8d486f4e0d26cf36"
          and parent[0x3a5e13:0x3a5e20]==bytes.fromhex("4c1c5c")+b"\xff"*10,"Changed preceding reader")
    check(r.rom_bytes()[0x3a5e16:0x3a5e80]==b"\xff"*106 and
          all((0xfa5e16+i).to_bytes(3,"little")not in parent for i in range(10)),"Unexpected FA reference")
    check(r.sha(parent[0x2d5e7d:0x2d5ec6])=="24343b3ffc2db68fc0d5c326f6964febf8f16f34e5e3c3a51ba25e8f97af752a"
          and r.sha(full[CODE:CODE+191])=="4435a895d066ac7b5c79ef01444b36e84822c5321ac58ae2bf9ceba80eb84406"
          and full[CODE+191:CODE+256]==parent[CODE+191:CODE+256],"Changed action readers")
    code=birch.name_entry.assemble("battle_response_guard")
    check(len(code)==164 and not any(code[100:128]+code[141:144]),"Unexpected guard size")
    patches=[(0x3a5e16,code[:100]),(CODE+192,code[128:141]),(CODE+208,code[144:])]
    return shortcuts.center.m.yew.join(full,full,patches)


def shortcut_checks(folder,*,parent=RESTORED,candidate=GUARDED):
    """Check ten identically localized menus around the three new actions."""
    counts={}
    for case in shortcuts.CASES:
        left,right=[folder/side/case for side in ("control","trial")]
        result,events=shortcuts.state(left,right,case,parent=parent,candidate=candidate)
        def menu_files(folder):
            return {p.name for p in folder.iterdir() if p.suffix in (".bin",".tsv",".srm",".dp")
                    and not (case=="defend" and ("-C2CC" in p.name or
                             p.name in ("turn.tsv","turn.bin","blank.tsv")))}
        names=menu_files(left)
        check(names==menu_files(right),"Different shortcut files")
        check({"state.bin","video.bin","draw.tsv","layer.tsv"}<=names,"Missing shortcut recordings")
        shortcuts.center.matrix.sw._match(left,right,sorted(names))
        check(len(events)%2==0 and (right/"video.bin").stat().st_size==len(events)*8*VIDEO,
              "Incomplete shortcut upload")
        entries=[]
        for i,(a,b) in enumerate(zip(events[::2],events[1::2]),1):
            name,row,*_=shortcuts.staged(left,right,i,a,b)
            shortcuts.visible(left,right,i,row,name,int(a[4],16)*16)
            entries.append(dict(index=i,row=row+1,name=name,actor=a[5],frame=int(a[0])+34))
        counts[case]=dict(frames=result["frames"],calls=len(events)//2,video=len(events)*8,
                          entries=entries)
    total={k:sum(v[k]for v in counts.values())for k in ("frames","calls","video")}
    check(total==dict(frames=9460,calls=49,video=784),"Wrong shortcut coverage")
    return dict(total=total,cases=counts)


def record_guarded(folder,base,image):
    """Record both sides and all ten shortcut paths, using two Mesen workers."""
    from concurrent.futures import ThreadPoolExecutor
    check(image==split_builder(r.sha(image))(base),"Mismatched guarded panel image")
    def side(job):
        path,cart=job
        record(path,cart)
        record_shortcuts(path,cart)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,[(folder/"control",base),(folder/"trial",image)]))


def timed(parent):
    """Replace one glyph of native setup on each enemy action before the copy."""
    trial=guarded(parent)
    extra=0x5e6b80
    check(trial[extra:0x5e7000]==trial[0x1e6b80:0x1e7000] and
          r.sha(trial[extra:0x5e7000])=="435da3f45fb6805fe930d8cb1bd5641aa0a2f88e2b7591f78c54dfac2df4c7c8",
          "Changed shortcut mirror")
    check(r.sha(trial[CODE:CODE+256])=="8a7783451e8011a0e093d4b8a82d671a015d1706c2d51a24d6424e3b6f9a601f"
          and trial[0x3d3792:0x3d3798]==bytes.fromhex("dfade58fe5dc")
          and trial[0x3d3864:0x3d386b]==bytes.fromhex("8483aed9d5e595"),"Changed glyph skip or guard")
    code=birch.name_entry.assemble("battle_response_time")
    check(len(code)==136 and trial[CODE+202:CODE+205]==bytes.fromhex("4c0162"),
          "Wrong timing loop or entry")
    return shortcuts.center.m.yew.join(trial,trial,[(CODE+202,bytes.fromhex("4c806b")),(extra,code)])


def wind(parent):
    """Allow the third enemy Wind Dart while restoring unmatched high-source timing."""
    trial=timed(parent)
    code=birch.name_entry.assemble("battle_response_time",defines=("THIRD",))
    check(len(code)==142 and r.sha(trial[0x5e6b80:0x5e7000])==
          "f8f984e2fad74da7080a053acf649461132de748ca6bffff6ffb47ccbc06122d","Changed wind reader")
    check(trial[CODE+120:CODE+137]==bytes.fromhex("e06438d021c9a615d0f0c00700d0eba2e0"),
          "Changed second Wind Dart guard")
    # The incoming guard already tested exactly 15A6 and 15B5. Accept
    # both through the copy routine with the same two-byte branch.
    return shortcuts.center.m.yew.join(trial,trial,[(CODE+128,b"\x90"),(0x5e6b80,code)])


def split_builder(candidate):
    return {TIMED:timed,WIND:wind,GATE:wind}.get(candidate,guarded)
