"""Compare the local ledgers since Nutmeg, counting each Steam source once."""
import json
from . import sage as s
from .remaster import check

BUILDS=[
    ('nutmeg','Nutmeg',359,130,'Pidona inn, jewel and Settings','nutmeg/trial'),
    ('clove','Clove',361,130,'Locked door, forge and a controller route to the end of the inn quest','clove/snow'),
    ('anise','Anise',363,132,'Cave hint, family greeting, companion names and seven battle labels','anise/field'),
    ('saffron-a','Saffron A',374,136,'Castle welcome and return, Pidona arrival, Equipment totals','saffron/timed/A'),
    ('basil','Basil',382,139,'Grandfather’s assignment, two alternate replies and Events numbers','basil/synced'),
    ('thyme','Thyme',389,142,'Kitchen, guest rooms, five battle positions and Equipment changes','thyme/aligned'),
    ('sage','Sage',394,142,'Bedroom scene, Julian’s battle panels and Warehouse','sage/aligned')]


def write(*,verified=False):
    folder=s.ROOT
    rows=[]
    before=None
    for key,title,count,scripts,note,path in BUILDS:
        data=json.loads((s.r.WORK/'story-map'/key/'records.json').read_text())
        v=data['stats']
        lines={x[0]for ev in data['events']for x in ev['translated']}
        check(len(lines)==v['records']==count and v['scripts']==scripts,'Changed history '+key)
        if before is None:
            first=lines
        if key=='sage':
            check(lines-before==set(s.bedroom.PAGES) and lines>=before and lines>=first,'Changed Sage entries')
            if verified:
                check(data['sha256']==s.SHA and json.loads((s.FINAL/'results.json').read_text())['sha256']==s.SHA,
                      'Missing verified results')
            else:
                title+=' · testing'
                path='sage/timed/guest'
        before=lines
        check((s.r.WORK/path/'index.html').exists(),'Missing comparison '+key)
        rows.append(f"""<tr><th><a href="../{path}/index.html">{title}</a></th>
        <td><a href="../story-map/{key}/index.html">{count}</a></td><td>{scripts}</td>
        <td>{v['both']} / {v['observed']}</td><td>{note}</td></tr>""")
    phase='Verified in emulators' if verified else 'Combined tests in progress'
    mode='aligned' if verified else 'timed'
    cards=[]
    for title,label,section,fn in [('Castle Leonid','Monika’s live name and comma','guest','walk/t78033.png'),
                                   ('Julian','Headsplitter','combat','trial/julian/23180.png'),
                                   ('Warehouse','Storage commands and page labels','warehouse','many/trial/1335.png')]:
        img=f'{mode}/{section}/{fn}'
        check((folder/img).exists(),'Missing screenshot '+img)
        cards.append(f'<a href="{mode}/{section}/index.html"><img src="{img}" alt="{label}"><b>{title}</b><br>{label}</a>')
    (folder/'progress.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>RS3 · From Nutmeg to Sage</title>
<style>body{{font:17px/1.55 system-ui;background:#102324;color:#f5f0df;margin:auto;max-width:1100px;padding:4%}}
a{{color:#9ce4ca;text-underline-offset:.18em}}h1,h2,b,strong{{color:#ffe1a2}}h1,h2{{font-family:Georgia;font-weight:400}}
h1{{font-size:clamp(42px,6vw,75px);line-height:1.1;margin:.28em 0}}h2{{margin:1.6em 0 .4em}}
p{{max-width:78ch}}article{{overflow:auto}}table{{border-collapse:collapse;font-size:.94em;width:100%;font-variant-numeric:tabular-nums}}
th,td{{text-align:left;padding:.75em;border-bottom:1px solid #42625f}}td:last-child{{min-width:15em}}tr:last-child{{background:#20413c}}
section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(270px,100%),1fr));gap:16px}}
img{{width:100%;image-rendering:pixelated;display:block;margin-bottom:10px}}small{{letter-spacing:1px}}</style>
<main><small>RS3 &nbsp; / &nbsp; PRIVATE 8 MiB TRIALS &nbsp; / &nbsp; {phase}</small><h1>From Nutmeg to Sage</h1>
<p>Six batches added <strong>{len(lines-first)} distinct Steam entries</strong> and brought English to <strong>12 more scripts</strong>. Thomas’s controller route grew from 21 scripts to 66. It now reaches the Pidona Jewel from power-on.</p>
<section>{''.join(cards)}</section>
<h2>What changed</h2><p>Choose a build to see the pictures or an entry count to inspect its story tracker. The fourth column counts scripts with some English among those reached by controller.</p>
<article><table><thead><tr><th>Build</th><th>Entries</th><th>Scripts with English</th><th>Visited with English / visited</th><th>Highlights</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></article>
<h2>How far along is the translation?</h2>
<p>Of 154 visited scripts, 80 include English and 74 have no English recorded yet. Some scripts mix both languages. The recordings favor the openings and early quests. We still need to explore later quests, alternate outcomes and endings. A whole-game percentage would overstate what these visits tell us.</p>
<p>Outside the story tracker, the project covers 241 item names, 176 skills, 42 spells and 145 help entries. Fourteen item slots still use Japanese fallbacks. The business game and remaining graphics need separate review.</p>
<p><a href="../../PLAN.md">Project plan</a> · <a href="../../docs/regression.md">Test coverage</a> · <a href="../thyme/aligned/index.html">Thyme comparisons</a></p></main></html>''')
    return folder/'progress.html'
