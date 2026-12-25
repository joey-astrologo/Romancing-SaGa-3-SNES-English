"""Prepare the private Oregano ROM and an illustrated regression report."""
import argparse
import json
from . import oregano_checks as suite,marjoram_preview as prior
from .fennel_preview import STYLE,pic
from .remaster import check

o,root=suite.o,suite.root
TARGET=o.r.WORK/'oregano-hardware/RS3-Oregano-ExHiROM.sfc'


def validate(report):
    prior.validate_common(report,o.SHA,'Oregano',[443,146,154,84,1412],5235)
    p=report['palace']
    check(p['sha256']==o.SHA and (p['records'],p['marks'],p['prepare'],p['gear'])==(13,319,6015,4)
          and p['town']==dict(ticks=34700,party=25380,after=22667,clock=9,pictures=12),'Incomplete palace checks')
    check(report['safety']['routing']['marked']==3616,'Incorrect retired guard markers')
    check(set(p['cases'])=={'control',*o.palace.scene.CASES},'Missing reading speed or name')
    for key,data in p['cases'].items():
        control=key=='control'
        check(data==dict(names=11 if control else 4 if key in ('Li','I','WWWWWWWW') else 5,
                         waits=17 if control else 18,ink=0 if control else 67 if key in ('unchanged','slow') else 55,
                         gaps=0 if control else 5,arrest={'slow':12297,'unchanged':10827}.get(key,10738)),
              'Wrong confrontation measurements '+key)


def stage(image,report):
    validate(report)
    return prior.private_copy(image,TARGET,o.SHA,'Oregano')


def gallery(report):
    validate(report)
    def shot(case,frame,title):
        return pic(root,o.palace.ROOT/case/'katarina'/f't{frame}.png',title)
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Oregano · The arrest in Loanne</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / OREGANO / PRIVATE 8 MiB TRIAL</small>
<h1>The arrest in Loanne</h1>
<nav><a href="../palace/index.html">Complete exchange</a><a href="../palace/index.html#names">Names</a>
<a href="../../story-map/oregano/index.html">Story tracker</a><a href="spells/index.html">Spell checks</a>
<a href="../../marjoram/progress.html">Earlier batches</a></nav>
<h2>Inside Monika’s room</h2>
<p>Katarina can stay and confront the chancellor or prepare first. Staying now gives her the full Steam exchange. The test also chooses to prepare and checks that the group never enters.</p>
<section>''',shot('control',9628,'Marjoram · the guards arrive'),shot('normal',9628,'Oregano · the same moment'),
    '''</section><p>Thirteen Steam records include one pause and the apology that was already in English. The other eleven bring the total to <b>443 unique entries in 146 scripts</b>. The script count stays the same because the apology already counted.</p>
<h2>Reading at different speeds</h2>
<section>''',shot('normal',10013,'Katarina challenges the guards'),shot('normal',10258,'Katarina bargains for Monika’s safety'),
    '''</section><p>There are 18 manual stops, one more than before. Reusing the previous button sequence delays the arrest by about 1½ seconds. Adjusting the test controller restores the earlier timing. Reading more slowly also reaches the arrest.</p>
<aside>Six English replays checked 354 visible lines, including retained lines, and 30 five-pixel word gaps. The I, Li and eight-W cases use temporary name substitutions in memory.</aside>
<h2>What gets taken</h2>
<section>''',shot('control',11000,'Marjoram · after the arrest'),shot('normal',11000,'Oregano · after the arrest'),
    f'''</section><p>We checked 329 bytes of equipment, inventory and storage on each side of the transfer. The ordinary route and an assisted case with protected gear and a stack of 98 items both matched the original behavior. The next prison conversation is still in Japanese in this trial.</p>
<p>The later walk through Myules and Pidona matched all 12 reference pictures and nine processor and sound samples. Across the broader suite, 95 town and palace runs covered 413 pictures. The save checks covered 9 writes and 27 reloads.</p>
<aside><a href="../../../docs/oregano.md">Verification notes</a> ·
<a href="../../../docs/hardware-oregano.md">Console checklist</a> · <a href="results.json">Measurements</a>
<p>Private cartridge SHA-256 <code>{o.SHA}</code></p></aside></main></html>''']
    (root/'index.html').write_text(''.join(page))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify(gallery=True)
    gallery(report)
    (root/'results.json').write_text(json.dumps(report,indent=2))
    if args.stage:
        print(stage(o.read(),report))
