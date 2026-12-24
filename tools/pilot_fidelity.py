"""Compare the four original installed English events with Steam by message ID."""
from contextlib import closing
from difflib import SequenceMatcher
from html import escape
import json
import re
import sqlite3

from . import arrival, batch, cartridge, exchange, font, kitchen, latest, opening
from . import regression as r, ride, room, selector, sfc, ship, tavern, tavern_end
from .remaster import check

ROOT=r.WORK/"pilot-fidelity"
PILOT="8c19c71205e0f06b80fdfa044c84a2c91cf38f2db03f6c9392c748d7c43bba73"
TAVERN=(59681,59695,59701,59720,59783,59793,59803,59818,59844,59864,59872,59891)
IDS={0x401:room.LINES,0x846:opening.LINES,0x849:(ride.LINE,),0x84a:TAVERN}
SCENES={0x401:"Katarina’s choice",0x846:"The patrol",0x849:"Monika’s ride",0x84a:"The Sinon tavern"}
NOTES={
    59200:"Ellen’s two thoughts occupy two pages.",
    59231:"The SFC places Sarah’s live name on the next page.",
    59246:"The SFC centers the shared laughter.",
    59594:"Steam requests a pause. The SFC retains an automatic timed advance.",
    59695:"The following input wait belongs to Steam ID 59701.",
    59701:"Pause only. No spoken words or choice text.",
    59720:"The Thomas route reads his name. Five other routes use Tom. Ellen’s name stays live.",
    59793:"The SFC looks up Sarah’s name before the characters turn.",
    59803:"Shortened for the two original pauses. The first part of the Steam line needs 153 pixels in a 144-pixel row.",
    59818:"Rephrased for the walk to the kitchen. The second Steam row measures 160 pixels in the 144-pixel window.",
    59844:"Ellen, Yarmouth and Myules are live lookups. Sarah and Thomas leave before this exchange.",
    59872:"The SFC inserts Loanne and pauses twice. Steam English omits the place and pauses three times.",
    59891:"The SFC inserts Julian’s live name. Steam English omits that address. The pauses also move.",
}
DEFAULTS={"*NPCname $02":"Sarah","*NPCname $01":"Ellen","*NPCname $03":"Thomas",
          "*place $19":"Yarmouth","*place $09":"Myules"}


def normalize(text):
    return " ".join(text.split())


def source(tokens):
    words=[]
    for token in tokens:
        if token in sfc.CONTROL:
            words.append("\n")
        elif token in DEFAULTS:
            words.append(DEFAULTS[token])
        else:
            check(len(token)==1,"Unexpected pilot directive "+token)
            words.append(token)
    return normalize("".join(words))


def variants(cells,line):
    if line!=59720:
        return {"":source(sfc.symbols(cells))}
    paths={hero:source(tokens) for hero,tokens in tavern.split(cells).items()}
    check(set(paths)==set(tavern.ROUTES) and len({v for k,v in paths.items() if k!="thomas"})==1,
          "Unreviewed request variant")
    return {"Thomas":paths["thomas"],"Julian, Ellen, Sarah, Khalid and Monika":paths["julian"]}


def proof(image,report,rows,rebuilt):
    """Only trust text from the compilers after checking installed bytes and bounds."""
    original,(_,_,_,reference)=rebuilt
    pilot=rebuilt[1][0]
    check(r.sha(pilot)==PILOT and r.sha(image)==report["sha256"],"Unexpected pilot or reviewed image")
    table=int(report["directory"]["address"],16)-0xc00000
    check(selector.verify(original,image,rows,table=table)==report["directory"],"Wrong selector")
    expected=reference["events"]
    lookup={n:(a,b) for n,a,b in rows if n in batch.PILOT}
    check(set(lookup)==set(IDS)==batch.PILOT,"Missing installed pilot events")
    def match(a,n):
        check(image[a:a+n]==pilot[a:a+n],f"Changed pilot data at {a+0xc00000:06X}")
    for event,(start,end) in lookup.items():
        key=f"{event:03X}"
        record=expected[key]
        check(record==report["events"][key] and
              (start+0xc00000,end+0xc00000)==(int(record["start"],16),int(record["end"],16)),
              "Changed pilot event bounds")
        match(start,end-start)
    widths,masks=cartridge.alphabet(batch.PILOT_FONT)
    check(len(widths)==44,"Changed Bold pilot alphabet")
    for pos,raw in ((cartridge.FINAL_WIDTHS,widths),(cartridge.TRIAL_MASKS,masks)):
        check(image[pos:pos+len(raw)]==raw,"Changed pilot alphabet data")
    match(cartridge.LETTERS,128)
    match(tavern_end.TABLE,32+26*64)


