"""Private side-by-side gallery for the first release using 4D."""
import json
import re
from . import rosehip_stage as s
from .fennel_preview import header,pic
from .remaster import check

t,root=s.t,s.root


def evidence():
    d=json.loads((root/'verified.json').read_text())
    check(d['parent']==t.PARENT and d['sha256']==t.SHA and d['patch']==s.PATCH and
          d['layers']==s.LAYERS and d['fields']==s.entries() and
          d['safety']['routing']['sha256']==d['battle']['trial']==d['menu']['sha256']==t.SHA and
          d['safety']['routing']['probes']==539141 and d['controls']['panels']==97 and
          d['order'] and d['reader']['empty']==s.LAYERS['reader'],'Rosehip evidence mismatch')
    return d


def render():
    d=evidence()
    out=[header('Cain and the Divine Order','PRIVATE PLAYTEST').replace('FENNEL','ROSEHIP'),
         '''<nav><a href="#pidona">Pidona</a><a href="#loanne">Loanne</a>
         <a href="#battle">Yarmouth</a><a href="#safety">Checks</a><a href="../cumin/progress.html">Progress</a></nav>
         <aside><strong>36 new Steam records · English in 17 more scripts</strong>
         <p>Rosehip brings the field total to 778 distinct records in 265 scripts. The five new battle commands
         count separately. Choose any picture for the original capture.</p>
         <a href="../../build/latest-build/RS3-English-Rosehip-ExHiROM.sfc">Private ROM · 8 MiB</a> ·
         <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Rosehip-ExHiROM.ips">IPS · Japanese v1.1</a></aside>
         <h2 id="pidona">Back at the forge</h2>
         <p>Katarina can return to Cain after recruiting Nora. The first two pairs are from a controller run.
         The menu uses temporary workshop flags to test all four answers.</p>''']
    def pair(title,a,b,labels=('Before','Rosehip')):
        out.append('<h3>'+title+'</h3><section>'+pic(root,a,labels[0])+pic(root,b,labels[1])+'</section>')
    def scene(title,key,tick):
        pair(title,t.order.ROOT/'paired'/key/'base'/f't{tick}.png',t.order.ROOT/'rose'/key/'trial'/f't{tick}.png')
    scene('Cain’s plans','cain',32988)
    scene('A request for help','cain',33166)
    scene('Nora’s four options · assisted','recruit',28896)
    out.append('''<h2>The Divine Order</h2>
    <p>The walk to the priest starts at power-on. The sign and confrontation need specific story flags.
    These assisted visits include both Black and Herman. One Steam line in the confrontation already
    appeared in an earlier build and is counted only once.</p>''')
    scene('The Archlord','order',28820)
    scene('The closed door · assisted','sign',27490)
    scene('Jackal the Pirate · assisted','black6',29870)
    out.append('''<p><a href="../pidona-order/rose/index.html">See the other characters and branches</a></p>
    <h2 id="loanne">Decisions at the throne</h2><p>The tests set the advisor and balance at a saved
    throne visit. Each invitation costs 10,000 aurums. Choosing the second answer or pressing B keeps
    the treasury intact. Declining reinforcements still gives up the outpost.</p>''')
    for key,tick,title in [('drills-8',136680,'Military drills'),('lure-8',136680,'Luring out the Ryblov Army'),
                           ('outpost-5',137780,'Reinforce or surrender')]:
        pair(title,s.menu.proof.ROOT/'control'/key/f't{tick}.png',t.FINAL/'advisors'/key/f't{tick}.png')
    out.append('''<p>The longer choices become selectable three or four frames later.
    <a href="../hibiscus/advisors/paired/index.html#timing">Compare the first working B press</a>.
    The separate <a href="../hibiscus/advisors/paired/index.html">advisor report</a> includes
    the maximum Domestic ratings and leaving the throne.</p>
    <h2 id="battle">Yarmouth’s backup fight</h2>
    <p>Five commands now appear in English when they first open and after L then B.
    These pairs isolate the battle change. Both versions still reach the same defeat and reset.
    The headers, Warbat labels and attack announcements need a separate pass.</p>''')
    for key,title in [('rush-50408','Souffle’s Fleuret'),('rush-50473','Robin’s four commands'),
                      ('robin-51114','Piercing Lightning after Defend')]:
        pair(title,*(t.FINAL/'battle'/f'{key}-{side}.png'for side in ('control','trial')))
    out.append(f'''<p><a href="{t.FINAL.name}/battle/index.html">All five restores</a></p>
    <h2 id="safety">What passed</h2>
    <p>Two controller runs from power-on checked the earlier workshop and the square battle.
    Ten palace recordings and 97 workshop panels matched. The advisor and Help recordings cover
    35 assisted visits. The new <a href="../quince/final/index.html">dialogue storage checks</a>
    include the previous script in bank EF.</p>
    <p>The cartridge passed 12 startup cases, 3,072 selectors, {d['safety']['routing']['probes']:,}
    character checks, nine save writes, 27 reloads and six prior save imports. Physical testing is deferred.</p>
    <p>Still separate · <a href="../pidona-workshop/exit/index.html">timing for Nora’s reply after declining</a>.
    That line stays in Japanese in this build.</p>
    <nav><a href="verified.json">Verification data</a><a href="../../docs/spacing-review.md">Polish log</a>
    <a href="../primrose/index.html">Primrose</a></nav></main></html>''')
    page='\n'.join(out)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check(f'id="{url[1:]}"' in page if url.startswith('#')else(root/url.split('#')[0]).is_file(),
              'Missing gallery link '+url)
    return page


if __name__=='__main__':
    (root/'index.html').write_text(render())
