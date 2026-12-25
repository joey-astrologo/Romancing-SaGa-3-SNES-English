"""Review and stage the private Rosemary cartridge after all joined checks."""
import argparse
import json
import re
from . import rosemary_checks as suite, marjoram_preview as earlier
from .fennel_preview import STYLE,pic
from .remaster import check

z,root=suite.z,suite.root
TARGET=z.r.WORK/'rosemary-hardware/RS3-Rosemary-ExHiROM.sfc'


def validate(result):
    earlier.validate_common(result,z.SHA,'Rosemary',[457,150,154,87,1401],5485)
    check(result['squall']['logs']==43 and result['squall']['pictures']==65 and
          0<=result['squall']['repeat_differences']<=63,'Incomplete Squall comparison')
    army,gates,battle=[result[k]for k in ('army','gates','battle')]
    check(army['formation']['trial']==army['orders']['sha256']==gates['sha256']==battle['trial']==z.SHA
          and army['six']['control']==z.HASHES['army'] and battle['control']==z.HASHES['combat'],
          'Mismatched Rosemary evidence')
    check([army['orders'][key]for key in ('slots','natural','assisted','pairs','pictures','battle','field')]==
          [45,6,39,8,20,19700,49130]and army['changes']==6712 and army['six']['strip_changes']==4403 and
          army['formation']['tiles']==2309 and army['formation']['menus']==4 and army['victories']['identical']==27,
          'Incomplete army comparison')
    check([gates[key]for key in ('marks','transfer','dispatch')]==[48,1360,229379] and
          set(gates['cases'])=={'Katarina',*suite.gates.party.FLAGS,*suite.gates.DUTY}and
          sum(c['photos']for c in gates['cases'].values())==68 and
          gates['cases']['Katarina']==dict(samples=18940,photos=17),'Missing gate paths')
    for hero,party in [('ellen',35510),('sarah',35870),('monika',35810)]:
        check(battle[hero]==dict(party=party,video=28301,visible=68 if hero=='monika'else 0),
              'Incomplete battle '+hero)
    check(battle['cpu']==9 and battle['memory']==415 and battle['delta']==z.battle.DELTA and
          result['wide']==dict(ellen=40,sarah=42,monika=37),'Missing title evidence')


def stage(image,result):
    validate(result)
    return earlier.private_copy(image,TARGET,z.SHA,'Rosemary')


def gallery(report):
    validate(report)
    def pair(folder,name):
        return ''.join(pic(root,z.ROOT/folder/side/(name+'.png'),caption)
                       for side,caption in [('control','Before'),('trial','Rosemary')])
    def gate(mode,name):
        return ''.join(pic(root,z.ROOT/'gates'/(mode+'-'+side)/(name+'.png'),'Assisted · '+caption)
                       for side,caption in [('control','Before'),('trial','Rosemary')])
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Rosemary · Army orders and the Loanne gate</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / ROSEMARY / PRIVATE 8 MiB TRIAL</small>
<h1>Leading the army</h1>
<nav><a href="../army-joined/orders/index.html">All 45 orders</a>
<a href="../army-joined/formation/index.html">Formation choices</a>
<a href="../gates/index.html">Loanne gate</a><a href="../battle/index.html">Monika’s battles</a>
<a href="../../story-map/rosemary/index.html">Story tracker</a><a href="spells/index.html">42 spells</a></nav>
<h2>Khalid’s first six orders</h2><section>''',pair('army-joined/orders','0'),
    '''</section><p>The first menu matches ordinary play. To see all 45 labels, we restored the same battle and temporarily changed the six IDs in the menu. The other 39 display tests leave their natural unlocks and effects to future playthroughs.</p>
<h2>Choosing a formation</h2><section>''',pair('army-joined/formation','first_prompt'),
    '''</section><section>''',pair('army-joined/formation','first_formation'),
    '''</section><p>Both fights use the Steam prompt. Column is selected in each fight. Echo Ctr appears as the second option. The victory messages use a narrower layout and still show the original Japanese.</p>
<aside>During 19,700 battle samples, only the order list and the formation prompt and choices changed. Both victories and the return to Loanne matched the reference.</aside>
<h2>The choice at Loanne</h2><p>The recorded controller route skips these two conversations. Temporary party and role flags let us see both, with Katarina’s sprite still on screen. The test presses Down, then Up, and checks both exits.</p><section>''',
    gate('first','talk'),'</section><section>',gate('first','options'),
    '''</section><h2>Mikhail’s reply</h2><section>''',gate('duty','duty'),
    '''</section><p>The gate checks cover 24 paired routes, including every value of the four-bit role flag. The earlier trial moved the whole event and changed a later encounter. Rosemary leaves the original entry points in place and switches to the English lines only when the character speaks.</p>
<h2>Artful Slash and Knee Split</h2><section>''',
    ''.join(pic(root,z.ROOT/'battle'/side/'monika'/'17820.png',label)for side,label in [('control','Before'),('trial','Rosemary')]),
    '</section><section>',
    ''.join(pic(root,z.ROOT/'battle'/side/'monika'/'22800.png',label)for side,label in [('control','Before'),('trial','Rosemary')]),
    f'''</section><p>Only two 34-frame titles changed across 84,903 video pairs. Knee Split prepares one scroll value a frame earlier in memory. The visible title begins at the same time.</p>
<aside><b>457 distinct Steam story entries across 150 scripts.</b> Of 154 scripts visited on eight opening routes, 87 have at least one English passage. Some of those passages require a different branch.</aside>
<p><a href="../../../docs/rosemary.md">Verification notes</a> · <a href="results.json">Measurements</a> ·
<a href="../../../docs/hardware-rosemary.md">Console checklist</a></p><code>{z.SHA}</code></main></html>''']
    html=''.join(page)
    (root/'results.json').write_text(json.dumps(report,indent=2))
    for url in re.findall(r'(?:href|src)="([^"]+)"',html):
        check((root/url).is_file(),'Missing preview file '+url)
    (root/'index.html').write_text(html)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify(gallery=True)
    gallery(report)
    if args.stage:
        print(stage(z.read(),report))
