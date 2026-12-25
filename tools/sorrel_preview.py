"""A local review page for the combined test. The playable build remains separate."""
import json
import re
from . import sorrel_checks as tests, marjoram_preview as earlier
from .fennel_preview import STYLE,pic
from .remaster import check

v,root=tests.v,tests.root
progress=(478,161,156,92,1390)


def validate(report):
    earlier.validate_common(report,v.SHA,'Sorrel',list(progress),5975)
    check(report['sources']['routes']['khalid']==41,'Wrong Loanne route')
    check(report['blanking']==dict(case='list/c3',controls=4,writes=54,max_clocks=24),'Unexpected spell timing')
    a=report['army']
    check(a==dict(sha256=v.SHA,pictures=88,samples=8430,frames=[51630,54318],
                  reference=dict(sha=v.army.phase.SHA,assisted=8430,phase=2380,fallback=4122,luna=54318,default=51630)),
          'Missing strategy evidence')
    check(report['memory']==dict(palace=24851,hall=11734,**{k:3022 for k in tests.memory.hall.EDITS}),
          'Incomplete post-award recording')
    e=report['ellen']
    check(e['trial']==v.SHA and e['control']==v.HASHES['quiet'] and e['routing']==229379 and e['markers']==194
          and e['cpu']==dict(identical=6156,new=7,rejected=38),'Wrong dialogue dispatch')
    expected=dict(walk=dict(frames=[7928,7928],pictures=42,windows=27,palette=58),
                  slow=dict(frames=[3061,3181],pictures=28,windows=27,palette=62))
    expected.update({key:dict(frames=[2406,2406],pictures=6,windows=4,palette=58)for key in v.visit.EDITS})
    check(e['cases']==expected,'Incomplete pub replay')
    check(report['growth']==dict(control=v.HASHES['no_growth'],trial=v.SHA,layout=v.LAYOUT,field=137415,
          turns=129416,frames=2519,visible=66,ram=148,cpu=63,draw_phase=[61109],
          memory=v.growth.g.MEMORY[v.LAYOUT],notices=4),'Growth evidence changed')
    check(report['matrix']==dict(layout=v.LAYOUT,cases=468,actors=6,positions=6,skills=11,pools=2,translated=18,
          fallback=450,states=2808,corrected=204,cpu_differences_before=1206,
          ram_differences_before=702,incorrect_fallbacks=0),'Incomplete growth dispatch')
    s=report['squall']
    check(s['logs']==43 and s['pictures']==65 and 0<=s['repeat_differences']<65,'Incomplete spell comparison')


def gallery(report):
    validate(report)
    page=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Sorrel study</title>
<style>{STYLE} h3{{margin:1.6em 0 .6em}}nav{{margin-top:1em}}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE EMULATOR TEST / SORREL {v.PAIR}</small>
<h1>Khalid’s road to Loanne</h1>
<aside>These captures come from the combined trial. It uses the wider battle notice and clears the active speaker’s box. Both layouts are still under review. <a href="../../../../chervil/cage/index.html">Chervil</a> remains the playable build.</aside>
<nav><a href="#awards">Army awards</a><a href="#pub">Ellen at the pub</a><a href="#growth">Growth notices</a>
<a href="../../../../story-map/sorrel/index.html">Story tracker</a></nav>
<p>The opening recordings now reach 156 distinct scripts. Of these, 92 have at least one English entry. The full ledger has 478 Steam entries in 161 scripts. Khalid’s trip to the pub adds two recorded scripts, including the conversation with Ellen.</p>
<h2 id="awards">Learning new strategies</h2>
<p>These two victories teach Rear March and Swift March. Timing matters here. The <a href="../../../../oregano-menu/victory/edited/phase/index.html">first attempt with Luna</a> changed the second fight’s outcome. The corrected renderer keeps the same results, orders and return to the field.</p>"""]
    def pair(title,left,right,before='Before',after='Sorrel'):
        page.append('<h3>'+title+'</h3><section>'+pic(root,left,before)+pic(root,right,after)+'</section>')
    army=v.ROOT/'army'
    for name,label in [('one-a','The commander’s name'),('one-b','Rear March'),('two-b','Swift March')]:
        pair(label,v.army.phase.v.ROOT/'paired/control'/(name+'.png'),army/'default'/(name+'.png'))
    pair('Typing the same name',army/'default/one-a.png',army/'matrix/05-Khalid.png','Default','Typed at a checkpoint')
    pair('Luna’s first victory',v.army.phase.e.ROOT/'luna/control/name.png',army/'luna/name.png')
    page.append("""<p>The other nine strategy IDs retain their previous messages here. The test checks 34 combinations of names and orders. On the way to Loanne, 56 bytes of old lettering stay in work RAM. A second replay confirms every other byte matched in 87,959 samples.</p>
<h2 id="pub">Ellen at the pub</h2>
<p><a href="../ellen/index.html">Read the exchange and check the edited names</a> · <a href="../../../../chervil-scene/windows.html">Compare clearing and scrolling</a></p>""")
    visit=v.ROOT/'loanne'
    pair('Khalid speaks',visit/'control/walk/page0.png',visit/'trial/walk/page0.png')
    pair('The period follows the live name',visit/'trial/walk/page10.png',visit/'trial/WWWWWWWW/name.png',
         'Default','Eight W’s at a checkpoint')
    pair('Ellen joins',visit/'control/walk/together.png',visit/'trial/walk/together.png')
    page.append("""<p>Steam uses 14 pauses here and Japanese uses 12. In the ordinary replay both heroes step outside together at the same time. Fire and shelf colors briefly differ at 58 pixels in the pub. The street pictures match exactly. Waiting an extra second at each pause adds two seconds to the English replay.</p>
<h2 id="growth">Thomas’s battles</h2><p><a href="../battle/index.html">All four notices</a> · <a href="../../../../coriander-battle/comparison.html">Compare width and height</a></p>""")
    for name,t in [('Bow',57825),('SP',61125),('Spear/Shortsword',104694)]:
        pair(name,*(v.ROOT/'battle'/side/f'growth{t}.png' for side in ('control','trial')))
    page.append(f"""<p>One intermediate glyph draws differently during SP. The 63 CPU and sound checkpoints agree. The first implementation changed 204 unrelated combinations in an assisted test. The corrected version matches all 450 that must keep their original behavior, and all 18 that should display the new lettering.</p>
<h2>Regression checks</h2><p>Four recordings isolated a small timing difference at the end of the Sparkling Mist menu test. During vertical blank, 54 brightness writes moved by up to 24 master clocks on the same scanlines. The brightness values and battle states match.</p><p>The recorded tests include 13 victories, 360 forest exits and 27 save reloads. Mesen returned different buffered pictures at {report['squall']['repeat_differences']} of 65 capture points during two Squall runs. All have earlier matches at the same frame and the 43 binary and log files agree.</p>
<nav><a href="spells/index.html">42 spells</a><a href="results.json">Measurements</a><a href="../../../../../docs/sorrel.md">Test notes</a></nav>
<p><code>{v.SHA}</code></p></main></html>""")
    html=''.join(page)
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    for url in re.findall(r'(?:href|src)="([^"]+)"',html):
        check((f'id="{url[1:]}"'in html)if url.startswith('#')else(root/url).is_file(),'Missing page link '+url)
    (root/'index.html').write_text(html)


if __name__=='__main__':
    report=tests.verify(gallery=True)
    gallery(report)
    print(root/'index.html')
