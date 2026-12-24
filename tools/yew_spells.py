"""Native Yew command and speech width inventory. No cartridge edits."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from html import escape
import hashlib
import json
import shutil
import sqlite3

from . import ash_actions as actions, sfc, spell_list, spell_menu, yew
from .remaster import check

r=yew.r
CART=yew.ROOT/"trial/test.sfc"
START=yew.ROOT/"actions/trial/start.mss"
ROOT=r.WORK/"yew-spells"
KNOWN={*actions.ROWS,0xbf,0xc0}
IDS=range(0xaa,0xd4)
SCENES=("list","assisted")
EVIDENCE="229745afae39a3e4b04c632c9ab20779556630bd9ba47f413fbd3cbe089c3edd"


def capture(root,*,workers=1):
    """Boot from Yew's own Thomas checkpoint and inspect each entry twice."""
    image=CART.read_bytes()
    check(r.sha(image)==yew.SHA and workers in (1,2),"Wrong image or concurrency")
    check((START.parent/"sha256.txt").read_text().strip()==yew.SHA,"Wrong battle checkpoint")
    root.mkdir(parents=True)
    def run(folder):
        spell_menu.capture(folder,image,script="yew_spells.lua")
    for scene in SCENES:
        d=root/scene
        d.mkdir()
        shutil.copyfile(START,d/"start.mss")
        with ThreadPoolExecutor(workers) as executor:
            list(executor.map(run,[d/f"{k:02x}" for k in IDS]))


def names(image):
    """Require agreement of the ten-byte name, Japanese text and current English menu."""
    check(r.sha(image)==yew.SHA,"Expected Yew")
    field={k:(p,count,text)for k,p,count,text in spell_list.entries(image) if p<0x3000}
    field[0xbf]=spell_menu.NAME
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=db.execute("""SELECT s.slot,s.offset,s.raw,s.decoded,t.ja,t.en FROM slots s
           JOIN strings t ON t.category=s.category AND t.id=s.slot+1
           WHERE s.category='skills' AND s.slot BETWEEN 170 AND 211 ORDER BY s.slot""").fetchall()
    check([row[0] for row in rows]==sorted(field)==list(IDS),"Missing spells")
    result={}
    for k,p,raw,decoded,ja,en in rows:
        check(p==0x3d27c0+k*10 and image[p:p+10]==raw and decoded==ja and
              field[k]==(p&65535,10,en),"Mismatched field or Steam name")
        ink,advance=actions.font.latin.compose(en,actions.font.batch.FONT)
        check(advance<=160 and 0<min(y for x,y in ink) and max(y for x,y in ink)<15,
              "Field letter overflow")
        glyphs=len(list(sfc.tokenize(raw.rstrip(b"\x50"))))
        check(glyphs==len(ja),"Unexpected Japanese glyph count")
        result[k]=dict(slot=f"{k:02X}",steam=k+1,source=f"{p+0xc00000:06X}",ja=ja,name=en,
                       glyphs=glyphs,ink=max(x for x,y in ink)-min(x for x,y in ink)+1,
                       bold=advance,field=160)
    return result


