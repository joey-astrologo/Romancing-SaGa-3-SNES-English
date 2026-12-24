"""Compare private, installed story text with its Steam source before editing."""
from collections import Counter
from contextlib import closing
from html import escape
import json
import sqlite3

from . import batch, regression as r, rowan_expansion, script_progress
from .remaster import check

DEFAULTS={"*NPCname $02":"Sarah","*NPCname $03":"Thomas","*NPCname $04":"Khalid",
          "*NPCname $06":"Monika","*NPCname $08":"Leonid","*NPCname $30":"Godwin",
          "*NPCname $FC":"Brother","*NPCname $FE":"Count",
          "*place $08":"Loanne","*place $0a":"Sinon","*place $0b":"Podorui"}


def wording(text):
    # The source can place a pause mid-sentence without an adjacent space.
    return " ".join(text.replace("⏸"," ").split())


def require_source(source,rendered):
    """Reflow is allowed. Any different words or punctuation require review."""
    check(wording(source)==wording(rendered),"Text differs from Steam")


def expand(text):
    for key,name in DEFAULTS.items():
        text=text.replace("["+key+"]",name)
    check("[*" not in text,"Unresolved live token")
    return text


def camp(trial):
    """Use the builder's English rows and the known default values of live names."""
    from . import camp_advance, camp_alder, camp_birch, camp_brook, camp_cedar, camp_continued
    from . import camp_grove, camp_hazel, camp_linden, camp_maple, camp_next, camp_north
    from . import camp_podorui, camp_request, camp_rowan, camp_spruce, camp_vale, camp_willow
    def join(*parts):
        return " ".join(p.strip() for p in parts if p.strip())
    north=camp_north.TEXT
    grove=camp_grove.TEXT
    request=camp_request.TEXT
    cont=camp_continued.TEXT
    reply=camp_hazel.ANSWER
    willow=camp_willow.TEXT
    julian=camp_alder.TEXT
    return {
        60854:"Monika, "+camp_advance.TEXT,
        60863:join(*camp_brook.TEXT[:3]),
        60876:join(*grove[:2],"Monika,",*grove[2:]),
        60888:join(*camp_vale.TEXT),
        60902:join(*camp_cedar.TEXT),
        60918:join(*north[:4],"Monika,",*north[4:]),
        60937:join(*request[:3],"Monika",*request[3:],"in Podorui."),
        60958:camp_podorui.TEXT[0],
        60962:join(*camp_podorui.TEXT[1:]),
        60972:join(*willow[:3],"Monika,",willow[3]),
        60989:join(*camp_maple.TEXT),
        61003:join("Monika,",*camp_birch.TEXT),
        61038:camp_next.LINES[0],
        61059:join(*camp_next.LINES[1:]),
        61071:join(*cont[:3],"Loanne.",*cont[3:],"Monika."),
        61108:join(*trial[3]["852"]["place"]["lines"]),
        61177:join(*camp_linden.TEXT),
        61185:"Guard Monika with your life.",
        61239:join(*camp_hazel.QUESTION,"Thomas?"),
        61252:join(*reply[:2],"Podorui",*reply[2:]),
        61274:join(camp_hazel.THANKS,"Thomas."),
        61311:join(camp_spruce.QUESTION[0],"Monika",camp_spruce.QUESTION[1]),
        61327:join(*julian[:2],"Julian."),
        61343:join(*julian[2:4]),
        61350:julian[4],
        61373:join(*camp_rowan.DRAFT[61373][0][2]),
        61383:"Come on, Sarah.",
        61412:join(*camp_rowan.CHANCE,*camp_rowan.DRAFT[61412][1][2]),
        61425:"Let's go, Sarah!",
        61436:join(*camp_rowan.DRAFT[61436][0][2]),
        61458:join(*camp_rowan.DRAFT[61458][0][2],"Brother."),
    }


