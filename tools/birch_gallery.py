"""An offline comparison of decoded battle panels and the final camp warning."""
from . import batch, latin, regression as r, reward_birch
from .comparison import comparison
from .remaster import check


def measurements(results):
    rows=[]
    seen=set()
    for encounter in ("6E6","A16"):
        for panel in results["victories"][encounter]["panels"]:
            name=panel["label"]
            if name in seen:
                continue
            seen.add(name)
            width=latin.compose(name,batch.FONT)[1]
            spare=panel["pixels"]-width
            uploads=[str(x["frame"]) for x in results["video"]["uploads"] if x["action"]==name]
            check(uploads and spare>=0,"Missing transfer or clipped action")
            rows.append(f'<tr><th scope="row">{name}</th><td>{panel["old"]} → {panel["pixels"]} px</td>'
                        f'<td>{width} px</td><td>{spare} px</td><td>{", ".join(uploads)}</td></tr>')
    check(len(seen)==5,"Missing wider labels")
    return '''<h3>How close is the fit?</h3>
    <p>The opening is the usable space between the borders. Letter widths include the outline.
    The last column shows the first frame when the complete panel is in video memory on both cartridges.</p>
    <div class="scroll"><table><thead><tr><th scope="col">Action</th><th scope="col">Opening</th>
    <th scope="col">Lettering</th><th scope="col">Spare</th><th scope="col">Frame</th>
    </tr></thead><tbody>'''+''.join(rows)+'''</tbody></table></div>
    <p>Lightning Pierce has one spare pixel. Ultrasonic Wave appears twice.
    Mirage Blade extends to the left so the right border stays put.</p>'''


