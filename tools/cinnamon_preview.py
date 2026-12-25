"""A private Cinnamon trial, with matched screenshots and a hardware checklist."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from . import cinnamon_suite as suite
from .remaster import check

ROOT,SHA,r=suite.ROOT,suite.SHA,suite.r
TARGET=r.WORK/'cinnamon-hardware/RS3-Cinnamon-ExHiROM.sfc'


def validate(v):
    a,b,t,f=v['safety'],v['batteries'],v['town'],v['formation']
    p=v['battle']['palace']
    check(v['sha256']==SHA==a['routing']['sha256']==v['battle']['candidate']==v['street']['sha256']==f['sha256']
          and t['routing']==p['routing']==v['street']['routing']==dict(slots=3072,bank53=2577,bank55=391,samples=229379)
          and t['frames']==dict(inn=24135,party=27398,port=50800,funds=28160) and t['aligned']==1116
          and (a['routing']['arrival_marks'],a['routing']['audience_marks'])==(2577,391)
          and len(a['boot'])==12 and a['saves']['writes']==9 and a['saves']['reloads']==27
          and a['player']['imports']==6 and (b['writes'],b['imports'],b['restarts'])==(3,24,3)
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and v['skills']['six']['frames']==1481 and f['corrected'] and len(f['formations'])==8
          and tuple(f['skills']['equipment']['corrected_frames'])==(2940,3120,3180)
          and len(v['items'])==len(v['wallet']['forest'])==8 and v['routes']['army']==19700
          and v['spells']['distinct']==42 and v['spells']['writes']==125830
          and v['margins']==dict(centered=14,preserved=28) and v['pub']==45 and p['pictures']==88
          and len(v['battle']['routes'])==6 and v['battle']['forest']==54517
          and v['battle']['panel']['margins']==[31,32] and v['street']['frames']==27240
          and v['battle']['canopy']==dict(samples=27,runs=6,end=suite.c.bird.CANOPY_END)
          and tuple(v['sources'][key] for key in ('records','scripts','observed','both'))==(349,123,117,60)
          and set(map(str,v['exits']))=={'0','5','6'}
          and all(x['pairs']==x['same']+x['neither']==120 for x in v['exits'].values()),'Incomplete Cinnamon evidence')


def stage(data,v):
    validate(v)
    check(r.sha(data)==SHA,'Unexpected Cinnamon cartridge')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent) as d:
            tmp=Path(d)/TARGET.name
            tmp.write_bytes(data)
            check(tmp.read_bytes()==data,'Incomplete write')
            os.link(tmp,TARGET)
    check(TARGET.read_bytes()==data,'Conflicting Cinnamon file')
    return TARGET


def gallery(v):
    validate(v)
    def panel(title,note,left,right):
        def picture(name,caption):
            check((ROOT/(name+'.png')).is_file(),'Missing comparison '+name)
            return f'<figure><figcaption>{caption}</figcaption><a href="{name}.png"><img src="{name}.png" alt="{title} · {caption}"></a></figure>'
        return f'<h2>{title}</h2><p>{note}</p><section>'+picture(left,'Before')+picture(right,'Cinnamon')+'</section>'
    name='camp/monika/WWWWWWWW/peck1'
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romancing SaGa 3 · Cinnamon</title>
<style>body{{font:17px/1.55 system-ui;background:#142934;color:#fff3d7;margin:auto;max-width:1080px;padding:4%}}
h1,h2{{font:normal 2em Georgia}}h1{{font-size:clamp(3em,7vw,5em);margin:.2em 0}}
h2{{border-top:1px solid #446466;margin:1.3em auto .1em;padding-top:.7em}}p{{max-width:74ch}}
a,small,figcaption{{color:#9ce2d1}}strong{{color:#ffcf94}}figure{{margin:0}}
section{{display:grid;gap:1em;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr))}}img{{width:100%;image-rendering:pixelated}}
td,th{{padding:.45em;border-bottom:1px solid #446466;text-align:right}}th:first-child{{text-align:left}}div{{overflow:auto}}code{{overflow-wrap:anywhere}}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TRIAL</small>
<h1>Cinnamon</h1><p>Follow Katarina from Myules to Pidona, then ask about the mansion and speak to the palace guards. Open Formation after Equipment and Skills to check the heading.</p>
<p><a href="../../../docs/hardware-cinnamon.md">FXPak Pro checklist</a> · <a href="../../story-map/cinnamon/index.html">Story tracker</a> · <a href="suite.json">Test results</a></p>
<div><table><thead><tr><th>Story coverage</th><th>Hemlock</th><th>Redwood</th><th>Sequoia</th><th>Cinnamon</th></tr></thead>
<tbody><tr><th>Steam text records</th><td>298</td><td>331</td><td>347</td><td>349</td></tr>
<tr><th>Scripts with English</th><td>92</td><td>116</td><td>121</td><td>123</td></tr>
<tr><th>Reached by controller</th><td>90</td><td>101</td><td>115</td><td>117</td></tr>
<tr><th>Reached with English</th><td>48</td><td>54</td><td>58</td><td>60</td></tr></tbody></table></div>
<p>One script may contain a whole exchange or a single reply. The tracker also has {v['sources']['leads']:,} possible matches to review. Menus, graphics, minigames and playtesting are separate.</p>
{panel('In front of the palace','Both guards use this line. They accept input two frames later in English.','street/base/t26930','street/edit/t26930')}
{panel('House Claudius','The speaker pauses before naming the former owners, as in Steam.','street/base/t26100','street/edit/t26100')}
{panel('A heading that survives changing menus','The old header could stay Japanese with a party of two. All ten Formation and Skills routes passed.','../trial/formation/skills/equipment/after/2940','formation/skills/equipment/after/2940')}
{panel('Three party members','A test with a reduced party shows three of the 21 ordinary Formation records.','../../redwood-formations/final/n3/base/2730','formation/n3/trial/2730')}
{panel('Caldawing','The lower label leaves 31 and 32 pixels on each side. The attack above it stays in place.','bird/probe/'+name,'bird/post/'+name)}
<p><a href="bird/index.html">Battle recording</a> · <a href="spells/index.html">42 spell announcements</a> · <a href="../../redwood-formations/final/index.html">Formation list study</a></p>
<h2>Save testing</h2><p>Emulator checks covered 12 boots, nine writes, 27 reloads and six custom-name imports. The separate alias checks covered three writes, three cold restarts and 24 imports. A console check is still open.</p>
<p>The special inn offer, Pidona jewel clues and English Settings are in separate studies.</p><code>{SHA}</code></main></html>'''
    (ROOT/'suite.json').write_text(json.dumps(v,indent=2)+'\n')
    (ROOT/'preview.html').write_text(page)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    v=suite.verify()
    gallery(v)
    if args.stage:
        print(stage(suite.image(),v))
