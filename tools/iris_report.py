"""Controller paths and assisted comparisons for the first three-batch pilot."""
import json
import re
from . import iris_pilot as pilot
from .fennel_preview import STYLE, pic
from .remaster import check


def evidence():
    report = json.loads((pilot.ROOT/'verified.json').read_text())
    check(report['sha256']==pilot.SHA and report['parent']==pilot.a.SHA and report['layers']==pilot.HASHES
          and report['dialogue']['records']==pilot.freesia.LINES
          and report['dialogue']['events']==sorted(pilot.freesia.NATIVE)
          and report['menu_ids']==pilot.gardenia.RECORDS and report['menu_events']==sorted(pilot.gardenia.NATIVE)
          and report['safety']['routing']['sha256']==pilot.SHA and report['battle']['sha']==pilot.SHA
          and report['menu']['sha256']==pilot.SHA, 'Stale pilot report')
    return report


def render():
    data = evidence()
    root = pilot.ROOT
    from . import iris_stage
    final = json.loads((iris_stage.APPROVED/'verified.json').read_text())
    check(final['sha256']==iris_stage.SHA and final['parent']==pilot.SHA and
          final['gap']==4 and final['edges']==9, 'Unverified spacing')
    dialogue, menus, battle = data['dialogue'], data['menu'], data['battle']
    saves = data['safety']['saves']
    def pair(title, left, right):
        return ('<h3>'+title+'</h3><section>'+pic(root,pilot.r.WORK/left,'Before · Azalea')
                +pic(root,pilot.r.WORK/right,'After · Iris')+'</section>')
    parts = [f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RS3 · Iris · Three batches together</title><style>{STYLE}
h3{{font-size:1.06em}}aside strong{{font-size:1.5em;color:#ffdaa1}}section{{margin-bottom:1.5em}}</style>
<main><small>ROMANCING SAGA 3 / IRIS / PRIVATE PLAYTEST</small>
<h1>Yarmouth, government and the Evil Ogre</h1>
<nav><a href="../../build/latest-build/RS3-English-Iris-ExHiROM.sfc">Iris ROM · 8 MiB</a>
<a href="../../build/latest-build/RS3-JP-v1.1-to-English-Iris-ExHiROM.ips">Iris IPS · Japanese v1.1</a>
<a href="#town">Yarmouth</a><a href="#government">Government</a><a href="#battle">Battle</a>
<a href="#tests">Verification</a><a href="../cumin/progress.html">Project progress</a></nav>
<aside><strong>67 new Steam records · 18 more scripts with English</strong>
<p>36 dialogue records and 31 government options bring the field total to 668 in 237 scripts.
The two enemy name panels are tracked separately. Select any picture to see the original capture.</p></aside>
<h2 id="town">Katarina in Yarmouth</h2>
<p>From power-on, Katarina visits the warehouse and a house. The combined recording matches the separate
translation across {dialogue['cold']:,} frames. Two additional button presses preserve Steam’s pauses.
The other speakers use assisted tests. <a href="../freesia/final/index.html">Compare all branches</a>.</p>''']
    for n,title in ((28210,'Inside the warehouse'),(29500,'Robin intervenes'),(34120,'Inside the house'),(39170,'Robin leaves')):
        parts.append(pair(title,f'freesia/final/base/t{n}.png',f'freesia/joined/trial/t{n}.png'))
    parts.append('''<h3>Four beats of laughter</h3>
<p>The final Iris build keeps a four-pixel gap here. The third “a” finishes on its own beat.
<a href="../freesia/beats/index.html">Compare each beat</a>.</p><section>''' +
                 pic(root,pilot.r.WORK/'freesia/joined/trial/t28620.png','Pilot · five pixels') +
                 pic(root,root/'approved/trial/t28620.png','Final Iris · four pixels') + '</section>')
    parts.append(f'''<h2 id="government">Mikhail’s government menus</h2>
<p>Julian’s normal route agrees across {menus['cold']:,} frames. A temporary flag opens the government menu.
We checked {menus['assisted']} assisted cases, including early input. Military can return two frames earlier
without Mercenaries. The lower status text and some follow-up screens still need translation.
<a href="../gardenia/paired/index.html">Compare all menus</a> · <a href="../gardenia/iris/index.html">View access checks</a></p>''')
    for case,n,title in (('castle',136836,'Main choices'),('castle',136995,'Military'),('taxes',136995,'Taxes')):
        parts.append(pair(title,f'gardenia/paired/control/{case}/t{n}.png',f'gardenia/iris/trial/{case}/t{n}.png'))
    parts.append(f'''<h2 id="battle">The two enemy panels</h2>
<p>The 60-pixel interior leaves six pixels before the lettering and seven after it.
All {battle['paired_frames']:,} recorded battle frames on Katarina’s and Khalid’s routes match the corrected
standalone version. <a href="../dahlia-fix/narrow/index.html">Zoom in and compare both routes</a>.</p>''')
    for n,title in ((22435,'Selecting the Ogre'),(23100,'The Ogre attacks')):
        parts.append(pair(title,f'dahlia-fix/narrow/fight-{n}-before.png',f'iris-pilot/battle/route/t{n}.png'))
    parts.append(f'''<h2 id="tests">Verification</h2><p>The pilot before the four-byte spacing edit passed 12 boot checks, {saves['writes']} saves, {saves['reloads']} reloads,
{saves['screens']} save screens and six player imports. Mesen checked 3,072 event lookups and 473,605 marker positions.
These are emulator results. The final build passed a new Yarmouth replay and nine transition images. Hardware testing is deferred.</p>
<nav><a href="verified.json">Measurements</a><a href="../freesia/final/trial/t28620.png">Third laugh in progress</a></nav>
<p>Final ROM SHA-256 <code>{iris_stage.SHA}</code></p></main></html>''')
    page = ''.join(parts)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check(f'id="{url[1:]}"' in page if url.startswith('#') else (root/url).is_file(), 'Missing '+url)
    return page


if __name__=='__main__':
    (pilot.ROOT/'index.html').write_text(render())
