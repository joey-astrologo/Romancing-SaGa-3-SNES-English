"""Private reuse of the existing spell strips outside Thomas's first row."""
from . import combat_art as art, larch_magic as magic, yew
from .remaster import check

r=art.r
ROOT=r.WORK/"magnolia_slots"
CART=r.WORK/"magnolia/test.sfc"
BASE="26137bdabfa5645056d4bd136f07f16962dfa60d7e075fe9a99143f048318e2e"
HOOKS=(
    (0x5b500e,"d020","d028"),(0x5b5038,"000000","4c40f0"),
    (0x5b581c,"d0f1","d09a"),(0x5b57b8,"000000","4c00f0"),
    (0x5b5917,"d0f6","d0c7"),(0x5b58e0,"000000","4c90f0"),
)

def bubble():
    ink=magic.a.letters("Sunshine")
    left=218-4-max(x for x,y in ink)
    pixels=bytearray(b"\x00\xff"*176)
    for x,y in ink:
        x+=left-136
        check(0<=x<88 and 0<=y<16,"Clipped announcement")
        p=y//8*176+x//8*16+2*(y%8)
        mask=128>>(x%8)
        pixels[p]|=mask
        pixels[p+1]^=mask
    return bytes(pixels)


def edits(image):
    check(r.sha(image)==BASE,"Expected Magnolia")
    check(image[0x5bf000:0x5bf360]==image[0x1bf000:0x1bf360] and
          image[0x5b57b8:0x5b57bb]==image[0x1b57b8:0x1b57bb],"Occupied mirror")
    check(image[0x5b7a35:0x5b7a3d]==bytes.fromhex("daa2be00bf20955b") and
          image[0x5b59c2:0x5b59c6]==bytes.fromhex("fa68286b") and
          image[0x5b5030:0x5b5036]==bytes.fromhex("a5aa5c3de6ff"),"Unrecognized exits")
    code=art.name_entry.assemble("magnolia_slots")
    check(len(code)<=512,"Code overlap")
    out=[(0x5bf000,code),(0x5bf200,bubble())]
    for addr,before,after in HOOKS:
        value=bytes.fromhex(before)
        check(image[addr:addr+len(value)]==value,"Unrecognized hook")
        out.append((addr,bytes.fromhex(after)))
    return sorted(out)


def apply(image):
    return yew.join(image,image,edits(image))

SHA="fcc392a2b1eb25cef9e0efab3fee395f116484e67b93cfda60c458bb3114c0b9"


def measure(path,name,y=151):
    """Find the flat paper by excluding the two rounded columns on each side."""
    from itertools import groupby
    pic=art.picture(path)
    check(pic.size==(256,224),"Unexpected resolution")
    bg,ink=(123,107,90),(24,)*3
    def clear(x):
        return all(pic.getpixel((x,j)) in (bg,ink) for j in range(y,y+16))
    paper=max((list(xs) for ok,xs in groupby(range(256),clear) if ok),key=len)
    points={(x,j)for x in paper for j in range(16) if pic.getpixel((x,y+j))==ink}
    mark=max(x for x,_ in points)
    left=min(x for x,_ in points)
    text=magic.a.letters(name)
    dx=left-min(x for x,_ in text)
    words={(x+dx,j)for x,j in text}
    punctuation={(mark,j)for j in (3,4,5,6,7,8,9,11,12)}
    check(points==words|punctuation and mark-max(x for x,_ in words)==4,"Letter or punctuation mismatch")
    l,r=left-paper[0],paper[-1]-mark
    delta=0 if abs(l-r)<=1 else (r-l)//2
    return dict(left=l,right=r,delta=delta,start=paper[0],end=paper[-1],
                y=y,mark=mark,name=name)


