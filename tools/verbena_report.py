"""Reproduce the private Verbena playtest and Thomas route comparison."""
import json
import re
from . import verbena_stage as s
from .fennel_preview import header,pic
from .remaster import check

v,root=s.v,s.root


def evidence():
    d=json.loads((root/'verified.json').read_text())
    check(d['parent']==v.prev.SHA and d['sha256']==v.SHA and d['patch']==s.PATCH and
          d['layers']==s.LAYERS and d['fields']==s.entries() and
          d['safety']['routing']['sha256']==d['battle']['trial']==d['menu']['sha256']==
          d['development']['trial']==d['repair']['sha256']==v.SHA and
          d['safety']['routing']['probes']==539141 and d['controls']['panels']==97 and
          d['house']['video']==3108 and len(d['development']['visits'])==53 and
          d['repair']['thomas']['frames']==137415,'Verbena evidence mismatch')
    return d


def render():
    d=evidence()
    out=[header('The story of House Claudius','PRIVATE PLAYTEST').replace('FENNEL','VERBENA'),
         '''<nav><a href="#home">Pidona</a><a href="#thomas">Thomas’s route</a><a href="#development">Development</a>
         <a href="#battle">Warbat</a><a href="#safety">Checks</a><a href="../cumin/progress.html">Progress</a></nav>
         <aside><strong>17 additional Steam records · English in ten more scripts</strong>
         <p>Verbena brings the field total to 849 distinct active Steam records in 303 scripts.
         Weapon and armor proposals reuse 41 item names. The two attack titles count separately.
         Select a picture for its original size.</p>
         <a href="../../build/latest-build/RS3-English-Verbena-ExHiROM.sfc">Private ROM · 8 MiB</a> ·
         <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Verbena-ExHiROM.ips">IPS · Japanese v1.1</a></aside>
         <h2 id="home">A visit to Thomas’s family</h2>
         <p>Katarina travels from the palace to Pidona using controller input. The other visits set story
         flags at the table to reach the guest and history branches. Each comparison isolates one change.
         Every right-hand image comes from Verbena.</p>''']
    def pair(title,a,b,label='Before'):
        out.append('<h3>'+title+'</h3><section>'+pic(root,a,label)+pic(root,b,'Verbena')+'</section>')
    for title,key,tick in [('At the table','relative',29385),('The guest room','guest',29550),
                           ('An offer to tell the story','history',29881),('The succession','history',30042),
                           ('After the retreat','history',34390)]:
        pair(title,*(v.FINAL/'house'/key/side/f't{tick}.png'for side in ('base','trial')))
    out.append('''<p><a href="trial/house/index.html">All seven branches and the historical battle</a>.
    The battle captions still use Japanese. All 3,108 pictures of the reenactment match on the
    recorded schedule. Other reading speeds can change the duration. Both runs still show Ludwig
    retreating. One sentence about Clemens is in the <a href="../../docs/editorial.md">editing log</a>.</p>
    <h2 id="thomas">Restoring Thomas’s opening</h2>
    <p>With the same controller file, Redbud stayed in the forest while the earlier recording
    reached Pidona. The kitchen now uses its earlier text timing. The palace still draws custom names.</p>''')
    pair('Frame 123,432 · same buttons',v.repair.a.ROOT/'redbud/t123432.png',
         v.FINAL/'repair/long/t123432.png','Redbud')
    out.append('''<p>The corrected replay agrees with the earlier route for all 137,415 frames on the map,
    events, movement, clock, random cursor, saved party data and input. Full working RAM hashes vary on
    1,537 frames. <a href="../lotan/kitchen/index.html">Isolated repair and custom-name examples</a></p>
    <h2 id="development">Development at the throne</h2><p>Each new project costs 50,000 aurums.
    The 53 assisted visits set the treasury and research flags. They exercise all 18 weapons and
    23 armor items, as well as refusals and missing materials.</p>''')
    for name,key in [('Partisan','weapon-3B'),('Dragon Scale Shield','armor-56'),('Declining the Headband','armor-no')]:
        pair(name,v.dev.ROOT/'control'/key/'t137380.png',v.FINAL/'development/trial'/key/'t137380.png')
    out.append('''<p><a href="../hibiscus/development/aligned/index.html">Compare all 41 items</a>.
    An artificial state with no product assigned retains the game’s Japanese fallback name
    and the original charge if accepted. We have not seen this in normal play.</p>
    <h2 id="battle">Warbat attacks</h2>
    <p>Each title extends 40 pixels to the right, covering only background in the 245 changed frames.
    The upper left corner stays in place. The separate right-aligned Lightspeed title is still in Japanese.</p>''')
    for name,tick in [('Poison Fangs · two pixels left and three right',50661),
                      ('Ultrasonic Wave · three pixels on each side',51670)]:
        pair(name,*(v.FINAL/'battle'/f'rush-{tick}-{side}.png'for side in ('control','trial')))
    out.append(f'''<p><a href="trial/battle/index.html">Compare alternate turns, Defend and startup</a></p>
    <h2 id="safety">What passed</h2>
    <p>The game still reaches the same defeat and intro in the Yarmouth replay. All 84 pictures from
    Katarina’s meeting matched, including four custom names. Earlier workshop and palace checks
    and the earlier Help, advisor, policy and military recordings passed.</p>
    <p>Checks covered 12 startups, all 3,072 selectors, {d['safety']['routing']['probes']:,} routing probes,
    74,184 reader checks, 57,360 timing checks, nine writes, 27 reloads and six save imports.
    Physical testing is deferred.</p>
    <nav><a href="verified.json">Verification data</a><a href="../../docs/spacing-review.md">Polish log</a>
    <a href="../redbud/index.html">Redbud</a></nav></main></html>''')
    page='\n'.join(out)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check(f'id="{url[1:]}"' in page if url.startswith('#')else(root/url.split('#')[0]).is_file(),
              'Missing gallery link '+url)
    return page


if __name__=='__main__':
    (root/'index.html').write_text(render())