def audit(trial):
    check(r.sha(trial[1])==trial[2]["sha256"]==rowan_expansion.PARENT,"Expected Rowan")
    events=script_progress.translated(trial)
    text=camp(trial)
    check(len(text)==31,"Incomplete default readings")
    for n,a,b in trial[4]:
        if n in batch.PILOT:
            continue
        event=trial[3][f"{n:03X}"]
        copy=bytes.fromhex(event["copy"])
        check(copy==trial[1][a:b],"Changed installed script")
        for item in event["passages"]:
            if not item.get("rows"):
                continue
            line=item["line"]
            check(line not in text and bytes.fromhex(item["payload"]) in copy,"Unverified source passage")
            text[line]=" ".join(t["text"] for t in item["rows"])
    check(events.keys()==text.keys() and len(text)==130,"Missing story lines")
    rows=[]
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        for line in sorted(text):
            raw,=db.execute("SELECT en FROM messages WHERE line=?",(line,)).fetchone()
            source=expand(raw)
            group="Same wording" if wording(source)==wording(text[line]) else "Review"
            rows.append(dict(line=line,event=f"{events[line]:03X}",steam=raw,source=wording(source),
                             current=wording(text[line]),group=group))
    return rows


def write(root,trial):
    rows=audit(trial)
    root.mkdir(exist_ok=True,parents=True)
    counts=Counter(t["group"] for t in rows)
    (root/"lines.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
    page=['''<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Steam wording · Rowan</title><style>
body{font:17px/1.52 system-ui;margin:auto;max-width:1120px;padding:20px;color:#182c32;background:#f7f6ee}
header{padding:20px;background:#163941;color:#fffbef;border-radius:10px}h1{font:38px Georgia;margin:5px}
nav{padding:15px 5px;position:sticky;top:0;background:#f7f6ee}button,input{padding:9px;font:inherit}
button{background:#185448;color:white;border:0;border-radius:7px}article{border-top:1px solid #abbbb6;padding:13px;scroll-margin-top:90px}
article[data-edit="1"]{border-left:5px solid #c4691b;background:#fff6e7}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}small{color:#326b62;font-weight:700}
p{margin:.4em 0 1em}summary{cursor:pointer;color:#815127}pre{white-space:pre-wrap}
@media(max-width:630px){.grid{grid-template-columns:1fr;gap:0}nav{position:static}}
</style><header><h1>Steam wording and Rowan</h1>''',
          f'<p>{counts["Same wording"]} matching passages · {counts["Review"]} for review · 130 beyond the pilot</p></header>',
          '''<p>The left column uses the supplied Steam English with default names. The right column shows the
          current 4 MiB preview with default names. Line wrapping and pauses are ignored. Expand a row to
          inspect the source controls. Highlighted differences are open for restoration or editorial review.</p>
          <nav><button id="toggle">Show all</button> <input type="search" id="q" placeholder="Find a word or ID" aria-label="Find a word or ID"> <span id="n"></span></nav>''']
    for item in sorted(rows,key=lambda t:(t["group"]!="Review",t["line"])):
        key=item["line"]
        note='<p>Earlier spacing choice for “Our trek to Podorui”. Recheck the gaps with Steam’s full text.</p>' if key==61252 else ''
        page.append(f'<article id="L{key}" data-edit="{int(item["group"]=="Review")}"><b>{key} · Event {item["event"]} · {item["group"]}</b>'
                    f'<div class="grid"><div><small>Steam</small><p>{escape(item["source"])}</p></div>'
                    f'<div><small>Rowan</small><p>{escape(item["current"])}</p></div></div>{note}'
                    f'<details><summary>Source controls</summary><pre>{escape(item["steam"])}</pre></details></article>')
    page.append('''<script>
const q=document.querySelector('#q'),button=document.querySelector('#toggle')
let all=!!location.hash
function render(){
 let n=0
 document.querySelectorAll('article').forEach(a=>{
 a.hidden=(!all && a.dataset.edit==="0") || !a.textContent.toLowerCase().includes(q.value.toLowerCase())
 if(!a.hidden)n++
 })
 document.querySelector('#n').textContent=n+" passages"
 button.textContent=all?"Show differences":"Show all"
}
button.onclick=()=>{all=!all;render()}
q.oninput=render
render()
</script></html>''')
    (root/"index.html").write_text("\n".join(page))
    return counts
