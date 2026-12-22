"""Generate the offline, private pilot assessment from the latest local build."""
from collections import defaultdict
from contextlib import closing
from html import escape
import json
import sqlite3

from . import feasibility as f
from .build import WORK
from .remaster import check

HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romancing SaGa 3 · Translation pilot</title>
<style>
*{box-sizing:border-box}body{background:#10161e;color:#faf5df;margin:auto;padding:24px;max-width:1100px;font:16px/1.5 system-ui}
h1,h2,h3{line-height:1.2}h1{font:600 clamp(2rem,5vw,3.25rem)/1.1 Georgia,serif;margin:12px 0}
h2{border-top:1px solid #40505a;padding-top:24px;margin:32px 0 16px;color:#f4cc86}
p,td{color:#cfdae5}a,summary,small{color:#91d9ca}nav{display:flex;gap:1em;flex-wrap:wrap}
details{background:#19232f;margin:7px 0;padding:10px 16px;border-radius:6px}
summary{cursor:pointer;font-weight:600}table{width:100%;border-collapse:collapse;text-align:left}
td,th{border-bottom:1px solid #344859;padding:8px;vertical-align:top;overflow-wrap:anywhere}
tr:last-child td{border:0}th{font-size:0.9rem}td{font-variant-numeric:tabular-nums}
.line{table-layout:fixed;font-size:.9rem;min-width:615px}.line th:first-child{width:23%}
.line th:last-child{width:16%}.line td{white-space:pre-line}.scroll{overflow:auto}
.bar{display:grid;grid-template-columns: minmax(9em,1fr) 3fr 5em;align-items:center;gap:12px;margin:12px 0}
.bar b{text-align:right;font-variant-numeric:tabular-nums}.track{background:#273647;border-radius:4px}
.fill{height:13px;background:#72cbbd;border-radius:4px}.warn .fill{background:#edb966}
@media(max-width:600px){body{padding:16px}.bar{font-size:.86rem;gap:5px}details{padding:10px}}
</style><main id="top"><small>ROMANCING SAGA 3 &nbsp; / &nbsp; JAPANESE REV 1 &nbsp; / &nbsp; PRIVATE ANALYSIS</small>
<h1>Translation pilot</h1>
<p>Use the remaster as the English source. Verify each passage in its SFC event and plan for more storage. All figures below describe the supplied files.</p>
<nav><a href="#events">Script</a><a href="#sizes">Storage</a><a href="#names">Names</a>
<a href="#review">Inspect individual matches</a></nav>"""

GROUPS = {
    "supported": "Unflagged with a nearby match",
    "unflagged": "Unflagged without a nearby match",
    "reflow": "Different text layout",
    "sfc_auto_wrap": "Automatic SFC line break",
    "directives_differ": "Different variable or command counts",
    "overlap": "Overlapping unique matches",
    "no_english_text": "No English prose",
    "japanese_in_english": "Japanese in the English field",
    "reference_token": "Numeric markers in the English field",
}


def bar(label, value, total, warn=False):
    percent = 100 * value / total if total else 0
    return (f'<div class="bar{" warn" if warn else ""}"><span>{escape(label)}</span>'
            f'<div class="track"><div class="fill" style="width:{percent:.2f}%"></div></div>'
            f'<b>{value:,}</b></div>')


def table(headers, rows, style=""):
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>"
                   for row in rows)
    return f'<div class="scroll"><table class="{style}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def examples(db, totals):
    groups = defaultdict(list)
    query = """SELECT e.line,event_id,offset,size,e.ja,e.en,m.en_cells,e.flags,neighbors
               FROM event_review e JOIN messages m USING(line)
               WHERE e.status='unique_candidate' ORDER BY event_id,offset,e.line"""
    for line, event, start, size, ja, en, cells, flags, neighbors in db.execute(query):
        key = f.priority(set(flags.split(",")) - {""})
        if key == "unflagged" and neighbors:
            key = "supported"
        model = f.budget(json.loads(cells)) if key in ("supported","unflagged","reflow","sfc_auto_wrap") else None
        pair = f"{size} → {model if model is not None else '—'}"
        groups[key].append((f"{line} · {event:03X}\n{start:06X}", ja, en or "—", pair))
    check(groups.keys() <= GROUPS.keys() and sum(map(len, groups.values())) == totals["unique"],
          "Review groups changed")
    for key, title in GROUPS.items():
        rows = groups[key]
        if not rows:
            continue
        yield f"<details><summary>{title} · {len(rows):,}</summary>"
        yield table(["Line · Event / Offset", "Remaster Japanese", "Remaster English", "Bytes"], rows, "line")
        yield "</details>"


def page(db, report):
    measures = report["feasibility"]
    check(measures == f.summaries(db), "Rebuild the database and report together")
    script = measures["script"]
    total = script["total"]
    fixed = measures["fixed"]
    parts = [HEADER, '<h2 id="events">From script blocks to review candidates</h2>',
             '<p>Each row narrows the preceding set. A nearby match is a reason to review a passage first. Only a live trace can confirm the use of the text.</p>']
    for key, label in (("japanese_blocks","With Japanese text"), ("unique","One byte match"),
                       ("unique_english_lead","English lead"), ("unflagged","No flags"),
                       ("supported","Nearby support")):
        parts.append(bar(label, total[key], total["japanese_blocks"]))
    parts.append(f'<p>Of {script["nonempty_events"]:,} nonempty SFC events, {script["events_with_english_lead"]:,} contain a unique match with an English lead. Each event can contain many lines, multiple paths or only commands.</p>')
    parts.append('<h2 id="sizes">Which texts outgrow the original space?</h2><p>Gold shows the share exceeding each original span. The right column counts those over budget. Assume one byte per printable ASCII character, preserve known name, pause and line break commands, and skip unmodeled characters or commands. Pixel width still needs testing.</p>')
    for label, group in (("Dialogue",script["by_kind"]["text"]), ("Choices",script["by_kind"]["choice"]),
                         ("Fixed names",fixed["total"])):
        parts.append(bar(f'{label} / {group["modeled"]:,}', group.get("over",0), group["modeled"], True))
    parts.append('<h2 id="names">Name tables</h2><p>Agreement requires consistent source records and a populated English field. The size model excludes Japanese placeholders and special encodings.</p>')
    parts.append(table(["Category","Slots","Bytes per slot","Agree","Modeled","Too long"],
                       ((k.replace("_"," ").title(), v["slots"], v["width"], v.get("consistent",0),
                         v.get("modeled",0), v.get("over",0)) for k,v in fixed["by_category"].items())))
    parts.append('<h2 id="review">Inspect individual matches</h2><p>Expand any group to compare the original language columns. Each match appears once under its first review issue. Line numbers are decimal. Event IDs and file offsets are hexadecimal. Bytes show the original span followed by the storage estimate. A dash means no estimate.</p>')
    parts.extend(examples(db, total))
    return "\n".join(parts + ['<p><a href="#top">Back to top</a> · Keep this report private. It contains extracted game text.</p></main></html>'])


if __name__ == "__main__":
    with closing(sqlite3.connect((WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        html = page(db, json.loads((WORK/"report.json").read_text()))
    output = WORK / "feasibility.html"
    output.write_text(html, encoding="utf-8")
    print(output)
