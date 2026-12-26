"""The Pidona workshop, government Help and restored battle commands."""
import json
import re
from . import primrose_stage as s
from .fennel_preview import header,pic
from .remaster import check

p,root=s.p,s.root


def evidence():
    d=json.loads((root/'verified.json').read_text())
    check(d['parent']==p.l.SHA and d['sha256']==p.SHA and d['patch']==s.PATCH and
          d['layers']==p.LAYERS and d['fields']==[
              dict(records=list(p.w.w.SOURCES),events=list(p.w.w.NATIVE)),
              dict(records=list(p.h.RECORDS.values()),events=list(p.h.NATIVE))] and
          d['safety']['routing']['sha256']==d['battle']['trial']==d['menu']['sha256']==p.SHA and
          d['routes']==dict(pidona=32830,yarmouth=54350),'Primrose evidence mismatch')
    return d


def render():
    data=evidence()
    def pair(title,a,b,first='Before',last='Primrose'):
        return '<h3>'+title+'</h3><section>'+pic(root,a,first)+pic(root,b,last)+'</section>'
    d=data['workshop']
    text=[header('Nora’s workshop','PRIVATE PLAYTEST').replace('FENNEL','PRIMROSE'),
          '''<nav><a href="#pidona">Pidona</a><a href="#help">Government Help</a>
          <a href="#battle">Defend</a><a href="#checks">Checks</a>
          <a href="../cumin/progress.html">Project progress</a></nav>
          <aside><strong>32 new Steam records · 7 more scripts with English</strong>
          <p>The total reaches 742 field records in 248 scripts. The battle command fixes are tracked separately.</p>
          <a href="../../build/latest-build/RS3-English-Primrose-ExHiROM.sfc">Private ROM · 8 MiB</a> ·
          <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Primrose-ExHiROM.ips">IPS · Japanese v1.1</a></aside>
          <h2 id="pidona">The workshop in Pidona</h2>
          <p>Katarina visits the workshop with Tatyana. Two extra button presses give the longer English
          story room to breathe. The party gains Nora on the original frame, 32,706.
          <a href="../pidona-workshop/final/index.html">Read all the workshop lines</a>.</p>''']
    for t,title in [(28348,'A failed forging'),(29628,'The first master smith'),
                    (31228,'The offer'),(32668,'A new companion')]:
        name=f't{t}.png'
        text.append(pair(title,p.w.ROOT/'base'/name,p.FINAL/'workshop/trial'/name))
    text.append(f'''<p>Across {d['pairs']} tests, {d['screens']} captures matched the Bold font.
        These alternate pirate responses use assisted party flags.
        The short line after declining still needs translation.</p>''')
    text.append(pair('Two versions of the same lead',p.FINAL/'workshop/herman/trial/t32348.png',
                     p.FINAL/'workshop/black/trial/t32348.png','Herman · assisted','Black · assisted'))
    text.append('''<h2 id="help">Government Help</h2>
        <p>All three entries preserve Steam’s words and two reading pauses. General and Domestic Help each
        gain one pause. Military already had two. A and B both advance the text. The tests use an assisted
        visit to the throne. <a href="../hibiscus/help/index.html">See all six pages and exits</a>.</p>''')
    for key,title in [('main','General'),('military','Military'),('domestic','Domestic')]:
        folder=s.help_check.run.JOINED/(key+'-a')
        text.append(pair(title,folder/'t137270.png',folder/'t137540.png','Primrose · first page','Primrose · second page'))
    text.append('''<h2 id="battle">Returning from Defend</h2>
        <p>Pressing L and then B used to restore a Japanese command. Eight names now stay in English
        across 15 positions, including the turn after Katarina learns Blunt Strike.
        <a href="trial/battle/index.html">All 15 returns</a>.</p>''')
    for key,title in [('second-66164','Feint'),('after-68484','Moulin Rouge')]:
        text.append(pair(title,*(p.FINAL/'battle'/f'{key}-{side}.png' for side in ('control','trial'))))
    text.append(f'''<h2 id="checks">What passed</h2>
        <p>The integrated Pidona and Yarmouth routes match their references over 87,180 frames from power-on.
        The Help tests cover {data['menu']['assisted']} assisted cases including eight bypasses.
        Battle comparisons cover {data['battle']['frames']:,} frames.</p>
        <p>The private image passed 12 cold starts, 3,072 script lookups, 473,605 marker probes, 12,288 bank edge
        checks, nine save writes and 27 reloads. The patch reproduces the verified image from Japanese Rev 1.
        Physical console checks are deferred.</p>
        <nav><a href="verified.json">Verification data</a><a href="../../docs/spacing-review.md">Polish log</a>
        <a href="../lobelia/index.html">Earlier build</a></nav></main></html>''')
    page='\n'.join(text)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check(f'id="{url[1:]}"' in page if url.startswith('#') else (root/url.split('#')[0]).is_file(),
              'Missing report link '+url)
    return page


if __name__=='__main__':
    (root/'index.html').write_text(render())