def audit(root=CART.parent/"spells"):
    """Measure one reviewed cast per ID using the complete 42-spell corpus."""
    import json
    from . import sycamore_wide as sw
    check(r.sha((root/"trial/test.sfc").read_bytes())==BASE,"Wrong Thomas source")
    rows=json.loads((root/"results.json").read_text())["cases"]
    check(r.sha(json.dumps(rows,sort_keys=True).encode())==
          "f0bd6c11805418516e24ba0fa76d8ca6f5ef57299d3e902b1eb27fe0c3cbadf1","Wrong Thomas records")
    result={}
    for e in rows:
        if e["scene"]=="list" or not e["cast"]:
            continue
        k=int(e["slot"],16)
        d=root/"trial"
        if k in sw.wide.a.PINS:
            d=d/f"{k:02x}"
        elif k!=0xbf:
            d=d/"assisted"/f"{k:02x}"
        sw.captured(d,BASE)
        image=d/("11199-label.png" if k==0xbf else "speech.png")
        result[k]=dict(measure(image,e["name"]),image=image,actor="Thomas",slot=k)
    check(sorted(result)==list(range(0xaa,0xd4)),"Missing spell")
    return result


def review(julian,*,folder=ROOT):
    """Compare native lettering with precisely translated pixels in an SVG mockup."""
    from base64 import b64encode
    from html import escape
    import json
    spells=audit()
    check((julian.parent/"sha256.txt").read_text().strip()==SHA,"Wrong Julian study")
    first=dict(measure(julian,"Sunshine",87),image=julian,actor="Julian",slot=0xc6)
    rows=[first,spells[0xc6],*sorted((e for k,e in spells.items() if k!=0xc6),
                                   key=lambda e:(-abs(e["delta"]),e["name"]))]
    counts=[sum(bool(e["delta"])for e in spells.values()),max(abs(e["delta"])for e in spells.values())]
    check([first[k]for k in ("left","right","delta")]==[36,31,-3] and
          [spells[0xc6][k]for k in ("left","right","delta")]==[36,31,-3],"Changed Sunshine")
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Battle announcements · Margin review</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1290px;font:16px/1.5 system-ui,sans-serif;background:#10171f;color:#edf3fa;padding:22px}
p{max-width:860px}h1,h2,h3{color:#ffdd93;margin:.2em 0}h3{font-size:1.2rem}h4{margin:.15em 0}
article{background:#1d2834;border:1px solid #374858;border-radius:10px;padding:14px;margin:12px 0}
.pair{display:grid;gap:20px;grid-template-columns:repeat(2,minmax(0,1fr))}
svg{image-rendering:pixelated;display:block;width:100%;margin-top:9px}small,a{color:#a3d7f4}strong{color:#abe6c4}
input,select{color:#edf3fa;background:#233643;font:inherit;padding:6px 9px;border-radius:5px;border:1px solid #6d858e}
form{display:flex;flex-wrap:wrap;gap:8px;margin:15px 0}input{width:min(100%,250px)}
@media(max-width:670px){.pair{grid-template-columns:1fr;gap:9px}body{padding:9px}h1{font-size:1.4rem}}
</style><h1>Battle announcements · Letter spacing</h1>
<p><b>A</b> uses the actual Mesen frame. <b>B</b> is a mockup that moves the word and exclamation mark together. Both leave three clear pixels before the mark. The window stays in place.</p>
<p>Measurements count clear pixels on the flat part of the paper. Both Sunshine examples have 67 spare columns. Shifting three pixels left leaves <strong>33 left and 34 right</strong>. The extra pixel stays on the right when a move is needed.</p>
<p>Julian selects None as his signature weapon and has Sunshine in the private trial. Thomas uses the Magnolia spell recordings. Squall occurs naturally. The other 41 Thomas examples use a temporary spell list substitution.</p>
<a href="#all">Review the remaining 41 spells ↓</a>''']
    for i,e in enumerate(rows):
        if i==2:
            out.append(f'''<h2 id="all">Other spells · Thomas</h2>
<p>Across all 42 spells, including Sunshine, {42-counts[0]} are already within one pixel of center. {counts[0]} could move by one to {counts[1]} pixels. The largest moves appear first.</p>
<form onsubmit="return false">
<input id="query" placeholder="Filter by spell name" aria-label="Spell name">
<select aria-label="Filter by distance" id="filter"><option value="0">Show all</option>
<option value="1">Would move</option><option value="4">Moves of 4 px or more</option><option value="10">Moves of 10 px or more</option><option value="-1">Already centered</option></select>
<select id="sort" aria-label="Sort"><option value="amount">Largest shift first</option><option value="abc">Alphabetical</option><option value="slot">Spell ID</option></select>
</form><section id="book">''')
        pic=b64encode(e["image"].read_bytes()).decode()
        dx=e["delta"]
        move=f"{abs(dx)} px "+("left" if dx<0 else "right") if dx else "Already centered"
        name=escape(e["name"])
        x0,x1,y=e["start"],e["end"],e["y"]
        out.append(f'''<article data-slot="{e['slot']}" data-amount="{abs(dx)}" data-name="{name}">
<h3>{name} · {e['actor']}</h3>
<small>{e['slot']:02X} · Steam {e['slot']+1} · {move}</small>
<svg style="position:absolute;width:0;height:0"><defs><image id="raw{i}" href="data:image/png;base64,{pic}" width="256" height="224"/>
<clipPath id="clip{i}"><rect x="{x0}" y="{y}" width="{x1-x0+1}" height="16"/></clipPath></defs></svg>
<div class="pair">''')
        for title,d in (("A · Actual capture",0),("B · Centered mockup",dx)):
            out.append(f'''<div><h4>{title}</h4><span>{e["left"]+d} px left · {e["right"]-d} px right</span>
<svg viewBox="76 {y-13} 180 42" role="img" aria-label="{title} {name}"><use href="#raw{i}"/>''')
            if d:
                out.append(f'''<g clip-path="url(#clip{i})"><rect x="{x0}" y="{y}" width="{x1-x0+1}" height="16" fill="#7b6b5a"/>
<g transform="translate({d} 0)"><use href="#raw{i}" clip-path="url(#clip{i})"/></g></g>''')
            out.append('</svg></div>')
        out.append('</div></article>')
    out.append('''</section><script>
const el=id=>document.getElementById(id),book=el('book'),items=Array.from(book.children);
function show(){
 const q=el('query').value.toLowerCase(),d=+el('filter').value,s=el('sort').value;
 items.sort((a,b)=>s=='slot'?a.dataset.slot-b.dataset.slot:
 (s=='amount'?b.dataset.amount-a.dataset.amount:0)||a.dataset.name.localeCompare(b.dataset.name));
 for(const a of items){
 const m=+a.dataset.amount;
 a.hidden=!a.dataset.name.toLowerCase().includes(q)||(d<0?m!==0:m<d);
 book.append(a);
 }}
for(const e of document.querySelectorAll('input,select'))e.oninput=show;
</script></html>''')
    (folder/"review.html").write_text("\n".join(out))
    (folder/"margins.json").write_text(json.dumps([{k:v for k,v in e.items() if k!="image"}for e in rows],indent=2)+"\n")
    return counts

# Each fixture uses its own list generated by the game. The nonempty maps
# below are the only assisted edits made after loading the shared checkpoint.
CASES={
    "none":(9720,11224,0x31c,5,12125,{}),
    "wind":(10560,11560,0x49c,6,None,{0x4d8:(16,144)}),
    "plain38":(10560,11181,0x49c,6,12335,{}),
    "sarah38":(10470,11270,0x41c,6,12335,{0x41c:(0,6),0x41d:(0,6),0x458:(0,16)}),
    "life":(10560,11430,0x49c,6,12395,{0x4bf:(255,192)}),
}
PINS={
    "none":("f1aaf6666e5ccf703e48981b4c006763bd0acb86830eb8f39e67efc1809117c9",
        "b202603e839b3adc7adfa1a7c488fc0dbf4a2f18da6ffef5d481fa1a071b58c4"),
    "wind":("9a2c2ecd950e316fe842733c127e520d6b98cd6a569fe4f61225a4b1d309c570",
        "e0b0261b1ce0dd495fcc1a8665384209f370538c819f924d7ce49b329a615b69"),
    "plain38":("f17b7ac36871b964c918c9d3351b7623e16045e8f05caac2c2b89ed051312f74",
        "1c2dba122ff886e4bec6067522665494dad8afa9ad55d6a21fd4d381aa2aa1fe"),
    "sarah38":("851f57dea59933d26529c928bfe5a090066361a13ff194d1c527f6d2e47343bc",
        "b0e9292b0439caf72a7d880baee9d6d89b96690401b60f39c56c39738b7cc4cd"),
    "life":("70466089c5ef901e75a9b586dd446b868626ce6e36db9d76c7f3811733fd1e1d",
        "bb1a72742b6325286a5628638a58731ae4fd5175d465cc53e36590c10c64493f"),
}


def capture(folder):
    """Use the same battle checkpoint for all assisted comparisons."""
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    base=CART.read_bytes()
    trial=apply(base)
    check(r.sha(trial)==SHA,"Unexpected extra-row trial")
    checkpoint=CART.parent/"spells/trial/start.mss"
    check((checkpoint.parent/"test.sfc").read_bytes()==base,"Wrong saved battle")
    def side(which,image):
        d=folder/which
        d.mkdir(parents=True)
        (d/"test.sfc").write_bytes(image)
        shutil.copyfile(checkpoint,d/"start.mss")
        if which=="trial":
            art.capture(d/"ordinary",image)
        for k in CASES:
            art.spell_menu.capture(d/k,image,script="magnolia_slots.lua",tavern_hold=5850,last=12601)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,s,img)for s,img in (("control",base),("trial",trial))]
        for item in jobs:
            item.result()


def _state(left,right,k):
    action,draw,mp,start,win,assist=CASES[k]
    first=9650 if k=="none"else 10400
    pins=PINS[k]
    for d,digest in ((left,BASE),(right,SHA)):
        check((d/"sha256.txt").read_text().strip()==digest,"Wrong slot replay")
        if k!="none":
            old,new=[(d/f).read_bytes()for f in ("before.bin","after.bin")]
            check(len(old)==len(new)==1280 and
                  {i:(x,y)for i,(x,y)in enumerate(zip(old,new))if x!=y}==assist,"Changed assistance")
    if k=="none":
        check((left/"trace.tsv").read_bytes()==(right/"trace.tsv").read_bytes(),"Changed opening")
    raw=(left/"frames.bin").read_bytes()
    check(r.sha(raw)==pins[0] and raw==(right/"frames.bin").read_bytes() and
          len(raw)==2306*(12600-first),"Changed actor, party or RNG")
    source=(left/"spell.tsv").read_bytes()
    check(r.sha(source)==pins[1],"Changed source trace")
    expected=[s.split()for s in source.decode().splitlines()]
    got=[s.split()for s in (right/"spell.tsv").read_text().splitlines()]
    if k=="none":
        check(expected[0]==["795","weapon","8"],"Julian did not select None")
    for fields in expected:
        line,pc=fields[:2]
        if k=="none" and pc=="C2CC1E":
            fields[0]="11225"
        if k=="none" and pc in ("C2CC1E","C2CC37"):
            fields[3]=f"{int(fields[3],16)-2:04X}"
        delta={"none":{("9733","C23817"):25670,("11224","C2CC1E"):47294,("11225","C2CC37"):33674},
               "wind":{("10575","C23817"):17332}}.get(k,{}).get((line,pc))
        if delta:
            fields[-1]=str(int(fields[-1])+delta)
    check(got==expected,"Changed command or speech timing")
    check([int(x[0])for x in got if x[1]=="C2E09C"]==([win] if win else []),"Changed victory")
    end=win or 12600
    values=raw[mp:2306*(end-first):2306]
    check(set(values)=={start,start-1} and list(values)==sorted(values,reverse=True)
          and values[draw-first-1]==start-1,"Changed MP sequence")
    return dict(frames=12600-first,mp=[start,start-1],victory=win)


def _layers(left,right,k):
    """Check all captured VRAM, OAM and CGRAM using the measured upload times."""
    from . import larch_strips as strips
    action,draw=CASES[k][:2]
    times=[*range(action+10,action+38),*range(draw,draw+19)]
    for p in (left,right):
        check((p/"layer.tsv").read_text().splitlines()==
              [f"{i} 1 23 17 0 8192 6144 0 0" for i in times],"Changed display state")
    old,new=[(d/"layer.bin").read_bytes()for d in (left,right)]
    check(len(old)==len(new)==len(times)*strips.LAYER,"Missing scanout")
    want=bytearray(old)
    for pc in ("C2380F","C23817","C2CC1A","C2CC1E","C2CC37"):
        src,dst=[(d/(pc+".bin")).read_bytes()for d in (left,right)]
        check(len(src)==len(dst)==12288,"Missing tile staging")
        if pc=="C23817" and k in ("none","wind"):
            at,data=(0xa30,magic.a.label("Sunshine",6))if k=="none"else (0xe40,art.tiles()[0])
        elif pc=="C2CC1E" and k=="none":
            at,data=0x1910,bubble()
        elif pc=="C2CC37" and k=="none":
            check(src[:0x1910]==dst[:0x1910] and src[0x19e0:0x1b10]==dst[0x19e0:0x1b10]
                  and src[0x1be0:]==dst[0x1be0:],"Stray punctuation tiles")
            data=None
        else:
            check(src==dst,"Changed unrelated tile staging")
            continue
        if data is not None:
            sample=bytearray(src)
            n=len(data)//2
            for i in (0,1):
                p=at+512*i
                sample[p:p+n]=data[n*i:n*(i+1)]
            check(sample==dst,"Unexpected spell tiles")
        if pc=="C2CC1E":
            continue
        for j,(a,b)in enumerate(zip(src,dst)):
            if a==b:
                continue
            first=(9739 if pc=="C23817"else 11229) if k=="none" else 10581+int(j>=0x1000)
            for idx,t in enumerate(times):
                if (idx<28)==(pc=="C23817")and t>=first:
                    offset=idx*strips.LAYER+0xe00+j
                    check(want[offset]==a,"Wrong original upload")
                    want[offset]=b
    check(want==new,"Changed visible frame, palette or sprites")
    return dict(samples=len(times),**strips.brightness(left,right))


def _pictures(left,right,k):
    second=k in ("life","wind")
    shot="second.png"if second else "command.png"
    old,new=[art.picture(d/shot) for d in (left,right)]
    name={"none":"Sunshine","wind":"Squall"}.get(k)
    y=47 if second else 31
    if name:
        ink=magic.a.letters(name)
        outline={(x+i,j+h)for x,j in ink for i,h in ((1,0),(0,1),(-1,0),(0,-1))}-ink
        for tone,want in ((222,ink),(24,outline)):
            got={(x-32,j-y)for x in range(30,120)for j in range(y,y+16)
                 if new.getpixel((x,j))==(tone,)*3}
            check(got==want,"Error in spell name or outline")
    for tone in (222,24):
        marks=[{(x,j)for x in range(8,248)for j in range(2,66)
                if not(name and 30<=x<120 and y<=j<y+16) and pic.getpixel((x,j))==(tone,)*3}
               for pic in (old,new)]
        check(marks[0]==marks[1] and any(x>=184 for x,j in marks[0]),"Changed cost, cursor or neighboring word")
    if k=="none":
        margins=measure(right/"speech.png","Sunshine",87)
        check((margins["left"],margins["right"])==(36,31),"Changed Sunshine margins")
        a,b=[art.picture(d/"speech.png") for d in (left,right)]
        check(all(a.getpixel((x,j))==b.getpixel((x,j))for x in range(256)for j in range(224)
                  if not(136<=x<240 and 87<=j<103)),"Changed surrounding battle")
    else:
        check((left/"speech.png").read_bytes()==(right/"speech.png").read_bytes(),"Unrelated speech change")


def compare(folder,k):
    left,right=[folder/side/k for side in ("control","trial")]
    state=_state(left,right,k)
    _pictures(left,right,k)
    return dict(state,video=_layers(left,right,k))


def verify(folder):
    base,trial=[(folder/side/"test.sfc").read_bytes()for side in ("control","trial")]
    check(trial==apply(base) and r.sha(trial)==SHA,"Wrong slot trial")
    corpus=CART.parent/"spells/trial"
    for side in ("control","trial"):
        check((folder/side/"start.mss").read_bytes()==(corpus/"start.mss").read_bytes(),
              "Wrong assisted checkpoint")
    ordinary=folder/"trial/ordinary"
    check((ordinary/"sha256.txt").read_text().strip()==SHA,"Wrong ordinary capture")
    for file in ("trace.tsv","use.tsv","labels.tsv","combat.bin","state.bin","11199-label.png"):
        check((ordinary/file).read_bytes()==(corpus/file).read_bytes(),"Ordinary Squall changed")
    return {k:compare(folder,k) for k in CASES}


def gallery(folder):
    """Side-by-side screenshots, including the two confirmed remaining gaps."""
    from base64 import b64encode
    import json
    report=verify(folder)
    sections={
        "none":("Julian · Sunshine","Ordinary play from power-on. Choose None as Julian’s signature weapon. Sunshine costs one of his five MP. Both screens now use English."),
        "wind":("Thomas · Squall after Wind Dart","Assisted school flags. Wind Dart sets a seven-cell panel. The second command now uses English. The announcement was already translated."),
        "plain38":("Thomas · Squall in the first row","Ordinary spell from the opening checkpoint. Command and announcement remain in English."),
        "sarah38":("Sarah · Squall","Assisted school and MP. Both command and announcement remain in Japanese. This exposes the different speech location."),
        "life":("Thomas · Water of Life after Squall","Assisted second entry. The command remains in Japanese in this four-cell panel. The English announcement fits its own window."),
    }
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Other battle positions · Magnolia</title><style>
body{background:#10171f;color:#ecf4ff;margin:auto;max-width:1120px;font:16px/1.5 system-ui;padding:18px}
h1,h2,h3{color:#ffdd93;margin:8px 0}a,small{color:#ade1fc}
article{background:#1e2b37;border-radius:9px;padding:16px;margin:18px auto}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:14px}
img{display:block;width:100%;image-rendering:pixelated;margin:8px 0}
</style><h1>Beyond Thomas’s first spell</h1>
<p>The first two comparisons show the changes in the private trial. The last three check other positions. Use the original frame links for the full scenes.</p>
<a href="../review.html">Compare announcement margins for all 42 spells</a>''']
    for key,(title,note) in sections.items():
        cmd="second" if key in ("wind","life") else "command"
        cast=report[key]
        out.append(f'<article><h2>{title}</h2><p>{note}</p><small>{cast["frames"]:,} matched frames · {cast["mp"][0]} → {cast["mp"][1]} MP · 47 display samples</small><div class="pair">')
        for side,label in (("control","Magnolia"),("trial","Slot trial")):
            out.append(f'<div><h3>{label}</h3>')
            for stem in (cmd,"speech"):
                file=f"{side}/{key}/{stem}.png"
                src=b64encode((folder/file).read_bytes()).decode()
                out.append(f'<a href="{file}">Original {stem if stem=="speech"else "command"} frame</a>')
                out.append(f'<img width="256" alt="{label} {title}" src="data:image/png;base64,{src}">')
            out.append('</div>')
        out.append('</div></article>')
    out.append('</html>')
    (folder/"index.html").write_text("\n".join(out))
    (folder/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report
