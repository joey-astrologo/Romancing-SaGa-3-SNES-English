"""Private comparison report for the Marjoram trial."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from . import marjoram_checks as suite
from .fennel_preview import STYLE,pic,room
from .remaster import check

f,r,root=suite.m,suite.r,suite.root
TARGET=r.WORK/'marjoram-hardware/RS3-Marjoram-ExHiROM.sfc'


def validate(report):
    validate_common(report,f.SHA,'Marjoram',[432,146,154,84,1417],4916)
    check(report['knee']['control']==f.DIGESTS['story'] and report['knee']['trial']==f.SHA
          and report['palette']==23700,'Wrong Marjoram control')
    check(report['hall']==dict(bsnes=188,bsnes2014_accuracy=376,snes9x=188),'Wrong hallway')
    check(set(report['door'])=={'normal','story','town','reader'},'Missing door replay')
    for name,replay in report['door'].items():
        digest=f.DIGESTS['story'] if name=='story' else f.SHA
        check(replay==dict(sha256=digest,visible=31,gaps=4,markers=93,waits=6,
                           next=9339 if name=='reader' else 9009,later=0 if name=='reader' else len(suite.marjoram_route.EXTRA)),
              'Missing door measurements')
    ellen=report['knee']['ellen']
    check(set(ellen)=={'Luna','WWWWWWWW'} and all(
          [row['motion'][k]for k in ('frames','visible','restored')]==[12001,44,452 if name=='Luna' else 0] for name,row in ellen.items())
          and [report['knee'][k]['files']for k in ('thomas','khalid')]==[100,72],'Incomplete mastery replays')
    check([report['knee'][h]['visible']for h in ('thomas','khalid')]==[42,85],'Missing mastery notices')


def validate_common(report,digest,title,coverage,markers):
    j,stats,cases=report['journey'],report['sources'],report['bedroom']['cases']
    check(report['sha256']==j['sha256']==report['bedroom']['sha256']
          ==report['formation']['sha256']==report['safety']['routing']['sha256']==report['guest']['sha256']==digest,'Wrong '+title+' image')
    check([stats[k]for k in ('records','scripts','observed','both','leads')]==coverage
          and len(stats['routes'])==8 and stats['routes']['thomas']==66
          and report['routing']==[dict(slots=3072,bank53=markers,bank55=391,samples=229379)]*2
          and [report['safety']['routing'][k]for k in ('probes','arrival_marks','audience_marks')]==[244226,markers,391],
          'Incomplete routing checks')
    check(set(cases)=={f'{case}/{hero}' for case in room.CASES for hero in room.HEROES} and
          report['bedroom']['markers']==328 and [sum(c[k]for c in cases.values())for k in ('live','visible','gaps')]==[90,780,75],
          'Missing bedroom checks')
    check(report['spells']['distinct']==42
          and report['spells']['writes']==125830 and report['margins']==dict(centered=14,preserved=28),
          'Missing battle checks')
    check(tuple(j['wins'])==f.f.t.b.s.t.RESULTS and tuple(map(tuple,j['money']))==f.f.t.b.s.t.PURSE and
          (j['frames'],j['samples'],j['stills'],j['buttons'])==(137415,24,68,[]) and
          (report['guest']['controller'],len(report['guest']['cases']))==(80100,11)
          and {k:(v['runs'],v['pictures'],v['frames'])for k,v in report['town'].items()}==suite.prior.old.TOTALS,
          'Incomplete journeys')
    check(report['keyboard']==dict(screens=238,joins=64) and report['sarah']['samples']==35870
          and set(report['menus'])=={'skills','spells','wide'} and len(report['items'])==8
          and report['wallet']['forest']==8 and report['wallet']['snapshots']==90
          and len(report['formation']['formations'])==8 and report['routes']['army']==19700,'Incomplete menu or army tests')
    for name,count in [(0,59),(5,107),(6,120)]:
        check({int(k):v for k,v in report['exits'].items()}[name]==dict(pairs=120,before=count,after=count,
              earlier=0,later=0,same=count,neither=120-count,capped_delta_frames=0),'Encounter mismatch')
    safety=report['safety']
    check(len(safety['boot'])==12 and safety['saves']['writes']==9 and safety['saves']['reloads']==27 and safety['saves']['screens']==171
          and safety['player']['imports']==6 and [report['batteries'][k]for k in ('imports','writes','restarts')]==[24,3,3],
          'Incomplete save checks')


def stage(image,report):
    validate(report)
    return private_copy(image,TARGET,f.SHA,'Marjoram')


def private_copy(image,target,digest,title):
    check(r.sha(image)==digest,'Wrong '+title+' image')
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with TemporaryDirectory(dir=target.parent)as tmp:
            out=Path(tmp)/target.name
            out.write_bytes(image)
            check(out.read_bytes()==image,'Truncated cartridge')
            os.link(out,target)
    check(target.read_bytes()==image,'Existing '+title+' trial differs')
    return target


def gallery(report):
    validate(report)
    knee=r.WORK/'marjoram-knee/joined/Luna'
    hall=f.ROOT/'hall/snes9x'
    content=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Marjoram · A visitor at the door</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / MARJORAM / PRIVATE 8 MiB TRIAL</small>
<h1>A visitor at the door</h1>
<nav><a href="door/index.html">All six pages</a><a href="../../marjoram-knee/joined/index.html">Mastery notices</a>
<a href="spells/index.html">42 spells</a><a href="../../story-map/marjoram/index.html">Story tracker</a>
<a href="../progress.html">Nine-batch progress</a></nav>
<h2>Katarina answers the chancellor</h2>
<p>Four Steam entries bring the total to <b>432 across 146 scripts</b>. Of 154 scripts encountered in the eight opening routes, 84 have at least some English. Many later areas still need mapping.</p>
<section>''',pic(root,root/'door/control/katarina/t8490.png','Fennel · the chancellor asks about Monika'),
    pic(root,root/'door/normal/katarina/t8490.png','Marjoram · the same exchange in Bold'),
    '''</section><p>The English conversation has six pauses. The reader can linger on any page. Taking an extra 5½ seconds across the exchange delayed the next scene by exactly that amount. All four replays preserved the five-pixel word gaps at Monika’s name.</p>
<h2>Ellen masters Knee Split</h2><section>''',
    pic(root,knee/'control/mastery.png','Before · with the door translation only'),
    pic(root,knee/'trial/mastery.png','After · the complete Marjoram trial'),
    '''</section><p>Both custom names passed. Against the earlier timing reference, the only visible differences across 24,002 frames were the two 44-frame notices. All 172 files from Thomas and Khalid matched Fennel.</p>
<h2>Continue and the four flames</h2>
<p>At frame 1,450 the only pixels that changed were inside the four flames. Compare the middle image with the last one. They match exactly on all three emulator cores.</p><section>''',
    pic(root,hall/'old/hall.png','Fennel · 1,450'),pic(root,hall/'new/hall.png','Marjoram · 1,450'),
    pic(root,hall/'phase/hall.png','Fennel · 1,449'),
    f'''</section><p>The test checked 9 save writes, 27 reloads and 171 screenshots. Physical testing is still open.</p>
<aside><a href="../../../docs/hardware-marjoram.md">Console checklist</a> ·
<a href="../../../docs/marjoram.md">Verification notes</a> · <a href="results.json">Measurements</a>
<p>Private ROM SHA-256 <code>{f.SHA}</code></p></aside></main></html>''']
    (root/'index.html').write_text(''.join(content))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify(gallery=True)
    gallery(report)
    from . import marjoram_progress
    marjoram_progress.write()
    (root/'results.json').write_text(json.dumps(report,indent=2))
    if args.stage:
        print(stage(f.read(),report))
