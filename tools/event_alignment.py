"""Read-only Japanese message leads on instruction boundaries in the Rev 1 archive."""
from collections import Counter,defaultdict
from contextlib import closing
from html import escape
import json
import re
import sqlite3

from . import event_rebuild as archive, regression as r, sfc, windows
from .remaster import check

PLACE=re.compile(r"\*place \$([0-9A-Fa-f]{2})")


def literal(symbol):
    code=sfc.control(symbol)
    match=PLACE.fullmatch(symbol)
    if match:
        return bytes((0x3B,int(match[1],16)))
    return code


def stretches(rom,records,forms):
    """Keep real command boundaries including the second byte of each substitution."""
    for entry in records:
        pc=entry["start"]
        current=[]
        for code,args,count in entry.get("ops",()):
            op=windows.Op(pc,code,tuple(args),count,extra_format=forms.get(code))
            raw=op.encode()
            check(rom[pc:pc+len(raw)]==raw,"Changed instruction in "+entry["id"])
            if op.glyph or code in (0x24,0x2C,0x3B,0x4A):
                current.append((pc,raw))
            elif current:
                yield entry["id"],current
                current=[]
            pc+=len(raw)
        if current:
            yield entry["id"],current
        check(pc==entry["start"]+entry["length"],"Incomplete event "+entry["id"])


def unknowns(symbols,codes,items,known):
    """Reject contradictory kanji, control operands and glyphs with another reading."""
    proposed={}
    for char,token,(_,raw) in zip(symbols,codes,items):
        if token is not None:
            if raw!=token:
                return None
        elif raw in known or char.startswith("*") or len(raw)!=2 or not 32<=raw[0]<=35:
            return None
        elif "ぁ"<=char<="ヿ" or proposed.get(raw,char)!=char:
            return None
        else:
            proposed[raw]=char
    if len(set(proposed.values()))!=len(proposed):
        return None
    return proposed


def locate(streams,source,known,*,omit_breaks=False):
    lookup=defaultdict(list)
    items=[]
    for event,run in streams:
        section=[pair for pair in run if not omit_breaks or pair[1]!=b"\x24"]
        for n,(_,code) in enumerate(section):
            lookup[code].append((len(items),n))
        items.append((event,section))
    inv=sfc.reverse(known)
    hits={}
    for line,seq in source.items():
        if omit_breaks:
            seq=tuple(s for s in seq if s!="*newline")
        codes=[literal(s) or inv.get(s) for s in seq]
        if any(c is None and s.startswith("*") for c,s in zip(codes,seq)):
            continue
        anchors=[i for i,(s,c) in enumerate(zip(seq,codes)) if c and not s.startswith("*")]
        if len(anchors)<(6 if omit_breaks or None in codes else 3) or codes.count(None)*3>len(anchors):
            continue
        index=min(anchors,key=lambda i:len(lookup[codes[i]]))
        for block,n in lookup[codes[index]]:
            event,run=items[block]
            start=n-index
            end=start+len(seq)
            if start<0 or end>len(run):
                continue
            window=run[start:end]
            pairs=unknowns(seq,codes,window,known)
            if pairs is not None:
                pos,token=window[-1]
                hits.setdefault(line,[]).append(dict(event=event,start=window[0][0],end=pos+len(token),
                    proposals={code.hex().upper():s for code,s in pairs.items()}))
    return hits


def classify(streams,source,known):
    exact=locate(streams,source,known)
    relaxed=locate(streams,source,known,omit_breaks=True)
    frequency=Counter(tuple(s for s in seq if s!="*newline") for seq in source.values())
    votes=defaultdict(lambda:defaultdict(set))
    reverse=defaultdict(set)
    results={}
    for line,seq in source.items():
        hits=exact.get(line) or relaxed.get(line)
        if not hits:
            continue
        text=tuple(s for s in seq if s!="*newline")
        distinct={(p["event"],p["start"]) for p in hits}
        possible={(p["event"],p["start"]) for p in relaxed.get(line,[])}
        if frequency[text]!=1 or len(distinct|possible)!=1:
            group="Repeated"
        elif line not in exact:
            group="Check line breaks"
        elif hits[0]["proposals"]:
            group="Check glyphs"
            for raw,char in hits[0]["proposals"].items():
                votes[raw][char].add(text)
                reverse[char].add(raw)
        else:
            group="Exact"
        results[line]=dict(group=group,hits=hits)
    for result in results.values():
        if result["group"]!="Check glyphs":
            continue
        proposed=result["hits"][0]["proposals"]
        if all(len(votes[raw])==1 and len(votes[raw][char])>=2 and len(reverse[char])==1
               for raw,char in proposed.items()):
            result["group"]="Corroborated glyphs"
    return results


