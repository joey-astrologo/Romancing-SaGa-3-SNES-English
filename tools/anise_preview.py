"""Private Anise review pages use the captured images at their original resolution."""
import json
from pathlib import Path
from . import anise as a
from .remaster import check

r,ROOT,SHA=a.r,a.ROOT,a.SHA


def road_gallery(root=ROOT):
    result=a.route_check(root)
    folder=root/'route'
    panels=[]
    for title,tick,text in [
        ('Leonid’s hint',75352,'Steam 46082 opens a three-part conversation. The first button press still works at the same point in the replay.'),
        ('North of town',75418,'The second part scrolls into view. The rumour about the treasure fits on two lines.'),
        ('A pleasant distraction',75482,'The last three lines finish before the game records the cave hint. Both cartridges set the flag on the same frame.'),
        ('A family connection',123027,'The party has arrived in Pidona. This is the first part of Steam 58223.'),
        ('Welcome home',123085,'Both recordings give the second part half a second longer than our previous rapid-input test. All three English lines fit.'),
        ('At the locked door',135415,'The family visit leads to the same jewel purchase and free stay. The name Luna still comes from the keyboard.'),
        ('Outside the inn',137415,'Thomas stands in the same spot. The green and purple pedestrians at the right and a partly hidden figure by the lower wall differ. The 803 changed pixels are confined to those three areas.')]:
        panels.append(f'<h2>{title}</h2><p>{text}</p><section>')
        for key,label in [('base','Clove'),('test','Anise')]:
            src=f'{key}/t{tick}.png'
            panels.append(f'<figure><figcaption>{label} · frame {tick:,}</figcaption><a href="{src}"><img loading="lazy" alt="{label} · {title}" src="{src}"></a></figure>')
        panels.append('</section>')
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>From Castle Leonid to Pidona</title><style>
body{font:17px/1.6 system-ui;background:#122331;color:#f2ede1;max-width:1080px;margin:auto;padding:4%}
h1,h2{font:normal 1.85em Georgia;color:#ffe2ad}h1{font-size:clamp(2.25em,6vw,4em);margin:.25em 0}
h2{border-top:1px solid #445566;padding-top:.8em}p{max-width:76ch}
a,small,figcaption{color:#95d8d3}section{display:grid;gap:1.3em;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr))}
figure{margin:0}img{width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}</style>
<main><small>ROMANCING SAGA 3 / ANISE / Snes9x</small><h1>From Castle Leonid to Pidona</h1>
<p>Thomas, renamed Luna, wins 13 battles and returns to the street with one jewel and 2,620 aurums. Both recordings start from power-on. They use the same 137,415 frames of controller input. The party, movement, random state and money agree on every frame.</p>
<p>The trial adds English at two stops. Earlier scenes at the castle remain in Japanese. Select an image for the original size.</p>'''+''.join(panels)+f'''
<p><a href="results.json">Measurements</a> · <a href="../../../thomas-pidona/complete/index.html">Earlier route</a></p><code>{SHA}</code></main></html>'''
    (folder/'index.html').write_text(page)
    (folder/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


TARGET=r.WORK/'anise-hardware/RS3-Anise-ExHiROM.sfc'


def validate(v):
    s=v['safety']
    town=v['town']
    roster=v['roster']
    combat=v['combat']
    stats=v['sources']
    road=v['road']
    check(v['sha256']==road['sha256']==roster['trial']==s['routing']['sha256']==combat['image']==SHA
          and roster['control']==a.DIGESTS['no-roster'] and combat['base']==a.DIGESTS['no-names']
          and road['controls']==combat['tape'] and road['frames']==combat['thomas']['frames']==137415
          and road['samples']==24 and len(road['ink'])==5 and road['street']==803
          and tuple(road['victories'])==a.road.t.RESULTS and tuple(map(tuple,road['money']))==a.road.t.PURSE,
          'Wrong Anise recording')
    check(len(roster['sweep']['slots'])==35 and len(roster['detailed'])==8
          and set(roster['heroes'])=={'default','custom','legacy'}
          and all(d['states']==960 and d['screens']==6 for d in roster['heroes'].values())
          and roster['heroes']['legacy']['different']==379
          and combat['thomas']['labels']==13 and combat['thomas']['visible']==380
          and combat['khalid']['visible']==128 and len(combat['monika'])==2 and len(combat['panels'])==11
          and set(combat['guards'])=={'peck','oldpeck','wolf','wrong'},'Missing name displays')
    check(tuple(stats[k] for k in ('records','scripts','observed','both','leads'))==(363,132,152,71,1451)
          and stats['routes']['thomas']==64 and len(stats['routes'])==8
          and town['routing']==v['palace']['routing']==dict(slots=3072,bank53=3056,bank55=391,samples=229379)
          and v['palace']['pictures']==88 and town['aligned']==1116 and len(town['rooms'])==9
          and town['clue']==dict(cold='882',clue='86C',nosale='882',nohint='882')
          and town['frames']==dict(inn=24135,party=27398,port=50800,funds=28160)
          and (s['routing']['arrival_marks'],s['routing']['audience_marks'])==(3056,391),
          'Incomplete route tests')
    check(len(s['boot'])==12 and (s['saves']['writes'],s['saves']['reloads'])==(9,27)
          and s['player']['imports']==6 and tuple(v['batteries'][k]for k in ('writes','imports','restarts'))==(3,24,3)
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and v['formation']['corrected'] and len(v['formation']['formations'])==8
          and len(v['items'])==len(v['wallet']['forest'])==8 and v['routes']['army']==19700
          and (v['spells']['distinct'],v['spells']['writes'],v['spells']['shifts'])==(42,125830,341)
          and v['margins']==dict(centered=14,preserved=28) and v['pub']==45
          and len(v['timing']['replays'])==6 and len(v['timing']['changes']['none'])==7
          and set(map(str,v['exits']))=={'0','5','6'} and
          all(x['pairs']==x['same']+x['neither']==120 for x in v['exits'].values()),'Incomplete regression coverage')


def stage(data,report):
    from tempfile import TemporaryDirectory
    import os
    validate(report)
    check(r.sha(data)==SHA,'Unexpected Anise image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent) as temp:
            path=Path(temp)/TARGET.name
            path.write_bytes(data)
            check(path.read_bytes()==data,'Truncated staged file')
            os.link(path,TARGET)
    check(TARGET.read_bytes()==data,'Existing Anise ROM mismatch')
    return TARGET


def coverage(stats):
    rows=[]
    for name in ('magnolia','hemlock','redwood','sequoia','cinnamon','nutmeg','clove','anise'):
        source=r.WORK/'story-map'/name/'records.json'
        data=json.loads(source.read_text())['stats']
        if name=='anise':
            check(data==stats,'Stale Anise story tracker')
        link=f'../../story-map/{name}/index.html'
        cells=''.join(f'<td>{data[k]}</td>' for k in ('records','scripts','observed','both'))
        rows.append(f'<tr><th scope="row"><a href="{link}">{name.title()}</a></th>{cells}</tr>')
    return '''<h2>How far the recordings reach</h2>
<p>Since Nutmeg, the recordings have reached 21 more scripts. Thomas alone now reaches 64, up from 21. Several openings visit the same scripts, so each script counts once across the eight routes.</p>
<div style="overflow:auto"><table><thead><tr><th>Build</th><th>Steam records</th><th>Scripts with English</th><th>Scripts visited</th><th>Visited with English</th></tr></thead><tbody>'''+''.join(rows)+'''</tbody></table></div>
<p>Of the 132 scripts with English, 61 still need a recorded visit. Another 81 visited scripts have no tracked English yet. Some scripts only control game logic. Reaching a script does not prove that every branch or line was shown.</p>
<p>Older trackers could count a visit at a shared script boundary. Anise excludes these visits. The tracker still has 1,451 Japanese matches to review. More scenes need manual matching. Menus, battles and graphics are tracked separately.</p>'''


def gallery(report):
    validate(report)
    def pair(title,note,folder,frame,before='control',after='trial'):
        content=[]
        for key,label in ((before,'Before'),(after,'Anise')):
            src=f'{folder}/{key}/{frame}.png'
            check((ROOT/src).is_file(),'Missing picture '+src)
            content.append(f'<figure><figcaption>{label}</figcaption><a href="{src}"><img src="{src}" alt="{title} · {label}"></a></figure>')
        return f'<h2>{title}</h2><p>{note}</p><section>'+''.join(content)+'</section>'
    entries=[
        pair('The cave north of town','All three parts of Leonid’s hint use Steam 46082. Both versions set the cave flag on the same frame.','route','t75418','base','test'),
        pair('Family in Pidona','Thomas’s relative explains how they are related. The second part uses three full lines.','route','t123027','base','test'),
        pair('Peck and Helldiver','The top panel names the action. The bottom one names the attacker. They overlap for 31 frames.','combat','thomas/90989'),
        pair('Lobo in the snow','This position used to fall back to the Japanese name.','combat','thomas/95386'),
        pair('Bai Meiniang','The widest new name takes 67 of 96 pixels. An assisted test puts this character in the party to check the name and compact HP and LP.','roster/slot-24','900')]
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Anise · From Castle Leonid to Pidona</title><style>
body{font:17px/1.6 system-ui;background:#122331;color:#f2ede1;max-width:1110px;margin:auto;padding:4%}
h1,h2{font:normal 1.9em Georgia;color:#ffe2ad}h1{font-size:clamp(3em,7vw,5em);margin:.15em 0}
h2{border-top:1px solid #445566;padding-top:.8em}p{max-width:76ch}a,small,figcaption{color:#95d8d3}
nav{display:flex;flex-wrap:wrap;gap:1em}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr));gap:1em}
figure{margin:0}img{width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}b{color:#ffe2ad}</style>
<style>table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{text-align:right;border-bottom:1px solid #445566;padding:.6em}th:first-child{text-align:left}tr:last-child td{color:#ffe2ad}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TRIAL</small><h1>Anise</h1>
<p>Two more Steam records bring English to two more scripts. The project now uses <b>363 records in 132 scripts</b>. Controller recordings have reached 152 scripts across eight openings, including 71 with English.</p>
<nav><a href="route/index.html">Thomas’s route</a><a href="combat/index.html">Battle labels</a><a href="roster/index.html">Companion names</a><a href="spells/index.html">42 spells</a><a href="../../story-map/anise/index.html">Story tracker</a></nav>
<p>The two story pairs come from unassisted runs of Clove and Anise. The battle and menu comparisons use the combined cartridge with just the corresponding change removed on the left.</p>'''+''.join(entries)+f'''
{coverage(report['sources'])}
<h2>What passed</h2><p>Thomas won 13 battles and finished the inn quest. Both versions agreed on player position, party, money and random state over 137,415 frames. Outside the inn three pedestrian areas differed. The checks also cover 35 menu slots, all 3,072 event pointers, 360 paired forest exits, nine save writes and 27 reloads.</p>
<h2>Still in review</h2><p>The castle gate, audience, victory report and singular inn wording are separate trials. Slot 9 uses “Young boy” from the Steam game data. A legacy Japanese save showed identical menu screens with temporary memory differences. The <a href="../../anise-menu/clean/index.html">revised reader</a> resolves those differences in a separate test.</p>
<nav><a href="../../../docs/anise.md">Verification notes</a><a href="../../../docs/hardware-anise.md">FXPak Pro checklist</a><a href="results.json">Measurements</a></nav><p><code>{SHA}</code></p></main></html>'''
    (ROOT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (ROOT/'index.html').write_text(page)


if __name__=='__main__':
    import argparse
    from . import anise_suite as suite
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify()
    validate(report)
    road_gallery()
    suite.prior.prev.spells.gallery(ROOT/'spells',candidate=SHA)
    gallery(report)
    if args.stage:
        print(stage(a.read(),report))
