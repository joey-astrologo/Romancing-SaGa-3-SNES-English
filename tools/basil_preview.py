"""Build the private Basil report and stage only the verified image."""
import json
from pathlib import Path
import os
from tempfile import TemporaryDirectory
from . import basil_checks as suite
from .remaster import check

b,r=suite.b,suite.r
root=b.FINAL
TARGET=r.WORK/'basil-hardware/RS3-Basil-ExHiROM.sfc'


def validate(v):
    journey=v['journey']
    routing=v['safety']['routing']
    check(v['sha256']==journey['sha256']==routing['sha256']==v['journal']['trial']==
          v['formation']['sha256']==b.SHA and v['castle']['sha256']==b.castle.SHA,
          'Unexpected Basil image')
    check(tuple(v['sources'][k]for k in ('records','scripts','observed','both','leads'))==
          (382,139,152,77,1445) and len(v['sources']['routes'])==8 and
          v['sources']['routes']['thomas']==64 and
          v['town']['routing']==v['palace']['routing']==dict(slots=3072,bank53=3766,bank55=391,samples=229379)
          and tuple(routing[k]for k in ('probes','arrival_marks','audience_marks'))==(244226,3766,391),
          'Incomplete Basil routing or text')
    check(tuple(journey['wins'])==b.s.t.RESULTS and tuple(map(tuple,journey['money']))==b.s.t.PURSE and
          (journey['frames'],journey['samples'],journey['stills'])==(137415,24,41) and
          journey['buttons']==[i+j for i in (113323,113339,113347) for j in range(3)] and
          v['names']==dict.fromkeys(('Luna',*b.sinon.EDITS),33) and
          v['branches']==dict.fromkeys(('4DF','4E0','4E1','4E2'),524) and
          (v['town']['rooms'],v['town']['clue'],v['palace']['pictures'])==(9,4,88),'Incomplete field run')
    check(v['journal']['totals']==dict(states=12046,rows=240,video=350,party=172,beam=17896,screens=61)
          and len(v['formation']['formations'])==8 and v['formation']['skills']['equipment']['dma']==787
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and v['wallet']['forest']==8 and len(v['items'])==8 and v['routes']['army']==19700
          and v['pub']==45 and v['battle']['thomas']['visible']==136 and len(v['battle']['mesen'])==4
          and v['battle']['khalid']['temporary']==0 and v['spells']['distinct']==42 and
          v['spells']['writes']==125830 and v['margins']==dict(centered=14,preserved=28),
          'Incomplete menus or battles')
    check(len(v['safety']['boot'])==12 and v['safety']['saves']['writes']==9 and
          v['safety']['saves']['reloads']==27 and v['safety']['player']['imports']==6 and
          tuple(v['batteries'][k] for k in ('imports','writes','restarts'))==(24,3,3),
          'Missing save checks')
    exits={int(k):z for k,z in v['exits'].items()}
    for item,count in [(0,59),(5,107),(6,120)]:
        check(exits[item]==dict(pairs=120,before=count,after=count,earlier=0,later=0,same=count,
              neither=120-count,capped_delta_frames=0),'Different encounters from Saffron')