def survey(db,rom):
    records=archive.extract(rom,extended=True)
    streams=list(stretches(rom,records,archive.supplemental(rom)))
    known={bytes.fromhex(code):letter for code,letter in db.execute("SELECT code,glyph FROM glyphs")}
    data={line:(json.loads(cells),label,status,ja,en) for line,cells,label,status,ja,en in
          db.execute("SELECT line,ja_cells,label,status,ja,en FROM messages WHERE status!='no_japanese_text' ORDER BY line")}
    source={line:tuple(sfc.symbols(row[0])) for line,row in data.items()}
    results=classify(streams,source,known)
    leads={}
    for line,item in results.items():
        _,label,status,ja,en=data[line]
        if status in ("unique_candidate","seed","ambiguous") or item["group"]=="Repeated":
            continue
        target,=item["hits"]
        if item["group"]=="Exact":
            inv=sfc.reverse(known)
            check(b"".join(literal(c) or inv[c] for c in source[line])==rom[target["start"]:target["end"]],
                  "Failed literal round trip")
        leads[line]=dict(label=label,previous=status,ja=ja,en=en,group=item["group"],**target)
    return dict(sha256=r.sha(rom),messages=len(source),matched=len(results),
                counts=dict(Counter(e["group"] for e in leads.values())),leads=leads)


def render(report):
    rows=report["leads"]
    page=["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RS3 · Japanese script matches</title><style>
body{background:#f3f0e7;color:#162d34;font:16px/1.45 system-ui;margin:auto;max-width:1120px;padding:1rem}
h1{font:2rem Georgia;margin:.25em 0}p{max-width:78ch}header{background:#15393c;color:#fffdeb;padding:1.3rem 1.6rem;border-radius:1rem}
nav{background:#f3f0e7;padding:1rem 0;position:sticky;top:0;display:flex;align-items:center;gap:.7rem;flex-wrap:wrap}
input,select{font:inherit;padding:.45rem;border:1px solid #789;border-radius:.3rem;max-width:95%}
article{display:grid;grid-template-columns:16rem 1fr 1.1fr;gap:1rem;background:#fff;margin-bottom:.55rem;padding:1rem;border-radius:.6rem}
[hidden]{display:none}section{white-space:pre-wrap}b,code,small{display:block}b{color:#1f654e}code{margin:.28rem 0}
small{color:#425460;overflow-wrap:anywhere}a{color:#035646}
@media(max-width:750px){article{grid-template-columns:1fr}nav{position:static}}</style>
<header><h1>Japanese script matches</h1>
<p>These leads connect Steam messages to locations in the Japanese cartridge. Some were already translated by hand.
The English column shows the Steam source. Use the separate playtest report to check what appears in the game.</p>
<p>Exact matches reproduce every byte using known glyphs and live controls. Other entries need a line break or character check.
Corroborated readings have at least two different source messages. The tool leaves the dictionary and ROM untouched.</p></header>
<nav><label>Evidence <select id="group"><option value="">All leads</option>"""]
    for key in ("Exact","Corroborated glyphs","Check glyphs","Check line breaks"):
        page.append(f'<option value="{key}">{key} ({report["counts"].get(key,0)})</option>')
    page.append('</select></label><input id="search" aria-label="Search" placeholder="Event, line, text or code">'
                '<output aria-live="polite" id="count"></output></nav>')
    for line,item in sorted(rows.items(),key=lambda pair:(pair[1]["event"],pair[1]["start"],pair[0])):
        pc=item["start"]+0xc00000
        codes=", ".join(k+" → "+v for k,v in item["proposals"].items())
        label=escape(item["label"] or "")
        page.append(f'<article id="L{line}" data-group="{item["group"]}"><div><b>{item["group"]}</b>'
                    f'<code>Event {item["event"]} · {pc>>16:02X}:{pc&65535:04X}</code>'
                    f'<a href="#L{line}">Line {line}</a> · {label}<small>{escape(codes)}</small></div>'
                    f'<section lang="ja">{escape(item["ja"])}</section><section>{escape(item["en"])}</section></article>')
    page.append("""<script>
const el=id=>document.getElementById(id), group=el("group"), search=el("search");
const rows=Array.from(document.querySelectorAll("article"));
function update(){
 const term=search.value.trim().toLowerCase();
 let shown=0;
 for(const row of rows){
  row.hidden=(group.value!=="" && group.value!==row.dataset.group)||!row.textContent.toLowerCase().includes(term);
  if(!row.hidden) shown++;
 }
 el("count").textContent=shown+" of "+rows.length+" leads";
}
search.addEventListener("input",update);
group.addEventListener("change",update);
update();
</script></html>""")
    return "\n".join(page)


def run(root):
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report=survey(db,r.rom_bytes())
    root.mkdir(exist_ok=True)
    (root/"leads.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    (root/"index.html").write_text(render(report))
    print(report["counts"])


if __name__=="__main__":
    run(r.WORK/"event-alignment")
