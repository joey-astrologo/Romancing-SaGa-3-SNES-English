"""Measured route coverage alongside the project effort estimate."""
import json
import re
from . import chervil as c, project_progress
from .marjoram_progress import BUILDS, counts, STYLE, pic
from .remaster import check


def write():
    builds={k:counts(k) for k in (*BUILDS,'oregano','parsley','rosemary','chervil')}
    (entries,scripts,seen,total),routes=builds['chervil']
    previous,old=builds['rosemary']
    proof=json.loads((c.FINAL/'results.json').read_text())
    check((entries,scripts,seen,total)==(470,160,91,154) and previous==(457,150,87,154)
          and proof['sha256']==c.SHA and c.read()==(c.r.WORK/'chervil-hardware/RS3-Chervil-ExHiROM.sfc').read_bytes(),
          'Different installed trial or coverage')
    update=(f'Since Rosemary, Chervil added {entries-previous[0]} Steam entries and brought English to '
            f'{scripts-previous[1]} more scripts. Katarina’s opening reaches {seen-previous[2]} of these. '
            'The build also adds ten battle notices and restores the timing of other item drops. '
            'The overall estimate remains in the same range.')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Progress through Chervil</title>
<style>{STYLE}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}td,th{{padding:.42em;border-bottom:1px solid #38565b;text-align:right}}th:first-child{{text-align:left}}article{{overflow:auto}}meter{{width:100%;accent-color:#93eac7}}.new{{color:#ffdaa1}}
</style><main><small>ROMANCING SAGA 3 / PRIVATE PLAYTEST / 25 DECEMBER</small>
<h1>Project progress · Chervil</h1>
<nav><a href="cage/index.html">Before and after</a><a href="../story-map/chervil/index.html">Story tracker</a>
<a href="../chervil-hardware/RS3-Chervil-ExHiROM.sfc">Play Chervil · 8 MiB</a>
<a href="../../docs/hardware-chervil.md">FXPak Pro checklist</a></nav>
{project_progress.overview(spell_folder='cage',changes=update)}
<section>''']
    for path,label in [('refusals/natural/refusal','Tatyana’s reply'),('inn/female-go-wide/options','The question stays visible'),
                       ('show/trial/walk/reply','Katarina in the blue tent'),('battle/trial/notice61150','Cudgel pickup')]:
        page.append(pic(c.ROOT,c.ROOT/(path+'.png'),label))
    page.append(f'''</section><p>We used temporary quest flags for the inn and the blue tent. The pub and Thomas’s battle use ordinary controller inputs.</p>
<h2 id="story">{entries} Steam entries across {scripts} scripts</h2>
<aside>We reached {total} distinct scripts in the eight opening recordings. <strong>{seen} of them ({seen/total:.0%}) contain English</strong>, up from {previous[2]} in <a href="../rosemary/progress.html">Rosemary</a>. Some scripts control events without showing any text. Others have multiple branches, and the recording might follow a branch that still uses Japanese.</aside>
<p>Each Steam record counts once even if several speakers use it. A script visited by multiple characters counts once in the total. The recordings exclude visits that require temporary story flags.</p>
<article><table><thead><tr><th>Opening</th><th>Rosemary</th><th>Chervil</th><th>Scripts with English</th></tr></thead><tbody>''')
    for hero,(n,den) in routes.items():
        a,b=old[hero]
        cls=' class="new"' if a!=n else ''
        page.append(f'<tr{cls}><th>{hero.title()}</th><td>{a} / {b}</td><td>{n} / {den}</td><td><meter max="{den}" value="{n}">{n}/{den}</meter></td></tr>')
    page.append('''</tbody></table></article><details><summary>Story progress by build</summary>
<article><table><thead><tr><th>Build</th><th>Entries</th><th>Scripts with English</th><th>Visited with English</th></tr></thead><tbody>''')
    for key,((n,s,b,v),_) in builds.items():
        page.append(f'<tr><th><a href="../story-map/{key}/index.html">{key.split("-")[0].title()}</a></th><td>{n}</td><td>{s}</td><td>{b} / {v}</td></tr>')
    first=builds['nutmeg'][0]
    trial,_=counts('sorrel')
    check(first==(359,130,63,131) and trial==(478,161,92,156),'Recheck progress figures')
    page.append(f'''</tbody></table></article></details>
<p>Across the {len(builds)-1} steps from Nutmeg through Chervil, we added <b>{entries-first[0]} Steam entries</b> and brought English to <b>{scripts-first[1]} more scripts</b>. The opening recordings now reach {total-first[3]} additional scripts.</p>
<h2>What we checked</h2><p><a href="cage/index.html#pub">Robin and the Minstrel</a> get {proof['movies']['robin']/60:.2f} and {proof['movies']['minstrel']/60:.2f} seconds. We verified <a href="show/index.html">eight reactions</a>, 13 victories, 360 forest exits and 27 save reloads. An older Mesen test returned different stills on {proof['squall']['repeat_differences']} of 65 frames. All have matching earlier captures and unchanged logs. See the <a href="../../docs/chervil.md">test notes</a>.</p>
<h2 id="next">Next in testing</h2>
<p>The <a href="../sorrel/guarded/AB/campaign/index.html">Sorrel trial</a> adds Khalid’s conversation with Ellen, battle growth messages and edited names in army victories. Chervil remains the latest playable build.</p>
<section>''')
    for path,label in [('loanne/trial/walk/page0','Sorrel · Loanne pub'),('battle/trial/growth104694','Sorrel · Spear/Shortsword')]:
        page.append(pic(c.ROOT,c.r.WORK/'sorrel/guarded/AB'/(path+'.png'),label))
    page.append(f'''</section><p>The trial reaches {trial[0]} Steam entries in {trial[1]} scripts. Of {trial[3]} scripts visited, {trial[2]} have English. We checked the remaining {trial[3]-trial[2]} against the Japanese ROM. <a href="../sorrel/audit/index.html">Five have direct lettering</a>, including two at Thomas’s home in Pidona. Others may call scripts that still show Japanese.</p>
<h3>Separate experiments</h3>
<nav><a href="../chervil-julian/retimed/index.html">Julian at the pub</a>
<a href="../oregano-menu/victory/edited/phase/awards/paired/index.html">All 11 attack awards</a>
<a href="../sorrel-targets/index.html">Japanese battle targets</a></nav>
<p>We still need a console playtest of Chervil. The <a href="../../docs/preview-juniper-events.md">standard 4 MiB ROM and IPS</a> remain Juniper Events.</p></main></html>''')
    html=''.join(page)
    for url in re.findall(r'(?:href|src)="([^"]+)"',html):
        path,_,anchor=url.partition('#')
        check(not path or (c.ROOT/path).is_file(),'Missing link '+url)
        if anchor:
            target=(c.ROOT/path).read_text() if path else html
            check(f'id="{anchor}"' in target,'Missing anchor '+url)
    (c.ROOT/'progress.html').write_text(html)


if __name__=='__main__':
    write()
