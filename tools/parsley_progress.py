"""Private progress report from the verified opening ledgers and actual captures."""
import re
from . import parsley as p
from .marjoram_progress import BUILDS, counts, STYLE, pic
from .remaster import check


def write():
    data={k:counts(k) for k in (*BUILDS,'oregano','parsley')}
    (entries,scripts,both,visited),routes=data['parsley']
    first,previous=data['nutmeg'][0],data['marjoram'][0]
    check((entries,scripts,both,visited)==(453,148,85,154),'Unexpected Parsley ledger')
    check(p.read()==(p.r.WORK/'parsley-hardware/RS3-Parsley-ExHiROM.sfc').read_bytes(),'Trial mismatch')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Through Parsley</title>
<style>{STYLE}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
td,th{{padding:.45em;border-bottom:1px solid #38565b;text-align:right}}th:first-child{{text-align:left}}
article{{overflow:auto}}meter{{width:100%;accent-color:#93eac7}}tbody tr:last-child{{color:#ffdaa1}}
</style><main><small>ROMANCING SAGA 3 / PRIVATE PLAYTEST / 25 DECEMBER</small>
<h1>Through Parsley</h1>
<nav><a href="rescue/index.html">Compare screenshots</a><a href="../story-map/parsley/index.html">Story tracker</a>
<a href="../parsley-hardware/RS3-Parsley-ExHiROM.sfc">Play Parsley · 8 MiB</a>
<a href="../../docs/hardware-parsley.md">FXPak Pro checklist</a></nav>
<h2>{entries} Steam story entries · {scripts} scripts</h2>
<aside>The {len(data)-1} batches since Nutmeg added <strong>{entries-first[0]} entries</strong> and brought English to <strong>{scripts-first[1]} more scripts</strong>. The two since Marjoram added {entries-previous[0]} entries in Katarina’s palace and prison scenes.</aside>
<p>Each image opens at full size. The comparison links show both versions.</p><section>''']
    for path,url,title in [
        ('oregano/palace/normal/katarina/t9628','../oregano/palace','Confrontation in Loanne'),
        ('parsley/prison/trial/katarina/t11428','prison','The rescue'),
        ('parsley/battle/trial/sarah/15274','battle','Sarah uses Rapid Volley'),
        ('parsley/battle/trial/sarah/24902','battle','Sarah’s victory notice')]:
        page.append('<div>'+pic(p.ROOT,p.r.WORK/(path+'.png'),title)+f'<a href="{url}/index.html">Compare · {title}</a></div>')
    page.append(f'''</section><h2>Eight opening routes</h2>
<p>The controller recordings reach {visited} different scripts. <strong>{both} ({both/visited:.0%}) have at least one English passage</strong> and {visited-both} have none recorded. The routes overlap and cover different amounts of play. An English passage can belong to a different branch of a visited script. This measure cannot tell us the percentage of the whole game translated.</p>
<article><table><thead><tr><th>Character</th><th>Nutmeg</th><th>Parsley</th><th>Scripts with English</th></tr></thead><tbody>''')
    for hero,(n,total) in routes.items():
        a,b=data['nutmeg'][1][hero]
        page.append(f'<tr><th>{hero.title()}</th><td>{a} / {b}</td><td>{n} / {total}</td><td><meter max="{total}" value="{n}">{n}/{total}</meter></td></tr>')
    page.append('''</tbody></table></article><h2>Story progress by build</h2>
<p>Each Steam entry counts once across all pages. Menus, combat graphics and item names are tracked separately. Select a build to explore its scripts.</p>
<article><table><thead><tr><th>Build</th><th>Entries</th><th>Scripts with English</th><th>Visited with English</th></tr></thead><tbody>''')
    for key,((n,s,b,v),_) in data.items():
        page.append(f'<tr><th><a href="../story-map/{key}/index.html">{key.split("-")[0].title()}</a></th><td>{n}</td><td>{s}</td><td>{b} / {v}</td></tr>')
    page.append('''</tbody></table></article><h2>What we’ve tested</h2>
<p><a href="../../docs/parsley.md">Parsley</a> passed 188 targeted tests including a rerun, the three-emulator save checks, 360 forest exits and <a href="rescue/spells/index.html">42 spell checks</a>. The rescue restores equipment on the original frame. The key response used assisted tests. A regular playthrough and physical console check are still open.</p>
<p>The earlier <a href="../elm-tests/help/index.html">145 help descriptions</a> and <a href="../../docs/inventory.md">241 item translations</a> have separate checks. Some items still have Japanese names.</p>
<h2>In testing · Rosemary</h2><section>''')
    for sub,label in [('control','Parsley · original orders'),('trial','Rosemary · six orders on Khalid’s route')]:
        page.append(pic(p.ROOT,p.r.WORK/'rosemary/army'/sub/'goblins.png',label))
    page.append('''</section><p><a href="../rosemary/army/index.html">Compare the army menus</a>. The <a href="../rosemary/orders/index.html">45-order study</a> covers six commands in normal play and 39 with assisted menu IDs. All 20 pictures matched in the regular replay after adding the 39 commands. Victory messages still use the original text.</p>
<p>Compare the <a href="../oregano-menu/formation/guarded/index.html">formation prompt</a>, <a href="../parsley-dialogue/local/index.html">gate conversations</a> and <a href="../parsley-battle/proof/index.html">Monika’s two battle titles</a>. These changes are in combined testing and remain separate from Parsley.</p>
<p>Later quests, alternate outcomes, endings, the business game, remaining menus and battle text, proofreading and full playthroughs are still ahead. The <a href="../../docs/preview-juniper-events.md">4 MiB ROM and IPS</a> remain Juniper Events.</p></main></html>''')
    html=''.join(page)
    for target in re.findall(r'(?:href|src)="([^"]+)"',html):
        check((p.ROOT/target).is_file(),'Missing link '+target)
    (p.ROOT/'progress.html').write_text(html)


if __name__=='__main__':
    write()
