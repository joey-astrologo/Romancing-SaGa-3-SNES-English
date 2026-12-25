"""Summarize successive verified ledgers, separating visited scripts from translated records."""
import json
from . import marjoram as m
from .fennel_preview import STYLE,pic
from .remaster import check

ROOT=m.ROOT
BUILDS=('nutmeg','clove','anise','saffron-a','basil','thyme','sage','dill','fennel','marjoram')


def counts(key):
    data=json.loads((m.r.WORK/'story-map'/key/'records.json').read_text())
    rows=data['events']
    stats=data['stats']
    per_route={}
    for hero,total in stats['routes'].items():
        seen=[row for row in rows if hero in row['seen']]
        check(len(seen)==total,'Changed route count')
        per_route[hero]=(sum(bool(row['translated'])for row in seen),total)
    totals=(len({item[0]for row in rows for item in row['translated']}),
            sum(bool(row['translated'])for row in rows),
            sum(bool(row['translated']and row['seen'])for row in rows),sum(bool(row['seen'])for row in rows))
    check(totals==tuple(stats[k]for k in ('records','scripts','both','observed')),'Changed coverage')
    return totals,per_route


def write():
    data={k:counts(k)for k in BUILDS}
    check(data['nutmeg'][0]==(359,130,63,131) and data['basil'][0]==(382,139,77,152)
          and data['marjoram'][0]==(432,146,84,154),'Wrong batch totals')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Progress through Marjoram</title>
<style>{STYLE}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}td,th{{padding:.5em;border-bottom:1px solid #38565b;text-align:right}}th:first-child{{text-align:left}}article{{overflow:auto}}meter{{width:100%;accent-color:#93eac7}}article tr:last-child{{color:#ffdaa1}}
</style><main><small>ROMANCING SAGA 3 / PRIVATE TESTS / 25 DECEMBER</small>
<h1>From Nutmeg to Marjoram</h1>
<aside>Nine batches added <strong>73 Steam entries</strong> and brought English to <strong>16 more scripts</strong>. The last five batches account for 50 entries and seven scripts.</aside>
<p>Thomas can reach the Pidona Jewel from power-on through 13 victories. The shared storm, bedroom exchange and chancellor’s visit now use Steam dialogue. Ellen’s Knee Split notice restores the earlier exit timing.</p>
<section>''']
    for target,path,label in [('second/index.html','marjoram/second/door/normal/katarina/t8490','Katarina answers the door'),
             ('../marjoram-knee/joined/index.html','marjoram-knee/joined/Luna/trial/mastery','Ellen masters Knee Split'),
             ('../fennel/fixed/bedroom/index.html','fennel/fixed/bedroom/normal/monika/t6418','Monika’s bedroom scene'),
             ('../dill/aligned/vendor/index.html','dill/aligned/vendor/buy/trial/1035','Purchasing spells')]:
        page.append('<div>'+pic(ROOT,m.r.WORK/(path+'.png'),label)+f'<a href="{target}">Compare · {label}</a></div>')
    page.append('''</section><h2>Story coverage</h2><p>Each Steam entry counts once, even when it spans several pages. Each script counts as soon as one passage is in English. A script may still have Japanese text on the same route or another branch.</p>
<article><table><tr><th>Tracker</th><th>Steam entries</th><th>Scripts with English</th><th>Visited with English</th></tr>''')
    for k,((entries,scripts,both,seen),_) in data.items():
        label=k.split('-')[0].title()
        page.append(f'<tr><th><a href="../story-map/{k}/index.html">{label}</a></th><td>{entries}</td><td>{scripts}</td><td>{both} / {seen}</td></tr>')
    page.append('''</table></article><h2>Eight opening routes</h2>
<p>The routes overlap. Together they reached 154 different scripts. Of those, 84 have some English and 70 have none recorded. Each bar covers only the scripts visited by that replay. Route lengths vary.</p>
<table><tr><th>Character</th><th>Nutmeg</th><th>Marjoram</th><th>Visited with English</th></tr>''')
    for hero,(n,total)in data['marjoram'][1].items():
        a,b=data['nutmeg'][1][hero]
        page.append(f'<tr><th>{hero.title()}</th><td>{a} / {b}</td><td>{n} / {total}</td><td><meter min="0" max="{total}" value="{n}">{n}/{total}</meter></td></tr>')
    page.append('''</table><h2>What remains</h2>
<p>We’re working on Katarina’s confrontation and Khalid’s tavern scene. The later quests, alternate outcomes, endings, business game, remaining menus and battle text still need coverage. The script counts cannot tell us the share of the whole game completed.</p>
<p>Marjoram passed 360 forest exits, 42 spell announcement checks, nine save writes and 27 reloads. Physical testing remains open.</p>
<nav><a href="second/index.html">Marjoram comparisons</a><a href="../../docs/marjoram.md">Verification</a>
<a href="../../docs/hardware-marjoram.md">FXPak Pro</a><a href="../marjoram-hardware/RS3-Marjoram-ExHiROM.sfc">Private 8 MiB trial</a></nav>
</main></html>''')
    (ROOT/'progress.html').write_text(''.join(page))


if __name__=='__main__':
    write()