def gallery(root,result):
    reader(root,result['sha256'])
    page,compare=comparison(root,"Birch","Willow",(
        ("turns","Five wider attacks"),("camp","War camp"),("messages","New rewards"),
        ("coins","Singular and plural"),("checks","Replay results")),switchable=True)
    page.append('''<style>
    .scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;white-space:nowrap}
    th,td{text-align:right;border-bottom:1px solid var(--line);padding:.56rem .75rem}
    th:first-child{text-align:left;padding-left:0}thead th,tbody td:nth-child(4){color:var(--gold)}
    tbody th{font-weight:500}h3{font:700 1.4rem Georgia,serif;color:var(--gold)}
    .metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(10rem,1fr));gap:1rem}
    .metrics div{color:var(--teal)}.metrics b{display:block;font:700 2rem Georgia,serif;color:var(--gold)}
    .note{color:var(--teal);border-left:3px solid var(--teal);padding-left:1rem}
    </style>
    <p>Choose an attack, then select <b>After</b> to see the new panel at a larger size.
    Both games use the same prepared solo Katarina for the battle replays.</p>''')
    def turn(label,key,number):
        shot=f"menus{key}/action-{number}"
        return label,"boss/control/"+shot,"boss/"+shot
    compare("turns","Five wider attacks",
            "The five names from the Willow experiment now run on the cartridge. "
            "Look at the top left for the enemy’s attack. Katarina’s Mirage Blade appears on the right.",
            "Pick a turn",[
                turn("Lightning Pierce","6E6",1),turn("Deadly Fumes","A16",2),
                turn("Tail Swipe","A16",3),turn("Ultrasonic Wave","A16",4),
                turn("Wave again","A16",6),turn("Mirage Blade","A16",8)],captions=("Willow","Birch"))
    page.append(measurements(result))
    compare("camp","One last warning",
            "After Monika accepts the trip, Mikhail warns her about Count Leonid. "
            "We kept the SFC’s two pauses and shortened the longer Steam joke. "
            "These captures use controller input from power-on. The game reads Monika’s name as it draws the first line.",
            "Follow the conversation",[(label,f"camp/{hero}-base/{shot}",f"camp/{hero}/{shot}")
                for label,hero,shot in (("Mikhail · warning","mikhail","thirst"),("Mikhail · departure","mikhail","prepare"),
                    ("Julian","julian","prepare"),("Khalid","khalid","prepare"),
                    ("Julian · delayed","julian-late","prepare"))])
    page.append('<p><a href="camp-birch-review.html">Compare edited names</a> · <a href="birch-camp.html">Step through the camp conversation</a></p>')
    page.append('''<p class="note">The following tests change values sent to the display.
    The actual victories still gave Katarina WP, Dragon Scale and 76 aurums.</p>''')
    compare("messages","More victory messages",
            "Compare Willow and Birch with the same temporary message inputs. "
            "The MP and WP prompts share part of the original Japanese text. Fish Scale and Dragon Scale are separate items.",
            "Choose a test case",[(label,"rewards/control/"+file,"rewards/trial/"+file)
                for label,file in (("Fish Scale","6E6/reward"),("1 aurum","A16/reward"),
                    ("MP · Gwayne","6E6/gain"),("MP · Naga","A16/gain"))],captions=("Willow","Birch"))
    compare("coins","When does the ending change?",
            "Only an award of exactly one takes the singular. Compare the new singular form with six larger test values. "
            "The game still draws every digit.", "Compare one aurum with",
            [(f"{n:,}","rewards/trial/A16/reward",f"plural/trial/{n}/reward") for n in reward_birch.PLURALS],
            captions=("Birch · singular","Birch · plural"))
    compare("earned","What the fights actually awarded",
            "These are the original outcomes in both assisted fights. The tests compare the rewards, damage and following dialogue.",
            "Choose a message",[(label,"boss/control/"+file,"boss/"+file)
                for label,file in (("Dragon Scale","menus6E6/reward"),("76 aurums","menusA16/reward"),
                                   ("WP · Gwayne","menus6E6/gain"),("WP · Naga","menusA16/gain"))],
            captions=("Willow","Birch"))
    matrix=result["matrix"]
    expanded=result["expanded"]
    total=sum(b["samples"] for b in result["victories"].values())
    page.append(f'''<article id="checks"><h2>Replay results</h2><div class="metrics">
    <div><b>{total}</b>action and HP records</div>
    <div><b>{result["video"]["frames"]}</b>paired video frames</div>
    <div><b>{matrix["routes"]}</b>event routes</div>
    <div><b>{matrix["markers"]:,}</b>dialogue markers</div>
    <div><b>{result["passages"]}</b>passages beyond the pilot</div></div>
    <p>Across the two fights, the recorded actions and HP match Willow and Japanese Rev 1. The video checks compare
    all 64 KiB per frame, allowing only the expected translated panels to differ.</p>
    <h3>Separate 8 MiB experiment</h3><p>The test moved {expanded["events"]} events from two banks,
    covering {expanded["bytes"]:,} script bytes and {expanded["markers"]} translated markers.
    Birch stays at 4 MiB. Other battle formations, the business screens and physical hardware still need testing.</p>
    </article><footer><nav><a href="willow-preview.html">Willow gallery</a>
    <a href="willow-widths.html">Earlier width experiment</a><a href="#top">Back to top</a></nav></footer></body></html>''')
    (r.WORK/"birch-preview.html").write_text("\n".join(page)+"\n")


# Frames sampled by the controller-only Mikhail route, in chronological order.
CHAPTERS=(
    ("A warning from Loanne",("greeting","news","power","risk","question","sinon","debt","reward")),
    ("The escort request",("departure","warning","stay","request","following","podorui","vampires")),
    ("Count Leonid",("leonid","agree","brother","thirst","prepare")),
    ("The Tornado",("61038","61059","61063","surprise","travel","escort","61089","61099","cleared")),
    ("The party departs",("61876","after")),
)


