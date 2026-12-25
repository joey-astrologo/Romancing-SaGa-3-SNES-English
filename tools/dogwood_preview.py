"""Rebuild and recheck the Wind Dart and Loanne gate trial on the same image."""
from pathlib import Path
import json
import os
import tempfile
from . import dogwood as g, loanne_gate as gate, chestnut_spells as matrix
from .remaster import check

r=g.r
ROOT=g.FINAL
SHA=g.GATE


def build():
    restored=g.previous.build()
    first=g.combine(restored)
    control=g.chapter.build(restored)
    actor=g.actions.wind(control)
    baseline,image=g.gate_images(actor)
    check(first==gate.SOURCE.read_bytes() and g.actions.wind(baseline)==image
          and gate.build(actor,parent=g.ACTOR)==image,'Gate changed battle logic')
    check((actor,image)==gate.joined() and baseline==(ROOT/'baseline.sfc').read_bytes(),
          'Changed verification pair')
    return image


def tracker():
    return g.previous.story_map.write(ROOT,ROOT/'extra',SHA,'Dogwood-Gate',throne=True,
                                      audience='gate',palace=ROOT/'palace')


def verify():
    from . import battle_response_items
    image=build()
    v=dict(sha256=SHA,palace=gate.verify_joined(),panels=g.panels(ROOT,candidate=SHA),
           wallet=g.wallet(ROOT,image,candidate=SHA),menus=g.b.c.check_menus(ROOT,image,candidate=SHA),
           keyboard=g.b.camp(ROOT,image,candidate=SHA),safety=g.m.s.safety(ROOT/'safety',image,audience='gate'))
    v.update(g.m.campaign_results(ROOT,image,candidate=SHA))
    v['third']=battle_response_items.wind(ROOT/'actions',parent=g.BASELINE,candidate=SHA)
    v['spells']=matrix.gallery(ROOT/'spells',candidate=SHA)
    v['exits']=g.gate_exits()
    v['sources']=tracker()
    return v


def stage(image,v):
    safety=v['safety']
    check(r.sha(image)==v['sha256']==safety['routing']['sha256']==v['palace']['gate']['sha256']
          ==v['panels']['candidate']==SHA and v['sources']['records']==282
          and (safety['routing']['arrival_marks'],safety['routing']['audience_marks'])==(1832,391)
          and len(safety['boot'])==12 and safety['saves']['reloads']==27 and safety['player']['imports']==6
          and v['routes']['army']==19700 and v['palace']['actor']['pictures']==99
          and v['panels']['commands']['frames']==9460 and v['keyboard']['joins']==64
          and v['third']['actor']=='15B5' and v['third']['frames']==5770
          and len(v['items'])==len(v['wallet']['forest'])==8 and v['spells']['distinct']==42
          and v['spells']['casts']==57 and v['spells']['slots']==5
          and set(v['exits'])=={0,5,6} and all(row['same']+row['neither']==120 for row in v['exits'].values()),
          'Incomplete gate checks')
    target=r.WORK/'dogwood-hardware/RS3-Dogwood-ExHiROM.sfc'
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=target.parent)as tmp:
            trial=Path(tmp)/target.name
            trial.write_bytes(image)
            check(trial.read_bytes()==image,'Changed trial')
            os.link(trial,target)
    check(target.read_bytes()==image,'Conflicting Dogwood cartridge')
    return target