def pixels(blob):
    """Return the 256 by 16 staging area as rows of 2bpp indices."""
    check(len(blob)==1024,"Missing tile row")
    rows=[]
    for y in range(16):
        row=[]
        for n in range(y//8*512+2*(y%8),y//8*512+512,16):
            row.extend(((blob[n]>>i)&1)|((blob[n+1]>>i)&1)<<1 for i in range(7,-1,-1))
        rows.append(row)
    return rows


def delta(first,last):
    return {(x,y) for y in range(16) for x in range(256) if first[y][x]!=last[y][x]}


def command(d,cells):
    img=actions.art.picture(d/"command.png")
    data=pixels((d/"C23817.bin").read_bytes())
    levels=set()
    edge=0
    for y,line in enumerate(data):
        for x in range(30,24+16*cells):
            if line[x] not in (1,3):
                continue
            color=img.getpixel((x,y+31))
            normal=(222 if line[x]==1 else 24,)*3
            faded=(156 if line[x]==1 else 8,)*3
            if x<32:
                check(color==normal,"Changed command border")
                edge+=1
            else:
                check(color in (normal,faded),"Changed command lettering")
                levels.add(color==faded)
    check(len(levels)==1,"Mixed command palette")
    return levels.pop(),edge


def bounds(points):
    return min(x for x,y in points),max(x for x,y in points)


def stage(d,has_speech):
    def row(pc):return pixels((d/f"C2{pc}.bin").read_bytes())
    cmd=bounds(delta(row("380F"),row("3817")))
    if not has_speech:return cmd,None
    before,after,marked=[row(pc)for pc in ("CC1A","CC1E","CC37")]
    ink=delta(before,after)
    mark=delta(after,marked)
    check(mark,"Missing exclamation mark")
    x0,x1=bounds(ink)
    mx,stop=bounds(mark)
    check(mx==stop and len(mark)==9 and all(marked[y][x]==1 for x,y in mark),"Changed exclamation mark")
    left,right=x0,x1
    def blank(x):return all(line[x]==2 for line in before)
    while left>0 and blank(left-1):left-=1
    while right<255 and blank(right+1):right+=1
    check(all(blank(x) for x in range(left,right+1)) and right>=mx,"Nonuniform speech area")
    screenshot=actions.art.picture(d/"speech.png")
    # Check the full paper, glyphs and punctuation against the actual presented frame.
    expected=ink|mark
    for y in range(16):
        for x in range(left,right+1):
            check(screenshot.getpixel((x,y+151))==((24,)*3 if (x,y) in expected else (123,107,90)),
                  "Mismatched announcement pixels for "+d.name)
    return cmd,dict(old=(x0,x1),mark=mx,paper=(left,right))


def observe(d,meta,boost):
    check((d/"sha256.txt").read_text().strip()==yew.SHA,"Wrong recording")
    lines=(d/"spell.tsv").read_text().splitlines()
    header="6363 999 999 999 999" if boost else "0606 74 74 88 88"
    check(lines[:3]==["10400 before 0606 74 74 88 88","10400 battle "+header,
                      "10516 list 14E2 BF "+meta["slot"]],"Changed fixture")
    rows=[ln.split() for ln in lines[3:]]
    readers=[ln[2] for ln in rows if ln[1]=="reader"]
    events=[ln for ln in rows if ln[1]!="reader"]
    seen={ln[1]:ln for ln in events}
    check(len(seen)==len(events) and events[-1][1]=="end","Repeated command or truncated route")
    def at(pc):
        row=seen[pc]
        check(row[2]==meta["source"] and row[5:9]==["1579","0A","00",meta["slot"]],
              "Wrong spell or actor at "+pc)
        return row
    measured=int(at("C2384F")[-1],16)
    panel=at("C2380F")
    check(panel[3]=="0404" and measured==int(panel[4],16)==int(at("C23817")[4],16)
          and int(panel[9],16)==(99 if boost else 6),"Command width or MP drift")
    check((d/"command.png").is_file(),"Missing menu capture")
    spoken="C2CC1A" in seen
    cmd,speech=stage(d,spoken)
    result=dict(cells=measured,command=cmd,readers=readers,frame=int(panel[0]),speech=speech,
                end=int(events[-1][0]),result="cast" if spoken else "victory" if "C2E09C" in seen else "timeout")
    result["dim"],result["edge"]=command(d,measured)
    check(result["dim"]==(result["result"]=="timeout"),"Unexpected unavailable spell")
    if spoken:
        line=at("C2CC1A")
        mp=int(panel[9],16)-int(line[9],16)
        width=int(line[4],16)
        check(int(at("C2CC03")[-1],16)+2==width and int(at("C2CC1E")[0])+18==result["end"] and
              line[3].startswith("13") and mp>0,"Speech geometry or MP drift")
        speech.update(cells=width,mp=mp,frame=int(line[0]),origin=line[3])
    else:
        check(not boost and not (d/"speech.png").exists() and events[-1][2]=="06",
              "Unexplained missing announcement")
    return result


def route(meta,obs):
    """Test both dispatcher paths, including the 28CE/2F40 prefilter."""
    ptr=int(meta["source"][2:],16)
    readers=["FFE61B"]
    if obs["cells"]>=4:
        readers+=["5B5384","5B5800"]
    if not ptr&0xd031:
        readers+=["5B5348","5B5720","5B53E0"]
    if ptr!=0x2f40:
        readers+=["5B5086","5B5900"]
    check(readers==obs["readers"],"Unexpected 5B dispatch for "+meta["name"])


def classify(meta,obs):
    """Calculate fit without changing the frame or shortening a Steam label."""
    code=int(meta["slot"],16)
    cells=obs["cells"]
    measured=obs["speech"]
    x0,x1=measured["old"]
    paper,end=measured["paper"]
    left=(paper+7)//8*8
    right=(end+1)//8*8-1
    check(left<=x0<=x1<=right,"Old speech crosses an edge tile")
    check(24<=obs["command"][0] and obs["command"][1]<24+16*cells,"Old command exceeds strip")
    # As in ash_actions.label, leave the final tile to the right border.
    budget=16*cells-8
    needed=(meta["bold"]+8+15)//16
    cap=measured["mark"]-3-left
    # Exact masks are 128..223 for Wind Dart, and 136..207 for Libation.
    template=(cells==7 and 128<=x0<=x1<224 and meta["ink"]<=218-3-128 or
              cells==4 and 136<=x0<=x1<208 and meta["ink"]<=204-3-136)
    if code in KNOWN:group="English"
    elif needed>cells:group="Widen"
    elif cells<4:group="Short gate"
    elif template:group="Reuse"
    else:group="New strip"
    if group in ("Reuse","New strip","Short gate"):
        check(meta["ink"]<=cap,"Speech needs separate expansion")
    return dict(group=group,command_budget=budget,minimum_cells=needed,bubble_budget=cap,
                extends=measured["mark"]+14<=end and meta["ink"]<=cap+14 and meta["ink"]>cap,
                spill=cells==7 and x1>=224)


def audit(root=ROOT):
    image=CART.read_bytes()
    for scene in SCENES:
        check((root/scene/"start.mss").read_bytes()==START.read_bytes(),"Wrong checkpoint")
    rows=[]
    digest=hashlib.sha256()
    for k,m in names(image).items():
        pair=[root/scene/f"{k:02x}" for scene in SCENES]
        normal,boost=[observe(d,m,i==1) for i,d in enumerate(pair)]
        route(m,boost)
        check(boost["cells"]==m["glyphs"]+int(k==0xc0) and boost["cells"]==normal["cells"] and
              boost["speech"]["cells"]==boost["cells"]+2,"Changed measured field width")
        files=["C2380F.bin","C23817.bin"]
        if normal["speech"]:
            files+=["C2CC1A.bin","C2CC1E.bin","C2CC37.bin"]
        for f in files:
            check((pair[0]/f).read_bytes()==(pair[1]/f).read_bytes(),"Changed staging across fixtures")
        for d in pair:
            for f in ("spell.tsv","C2380F.bin","C23817.bin","C2CC1A.bin","C2CC1E.bin","C2CC37.bin"):
                if (d/f).is_file():
                    digest.update((d/f).read_bytes())
        rows.append(dict(**m,**classify(m,boost),original=normal,assisted=boost))
    check(digest.hexdigest()==EVIDENCE,"Changed action traces or staging")
    return dict(sha256=yew.SHA,evidence=digest.hexdigest(),
                groups=dict(Counter(row["group"] for row in rows)),
                original=dict(Counter(row["original"]["result"] for row in rows)),rows=rows)


def gallery(root=ROOT):
    report=audit(root)
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yew · 42 battle spells</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1550px;background:#12202d;color:#f3f7fa;font:16px/1.45 system-ui;padding:1.5rem}
h1,h2,strong{color:#ffdda0}p{max-width:85ch}a{color:#a0def2}button,input{font:inherit;padding:.45rem .75rem;margin:3px;background:#284052;color:inherit;border:1px solid #476678;border-radius:5px}
button[aria-pressed=true]{color:#102034;background:#ffdda0}button:hover{cursor:pointer}
table{border-spacing:0;min-width:1090px;width:100%;text-align:left;font-size:.92rem}
th{position:sticky;top:0;background:#284052;z-index:1}th,td{padding:.7rem;vertical-align:top;border-bottom:1px solid #42627c}
tr:nth-child(even){background:#193042}.scroll{overflow:auto;max-height:76vh}
.crop{position:relative;overflow:hidden;width:288px;height:57px;display:block;margin:0 0 4px}
.crop img{position:absolute;width:384px;height:336px;image-rendering:pixelated;top:-24px;left:0}
.speech img{left:-120px;top:-210px}.speech{width:264px}
small{display:block;color:#c1d7e7}.name{font-size:1.04rem}code{font-size:.88rem}
</style>
<h1>Yew · All 42 combat spells</h1>
<p>Five commands and announcements are in English. The other 37 are shown exactly as the cartridge drew them.
The Steam names and fit estimates are a plan for future patches. No cartridge changes were made for this review.</p>
<p><strong>Original stats</strong> uses Thomas’s six MP and the opening enemies. Squall is his ordinary spell.
The other 41 choices are assisted temporary substitutions. Twenty casts reached the announcement,
11 fights ended first and 11 entries were dim. <strong>Display test</strong> gives Thomas 99 battle MP and
each enemy 999 HP to expose all 42 announcements. Select a crop for the original screenshot.</p>
<p>Each field name has 160 px. The command compares outlined Bold width with the window after reserving the last tile.
Speech compares the ink width with the space before the observed exclamation mark, leaving a three-pixel gap.
MP is the amount spent in the display test. Hasten Time spent all available MP in both runs.</p>
<p><strong>Reuse</strong> fits the recorded Wind Dart or Libation tile spans.
<strong>New strip</strong> fits the window with a different tile span.
<strong>Short gate</strong> needs a path for a three-cell command.
<strong>Widen</strong> needs more command cells. Minimums preserve the current last tile.</p>
<nav id="choices"><button aria-pressed="true" data-group="">All 42</button>''']
    for group in ("Reuse","New strip","Short gate","Widen","English"):
        html.append(f'<button aria-pressed="false" data-group="{group}">{group} · {report["groups"][group]}</button>')
    html.append('''<input type="search" id="search" aria-label="Find name or slot" placeholder="Name or slot"></nav>
<div class="scroll"><table><thead><tr><th>Steam / SFC</th><th>Plan</th><th>Command</th><th>Speech</th>
<th>Original stats</th><th>Display test · command</th><th>Display test · speech</th></tr></thead><tbody>''')
    def crop(scene,key,kind):
        link=f"{scene}/{key}/{kind}.png"
        return (f'<a class="crop {kind}" href="{link}"><img loading="lazy" alt="{scene} {kind} {key}" '
                f'src="{link}"></a>')
    for v in report["rows"]:
        key=v["slot"].lower()
        group=v["group"]
        orig=v["original"]
        test=v["assisted"]
        speech=test["speech"]
        old=speech["old"]
        status={"cast":"Cast","victory":"Victory first","timeout":"Dim, no cast"}[orig["result"]]
        note="One pixel past the old strip" if v["spill"] else ""
        if group=="Widen":note=f'Minimum {v["minimum_cells"]} cells'
        if v["extends"]:note+=". Test shifting !"
        visible=crop("list",key,"command")
        if orig["speech"]:visible+=crop("list",key,"speech")
        html.append(f'''<tr data-group="{group}" data-name="{escape(v["name"].lower())} {key} {v["ja"]}">
<td><strong class="name">{escape(v["name"])}</strong><br>{v["ja"]}
<small>Steam {v["steam"]} · {v["slot"]}<br>FD:{v["source"][2:]}<br>{v["glyphs"]} glyphs</small></td>
<td>{group}<small>{note}</small></td>
<td>{v["bold"]} / {v["command_budget"]} px<small>{test["cells"]} cells</small></td>
<td>{v["ink"]} / {v["bubble_budget"]} px<small>{speech["cells"]} cells<br>x{old[0]}–{old[1]}<br>! x{speech["mark"]}</small></td>
<td>{visible}<a href="list/{key}/spell.tsv">{status} · {"ordinary" if key=="bf" else "assisted"}</a></td>
<td>{crop("assisted",key,"command")}Frame 10597 · {speech["mp"]} MP</td>
<td>{crop("assisted",key,"speech")}Frame {test["end"]} · <a href="assisted/{key}/spell.tsv">Trace</a></td></tr>''')
    html.append('''</tbody></table></div><p><a href="report.json">All measurements and code paths</a></p>
<script>
let group='';
const buttons=document.querySelectorAll('button'), search=document.getElementById('search');
function show(){
  buttons.forEach(b=>b.setAttribute('aria-pressed',b.dataset.group===group));
  document.querySelectorAll('tbody tr').forEach(row=>{
    row.hidden=(group && row.dataset.group!==group)||!row.dataset.name.includes(search.value.trim().toLowerCase());
  });
  document.querySelector('.scroll').scrollTop=0;
}
buttons.forEach(b=>b.onclick=()=>{group=b.dataset.group;show()});
search.oninput=show;
</script></html>''')
    (root/"index.html").write_text("\n".join(html)+"\n")
    (root/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    return report
