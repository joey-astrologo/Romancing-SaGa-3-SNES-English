"""Private in-game review of the verified Lobelia image."""
import json
import re
from . import lobelia_stage as stage
from .fennel_preview import header, pic
from .remaster import check

l, root = stage.l, stage.ROOT


def evidence():
    data = json.loads((root/'verified.json').read_text())
    check(data['sha256']==l.SHA and data['parent']==l.iris_stage.SHA and data['patch']==stage.PATCH and
          data['layers']==l.HASHES and data['menu']['records']==l.hibiscus.RECORDS and
          data['menu']['events']==sorted(l.hibiscus.NATIVE) and
          data['dialogue']['records']==list(l.kalmia_run.k.LINES) and
          data['dialogue']['events']==sorted(l.kalmia_run.k.NATIVE) and
          data['menu']['sha256']==data['battle']['trial']==data['safety']['routing']['sha256']==l.SHA
          and data['dialogue']['cold']==54350 and data['safety']['high_edges']==12288,
          'Unverified Lobelia report')
    return data


def render():
    data = evidence()
    dialogue,menu,battle = data['dialogue'],data['menu'],data['battle']
    safety = data['safety']
    def pair(title,left,right,labels=('Before · Iris','After · Lobelia')):
        return ('<h3>'+title+'</h3><section>'+pic(root,left,labels[0])+pic(root,right,labels[1])+'</section>')
    out = [header('Two Robins in Yarmouth','PRIVATE PLAYTEST').replace('FENNEL','LOBELIA'),
           '''<nav><a href="#shop">Weapon shop</a><a href="#government">Loanne</a>
           <a href="#battle">Mikhail</a><a href="#timing">Timing and saves</a>
           <a href="../cumin/progress.html">Overall progress</a></nav>
           <aside><strong>42 new Steam records · 4 more scripts with English</strong>
           <p>The playable build reaches 710 distinct records across 241 scripts. The five battle
           commands are counted separately. Some branches and follow-up screens still show Japanese.</p>
           <a href="../../build/latest-build/RS3-English-Lobelia-ExHiROM.sfc">Private ROM · 8 MiB</a> ·
           <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Lobelia-ExHiROM.ips">IPS · Japanese v1.1</a></aside>
           <h2 id="shop">Outside the weapon shop</h2>
           <p>Katarina witnesses both disturbances. Two scripts already had seven translated records.
           This pass adds the remaining 16. The warning waits for a button on its final page.
           <a href="../kalmia/final/index.html">All 33 screens and seven assisted speakers</a>.</p>''']
    for title,t in [('Katarina steps in',42660),('The verdict',46198),('The handoff',49560)]:
        out.append(pair(title,l.kalmia_run.ROOT/f'base/t{l.kalmia_run.BASE.get(t,t)}.png',
                        l.FINAL/f'yarmouth/trial/t{t}.png'))
    out.append(f'''<p>The <a href="../kalmia/final/index.html#polish">laugh</a> outside the shop starts four pixels farther left to keep the exclamation mark on its line.</p>
           <h2 id="government">Loanne’s government panel</h2>
           <p>26 Steam labels cover Populace, Industry, Prestige and Funds. The original game still computes
           the displayed amount. A temporary flag gives access to the menu. The {menu['assisted']} assisted
           tests cover all status levels, 26 balances and the earliest accepted B press.
           <a href="../hibiscus/paired/index.html">Compare balances and return from Help</a>.</p>''')
    for title,value in [('A single aurum',1),('Grouped digits',99999999)]:
        name=f'funds-{value}/t136795.png'
        out.append(pair(title,stage.funds.run.PAIRED/'control'/name,stage.funds.ROOT/name,
                        ('Earlier government menu','Lobelia · assisted')))
    out.append(f'''<h2 id="battle">Mikhail’s second weapon and magic</h2>
           <p>Both party orders retain the same commands after canceling Defend.
           The checks compare {battle['frames']:,} frames, including the moving window.
           <a href="../jasmine/timed/index.html">All five choices and both party orders</a>.</p>''')
    for title,tag in [('Staff of Vivacity','cycle-162'),('Sunshine after B','restore-1062')]:
        out.append(pair(title,*(stage.staff.ROOT/f'katarina-{tag}-{side}.png' for side in ('control','trial')),
                        labels=('Earlier command list','Lobelia · Katarina’s route')))
    out.append(f'''<h2 id="timing">Why the first two builds stayed private trials</h2>
           <p>The first government change brought the Yarmouth defeat forward by 889 frames. A second
           attempt missed an earlier inn conversation. The repair preserves all {dialogue['cold']:,} frames
           of the shop replay, including the memory checks. Winning this fight is still an open test.
           <a href="diagnosis/index.html">Compare the failed attempts and the fix</a>.</p>
           <p>The combined image passed {len(safety['boot'])} cold starts, all 3,072 event lookups,
           {safety['routing']['probes']:,} character checks and {safety['high_edges']:,} bank boundary probes.
           Three cores completed nine save writes and {safety['saves']['reloads']} reloads.
           Hardware checks are deferred to a later milestone.</p>
           <nav><a href="verified.json">Verification data</a>
           <a href="../../docs/spacing-review.md">Spacing for final review</a>
           <a href="../../docs/editorial.md">Editing notes</a></nav></main></html>''')
    html = '\n'.join(out)
    for link in re.findall(r'(?:src|href)="([^"]+)"',html):
        check(f'id="{link[1:]}"' in html if link.startswith('#') else (root/link.split('#')[0]).is_file(),
              'Missing link '+link)
    return html


if __name__=='__main__':
    (root/'index.html').write_text(render())
