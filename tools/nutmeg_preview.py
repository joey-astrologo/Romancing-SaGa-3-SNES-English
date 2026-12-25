"""Build the Nutmeg comparison from verified emulator evidence and stage it privately."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from . import nutmeg_suite as suite
from .remaster import check

n,r,ROOT,SHA=suite.n,suite.r,suite.ROOT,suite.SHA
TARGET=r.WORK/'nutmeg-hardware/RS3-Nutmeg-ExHiROM.sfc'


def validate(v):
    a,b,t,f=v['safety'],v['batteries'],v['town'],v['formation']
    fight=v['battle']
    stats=v['sources']
    checks=t['rooms']['cases']
    clues=t['clues']['results']
    check(v['sha256']==SHA==a['routing']['sha256']==t['rooms']['sha256']==t['clues']['sha256']==f['sha256']
          and t['routing']==fight['palace']['routing']==t['rooms']['routing']==t['clues']['routing']==
              dict(slots=3072,bank53=2765,bank55=391,samples=229379)
          and t['frames']==dict(inn=24135,party=27398,port=50800,funds=28160) and t['aligned']==1116
          and (a['routing']['arrival_marks'],a['routing']['audience_marks'])==(2765,391)
          and len(a['boot'])==12 and a['saves']['writes']==9 and a['saves']['reloads']==27
          and a['player']['imports']==6 and (b['writes'],b['imports'],b['restarts'])==(3,24,3)
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and v['skills']['six']['frames']==1481 and f['corrected'] and len(f['formations'])==8
          and tuple(f['skills']['equipment']['corrected_frames'])==(2940,3120,3180)
          and len(v['items'])==len(v['wallet']['forest'])==8 and v['routes']['army']==19700
          and v['timing']=={key:dict(changes=10 if key=='none' else 13,peak=16) for key in suite.PHASE_PATHS}
          and v['spells']['distinct']==42 and v['spells']['writes']==125830
          and v['margins']==dict(centered=14,preserved=28) and v['pub']==45 and fight['palace']['pictures']==88
          and set(map(str,v['exits']))=={'0','5','6'}
          and all(x['pairs']==x['same']+x['neither']==120 for x in v['exits'].values()),'Missing Nutmeg regressions')
    check(set(checks)==set(n.rooms.MODES) and checks['gift']['wp']==checks['paid']['wp']==[1,26]
          and checks['paid']['money']==[2100,2098] and checks['gift']['money']==[2100,2100]
          and checks['short']['events'][-1]=='884' and checks['quote']['ink']['choice']==2117
          and t['journey']==dict(frames=6743,release=35571,paid=500,balance=1600,flags=[0,64,65,66,67],
                                  prerequisite='33=C',snapshots=14)
          and [clues[k]['inn'] for k in n.clue.MODES]==['882','86C','882','882']
          and set(t['rooms']['lines']+t['clues']['lines'])==set(n.ledger())
          and tuple(stats[k] for k in ('records','scripts','observed','both','leads'))==(359,130,131,63,1452),
          'Incomplete quest evidence')
    video=fight['boss']['video']
    check(set(v['settings'])==set(n.settings.ROUTES) and
          all((m['states'],m['snapshots'],m['beam'])==(2681,46,5092) for m in v['settings'].values())
          and (video['frames'],video['visible'])==(6684,68) and len(fight['camp'])==6
          and fight['forest']==54517 and sum(x['commands'] for x in fight['camp'])==174000
          and [video['titles'][k]['margins'] for k in ('Headbutt','Impale')]==[[17,18],[8,9]]
          and [fight['probes'][k]['master_delta'] for k in ('Headbutt','Impale')]==[[6,256,0],[0,422,0]],
          'Incomplete Settings or action checks')


def stage(data,v):
    validate(v)
    check(r.sha(data)==SHA,'Unexpected Nutmeg cartridge')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent) as d:
            tmp=Path(d)/TARGET.name
            tmp.write_bytes(data)
            check(tmp.read_bytes()==data,'Incomplete write')
            os.link(tmp,TARGET)
    check(TARGET.read_bytes()==data,'Conflicting Nutmeg file')
    return TARGET


def panels():
    sections=[]
    def pair(title,text,before,after,labels=('Before','Nutmeg')):
        def picture(key,label):
            check((ROOT/(key+'.png')).is_file(),'Missing comparison '+key)
            return f'<figure><figcaption>{label}</figcaption><a href="{key}.png"><img loading="lazy" src="{key}.png" alt="{title} · {label}"></a></figure>'
        sections.append(f'<h2>{title}</h2><p>{text}</p><section>'+picture(before,labels[0])+picture(after,labels[1])+'</section>')
    pair('Settings','The lower hand moved eight screen pixels left to clear Normal. The cursor, sound and saved option bits passed all three routes.',
         'menu/restore/base/1620','menu/restore/trial/1620')
    for name,t,margin in [('Headbutt',66078,'17 and 18'),('Impale',68671,'8 and 9')]:
        pair(name,f'The upper box has {margin} pixels beside the title. The lower enemy name still needs its own translation.',
             f'battle/control/{t}',f'battle/wide/{t}')
    for key,t,title,note in [
            ('cold',29295,'A busy servant','Katarina reaches this reply from power-on.'),
            ('cold',31205,'A fan of Ludwig','This is the ordinary reply in the pub.'),
            ('clue',29295,'Looking for House Claudius','From here the test supplies Thomas’s story flag. All subsequent clues come from play.'),
            ('clue',31405,'A man in pink','The last line scrolls the start of his question away. The text retains both Steam sentences.'),
            ('clue',33425,'A Pidona Jewel','The party buys the jewel for 500 aurums. Buying it without the lead still gives the normal inn menu.')]:
        pair(title,note,f'clue/base/{key}/t{t}',f'clue/edit/{key}/t{t}')
    for t,title,note in [(34785,'An extra choice','The price comes first in English. The original funds check still runs before the three choices appear.'),
                         (34950,'Upstairs','The party keeps its remaining 1,600 aurums. The next quest stage and the return of control match the original.')]:
        pair(title,note,f'through/base/t{t}',f'through/edit/t{t}')
    pair('Two different outcomes','A paid stay returns to the counter. “Make it free.” leaves the party upstairs. These are both English recordings.',
         'rooms/edit/paid/end','through/edit/t35900',('Paid · Two aurums','Free · After the jewel purchase'))
    return ''.join(sections)


def gallery(v):
    validate(v)
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nutmeg · Pidona, Settings and palace battle</title><style>
body{{font:17px/1.55 system-ui;background:#112b30;color:#fff1d8;max-width:1100px;margin:auto;padding:4%}}
h1,h2{{font:normal 2em Georgia}}h1{{font-size:clamp(3em,7vw,5em);margin:.2em 0}}h2{{border-top:1px solid #486964;padding-top:.75em}}
small,figcaption,a{{color:#97ddcc}}strong{{color:#ffcf94}}p{{max-width:76ch}}figure{{margin:0}}
nav{{display:flex;flex-wrap:wrap;gap:1em}}section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,392px),1fr));gap:1em}}
img{{width:100%;image-rendering:pixelated}}code{{overflow-wrap:anywhere}}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TRIAL</small><h1>Nutmeg</h1>
<p>Ten more Steam records bring the story tracker to <strong>359 records in 130 scripts</strong>. Controller runs have reached 131 scripts, including 63 with English. The assisted quest runs below are excluded from those visits.</p>
<nav><a href="../../story-map/nutmeg/index.html">Story tracker</a><a href="../../../docs/hardware-nutmeg.md">Hardware checklist</a><a href="spells/index.html">42 spells</a><a href="results.json">Test results</a></nav>
{panels()}
<p><a href="../../pidona-inn/rooms/paired/index.html">Nine inn comparisons</a> · <a href="../../pidona-clue/rooms/index.html">Clue study</a> · <a href="../../cinnamon-menus/strict/index.html">Settings study</a></p>
<h2>Remaining work</h2><p>The conversation at the locked door upstairs still mixes English and Japanese. A controller route to the jewel quest as Thomas and a console test remain open. The shop statistics and Evil Ogre panel are separate studies.</p>
<p>The emulator suite includes 12 boots, nine save writes, 27 reloads, six custom-name imports and 24 alias imports. All 360 item exit pairs agree.</p><code>{SHA}</code></main></html>'''
    (ROOT/'results.json').write_text(json.dumps(v,indent=2)+'\n')
    (ROOT/'index.html').write_text(page)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=suite.verify()
    suite.prev.spells.gallery(ROOT/'spells',candidate=SHA)
    gallery(result)
    if args.stage:
        print(stage(n.read(),result))
