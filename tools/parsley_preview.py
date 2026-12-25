"""Before and after evidence and private staging for Parsley."""
import argparse
import json
from . import parsley_checks as suite,marjoram_preview as parent
from .fennel_preview import STYLE,pic
from .remaster import check

p,root=suite.p,suite.root
TARGET=p.r.WORK/'parsley-hardware/RS3-Parsley-ExHiROM.sfc'


def validate(report):
    parent.validate_common(report,p.SHA,'Parsley',[453,148,154,85,1405],5437)
    rescue,volley=report['rescue'],report['volley']
    check(rescue['sha256']==volley['trial']==p.SHA and volley['control']==p.STORY and
          report['safety']['routing']['marked']==3616,'Incorrect Parsley controls')
    check([rescue[k]for k in ('records','marks','pictures')]==[10,202,174]and
          rescue['inn']==dict(ticks=34700,party=23578,clock=7,pictures=13,restore=11822,contact=19651,
                              identical=11410),'Incomplete prison checks')
    check(set(rescue['cases'])==set(p.rescue.CASES),'Missing prison route')
    for case,data in rescue['cases'].items():
        if case.startswith('key'):
            expected=dict(names=0,ink=0 if case.endswith('-base')else 6,gaps=0,waits=2,handoff=11122+int(case[3]))
        elif case=='control':
            expected=dict(names=9,ink=0,gaps=0,waits=11,handoff=11824)
        else:
            expected=dict(names=5 if case in p.rescue.CUSTOM else 6,ink=60,gaps=7,waits=14,
                          handoff=12944 if case=='slow'else 11824)
        check(data==expected,'Changed prison measurements '+case)
    for name,party,visible,final in [('ellen',35510,34,0),('sarah',35870,78,441),('monika',35810,0,0)]:
        check([volley[name][k] for k in ('party','visible','video','final_bytes')]==[party,visible,28301,final],
              'Missing Rapid Volley evidence '+name)
    check(set(report['battle_routes'])==set(suite.oregano_battle_routes.MANIFEST)
          and sum(report['battle_routes'].values())==369 and all(n>0 for n in report['battle_routes'].values()),'Missing routes')


def stage(image,report):
    validate(report)
    return parent.private_copy(image,TARGET,p.SHA,'Parsley')


def gallery(report):
    validate(report)
    def prison(case,tick,label):
        return pic(root,p.ROOT/'prison'/case/'katarina'/f't{tick}.png',label)
    def battle(side,tick,label):
        return pic(root,p.ROOT/'battle'/side/'sarah'/f'{tick}.png',label)
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Parsley · Out of the dungeon</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / PARSLEY / PRIVATE 8 MiB TRIAL</small>
<h1>Out of the dungeon</h1>
<nav><a href="../prison/index.html">Full conversation</a><a href="../prison/index.html#key">The key</a>
<a href="../battle/index.html">Rapid Volley</a><a href="../../story-map/parsley/index.html">Story tracker</a>
<a href="spells/index.html">42 spells</a></nav>
<h2>Katarina’s rescue</h2><p>The two versions reach the rescue on the same controller sequence. The English text uses 14 stops. The next scene begins on the same frame, and the inventory returns at tick 11,822.</p>
<section>''',prison('control',11428,'Before · the rescue'),prison('trial',11428,'After · Steam dialogue'),
    '''</section><p>The recorded opening follows the ordinary rescue. To check the alternate dialogue we set the key flag in memory to each of its two values. The tracker counts that script as translated and still awaits an ordinary visit.</p><section>''',
    prison('key1-base',11208,'Before · assisted key case'),prison('key1',11208,'After · assisted key case'),
    '''</section><aside>Ten new Steam entries bring the total to <b>453 across 148 scripts</b>. Of the 154 scripts reached across eight openings, 85 now have at least one translated passage.</aside>
<h2>Rapid Volley</h2><p>Sarah and Ellen have new English titles. The earlier title on Monika’s route retains its placement and timing.</p><section>''',
    battle('control',15274,'Before · Sarah’s route'),battle('trial',15274,'After · the attack title'),
    battle('control',24902,'Before · the victory notice'),battle('trial',24902,'After · Sarah acquires Rapid Volley'),
    '''</section><p>The comparison checks 84,903 frame pairs across three routes. The only visible differences are the two 34-frame attack titles and the 44-frame victory notice.</p>
<h2>After the rescue</h2><section>''',
    prison('control',18070,'Before · the gate'),prison('trial',18070,'After · the gate'),
    f'''</section><p>The longer walk to Myules moves one test-controller press six frames earlier. All 13 reference pictures, seven processor and sound samples and the final 11,410 full memory comparisons agree.</p>
<aside><a href="../../../docs/parsley.md">Verification notes</a> ·
<a href="../../../docs/hardware-parsley.md">Console checklist</a> · <a href="results.json">Measurements</a>
<p>Private cartridge SHA-256 <code>{p.SHA}</code></p></aside></main></html>''']
    (root/'index.html').write_text(''.join(page))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify(gallery=True)
    gallery(report)
    (root/'results.json').write_text(json.dumps(report,indent=2))
    if args.stage:
        print(stage(p.read(),report))