def gallery(v):
    from html import escape
    def link(p):
        check(p.is_file(),'Missing capture '+str(p))
        return escape(os.path.relpath(p,ROOT),quote=True)
    def panel(p,label):
        url=link(p)
        return f'<figure><figcaption>{label}</figcaption><a href="{url}"><img src="{url}" alt="{label}" loading="lazy"></a></figure>'
    def pair(title,a,b):
        return '<h3>'+title+'</h3><section>'+panel(a,'Before')+panel(b,'Dogwood')+'</section>'
    check(v['sha256']==r.sha((ROOT/'test.sfc').read_bytes())==SHA,'Unexpected comparison candidate')
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romancing SaGa 3 · Dogwood</title>
<style>
:root{color-scheme:dark}body{margin:auto;padding:3vw;max-width:1080px;font:17px/1.5 system-ui;background:#101d25;color:#f4ede5}
h1,h2,h3,b,strong{color:#ffdc9f}h1{font:clamp(3em,9vw,6em) Georgia;margin:.1em 0}h2{font:2rem Georgia;border-top:1px solid #45626d;padding-top:1em;margin-top:1.5em}
a,small{color:#9de0d1}a{text-underline-offset:4px}p{max-width:80ch}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:1em}
nav{display:flex;flex-wrap:wrap;gap:1em}figure{margin:0}img{width:100%;display:block;image-rendering:pixelated}figcaption{padding-bottom:.5em}
code{overflow-wrap:anywhere}li{margin:.5em 0}strong{font-size:1.4em}
</style>
<small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE 8 MiB TRIAL</small>
<h1>Dogwood</h1>
<nav><a href="#katarina">Katarina</a><a href="#actions">Battle</a><a href="#forest">Forest replays</a><a href="#results">Verification</a></nav>
<p>Five more Steam records bring the tracked script to 282. The new scenes cover Mikhail’s question, Katarina’s reply and her first attempt to return to Loanne. Each pair compares one change at the same point in play. Tap a picture to see the original emulator capture.</p>
<h2 id="katarina">Why did you lose the sword?</h2>
<p>The palace conversation uses the live item name and keeps both timed hesitations. The English Steam record between them is empty. It contributes no words to the count.</p>''']
    for file,title in [('talk','Mikhail’s question'),('sister','Katarina’s answer'),('farewell','The order to leave')]:
        left=g.ROOT/'palace/Katarina-control'/(file+'.png')
        right=ROOT/'palace/Katarina-trial'/(file+'.png')
        check(right.read_bytes()==(g.ROOT/'palace/Katarina-trial'/right.name).read_bytes(),
              'Different palace picture')
        parts.append(pair(title,left,right))
    parts.append(pair('The city gate',ROOT/'palace/Katarina-control/warning.png',ROOT/'palace/Katarina-trial/warning.png'))
    parts.append(f'''<p>Both versions begin the wait at frame 18,804. The first accepted tap is frame 18,807. The recorded route returns to the world map at frame 18,869. A different scene when Katarina is a companion still uses Japanese.</p>
<nav><a href="{link(g.ROOT/'palace/index.html')}">Alternate palace scenes</a><a href="{link(ROOT/'palace/index.html')}">Gate and prompt timing</a><a href="{link(r.WORK/'story-map/dogwood-gate/index.html')}">Story tracker</a></nav>
<h2 id="actions">After Defend</h2>
<p>Conserve Strength and Wind Dart now finish drawing at their original clock positions. Rapid Volley takes additional time within the same turn. The original command, outcome and victory frames agree.</p>''')
    for i,name in enumerate(('Conserve Strength','Wind Dart','Rapid Volley'),91):
        parts.append(pair(name,ROOT/f'actions/control/defend/{i}.png',ROOT/f'actions/trial/defend/{i}.png'))
    parts.append(pair('Wind Dart from a third enemy',ROOT/'actions/control/wind/wind.png',ROOT/'actions/trial/wind/wind.png'))
    parts.append(f'''<p>The action name and the lower box identifying the attacker follow separate paths. Faye’s name remains in Japanese at this position.</p>
<nav><a href="{link(ROOT/'actions/index.html')}">Commands, video memory and clocks</a> · <a href="{link(ROOT/'spells/index.html')}">All 42 spell announcements</a></nav>
<h2 id="forest">What happens after battle?</h2>
<p>All eight item recordings match Chestnut through the fight, return to the forest and later movement. We also varied two B presses after three items. Each of the 360 exit recordings matches Chestnut through the test window.</p><ul>''')
    for i,name in ((0,'Balm'),(5,'Faerie Stone'),(6,'Celestial Dust')):
        row=v['exits'][i]
        parts.append(f'<li><b>{name}</b> · {row["same"]} identical encounter times · {row["neither"]} with no encounter on either run</li>')
    parts.append(f'''</ul><p><a href="{link(g.ROOT/'exits/index.html')}">Why two earlier routes failed</a></p>
<h2 id="results">Checks on this trial</h2>
<p>Across eight opening recordings, {v["sources"]["both"]} scripts with English were reached. We track {v["sources"]["scripts"]} scripts with English overall. A visit does not cover every branch.</p>
<ul><li>12 emulator boots, nine writes, 27 reloads and six name imports</li>
<li>42 spells across 121 cases with {v["spells"]["shifts"]:,} horizontal timing changes in vertical blank</li>
<li>238 camp screenshots and 64 spacing checks with custom names</li>
<li>3,072 event lookups and 1,832 markers in bank 53</li></ul>
<p>Physical testing is pending. Use a separate save.</p>
<p><a href="results.json">All measurements</a> · <a href="{link(g.previous.ROOT/'index.html')}">Previous trial</a></p><code>{SHA}</code></html>''')
    (ROOT/'index.html').write_text('\n'.join(parts))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    gallery(result)
    (ROOT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(stage((ROOT/'test.sfc').read_bytes(),result))
    print(result['sha256'],result['sources'])