def installed(db,rebuilt):
    """Use assembly inputs that also supply the existing screenshot verifiers."""
    rom,(pilot,records,pages,_)=rebuilt
    out={}
    def add(line,start,lines,route=""):
        group=out.setdefault(line,{})
        check(route not in group,"Duplicate pilot line")
        group[route]=(start,"\n".join(lines))
    spoken=[p for p,_,ins in records if ins.op=="latin"]
    check(len(spoken)==3 and len(pages)==9,"Unexpected choice or opening layout")
    for line,start,(text,_,_) in zip(room.LINES,spoken,font.english(db)):
        add(line,start,(text,))
    for line,(a,b) in zip(opening.LINES,((0,1),(1,3),(3,4),(4,5),(5,7),(7,8),(8,9))):
        add(line,pages[a].start,[s.replace("{name}","Sarah") for page in pages[a:b] for s in page.lines])
    horse=ride.compile_event(rom,ride.english(db),batch.PILOT_FONT)
    check(pilot[ride.TARGET:ride.TARGET+len(horse.data)]==horse.data,"Unverified ride")
    add(ride.LINE,ride.TARGET+ride.SPEECH-ride.START,horse.lines)
    scene=arrival.compile_event(rom,arrival.english(db),batch.PILOT_FONT)
    for compiler in (exchange,kitchen,ship,tavern_end):
        scene=compiler.compile_event(rom,scene,compiler.english(db),batch.PILOT_FONT)
    check(pilot[arrival.TARGET:arrival.TARGET+len(scene.data)]==scene.data and
          pilot[tavern_end.TABLE:tavern_end.MASKS+26*64]==scene.table_and_masks,"Unverified tavern")
    add(59681,scene.start,scene.lines[:1])
    add(59695,scene.weather,scene.lines[1:])
    add(59701,scene.wait+2,())
    nick,body,ellen,thomas,reply=scene.text
    add(59720,scene.head+2,(thomas,body,ellen),"Thomas")
    add(59720,scene.join-len(b"".join(scene.nickname)),(nick,body,ellen),"Julian, Ellen, Sarah, Khalid and Monika")
    add(59783,scene.reply,(reply,))
    sarah=scene.at(kitchen.COMMA)-2
    check(pilot[sarah:sarah+2]==b"\x4a\x02","Changed Sarah lookup")
    add(59793,sarah,("Sarah,",))
    add(59803,scene.at(kitchen.QUESTION),scene.words[:3])
    add(59818,scene.at(kitchen.MOVING),scene.words[3:])
    add(59844,scene.at(ship.START),scene.news[:3])
    add(59864,scene.at(ship.REPLY),scene.news[3:])
    add(59872,scene.at(tavern_end.START),scene.closing[:4])
    add(59891,scene.at(tavern_end.REPLY),scene.closing[4:])
    check(set(out)=={n for ids in IDS.values() for n in ids},"Unassigned pilot text")
    return out


def compare(db,rebuilt):
    records=[]
    actual=installed(db,rebuilt)
    for event,ids in IDS.items():
        if event==ride.EVENT:
            offsets={ride.LINE:[ride.SPEECH]}
        else:
            offsets={}
            for line,pc in db.execute("SELECT line,offset FROM event_instructions "
                                      "WHERE event_id=? AND opcode='speech' ORDER BY offset",(event,)):
                offsets.setdefault(line,[]).append(pc)
        check(tuple(offsets)==ids,"Changed Japanese instruction mapping")
        for line in ids:
            row=db.execute("SELECT label,kind,en_cells FROM messages WHERE line=?",(line,)).fetchone()
            check(row is not None and row[2],f"Missing Steam line {line}")
            label,kind,raw=row
            cells=json.loads(raw)
            steam=variants(cells,line)
            check(set(steam)==set(actual[line]),"Route mismatch")
            results=[]
            for route,text in steam.items():
                pc,delivered=actual[line][route]
                shown=normalize(delivered)
                if line==59701:
                    check(not shown and not text and sfc.symbols(cells)==["*pause"],"Changed pause")
                else:
                    check(shown and text,"Missing pilot wording")
                results.append(dict(route=route,address=f"{pc+0xc00000:06X}",source=text,
                                    delivered=shown,rows=delivered.splitlines(),same=shown==text))
            status="Control" if line==59701 else "Exact" if all(v["same"] for v in results) else "Changed"
            records.append(dict(event=f"{event:03X}",line=line,label=label,kind=kind,status=status,
                                offsets=[f"{p:06X}" for p in offsets[line]],cells=cells,
                                variants=results,note=NOTES.get(line,"")))
    return records


def audit(trial):
    rom,image,report,_,rows,_=trial
    rebuilt=latest.pilot()
    check(rom==rebuilt[0],"Wrong Japanese base")
    proof(image,report,rows,rebuilt)
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        records=compare(db,rebuilt)
    def group(status):
        return [entry["line"] for entry in records if entry["status"]==status]
    exact,changed=group("Exact"),group("Changed")
    return dict(sha256=report["sha256"],events=len(IDS),text_ids=len(exact)+len(changed),
                exact=len(exact),changed=len(changed),changed_ids=changed,control_ids=group("Control"),
                unresolved_ids=[],records=records)


def highlight(before,after):
    """Mark changed words on both sides, retaining punctuation and case."""
    a,b=([*re.findall(r"\S+|\s+",s)] for s in (before,after))
    sides=[[],[]]
    for tag,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        for side,chunk in enumerate((a[i:j],b[k:l])):
            text=escape("".join(chunk))
            if text and tag!="equal":
                text=f"<mark>{text}</mark>"
            sides[side].append(text)
    return tuple("".join(chunks) for chunks in sides)


