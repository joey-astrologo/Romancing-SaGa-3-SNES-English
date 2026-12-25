"""Build the private Thyme report and stage only the verified image."""
import json
from pathlib import Path
import os
from tempfile import TemporaryDirectory
from . import thyme_checks as suite
from .remaster import check

t,b,r=suite.t,suite.b,suite.r
root=t.ALIGNED
TARGET=r.WORK/'thyme-hardware/RS3-Thyme-ExHiROM.sfc'


def validate(v):
    journey=v['journey']
    routing=v['safety']['routing']
    check(v['sha256']==journey['sha256']==routing['sha256']==
          v['formation']['sha256']==v['castle']['sha256']==t.TUNED,
          'Unexpected Thyme image')
    check(tuple(v['sources'][k]for k in ('records','scripts','observed','both','leads'))==
          (389,142,154,80,1442) and len(v['sources']['routes'])==8 and
          v['sources']['routes']['thomas']==66 and
          v['town']['routing']==v['palace']['routing']==dict(slots=3072,bank53=3955,bank55=391,samples=229379)
          and tuple(routing[k]for k in ('probes','arrival_marks','audience_marks'))==(244226,3955,391),
          'Incomplete Thyme routing or text')
    check(tuple(journey['wins'])==b.s.t.RESULTS and tuple(map(tuple,journey['money']))==b.s.t.PURSE and
          (journey['frames'],journey['samples'],journey['stills'])==(137415,24,58) and
          journey['buttons']==[i+j for i in (6929,6939,6959,7035,7049,7060,7079,7085,7139) for j in range(4)] and
          v['names']==dict.fromkeys(('Luna','Sarah',*suite.thyme_names.EDITS),41) and
          v['castle']==dict(sha256=t.TUNED,marks=53,controller=79980,assisted=4) and
          (v['town']['rooms'],v['town']['clue'],v['palace']['pictures'])==(9,4,88),'Incomplete field run')
    check(set(v['equipment'])==set(t.menu.MODES+t.menu.EXTRA)
          and all(z['states']==1621 for z in v['equipment'].values())
          and v['julian']==dict(frames=25300,bytes=0,video=25301,light=[22175,22235,22355],pixels=[42,42,21])
          and v['lighting']==suite.TUNED_LIGHT
          and len(v['formation']['formations'])==8 and v['formation']['skills']['equipment']['dma']==787
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and v['wallet']['forest']==8 and len(v['items'])==8 and v['routes']['army']==19700
          and v['pub']==45 and v['battle']['thomas']['visible']==102 and len(v['battle']['mesen'])==7
          and v['battle']['khalid']['visible']==68 and v['spells']['distinct']==42 and
          v['spells']['writes']==125830 and v['margins']==dict(centered=14,preserved=28),
          'Incomplete menus or battles')
    check(len(v['safety']['boot'])==12 and v['safety']['saves']['writes']==9 and
          v['safety']['saves']['reloads']==27 and v['safety']['player']['imports']==6 and
          tuple(v['batteries'][k] for k in ('imports','writes','restarts'))==(24,3,3),
          'Missing save checks')
    exits={int(k):z for k,z in v['exits'].items()}
    for item,count in [(0,59),(5,107),(6,120)]:
        check(exits[item]==dict(pairs=120,before=count,after=count,earlier=0,later=0,same=count,
              neither=120-count,capped_delta_frames=0),'Different encounters from Basil')


