"""Join verified post-pilot scripts to the private Japanese/English source review."""
from collections import Counter
from contextlib import closing
from html import escape
import json
import sqlite3

from . import regression as r
from .remaster import check


def translated(trial):
    """Count lines once, including hand-mapped controls that defeated byte search."""
    _,_,audit,events,spans,_=trial
    targets={n for n,_,_ in spans}
    lines={}
    def add(line,event):
        check(isinstance(line,int) and event in targets and line not in lines,"Duplicate line or missing script")
        lines[line]=event
    for key,entry in events.items():
        event=int(key,16)
        if entry["pilot"]:
            continue
        for p in entry["passages"]:
            if p.get("rows"):
                add(p["line"],event)
    for key in ("852","853","854","855","856","857"):
        if key not in events:
            continue
        for name,value in events[key].items():
            if name in ("passages","open_entries","links","callees","copy","pilot"):
                continue
            for part in value if isinstance(value,list) else [value]:
                for line in [part["line"]] if "line" in part else part["lines"]:
                    add(line,int(key,16))
    check(len(lines)==audit["passages"],"Passage ledger is incomplete")
    return lines


def review(db,lines):
    hits={}
    for line,event,offset,neighbors in db.execute(
            "SELECT line,event_id,offset,neighbors FROM event_review WHERE status='unique_candidate'"):
        check(line not in hits,"Multiple unique hits")
        hits[line]=(event,offset,neighbors)
    seen=set()
    for line,label,kind,ja,en,status,flags in db.execute(
            "SELECT line,label,kind,ja,en,status,flags FROM messages WHERE status!='no_japanese_text' ORDER BY line"):
        event,offset,neighbors=hits.get(line,(None,None,0))
        if line in lines:
            check(event in (None,lines[line]),"Script data and event match disagree")
            event=lines[line]
            seen.add(line)
            group="Included"
        elif status=="unique_candidate" and neighbors and not flags:
            group="Supported lead"
        elif status=="unique_candidate":
            group="Check context"
        else:
            group="Other source"
        yield group,line,event,offset,label,kind,status,flags,ja,en
    check(seen==set(lines),"Missing source line")


def render(rows,title,results):
    counts=Counter(row[0] for row in rows)
    n=results["passages"]
    check(counts["Included"]==n,"Unverified report count")
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RS3 · Script review</title><style>
body{font:16px/1.5 system-ui;margin:0;background:#f5f3ed;color:#162f33}
main{max-width:1180px;margin:auto;padding:1.5rem} h1{font:2.4rem Georgia;margin:.2em 0}
a{color:#075b53}p{max-width:85ch}nav{position:sticky;top:0;background:#163c3d;color:white;padding:12px;display:flex;flex-wrap:wrap;gap:1em;align-items:center}
input,select{min-width:12em;font:inherit;padding:.35em}article{display:grid;grid-template-columns:12fr 17fr 21fr;gap:1em;border-bottom:1px solid #bbc5c0;padding:1rem .5rem}
[hidden]{display:none}small{display:block;color:#455d61}section{white-space:pre-wrap;overflow-wrap:anywhere}
[data-group="Included"]{background:#e0ede5} @media(max-width:690px){article{grid-template-columns:1fr}main{padding:.5rem}}</style><main>''',
          f'<a href="{escape(title.lower())}-preview.html">Back to {escape(title)} screenshots</a>',
          f'<h1>{n} passages beyond the pilot</h1><p>{results["events"]} relocated events · '
          f'{results["matrix"]["routes"]} replay routes · {results["matrix"]["markers"]:,} English markers</p>',
          '<p>These counts describe the verified cartridge. A relocated event can still contain Japanese. '
          'The source list contains Japanese-bearing Steam blocks, including fragments, repeats and material '
          'that may have no SFC counterpart. It cannot measure the percentage of the game translated.</p>',
          '<p>Each row shows the original Steam Japanese and English. Wording can differ in the cartridge. '
          'A supported lead has a unique byte match, nearby evidence and no review flags. '
          'Other source includes the earlier pilot. Only included lines count toward the total above.</p>',
          '<nav><select aria-label="Review group" id="filter">']
    for name in ("Included","Supported lead","Check context","Other source","All"):
        page.append(f'<option value="{name}">{name} · {counts.get(name,len(rows)):,}</option>')
    page.append('<input type="search" aria-label="Find a line, event or text" placeholder="Try 854 or openg12" id="query"><output aria-live="polite" id="total"></output></nav>')
    for group,line,event,offset,label,kind,status,flags,ja,en in rows:
        key=f"Event {event:03X}" if event is not None else "Unconfirmed"
        location=f" · {offset:06X}" if offset is not None else ""
        details=escape(" · ".join(str(s) for s in (label,kind,status,flags) if s))
        page.append(f'<article data-group="{group}" id="line-{line}"><div><b>{key} · {line}</b>'
                    f'<small>{group}{location}</small><small>{details}</small></div>'
                    f'<section lang="ja">{escape(ja or "")}</section><section>{escape(en or "—")}</section></article>')
    page.append('''</main><script>
const filter=document.querySelector('#filter'),query=document.querySelector('#query');
const rows=Array.from(document.querySelectorAll('article'),a=>[a,a.textContent.toLowerCase()]);
function update(){
 const term=query.value.trim().toLowerCase();
 let n=0;
 for(const [a,text] of rows){
  a.hidden=(filter.value!=='All'&&a.dataset.group!==filter.value)||!text.includes(term);
  if(!a.hidden)n++;
 }
 document.querySelector('#total').value=n+' rows';
}
filter.onchange=query.oninput=update;
if(location.hash.startsWith('#line-'))filter.value='All';
update();
</script></html>''')
    return "\n".join(page)


def write(trial,results,title):
    check(results["sha256"]==r.sha(trial[1])==trial[2]["sha256"],"Review requires verified image")
    lines=translated(trial)
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rows=list(review(db,lines))
    page=render(rows,title,results)
    (r.WORK/(title.lower()+"-script.html")).write_text(page,encoding="utf-8")
    return Counter(row[0] for row in rows)
