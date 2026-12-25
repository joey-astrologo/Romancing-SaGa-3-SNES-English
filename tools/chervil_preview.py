"""Stage the joined private trial only after the Myules and campaign checks."""
import argparse
import json
import re
from . import chervil_checks as tests, marjoram_preview as earlier
from .fennel_preview import STYLE,pic
from .remaster import check

v,root=tests.v,tests.root
TARGET=v.r.WORK/'chervil-hardware/RS3-Chervil-ExHiROM.sfc'


def validate(report):
    earlier.validate_common(report,v.SHA,'Chervil',[470,160,154,91,1394],5781)
    b=report['battle']
    check(b['control']==v.HASHES['story'] and b['trial']==v.SHA and b['changes']==v.prev.guard.DELTA
          and [b[k]for k in ('field','battle','video','cpu','visible','memory','notices','legacy')]==
          [137415,129416,2519,63,604,743,10,7],'Incomplete victory coverage')
    f=report['forest']
    check(f['slots']==8 and f['snapshots']==144 and sorted(x['delta']for x in f['diagnosis'].values())==[-490,338],
          'Missing forest controls')
    q=report['squall']
    check(q['logs']==43 and q['pictures']==65 and 0<=q['repeat_differences']<=64,'Missing Squall controls')
    check(report['pub']==dict(roles=8,presses=12,ready=[20109,20129]),'Changed pub interaction')
    members,replies=report['members'],report['replies']
    for data,marks in ((members,12),(replies,19)):
        check(data['marks']==marks and data['routing']==229379 and set(data['cases'])==set(tests.members.ROUTES)
              and sum(s['pictures']for s in data['cases'].values())==51,'Missing member comparisons')
    check(replies['sha256']==v.SHA and replies['parent']==members['sha256'] and
          report['movies']==dict(robin=134,minstrel=101,repeat=39) and
          [members['cases'][k]['party']for k in ('natural','remove','cancel','back')]==[2,1,2,2],
          'Wrong refusal outcomes or timing')
    check(report['inn']==dict(sha256=v.SHA,marks=85,pictures=18,routing=229379,transfer=1632,ordinary_files=65),
          'Incomplete inn visit')
    c=report['cage']
    check(c['control']==v.HASHES['no_cage'] and c['trial']==v.SHA and c['probe']==229379 and
          set(c['cases'])==set(v.show.NAMES) and sum(case['pictures']for case in c['cases'].values())==90 and
          sum(case['markers']for case in c['cases'].values())==107 and
          {name:case['first_press']for name,case in c['edges'].items()}==
          dict(Julian=[22859,22864],Monika=[22861,22863],Katarina=[22861,22861]),'Unexpected cage outcomes')


def stage(image,report):
    validate(report)
    return earlier.private_copy(image,TARGET,v.SHA,'Chervil')


def gallery(report):
    validate(report)
    page=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Chervil</title>
