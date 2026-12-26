"""Reproducible gallery for government and battle captures on Redbud."""
import json
import re
from . import redbud_stage as s
from .fennel_preview import header,pic
from .remaster import check

t,root=s.t,s.root


def evidence():
    d=json.loads((root/'verified.json').read_text())
    check(d['parent']==t.prev.SHA and d['sha256']==s.t.SHA and d['patch']==s.PATCH and
          d['layers']==s.LAYERS and d['fields']==s.entries() and
          d['safety']['routing']['sha256']==d['battle']['trial']==d['menu']['sha256']==
          d['policy']['sha256']==d['military']['trial']==t.SHA and
          d['safety']['routing']['probes']==539141 and d['controls']['panels']==97 and
          d['policy']['assisted']==74 and len(d['military']['visits'])==24 and
          d['military']['disabled']==[54385],'Redbud evidence mismatch')
    return d


def render():
    d=evidence()
    out=[header('Decisions in Loanne','PRIVATE PLAYTEST').replace('FENNEL','REDBUD'),
         '''<nav><a href="#policy">Domestic and Diplomacy</a><a href="#army">Military</a>
         <a href="#battle">Yarmouth</a><a href="#safety">Checks</a><a href="../cumin/progress.html">Progress</a></nav>
         <aside><strong>54 new Steam records · English in 28 more scripts</strong>
         <p>Redbud brings the field total to 832 distinct active Steam records in 293 scripts.
         The four battle labels count separately. Click a picture to see its original size.</p>
         <a href="../../build/latest-build/RS3-English-Redbud-ExHiROM.sfc">Private ROM · 8 MiB</a> ·
         <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Redbud-ExHiROM.ips">IPS · Japanese v1.1</a></aside>
         <h2 id="policy">Domestic and Diplomacy</h2>
         <p>The throne tests supply different treasuries and alliances. Each pair uses the same buttons.
         The left side shows the preceding version of that feature. Every right side comes from Redbud.</p>''']
    def pair(title,a,b):
        out.append('<h3>'+title+'</h3><section>'+pic(root,a,'Before')+pic(root,b,'Redbud')+'</section>')
    def throne(title,key,tick,army=False):
        old,new=(s.army.ROOT,t.FINAL/'military/trial')if army else(s.council.ROOT,t.FINAL/'policy')
        pair(title,old/'control'/key/f't{tick}.png',new/key/f't{tick}.png')
    throne('Social policy · five prices','social-row2',137390)
    throne('Picking a destination','full-pay2',137335)
    throne('Choosing a donation','full-pay2',137690)
    out.append('''<p>With all five prices visible, the English list starts accepting B six frames later.
    A ten-frame press cancels both menus. The donation prompt opens on the same frame in both.
    <a href="../hibiscus/policy/aligned/index.html#limit">The “10 million” option</a> costs 9,994,390
    in the original game and in Redbud. We kept the Steam wording and the original price.</p>
    <h2 id="army">Military proposals and research</h2>
    <p>Each proposal costs 50,000 aurums. All three choices and all thirteen research results
    reached their original input frames. Three further tests reduced the treasury to 49,999 after
    the prompt opened to check the rejection and return.</p>''')
    for name,key,tick in [('Hiring mercenaries','hire-yes',137415),('Formation research','award923',137725),
                          ('Info Leak L5','award92E',137725),('Insufficient funds','study-short',137500)]:
        throne(name,key,tick,True)
    out.append('''<p>Info Leak L5 exists on the SFC. Its announcement survives in a disabled Steam event.
    The active Steam command list confirms the name. It is excluded from the active message count.
    <a href="../hibiscus/military/final/index.html#awards">All thirteen rewards</a></p>
    <h2 id="battle">Yarmouth’s backup fight</h2><p>Souffle, Robin and Warbat share the same left edge
    in the top window. Warbat has 24 pixels of space on each side in the lower window.
    Both replays end with the same defeat and return to the intro.</p>''')
    for key,title in [('rush-50408','Souffle'),('rush-50473','Robin'),('rush-50486','Selecting Warbat'),
                      ('rush-50661','Warbat attacks')]:
        pair(title,*(t.FINAL/'battle'/f'{key}-{side}.png'for side in ('control','trial')))
    out.append(f'''<p><a href="{t.FINAL.name}/battle/index.html">Battle detail and remaining Japanese</a>.
    Poison Fangs, Ultrasonic Wave and Lightspeed need separate work.</p>
    <h2 id="safety">What passed</h2><p>98 assisted government visits, ten early input tests and 35 earlier
    advisor and Help visits passed. Replays also covered ten palace cases, 97 workshop panels and 8,005
    paired battle frames. The name panels account for all 1,478 changed battle frames.</p>
    <p>Checks included 12 startups, 3,072 selectors, {d['safety']['routing']['probes']:,} routing probes,
    74,184 additional reader checks, nine writes, 27 reloads and six save imports. Hardware testing is deferred.</p>
    <p>Open investigation · A Thomas input recording already diverged on Rosehip. A separate trial
    restores the route to Pidona. It is outside this build.</p>
    <nav><a href="verified.json">Verification data</a><a href="../../docs/spacing-review.md">Polish log</a>
    <a href="../rosehip/index.html">Rosehip</a></nav></main></html>''')
    page='\n'.join(out)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check(f'id="{url[1:]}"' in page if url.startswith('#')else(root/url.split('#')[0]).is_file(),
              'Missing gallery link '+url)
    return page


if __name__=='__main__':
    (root/'index.html').write_text(render())