def stage(data,v):
    validate(v)
    check(r.sha(data)==b.SHA,'Wrong Basil image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent) as tmp:
            out=Path(tmp)/TARGET.name
            out.write_bytes(data)
            check(out.read_bytes()==data,'Incomplete ROM')
            os.link(out,TARGET)
    check(TARGET.read_bytes()==data,'Existing Basil differs')
    return TARGET


def gallery(v):
    validate(v)
    contents=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Basil · From Sinon to Pidona</title>
<style>
body{font:17px/1.57 system-ui;background:#102b28;color:#eaeede;max-width:1090px;margin:auto;padding:4%}
h1,h2{font:normal 2em Georgia;color:#ffda99}h1{font-size:clamp(3em,7vw,5em);margin:.2em 0}
h2{border-top:1px solid #54716d;padding-top:.8em}a,figcaption,small{color:#98ddc8}p{max-width:76ch}
nav{display:flex;gap:1.2em;flex-wrap:wrap}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(416px,100%),1fr));gap:1em}
figure{margin:0}img{width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}
strong{color:#ffda99}summary{cursor:pointer}details{padding:1em 0}
</style><main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TRIAL</small>
<h1>From Sinon to Pidona</h1>
<p>Basil adds eight Steam text records, four battle announcements and compact Events numbering. The tracker now covers <strong>382 records in 139 scripts</strong>, up from 374 in 136. The tracker counts a visit when a controller run enters a script. The party can still skip its dialogue.</p>
<nav><a href="../../story-map/basil/index.html">Story tracker</a><a href="../../basil-sinon/index.html">All 14 pages</a>
<a href="combat/index.html">Battle actions</a><a href="journal/index.html">Events journal</a><a href="spells/index.html">42 spells</a>
<a href="../../../docs/hardware-basil.md">Hardware checklist</a></nav>''']
    def pair(title,caption,images):
        contents.append(f'<h2>{title}</h2><p>{caption}</p><section>')
        for label,path in images:
            check((root/path).is_file(),'Missing Basil capture '+path)
            contents.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img loading="lazy" alt="{title} · {label}" src="{path}"></a></figure>')
        contents.append('</section>')
    for title,note,old,new in [
        ('Grandfather’s assignment','Thomas was named Luna on this power-on route. The comma leaves five pixels before the live name.',112528,112528),
        ('The daughter of House Claudius','The original scene uses the same three-row and four-row windows. Steam supplies all the English dialogue.',113008,113008)]:
        pair(title,note,[('Saffron A',f'../../basil-sinon/control/t{old}.png'),('Basil',f'route/t{new}.png')])
    pair('A letter home','Steam gives the final request two pages. The controller replay presses A once more. Grandfather still hands over 1,000 aurums on the same frame.',
         [('First page','route/t113347.png'),('Second page','route/t113368.png')])
    pair('Name width','Both are assisted restarts. All 33 rows matched the Bold font for six spellings.',
         [('Default name','names/Thomas/t112528.png'),('Eight wide letters','names/WWWWWWWW/t112528.png')])
    for mode,title,note in [('40','Leonid’s advice','The full Steam reply fits one window with the original single confirmation.'),
                            ('4000','A formal introduction','The game supplies Podorui and Leonid separately. Both fit the same line spacing as the surrounding words.')]:
        pair(title,'Assisted branch from the throne room. '+note,
             [('Saffron A',f'../../basil-castle/original/arrow-75359-{mode}/t75359.png'),
              ('Basil',f'arrow-75359-{mode}/t75359.png')])
    for turn,title,note in [(16951,'Knee Split','The action now has an English label in this party position.'),
                            (17176,'Shadow Weave','The <a href="combat/index.html">combat gallery</a> also shows the other archer.'),
                            (102256,'Feint','The new position leaves 28 pixels on each side. The older position remains unchanged pending <a href="../../basil-actions/feint.html">review</a>.')]:
        pair(title,note,[(label,f'combat/{side}/thomas/{turn}.png') for label,side in [('Before','control'),('Basil','trial')]])
    pair('Events journal','Assisted scrolling shows the ten-pixel spacing on two-digit row numbers. The objective text and heading are still Japanese.',
         [('Before','journal/control/many/9240.png'),('Basil','journal/trial/many/9240.png')])
    pair('Outside the inn','All 41 common screenshots matched Saffron. The 137,415-frame journey ended with the jewel and 2,620 aurums. The earlier battle results, all 360 paired forest exits and 27 save reloads passed.',
         [('Saffron A','../../saffron/timed/A/journey/t137415.png'),('Basil','route/t137415.png')])
    contents.append(f'''<p><a href="../../../docs/basil.md">Test notes</a> · <a href="results.json">Measurements</a></p>
<p>Testing on an FXPak Pro remains open. Use a separate save. SHA-256</p><code>{b.SHA}</code></main></html>''')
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
    chestnut_spells.gallery(root/'spells',candidate=b.SHA)
    gallery(report)
    if args.stage:
        print(stage(b.read(),report))
