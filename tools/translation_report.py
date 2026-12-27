"""Local, spoiler-gated inspection of the Phase 7A measurements."""
from collections import Counter
from html import escape
from . import batch,latin


def preview(row):
    """A measured ink example, without pretending it is a screenshot."""
    text=row['line'].replace('@',row['example'])
    pixels,_=latin.compose(text,batch.FONT)
    size=row['room']
    path=''.join(f'M{x} {y}h1v1h-1z' for x,y in sorted(pixels))
    return (f'<figure><svg viewBox="0 0 {size} 16" width="{size*3}" role="img" '
            f'aria-label="{escape(text)}" shape-rendering="crispEdges"><path fill="#fff" d="{path}"/></svg>'
            f'<figcaption>{row["event"]} · {row["ink"]} of {size} px · {escape(text)}</figcaption></figure>')


def table(title,headings,rows):
    body=[]
    for group,cells in rows:
        td=''.join('<td>'+escape(str(c or '—'))+'</td>' for c in cells)
        body.append(f'<tr data-kind="{escape(group)}">{td}</tr>')
    head=''.join(f'<th>{escape(x)}</th>' for x in headings)
    return f"""<details><summary>{title} · {len(body):,}</summary>
    <div class="tools"><input type="search" aria-label="Search {title}" placeholder="Search text or ID">
    <select aria-label="Filter {title}"><option value="">All entries</option></select>
    <output></output></div><div class="scroll"><table><thead><tr>{head}</tr></thead>
    <tbody>{''.join(body)}</tbody></table></div></details>"""