def render(result):
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Opening dialogue · Steam and SFC</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f3ed;color:#183434;font:17px/1.52 system-ui}
main{max-width:1120px;margin:2rem auto;padding:0 18px}h1{font:2.4rem Georgia;margin:0}p{max-width:86ch}
nav{position:sticky;top:0;background:#143d3d;padding:.8rem;display:flex;align-items:center;gap:1rem;
flex-wrap:wrap;color:white}input,select{padding:.4rem;font:inherit;max-width:100%}
article{scroll-margin-top:6rem;padding:1rem 1.2rem;margin:.8rem 0;background:#fff;
border-left:5px solid #357263;border-radius:3px}article[data-status="Changed"]{border-color:#bb601f}
article[data-status="Control"]{border-color:#7d8482}header{display:flex;align-items:baseline;
justify-content:space-between;gap:.4rem;flex-wrap:wrap}a{color:#135948}small,summary{color:#4f6465}
summary{cursor:pointer}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin:.55rem 0}
h2{font-size:1.08rem;margin:.1rem 0}h3{font-size:.9rem;margin:.6rem 0 .1rem;color:#436061}
mark{color:inherit;background:#ffe1a5}div+div mark{background:#ffd1bd}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.45 monospace}
aside{font-size:.93rem;margin:.7rem 0}strong{color:#803904}
@media(max-width:650px){section{grid-template-columns:1fr;gap:.25rem}nav{position:static}main{padding:0 8px}}
</style><main><h1>Opening dialogue and choices</h1>''',
           f'<p><b>{result["text_ids"]} Steam text IDs</b> · {result["exact"]} match · '
           f'<strong>{result["changed"]} changed</strong> · {len(result["unresolved_ids"])} unresolved</p>',
           '<p>All four changes are in the Sinon tavern. Highlighting shows the words or punctuation '
           'that differ. Both columns use default names. The comparison ignores layout spaces, line breaks '
           'and input pauses. Expand any entry for its original Steam cells and SFC rows.</p>',
           f'<p><small>English cartridge {result["sha256"][:12]} · Four pilot events · '
           'The separate pause at 59701 is outside the wording count.</small></p>',
           '<nav><select id="group" aria-label="Comparison"><option>Changed</option><option>All</option>'
           '<option>Exact</option><option>Control</option></select>'
           '<input id="find" type="search" placeholder="Event, ID or wording" aria-label="Search">'
           '<output aria-live="polite"></output></nav>']
    for row in result["records"]:
        event=row["event"]
        line=row["line"]
        status=row["status"]
        parts.append(f'<article id="line-{line}" data-status="{status}"><header><h2>'
                     f'<a href="#line-{line}">{line}</a> · {event} · {SCENES[int(event,16)]}</h2>'
                     f'<b>{status}</b></header>')
        for var in row["variants"]:
            left,right=highlight(var["source"],var["delivered"])
            if var["route"]:
                parts.append(f'<h3>{escape(var["route"])}</h3>')
            if status!="Control":
                parts.append(f'<section><div><h3>Steam</h3>{left}</div>'
                             f'<div><h3>SFC · {var["address"]}</h3>{right}</div></section>')
        if row["note"]:
            parts.append('<aside>'+escape(row["note"])+'</aside>')
        cells=json.dumps(row["cells"],ensure_ascii=False)
        parts.append('<details><summary>Source cells and installed rows</summary><small>'
                     f'{escape(row["label"])} · {escape(row["kind"])} · '
                     f'Japanese file offsets {", ".join(row["offsets"])}</small><h3>Steam cells</h3>'
                     f'<pre>{escape(cells)}</pre>')
        for var in row["variants"]:
            parts.append(f'<h3>SFC · {var["address"]} {escape(var["route"])}</h3><pre>'
                         +escape("\n".join(var["rows"]) or "Pause")+'</pre>')
        parts.append('</details></article>')
    parts.append('''</main><script>
const group=document.querySelector('#group'),search=document.querySelector('#find');
const entries=Array.from(document.querySelectorAll('article'));
function update(){
 const q=search.value.trim().toLowerCase();
 let shown=0;
 for(const row of entries){
  row.hidden=(group.value!=='All'&&group.value!==row.dataset.status)||!row.textContent.toLowerCase().includes(q);
  if(!row.hidden)shown++;
 }
 document.querySelector('output').value=shown+' entries';
}
group.onchange=search.oninput=update;
if(location.hash.startsWith('#line-'))group.value='All';
update();
</script></html>''')
    return "\n".join(parts)


def write(trial,root=ROOT):
    result=audit(trial)
    root.mkdir(parents=True,exist_ok=True)
    (root/"index.html").write_text(render(result),encoding="utf-8")
    (root/"results.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return result


if __name__=="__main__":
    from . import rowan_build
    info=write(rowan_build.build())
    print(ROOT/"index.html",info["changed_ids"])
