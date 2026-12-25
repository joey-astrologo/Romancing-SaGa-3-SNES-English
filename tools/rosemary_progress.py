"""Compare recorded opening routes and link the captures behind each milestone."""
import json
import re
from . import rosemary as z, project_progress
from .marjoram_progress import BUILDS, counts, STYLE, pic
from .remaster import check


def write():
    data={k:counts(k) for k in (*BUILDS,'oregano','parsley','rosemary')}
    (entries,scripts,both,visited),routes=data['rosemary']
    first,prev=data['nutmeg'][0],data['parsley'][0]
    check((entries,scripts,both,visited)==(457,150,87,154),'Unexpected Rosemary ledger')
    proof=json.loads((z.FINAL/'results.json').read_text())
    orders=proof['army']['orders']
    check(z.read()==(z.r.WORK/'rosemary-hardware/RS3-Rosemary-ExHiROM.sfc').read_bytes()
          and proof['sha256']==orders['sha256']==z.SHA,'Trial mismatch')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Through Rosemary</title>
<style>{STYLE}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
td,th{{padding:.45em;border-bottom:1px solid #38565b;text-align:right}}th:first-child{{text-align:left}}
article{{overflow:auto}}meter{{width:100%;accent-color:#93eac7}}.change{{color:#ffdaa1}}
</style><main><small>ROMANCING SAGA 3 / PRIVATE PLAYTEST / 25 DECEMBER</small>
<h1>Project progress</h1><p>Latest verified private trial · Rosemary</p>
<nav><a href="campaign/index.html">Before and after</a><a href="../story-map/rosemary/index.html">Story tracker</a>
<a href="../rosemary-hardware/RS3-Rosemary-ExHiROM.sfc">Play Rosemary · 8 MiB</a>
<a href="../../docs/hardware-rosemary.md">FXPak Pro checklist</a></nav>
{project_progress.overview()}
<h2 id="story">{entries} Steam story entries · {scripts} scripts</h2>
<aside>Since <a href="../parsley/progress.html">Parsley</a> we’ve added <strong>{entries-prev[0]} entries across {scripts-prev[1]} more scripts</strong>, {orders['slots']} army commands, formation selection and two of Monika’s attack titles. Over {len(data)-1} batches since Nutmeg, the story count rose by {entries-first[0]} entries and {scripts-first[1]} scripts.</aside>
<p>The campaign replay reaches {orders['natural']} commands. We showed the other {orders['assisted']} by changing the menu IDs at a checkpoint. These checks cover lettering and placement. Playing through to unlock all the tactics remains ahead.</p><section>''']
    def card(path,url,title):
        page.append('<div>'+pic(z.ROOT,z.r.WORK/(path+'.png'),title)+f'<a href="{url}/index.html">Compare · {title}</a></div>')
    card('rosemary/army-joined/orders/ordinary/goblins','army-joined/orders','Army commands')
    card('rosemary/army-joined/formation/trial/first_prompt','army-joined/formation','Formation choice')
    card('rosemary/gates/first-trial/options','gates','Loanne gate · assisted')
    card('rosemary/battle/trial/monika/17820','battle','Artful Slash')
    page.append(f'''</section><h2>Eight opening routes</h2>
<p>Of {visited} distinct scripts reached, <strong>{both} ({both/visited:.0%}) have at least one English passage</strong>. This measures the recorded routes only. A script can have multiple branches, and a recording may visit a different branch. The other {visited-both} include scripts that control events. A script can run without showing any text.</p>
<article><table><thead><tr><th>Character</th><th>Parsley</th><th>Rosemary</th><th>Scripts with English</th></tr></thead><tbody>''')
    for hero,(n,total) in routes.items():
        a,b=data['parsley'][1][hero]
        cls=' class="change"' if a!=n else ''
        page.append(f'<tr{cls}><th>{hero.title()}</th><td>{a} / {b}</td><td>{n} / {total}</td><td><meter max="{total}" value="{n}">{n}/{total}</meter></td></tr>')
    page.append('''</tbody></table></article><p>Katarina and Thomas visit a shared script, so adding the rows would count some changes twice. Both new gate speeches needed temporary story flags to display.</p>
<details><summary>Story progress by build</summary><p>Each Steam entry counts once across all pages. Menus, combat graphics and item names are separate.</p>
<article><table><thead><tr><th>Build</th><th>Entries</th><th>Scripts with English</th><th>Visited with English</th></tr></thead><tbody>''')
    for key,((n,s,b,v),_) in data.items():
        page.append(f'<tr><th><a href="../story-map/{key}/index.html">{key.split("-")[0].title()}</a></th><td>{n}</td><td>{s}</td><td>{b} / {v}</td></tr>')
    page.append('''</tbody></table></article></details><h2>Testing and remaining work</h2>
<p><a href="../../docs/rosemary.md">Rosemary</a> passed 214 targeted tests. We checked saves, all 42 spells and 360 forest exits. Two Mesen runs differed on 32 Squall stills. All matched prior captures for the same frame and all 43 accompanying files agreed. The physical console check remains open.</p>
<p>Later quests, alternate outcomes, endings, the business game, remaining menus and battle text, proofreading and full playthroughs are still ahead. The <a href="../../docs/preview-juniper-events.md">standard 4 MiB ROM and IPS</a> remain Juniper Events.</p>
<h2 id="next">In testing · Tarragon</h2><p>The <a href="../story-map/tarragon/index.html">working tracker</a> shows 460 Steam entries in 153 scripts, with English in 90 of 154 visited scripts. The pub now responds to party size. We are checking <a href="../tarragon/battle/index.html">ten battle notices</a> and <a href="../oregano-menu/victory/paired/index.html">names in army victories</a>.</p><p>The approved layouts center Tatyana’s answer and keep the inn question visible in B. They passed together in the <a href="../tarragon/myules/index.html">combined Myules trial</a>.</p><section>''')
    card('tarragon/pub/trial/cold/alone','../tarragon/pub','Solo pub visit')
    card('tarragon-party/paired/trial/natural/refusal','../tarragon-party/paired','Tatyana’s reply')
    card('tarragon/cry/reading/female-go-narrow/options','../tarragon/cry/reading','Inn A · original window')
    card('tarragon/cry/reading/female-go-wide/options','../tarragon/cry/reading','Inn B · wider window · selected')
    html=''.join(page)+'</section></main></html>'
    for target in re.findall(r'(?:href|src)="([^"]+)"',html):
        if target.startswith('#'):
            check(f'id="{target[1:]}"' in html,'Missing anchor '+target)
        else:
            check((z.ROOT/target).is_file(),'Missing link '+target)
    (z.ROOT/'progress.html').write_text(html)


if __name__=='__main__':
    write()