def render(d):
    t=d['lettering']
    c=t['counts']
    s=d['checks']
    proof=d['release']
    entries=d['rows']
    live=t['live']
    flags=sum(bool(r['unmatched']) for r in entries)
    only=sum(not r['fragments'] for r in entries)
    shared=sum(bool(r['shared']) for r in entries)
    repeat=sum(r['hits']>1 for r in entries)
    labels=Counter(r['status'] for r in d['labels'])
    sample=[next(x for x in live if x['event']=='909')]
    for key in ['Item','Number']:
        sample.append(min((x for x in live if x['kind']==key),key=lambda x:x['room']-x['ink']))
    page=f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Blackberry · Translation audit</title>
    <style>
    *{{box-sizing:border-box}}body{{margin:auto;max-width:1140px;padding:32px 5%;background:#faf8f1;color:#1b2c2d;font:16px/1.55 system-ui}}
    h1,h2{{font-family:Georgia,serif;line-height:1.12}}h1{{font-size:clamp(38px,6vw,62px);margin:.35em 0}}h2{{margin-top:1.4em}}
    strong,summary,a{{color:#075e58}}header{{border-top:5px solid #085f59;padding:22px 0}}
    header b{{text-transform:uppercase;font-size:13px;letter-spacing:.15em}}
    section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px}}
    section div,details,aside{{border:1px solid #dcdacd;background:#fffef9;border-radius:10px;padding:14px;margin:6px 0}}
    section strong{{display:block;font:700 33px Georgia}}aside{{background:#fff1d1}}
    details{{min-width:0}}summary{{cursor:pointer;font-weight:bold}}figcaption,small{{font-size:14px}}
    figure{{margin:20px 0}}svg{{display:block;max-width:100%;background:#112a53;border-right:2px solid #db9235;margin-bottom:6px}}
    .scroll{{overflow:auto;max-height:65vh}}table{{border-collapse:collapse;font-size:14px;width:100%;min-width:690px}}
    th,td{{padding:9px;vertical-align:top;text-align:left;border-bottom:1px solid #ddd;white-space:pre-line;overflow-wrap:anywhere;max-width:28em}}
    th{{position:sticky;top:0;background:#183c40;color:white}}tr:nth-child(even){{background:#f2f5f0}}
    .tools{{display:flex;gap:10px;align-items:center;margin:12px 0;flex-wrap:wrap}}
    input,select{{padding:8px;font:inherit;max-width:100%}}code{{overflow-wrap:anywhere}}
    </style><header><b>Private review · Blackberry · 7A</b>
    <h1>Translation audit</h1>Checks against the staged 8 MiB ROM and the local Steam archive.
    No gameplay edits. No new playthrough.</header>
    <section><div><strong>{len(entries):,}</strong>Steam records</div>
    <div><strong>{c['blocks']:,}</strong>field text blocks</div>
    <div><strong>{sum(x['values'] for x in live):,}</strong>layout cases</div>
    <div><strong>{c['skips']+c['tests']:,}</strong>skip and test sites</div></section>
    <h2>What needs a second look</h2>
    <aside><b>{flags} records</b> have at least one fragment the search could not locate in full.
    Another {only} contain only controls or variable text. These are leads for scene review.
    A name or item graphic can include the surrounding letters. A character branch may reuse the end of a sentence.
    Neither a search hit nor a gap establishes what players see.</aside>
    <p>All lists below start closed for spoilers. Search by Steam number, script number or wording.
    The three logged corrections were already present in Blackberry. The audit made no new edits.</p>
    <h2>What passed</h2>
    <ul><li>The published IPS reproduces the ROM from Japanese v1.1. The release hash, checksum, 86 glyphs,
    {s['pools']} script pools and {proof['choices']['original']} original choices passed their checks.</li>
    <li>All 185 help slots are accounted for, including two unused slots. The 145 skill and spell descriptions
    match their Steam page layouts. All 36 Events objectives and the formation help match the compiled data.</li>
    <li>Checked {s['battle']} battle directory slots, {s['army']} active army messages, battle graphic tiles and
    {s['assets']:,} bytes from all 12 business, minigame, map, tutorial and graphics layers.
    The earlier <a href="../blackberry/ending/index.html">ending report</a> includes {s['credits']['panels']} credit cards.</li>
    <li>The script scan checked {c['skips']:,} skips and both exits of {c['tests']:,} tests.
    It matched {c['seams']:,} repeated letters or spaces at block boundaries, including {c['interrupted seams']} across intervening instructions.
    The longest continuous run was {c['longest run']} blocks.</li></ul>
    <p>These are structural checks. They cannot exclude unknown graphics, a wrong speaker, timing issues, or clipping in
    a narrower window. The {c['native substitutions']} native substitution commands are separate from the template measurements.
    The <a href="../../docs/editorial.md">editing log</a> keeps the Steam wording policy and earlier exceptions.</p>
    <h2>Lettering and substitutions</h2>
    <details><summary>Three tight fits · reconstructed from Bold glyphs</summary>
    <p>The orange edge marks the end of the allocated tiles. These are font previews. The name, item or number
    is a test input and may exceed what a player normally encounters.</p>{''.join(map(preview,sample))}</details>"""
    page+=table('Live templates',['Script','Type','Template','Widest tested','Ink / budget','Cases'],
        ((x['kind'],[x['event'],x['kind'],x['line'],x['example'],f"{x['ink']} / {x['room']} px",x['values']])
         for x in sorted(live,key=lambda v:v['room']-v['ink'])))
    page+=table('Offset starts without a preceding matching block',['Script','Address','Previous bytes','Shift in px'],
                (('Offset',v) for v in t['joins']))
    page+='<p>Offset starts include intentional joins to other graphics and centering. They are listed for spacing review.</p>'
    page+='<h2>Steam comparison</h2><p>'+ ' · '.join(f'{escape(k)} {v:,}' for k,v in d['summary'].items())+'</p>'
    page+=f"""<p>The search ignores whitespace and pauses but retains punctuation and case. A group hit
    narrows the match to a release group. Called scripts use a direct reference. Joined text uses the
    source layout and separate panels. Branch and substitution rows are searched in fragments.
    The excerpt follows storage order. An @ marks variable text. Words can run together or appear partly hidden.</p>
    <p>{shared} records share wording with another ID and {repeat} have multiple substring hits.
    Repeated short replies, options and shared branches are common.</p>"""
    def category(r):
        if not r['fragments']:
            return 'Controls only'
        if r['unmatched']:
            return 'Partial text'
        return r['status']
    def row(r):
        detail=[r['note']]
        if r['unmatched']:
            detail.append(f"{r['unmatched']} of {r['fragments']} fragments unlocated")
        if r['elsewhere']:
            detail.append('Found in '+', '.join(r['elsewhere']))
        if r['shared']:
            detail.append('Same wording as '+', '.join(map(str,r['shared'])))
        if r['hits']>1:
            detail.append(f"{r['hits']} substring hits")
        return category(r),[r['line'],r['event'],r['status'],r['steam'],r['context'],'\n'.join(filter(None,detail))]
    headers=['Steam','Script','Evidence','Steam wording','Excerpt or reconstructed text','Notes']
    page+=table('Priority review',headers,(row(r) for r in entries if r['unmatched'] or not r['fragments']))
    page+=table('Logged corrections',headers,(row(r) for r in entries if r['status']=='Logged correction'))
    page+=table('All source records',headers,map(row,entries))
    page+=f"""<h2>Menu comparison</h2><p>{labels['exact']} exact matches, {labels['edited']} differences,
    {labels['different slot']} alternate slots and {labels['unmapped']} without a confirmed match in this comparison.
    Differences include accent markup and short labels. This table covers the shared reference labels.
    Later menu extensions and descriptions have separate checks.</p>"""
    page+=table('Reference labels',['Section','Field','Comparison','Steam','Installed','Notes'],
        ((x['status'],[x['group'],x['field'],x['status'],x['steam'],x['installed'],x['note']]) for x in d['labels']))
    page+=f"""<p><small>ROM SHA-256 <code>{proof['build']['sha256']}</code></small></p>
    <a href="audit.json">Audit data</a> · <a href="tests.log">Test run</a> ·
    <a href="../../docs/phase7a.md">Method and limits</a> · <a href="../blackberry/index.html">Release gallery</a>
    <script>
    for(const table of document.querySelectorAll('details:has(table)')){{
      const rows=Array.from(table.querySelectorAll('tbody tr'));
      const input=table.querySelector('input'), select=table.querySelector('select');
      for(const kind of new Set(rows.map(r=>r.dataset.kind))) select.add(new Option(kind,kind));
      const filter=()=>{{
        let visible=0;
        const query=input.value.toLowerCase().trim();
        for(const row of rows){{
          row.hidden=(select.value && row.dataset.kind!==select.value) || (query && !row.textContent.toLowerCase().includes(query));
          if(!row.hidden) visible++;
        }}
        table.querySelector('output').textContent=visible+' of '+rows.length;
      }};
      select.onchange=input.oninput=filter;
      filter();
    }}
    </script></html>"""
    return page