def reader(root,digest,*,version="Birch",highlights=None):
    """A script-free viewer. Every image is an unmodified controller replay screenshot."""
    import json
    from base64 import b64encode
    from html import escape
    check(version in ("Birch","Aspen"),"Unknown reader version")
    if highlights is None:
        highlights={"thirst":"New warning","prepare":""}
    path=root/"camp/mikhail"
    check((path/"image.sha256").read_text().strip()==digest,"Wrong camp cartridge")
    captures=json.loads((path/"core.json").read_text())["captures"]
    frames=sorted((int(t),name) for t,name in captures.items() if name!="opening")
    expected=[(name,chapter) for chapter,names in CHAPTERS for name in names]
    check([name for _,name in frames]==[name for name,_ in expected],"Unexpected chapter order")
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Birch · Mikhail’s war camp</title>
    <style>
    :root{color-scheme:dark;--sand:#ffdda5;--mint:#9bdfcf;--rule:#44626b}
    body{background:#0e1d25;color:#f9f4e5;max-width:1080px;margin:auto;padding:1.25rem;font:16px/1.5 system-ui}
    a,small{color:var(--mint)}small{letter-spacing:.12em}h1,h2{font-family:Georgia,serif;color:var(--sand);margin:.3em 0}
    h1{font-size:clamp(1.7rem,5vw,2.7rem)}h2{font-size:1.5rem}
    fieldset{border:0;min-width:0;margin:0;padding:0}legend{font-size:1rem;padding:0 0 .7rem}
    input{position:absolute;opacity:0}label{display:inline-block;padding:.52rem .92rem;cursor:pointer;
    border-radius:.4rem;border:1px solid var(--rule);margin:.22rem 0}
    p{max-width:65ch}img{width:100%;image-rendering:pixelated}section{display:none;align-items:center;
    grid-template-columns:minmax(0, 2fr) minmax(240px,1fr);gap:2rem}
    .controls{display:flex;gap:1rem}.controls label:last-child{background:var(--sand);color:#0e1d25}
    .controls span{align-self:center;color:var(--rule)}.jump{border-top:1px solid var(--rule);margin-top:1rem;padding-top:1rem}
    .jump label{margin-right:.5rem}.note{color:var(--mint)}
    @media(max-width:750px){section{grid-template-columns:1fr;gap:.5rem}img{max-height:55vh;object-fit:contain}}
    </style><body><small>ROMANCING SaGa 3 · BIRCH</small><h1>Mikhail’s war camp</h1>
    <fieldset><legend>Use Previous and Next, or focus the reader and use the arrow keys.</legend>''']
    for i,(_,title) in enumerate(expected,1):
        out.append(f'<input type="radio" name="page" id="p{i}" aria-label="Screen {i}, {escape(title)}"'
                   +(' checked' if i==1 else '')+'>')
    for i,((tick,name),(_,title)) in enumerate(zip(frames,expected),1):
        prev=f'<label for="p{i-1}">← Previous</label>' if i>1 else '<span>Start</span>'
        nxt=f'<label for="p{i+1}">Next →</label>' if i<len(frames) else '<label for="p1">Restart</label>'
        data=b64encode((path/(name+".png")).read_bytes()).decode()
        note="New in Birch · Mikhail’s last warning" if version=="Birch" and name in highlights else escape(highlights.get(name,""))
        out.append(f'''<style>#p{i}:checked~#s{i}{{display:grid}}#p{i}:focus-visible~#s{i}{{outline:2px solid var(--mint)}}
        #p{i}:checked~.jump label[for=p{i}]{{border-color:var(--sand);color:var(--sand)}}</style>
        <section id="s{i}"><img alt="{escape(title)} · screen {i}" src="data:image/png;base64,{data}">
        <div><small>{i:02d} / {len(frames)} · FRAME {tick}</small><h2>{escape(title)}</h2>
        <div class="controls">{prev}{nxt}</div><p class="note">{note}</p></div></section>''')
    out.append('<div class="jump">')
    for i,(name,chapter) in enumerate(expected,1):
        if i==1 or expected[i-2][1]!=chapter:
            out.append(f'<label for="p{i}">{escape(chapter)}</label>')
        if highlights.get(name):
            out.append(f'<label for="p{i}">{escape(highlights[name])}</label>')
    out.append('''</div></fieldset><p>These are selected frames from one Snes9x run using only controller inputs.
    Some screens show the window scrolling. Watch the gap after Monika’s name in the escort request on screen 13.</p>
    <p><a href="birch-preview.html#camp">Compare the two builds</a></p></body></html>''')
    out[0]=out[0].replace("Birch",version).replace("BIRCH",version.upper())
    out[-1]=out[-1].replace("birch-preview.html",version.lower()+"-preview.html")
    (r.WORK/(version.lower()+"-camp.html")).write_text("\n".join(out)+"\n")