<style>{STYLE} h3{{margin:1.6em 0 .6em}}nav{{margin-top:1em}}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TRIAL / SNES9X AND MESEN</small>
<h1>Myules after dark</h1>
<p>Katarina can chat at the pub, try to part with a companion or investigate the sound from another room at the inn. Opening the cage leads to eight different reactions.</p>
<aside><strong>470 Steam story entries across 160 scripts.</strong> Of the 154 scripts reached on the recorded openings, 91 contain some English. The assisted night at the inn and the seven temporary speaker changes are outside the ordinary route count.</aside>
<nav><a href="#pub">At the pub</a><a href="#inn">At the inn</a><a href="#battle">Thomas’s battles</a>
<a href="../show/index.html">All eight reactions</a><a href="../../story-map/chervil/index.html">Story tracker</a></nav>"""]
    def pair(title,left,right):
        page.append('<h3>'+title+'</h3><section>')
        for label,path in (('Before',left),('Chervil',right)):
            page.append(pic(root,path,label))
        page.append('</section>')
    page.append('<h2 id="pub">At the pub</h2><p>The first visit and Tatyana’s reply use controller recordings from power-on. The other speaker and roster examples use temporary values at a checkpoint. Click any capture to see it at its native resolution.</p>')
    for title,key in (('Traveling alone','alone'),('Katarina talks to the bartender','business')):
        pair(title,tests.t.p.FINAL/'town/pub/cold'/(key+'.png'),root/'town/pub/cold'/(key+'.png'))
    pair('Sarah’s version',tests.t.t.ROOT/'counter/control/4/alternate.png',v.ROOT/'counter/4/alternate.png')
    for mode,title,key in [('natural','Souffle is the current party name','member'),
                           ('natural','Tatyana’s centered reply','refusal'),
                           ('robin','Robin · 2.23 seconds','refusal'),
                           ('minstrel','Minstrel · 1.68 seconds','refusal')]:
        pair(title,v.ROOT/'members/control'/mode/(key+'.png'),v.ROOT/'refusals'/mode/(key+'.png'))
    page.append("""<p><a href="../../tarragon-party/larger/pace/index.html">Play the timing comparison</a>. The two longer replies have a larger window here. Other pubs still need those two replies checked. Tatyana retains the small bubble with 38 pixels on each side. Control returns three frames later than in the first centered trial.</p>
<h2 id="inn">A sound at the inn</h2>
<p>Two temporary quest flags trigger the night scene. The wider window keeps the question visible. Both answers reach the original destinations with the expected flags. From the decision to the cage, Katarina follows the normal walking controls.</p>""")
    d=v.ROOT/'inn'
    for title,hero,key in [('Katarina hears crying','female','cry'),('The question stays visible','female','options'),
                           ('The other reply','male','options')]:
        pair(title,d/(hero+'-go-original')/(key+'.png'),d/(hero+'-go-wide')/(key+'.png'))
    pair('Opening the cage',v.ROOT/'show/control/walk/reply.png',v.ROOT/'show/trial/walk/reply.png')
    page.append("""<p><a href="../show/index.html">Compare all eight replies</a>. Julian’s last line takes five additional frames to finish and Monika’s takes two. One press closes the window on every route.</p>
<h2 id="battle">Thomas’s battles</h2><p>The ten notices include two more positions for HP gains, three formation warnings and the Cudgel pickup. The wording follows Steam. The tense of item awards remains on the editing list.</p>""")
    for title,frame in [('HP gains · top',40186),('HP gains · bottom',41750),('Formation warning',77597),('Item pickup',61150)]:
        pair(title,*(v.ROOT/'battle'/side/f'notice{frame}.png'for side in ('control','trial')))
    page.append(f"""<p><a href="../battle/index.html">All ten notices</a> · <a href="spells/index.html">42 spells</a></p>
<h2>What the tests caught</h2>
<p>An earlier Cudgel check also changed the timing of other reward messages. Two <a href="../../tarragon/forest-diagnosis/index.html">forest comparisons</a> showed later encounters starting at different times. The corrected version matches every recorded forest file on all eight item routes. The separate sweep checks 360 menu exits.</p>
<p>Two Mesen runs returned different buffered pictures for {report['squall']['repeat_differences']} of 65 Squall screenshots. The checks require previous captures at the same frame plus all 43 binary and log files. These stills alone cannot establish timing.</p>
<nav><a href="../../../docs/chervil.md">Test notes</a><a href="results.json">Measurements</a>
<a href="../../../docs/hardware-chervil.md">Console checklist</a></nav><p><code>{v.SHA}</code></p></main></html>""")
    html=''.join(page)
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    for url in re.findall(r'(?:href|src)="([^"]+)"',html):
        check((f'id="{url[1:]}"'in html)if url.startswith('#')else(root/url).is_file(),'Missing link '+url)
    (root/'index.html').write_text(html)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=tests.verify(gallery=True)
    gallery(report)
    if args.stage:
        from . import chervil_progress
        print(stage(v.read(),report))
        chervil_progress.write()
