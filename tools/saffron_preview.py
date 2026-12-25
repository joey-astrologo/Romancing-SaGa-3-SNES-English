"""Verified private test image and before/after gallery. Layout choices remain open."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import os
from . import saffron_checks as suite
from .remaster import check

q=suite.q
r,root,digest=q.r,q.TIMED/'A',q.DIGESTS['A']
TARGET=r.WORK/'saffron-hardware/RS3-Saffron-A-ExHiROM.sfc'


def validate(v):
    journey=v['journey']
    routing=journey['routing']
    story=v['sources']
    gear=v['equipment']
    safety=v['safety']
    check(v['sha256']==journey['sha256']==safety['routing']['sha256']==gear['trial']==v['formation']['sha256']==digest
          and v['town']['routing']==v['palace']['routing']==routing==
          dict(slots=3072,bank53=3475,bank55=391,samples=229379)
          and (safety['routing']['arrival_marks'],safety['routing']['audience_marks'])==(3475,391),
          'Unknown Saffron image or controller probe')
    check(tuple(story[k]for k in ('records','scripts','observed','both','leads'))==(374,136,152,75,1448)
          and story['routes']['thomas']==64 and len(story['routes'])==8 and
          journey['frames']==137415 and journey['street']==751 and journey['samples']==24 and
          tuple(journey['wins'])==q.s.t.RESULTS and tuple(map(tuple,journey['money']))==q.s.t.PURSE and
          tuple(map(tuple,journey['pauses'][-2:]))==((109200,109310),(109373,109500)) and
          len(journey['heroes'])==3 and all(c==dict(states=960,screens=6,different=0)
          for c in journey['heroes'].values()),'Incomplete Saffron journey')
    check(len(safety['boot'])==12 and (safety['saves']['writes'],safety['saves']['reloads'])==(9,27)
          and safety['player']['imports']==6 and tuple(v['batteries'][k] for k in ('imports','writes','restarts'))==(24,3,3)
          and len(gear['equipment'])==7 and len(gear['shop'])==3 and len(v['formation']['formations'])==8
          and v['formation']['skills']['equipment']['dma']==787 and v['formation']['corrected']
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'},
          'Missing menu checks')
    check(v['town']['aligned']==1116 and len(v['town']['rooms'])==9 and v['town']['clue']==
          dict(cold='882',clue='86C',nohint='882',nosale='882') and v['pub']==45
          and v['palace']['pictures']==88 and v['routes']['army']==19700
          and tuple(v['spells'][k]for k in ('distinct','writes','shifts'))==(42,125830,341)
          and v['margins']==dict(centered=14,preserved=28) and len(v['items'])==len(v['wallet']['forest'])==8
          and tuple(v['combat'][k]['labels']for k in ('thomas','khalid','monika'))==(3,4,1)
          and len(v['combat']['mesen'])==3,'Incomplete battle or town checks')
    for key,expected in suite.saffron_forest.COUNTS.items():
        data={int(i):row for i,row in v['exits'].items()}[key]
        check(data['pairs']==120 and tuple(data[k] for k in
              ('before','after','earlier','later','neither','capped_delta_frames'))==expected,'Wrong encounter comparison')


def stage(image,report):
    validate(report)
    check(r.sha(image)==digest,'Wrong Saffron trial image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent) as tmp:
            out=Path(tmp)/TARGET.name
            out.write_bytes(image)
            check(out.read_bytes()==image,'Incomplete private file')
            os.link(out,TARGET)
    check(TARGET.read_bytes()==image,'Existing trial image differs')
    return TARGET


def progress(report):
    rows=[]
    for name in ('Nutmeg','Clove','Anise','Saffron A'):
        key=name.lower().replace(' ','-')
        data=json.loads((r.WORK/'story-map'/key/'records.json').read_text())
        stats=data['stats']
        if key=='saffron-a':
            check(stats==report['sources'] and data['sha256']==digest,'Stale story totals')
        cells=''.join(f'<td>{stats[k]}</td>' for k in ('records','scripts','observed','both'))
        rows.append(f'<tr><th scope="row"><a href="../../../story-map/{key}/index.html">{name}</a></th>{cells}</tr>')
    return '''<h2>Story progress</h2><div style="overflow:auto"><table>
<thead><tr><th>Build</th><th>Steam records</th><th>Scripts with English</th><th>Scripts reached</th><th>Reached with English</th></tr></thead>
<tbody>'''+''.join(rows)+'''</tbody></table></div>
<p>Since Nutmeg, Thomas’s longer journey took the controller tests from 21 to 64 scripts on his route. Across all eight openings, 61 scripts with English still need a recorded visit. Reaching a script can show just one branch.</p>
<p>There are 1,448 Japanese text matches to review. Some scripts only control game logic and other passages need manual matching. These totals cannot tell us the percentage of the game translated.</p>'''


def gallery(report):
    validate(report)
    def pair(title,note,old,new):
        row=[]
        for path,label in [(old,'Before'),(new,'Saffron A')]:
            check((root/path).is_file(),'Missing '+path)
            row.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img alt="{title} · {label}" loading="lazy" src="{path}"></a></figure>')
        return f'<h2>{title}</h2><p>{note}</p><section>'+''.join(row)+'</section>'
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Saffron A · Private translation review</title><style>
body{font:17px/1.55 system-ui;background:#132635;color:#fff3de;max-width:1080px;margin:auto;padding:4%}
h1,h2{font:normal 1.85em Georgia;color:#ffd78a}h1{font-size:clamp(3em,8vw,5em);margin:.2em 0}h2{border-top:1px solid #536366;padding-top:.75em}
nav{display:flex;gap:1em;flex-wrap:wrap}p{max-width:76ch}small,figcaption,a{color:#99dace}
section{display:grid;gap:1.2em;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr))}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:.6em;text-align:right;border-bottom:1px solid #536366}th:first-child{text-align:left}tbody tr:last-child{color:#ffd78a}
figure{margin:0}img{width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TEST</small><h1>Saffron A</h1>
<p>Eleven new Steam text records bring the total to <b>374 across 136 scripts</b>. Controller runs have reached 75 of those scripts. Two pause-only entries in Leonid’s audience are excluded. The SFC still contains Japanese text.</p>
<nav><a href="../../castle.html">Castle Leonid</a><a href="../../../saffron-pidona/index.html">Pidona</a><a href="combat/index.html">Battle labels</a><a href="equipment/index.html">Equipment</a><a href="spells/index.html">42 spells</a><a href="../../../story-map/saffron-a/index.html">Story tracker</a></nav>
<p>This trial keeps the original entrance indent and the earlier position of Bite. Both decisions remain open. Compare the <a href="../../../snow-leonid/gate.html">entrance</a> and <a href="../../../saffron-actions/spacing/index.html">Bite</a>.</p>''']
    parts.append(progress(report))
    for title,tick,note in [
            ('The count welcomes Monika',73980,'Steam uses “Velcome” in the opening line. The full castle comparison covers all 13 pages and ten assisted spellings.'),
            ('Victory at Loanne',109295,'The two prompts open at exactly the same frames as in Japanese.'),
            ('Instructions for the road',109481,'The native Loanne substitution still appears on the last line.'),
            ('At the dock',121858,'Thomas was renamed Luna. There are five clear pixels after “Master”.'),
            ('The house in Pidona',122968,'The family conversation begins on the original frame. The extra group greeting was checked separately with an assisted party count.')]:
        before='../../paired/control' if tick<119350 else '../../../saffron-pidona/control'
        parts.append(pair(title,note,f'{before}/t{tick}.png',f'journey/t{tick}.png'))
    parts.append(pair('Spiderweb','Both panels are live. Spiderweb has 35 pixels free on either side.',
                      'combat/control/thomas/43110.png','combat/trial/thomas/43110.png'))
    parts.append(pair('Equipment','The new digits use ten pixels per place. The signs on changes retain their original spacing.',
                      'equipment/normal/control/8220.png','equipment/normal/trial/8220.png'))
    parts.append(pair('Back in the street','The party, player position, balance and random state agree across 137,415 frames. Three pedestrians have moved since Anise. Thomas still carries one jewel and 2,620 aurums.',
                      '../../paired/control/t137415.png','journey/t137415.png'))
    parts.append(pair('After leaving Equipment','The two item trials use the same buttons. The first fight and item use agree. Later roaming enemies can move differently. In 360 paired exits the next fight began before the cutoff 287 times before and 286 after.',
                      'plain/0/back.png','forest/0/back.png'))
    parts.append(f'''<h2>Save and reload</h2><p>Nine save writes and 27 reloads passed. Three cores also loaded all eight alias saves. The revised name reader matched all 2,880 sampled memory states across default, edited and legacy names. Physical testing remains open.</p>
<p><a href="../../../../docs/saffron.md">Test notes</a> · <a href="results.json">Results</a> · <a href="../../../../docs/hardware-saffron.md">FXPak Pro checklist</a></p><code>{digest}</code></main></html>''')
    (root/'index.html').write_text(''.join(parts))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    from . import chestnut_spells
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    data=suite.verify()
    validate(data)
    chestnut_spells.gallery(root/'spells',candidate=digest)
    gallery(data)
    if args.stage:
        print(stage(q.read(root,'A'),data))