def stage(data,v):
    validate(v)
    check(r.sha(data)==t.TUNED,'Wrong Thyme image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent) as tmp:
            out=Path(tmp)/TARGET.name
            out.write_bytes(data)
            check(out.read_bytes()==data,'Incomplete ROM')
            os.link(out,TARGET)
    check(TARGET.read_bytes()==data,'Existing Thyme differs')
    return TARGET


def gallery(v):
    validate(v)
    contents=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Thyme · A night at Castle Leonid</title>
<style>
body{font:17px/1.57 system-ui;background:#102b28;color:#eaeede;max-width:1090px;margin:auto;padding:4%}
h1,h2{font:normal 2em Georgia;color:#ffda99}h1{font-size:clamp(3em,7vw,5em);margin:.2em 0}
h2{border-top:1px solid #54716d;padding-top:.8em}a,figcaption,small{color:#98ddc8}p{max-width:76ch}
nav{display:flex;gap:1.2em;flex-wrap:wrap}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(416px,100%),1fr));gap:1em}
figure{margin:0}img{width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}
strong{color:#ffda99}summary{cursor:pointer}details{padding:1em 0}
</style><main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TRIAL</small>
<h1>A night at Castle Leonid</h1>
<p>Thyme adds <strong>seven Steam records in three scripts</strong>. Two routes now cover the kitchen conversation. Thomas also reaches the castle guest rooms by controller from power-on. The tracker has grown from 382 to 389 records and from 139 to 142 scripts. A visit counts even if the game skips a line or only part of the script is in English.</p>
<nav><a href="kitchen/index.html">All nine pages</a><a href="castle/index.html">Guest rooms</a>
<a href="combat/index.html">Battle actions</a><a href="equipment/index.html">Equipment</a>
<a href="spells/index.html">42 spells</a><a href="../../story-map/thyme/index.html">Story tracker</a>
<a href="../../../docs/hardware-thyme.md">Console checklist</a></nav>''']

    def pair(title,caption,images):
        contents.append(f'<h2>{title}</h2><p>{caption}</p><section>')
        for label,path in images:
            check((root/path).is_file(),'Missing Thyme capture '+path)
            contents.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img loading="lazy" alt="{title} · {label}" src="{path}"></a></figure>')
        contents.append('</section>')

    pair('Cooking with Thomas','On Thomas’s route the game uses the name you entered. These runs use Luna.',
         [('Basil','../../thyme-kitchen/control/t6898.png'),('Thyme','route/t6899.png')])
    pair('Two ways to address a friend','Sarah uses the nickname from Steam. The assisted Thomas replay uses the unedited name. Seven name cases passed 287 row checks.',
         [('Sarah · Tom','kitchen/Sarah/t6479.png'),('Thomas · default','kitchen/Thomas/t6899.png')])
    pair('Bent family tradition','The longer exchange keeps all nine Steam pages. The two extra confirmations fit before the next scene. The final page still uses Julian’s name.',
         [('First reply','route/t6939.png'),('Last page','route/t7169.png')])
    for title,note,key,frame in [
        ('The guest rooms','The controller replay takes the right staircase after the audience. It reaches the same bedroom and returns to Leonid for directions. Some bedroom lines are still Japanese.','',76473),
        ('Goodnight, Lady Monika','This assisted check selects a companion on the recorded walk. The <a href="castle/index.html#actors">other cases</a> include an eight-letter name.','-0',76503)]:
        pair(title,note,[(label,f'castle/{side}{key}/t{frame}.png')for label,side in [('Before','base'),('Thyme','trial')]])
    for actor,turn,title in [('thomas',14007,'Brusque Slice'),('thomas',15560,'Artful Slash'),('thomas',52506,'Id Break'),
                             ('khalid',57608,'Feint'),('khalid',67130,'Blunt Strike')]:
        pair(title,f'{actor.title()}’s route · The panel stays up for the same 34 frames.',
             [(label,f'combat/{side}/{actor}/{turn}.png') for label,side in [('Before','control'),('Thyme','trial')]])
    pair('Equipment changes','The blue and red defense changes now use ten-pixel digits. The sign stays in its original column for this trial. <a href="../../thyme-menu/paired/signs.html">Compare both sign placements</a>.',
         [(label,f'equipment/normal/{side}/8550.png') for label,side in [('Before','control'),('Thyme','trial')]])
    pair('Back in Pidona','The main replay finishes with the jewel and 2,620 aurums. All 58 common screenshots matched Basil. The 13 victories, 360 forest exit comparisons and 27 save reloads passed.',
         [('Basil','../../basil/synced/route/t137415.png'),('Thyme','route/t137415.png')])
    contents.append(f'''<h2>What still needs checking</h2>
<p>Three frames on Julian’s route differ on one row of forest lighting. <a href="combat/lighting/index.html">Inspect the frames</a>. Testing on an FXPak Pro remains open. Please use a fresh save.</p>
<p><a href="../../../docs/thyme.md">Test notes</a> · <a href="results.json">Measurements</a> · <a href="../../basil/synced/index.html">Previous batch</a></p>
<code>{t.TUNED}</code></main></html>''')
    (root/'index.html').write_text(''.join(contents))
    (root/'results.json').write_text(json.dumps(v,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    from . import chestnut_spells
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify()
    validate(report)
    chestnut_spells.gallery(root/'spells',candidate=t.TUNED)
    gallery(report)
    if args.stage:
        print(stage(t.read(root),report))
