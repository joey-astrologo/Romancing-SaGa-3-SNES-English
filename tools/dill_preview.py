"""Dill photo report and private staging. Keep the standard Juniper pair separate."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from . import dill_checks as suite
from .remaster import check

d,root=suite.d,suite.root
r=d.r
TARGET=r.WORK/'dill-hardware/RS3-Dill-ExHiROM.sfc'


def validate(data):
    j,m,c,g=data['journey'],data['mikhail'],data['battle'],data['guest']
    check(data['sha256']==m['image']==j['sha256']==c['trial']==g['sha256']==data['formation']['sha256']
          ==data['safety']['routing']['sha256']==d.SHA and c['control']==d.DIGESTS['no_battle'],'Wrong Dill version')
    stats=data['sources']
    check([stats[k]for k in ('records','scripts','observed','both','leads')]==[412,144,154,82,1429]
          and len(stats['routes'])==8 and stats['routes']['thomas']==66 and
          data['routing']==[dict(slots=3072,bank53=4495,bank55=391,samples=229379)]*2 and
          [data['safety']['routing'][k] for k in ('probes','arrival_marks','audience_marks')]==[244226,4495,391],
          'Missing script or event tests')
    check(tuple(j['wins'])==d.t.b.s.t.RESULTS and tuple(map(tuple,j['money']))==d.t.b.s.t.PURSE and
          (j['frames'],j['samples'],j['stills'],j['buttons'])==(137415,24,68,[]) and
          (g['controller'],len(g['cases']))==(80100,11) and all(z['gap']==5 for z in g['cases'].values()) and
          {k:(v['runs'],v['pictures'],v['frames'])for k,v in data['town'].items()}==suite.TOTALS,
          'Incomplete journeys')
    weather=data['storm']
    check(weather['records']==10 and set(weather['cases'])=={'Monika','Luna',*suite.dill_weather.NAMES}
          and all(x['rows']==51 and x['pages']==16 and x['timed']==[66,68] for x in weather['cases'].values())
          and [m[k]for k in ('records','paths','lines','calls','late_matches')]==[8,344,100,18,22],
          'Incomplete opening checks')
    v=data['vendor']
    check(set(v)==set(d.menu.MODES) and [sum(z[k]for z in v.values())for k in ('states','beam','call','ppu')]==
          [16931,31024,531,218] and sum(len(z['poses'])for z in v.values())==97 and
          [c[k]for k in ('casts','pictures','samples','field','battle')]==[13,428,7849,24851,68481]
          and all(abs(a-b)<=1 for a,b in c['margins']),'Incomplete spell shop or skill comparisons')
    check(data['spells']['distinct']==42 and data['spells']['writes']==125830 and
          data['margins']==dict(centered=14,preserved=28) and data['keyboard']==dict(screens=238,joins=64)
          and data['sarah']['samples']==35870 and set(data['menus'])=={'skills','spells','wide'}
          and data['wallet']['forest']==8 and data['wallet']['snapshots']==90 and len(data['items'])==8
          and len(data['formation']['formations'])==8 and data['routes']['army']==19700,'Incomplete regression')
    for name,count in [(0,59),(5,107),(6,120)]:
        check({int(k):z for k,z in data['exits'].items()}[name]==dict(pairs=120,before=count,after=count,
              earlier=0,later=0,same=count,neither=120-count,capped_delta_frames=0),'Changed encounter')
    safety=data['safety']
    check(len(safety['boot'])==12 and safety['saves']['writes']==9 and safety['saves']['reloads']==27
          and safety['player']['imports']==6 and
          [data['batteries'][k]for k in ('imports','writes','restarts')]==[24,3,3],'Missing battery tests')


def stage(image,report):
    validate(report)
    check(r.sha(image)==d.SHA,'Wrong Dill image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent)as tmp:
            out=Path(tmp)/TARGET.name
            out.write_bytes(image)
            check(out.read_bytes()==image,'Truncated ROM')
            os.link(out,TARGET)
    check(TARGET.read_bytes()==image,'Conflicting Dill trial')
    return TARGET


def gallery(report):
    validate(report)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Dill · A storm over Loanne</title>
<style>body{background:#11232b;color:#f3ecdb;max-width:1100px;margin:auto;padding:4%;font:17px/1.55 system-ui}
h1,h2,strong{color:#ffdb96}h1,h2{font:normal 2em Georgia}h1{font-size:clamp(42px,7vw,84px);margin:.25em 0}
a,small,figcaption{color:#9ee3dc}nav{display:flex;flex-wrap:wrap;gap:1em}p{max-width:75ch}
section{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr))}
figure{margin:0}img{width:100%;image-rendering:pixelated}h2{border-top:1px solid #467078;padding-top:1em}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:.6em;border-bottom:1px solid #37525b}
td:first-child,th:first-child{text-align:left}code{overflow-wrap:anywhere}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TRIAL / DILL</small><h1>A storm over Loanne</h1>
<p>Monika and Katarina overhear a plot. Mikhail gives orders at the camp. All 18 new passages use the Steam text.
The spell shop and three more battle announcements are in English.</p>
<nav><a href="storm/index.html">Monika and Katarina</a><a href="mikhail/index.html">Mikhail</a>
<a href="vendor/index.html">Spell shop</a><a href="combat/index.html">Battle skills</a>
<a href="spells/index.html">42 spells</a><a href="../../story-map/dill/index.html">Story tracker</a></nav>
<h2>Progress since Sage</h2>
<table><thead><tr><th>Story measure</th><th>Sage</th><th>Dill</th></tr></thead><tbody>
<tr><td>Distinct Steam entries</td><td>394</td><td>412</td></tr>
<tr><td>Scripts with some English</td><td>142</td><td>144</td></tr>
<tr><td>Scripts visited by controller</td><td>154</td><td>154</td></tr>
<tr><td>Visited scripts with some English</td><td>80</td><td>82</td></tr></tbody></table>
<p>All eight protagonists have controller recordings. Script lengths vary and some English scenes still have Japanese branches.
These figures measure the work we can verify so far. The tracker excludes shops and battle labels.</p>''']
    def pair(title,note,left,right,first='Sage'):
        page.append(f'<h2>{title}</h2><p>{note}</p><section>')
        for label,file in [(first,left),('Dill',right)]:
            check((root/file).exists(),'Missing comparison '+file)
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{file}"><img src="{file}" loading="lazy" alt="{title} · {label}"></a></figure>')
        page.append('</section>')
    for title,note,n in [('Monika at the window','The wider window gives each sentence a line. The two automatic holds last 66 and 68 frames.',1198),
                         ('Tonight we strike','Steam’s two sentences fit in the small speech bubble.',1739),
                         ('An order to the guards','The live name keeps a five-pixel gap after “that”. The storm report shows the default and five edited names.',2621)]:
        pair(title,note,f'storm/control/katarina/t{2578 if n==2621 else n}.png',f'storm/trial/katarina/t{n}.png')
    pair('At the camp','The title now scrolls. Mikhail’s route runs 330 frames longer, about 5½ seconds. All 22 later pictures match at that offset.',
         '../../dill-mikhail/reference/native/walk/t1200.png','mikhail/walk/t1200.png')
    for title,mode,n,note in [('Buying a spell','buy',1035,'The controller hint uses the SFC X button.'),
                              ('Changing schools','decline',1155,'This assisted test shows the warning before replacing an existing school.')]:
        pair(title,note,f'vendor/{mode}/control/{n}.png',f'vendor/{mode}/trial/{n}.png','Before the shop change')
    pair('Demilune','The battle report checks 13 uses of Demilune, Alarm and Lightspeed across 428 frames.',
         'combat/control/59475.png','combat/trial/59475.png','Before the battle change')
    page.append('''<h2>What passed and what remains</h2>
<p>Thomas’s 137,415-frame trip and all 360 forest comparisons match the previous controls. Nine writes and 27 reloads passed on three emulator cores. A physical test is still open.
The next palace scene has 16 matched entries left to translate. Some skill rows and victory messages remain Japanese.</p>
<nav><a href="../../../docs/dill.md">Test notes</a><a href="results.json">Measurements</a>
<a href="../../../docs/hardware-dill.md">Console checklist</a><a href="../../sage/progress.html">Six earlier batches</a></nav>''')
    page.append(f'<p>SHA-256 <code>{d.SHA}</code></p></main></html>')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify()
    validate(report)
    suite.dill_weather.gallery(root/'storm')
    d.guard.gallery(root/'mikhail')
    d.menu.gallery(root/'vendor',d.read('no_menu'),d.read())
    d.battle.gallery(root/'combat')
    suite.dill_spells.gallery()
    gallery(report)
    if args.stage:
        print(stage(d.read(),report))
