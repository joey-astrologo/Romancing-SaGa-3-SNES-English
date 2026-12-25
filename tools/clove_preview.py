"""Build the Clove comparison from verified emulator evidence and stage it privately."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from . import clove_suite as suite
from .remaster import check

c,n,r,ROOT,SHA=suite.c,suite.n,suite.r,suite.ROOT,suite.SHA
TARGET=r.WORK/'clove-hardware/RS3-Clove-ExHiROM.sfc'


def validate(v):
    a,b,t,f=v['safety'],v['batteries'],v['town'],v['formation']
    fight=v['battle']
    stats=v['sources']
    checks=t['rooms']
    clues=t['clues']
    check(v['sha256']==SHA==a['routing']['sha256']==v['thomas']['image']==v['forge']['trial']==f['sha256']
          and t['routing']==fight['palace']['routing']==
              dict(slots=3072,bank53=2901,bank55=391,samples=229379)
          and t['frames']==dict(inn=24135,party=27398,port=50800,funds=28160) and t['aligned']==1116
          and (a['routing']['arrival_marks'],a['routing']['audience_marks'])==(2901,391)
          and len(a['boot'])==12 and a['saves']['writes']==9 and a['saves']['reloads']==27
          and a['player']['imports']==6 and (b['writes'],b['imports'],b['restarts'])==(3,24,3)
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and v['skills']['six']['frames']==1481 and f['corrected'] and len(f['formations'])==8
          and tuple(f['skills']['equipment']['corrected_frames'])==(2940,3120,3180)
          and len(v['items'])==len(v['wallet']['forest'])==8 and v['routes']['army']==19700
          and v['spells']['distinct']==42 and v['spells']['writes']==125830
          and v['margins']==dict(centered=14,preserved=28) and v['pub']==45 and fight['palace']['pictures']==88
          and set(map(str,v['exits']))=={'0','5','6'}
          and all(x['pairs']==x['same']+x['neither']==120 for x in v['exits'].values()),'Missing Clove regressions')
    check(set(checks)==set(n.rooms.MODES) and checks['gift']['wp']==checks['paid']['wp']==[1,26]
          and checks['paid']['money']==[2100,2098] and checks['gift']['money']==[2100,2100]
          and checks['short']['events'][-1]=='884'
          and clues==dict(cold='882',clue='86C',nosale='882',nohint='882')
          and t['door']['frames']==42840 and t['door']['release']==2114
          and set(t['door']['pauses'])==set(c.door.MODES)
          and all(len(rows)==7 for rows in t['door']['pauses'].values())
          and tuple(stats[k] for k in ('records','scripts','observed','both','leads'))==(361,130,152,69,1452)
          and stats['routes']['thomas']==64,'Incomplete quest evidence')
    journey=v['thomas']
    check((journey['frames'],journey['victories'],journey['aurums'],journey['jewel'],journey['control'])==
          (137415,13,2620,1,136221) and journey['pidona'][-1][1]==4
          and v['comparison']['first_change']==126466 and v['comparison']['bank_samples']==20
          and v['diagnostic']==dict(memory=19466,rng=41226,money=45755)
          and v['peck']==dict(valid=27,confirm=27),'Thomas replay incomplete')
    def totals(rows,keys):
        return [sum(row[k] for row in rows.values()) for k in keys]
    check(set(v['shop'])==set(c.shop.ROUTES) and totals(v['shop'],('states','scenes','fields'))==[10983,93,60]
          and set(v['forge']['routes'])==set(c.forge.MODES)
          and totals(v['forge']['routes'],('states','snapshots','transient'))==[2732,20,22],
          'Missing shop or forge checks')
    video=fight['boss']['video']
    check(set(v['settings'])==set(n.settings.ROUTES) and
          all((m['states'],m['snapshots'],m['beam'])==(2681,46,5092) for m in v['settings'].values())
          and (video['frames'],video['visible'])==(6684,68) and len(fight['camp'])==6
          and fight['forest']==54517 and sum(x['commands'] for x in fight['camp'])==174000
          and [video['titles'][k]['margins'] for k in ('Headbutt','Impale')]==[[17,18],[8,9]]
          and [fight['probes'][k]['master_delta'] for k in ('Headbutt','Impale')]==[[6,256,0],[0,228,0]],
          'Incomplete Settings or action checks')


def stage(data,v):
    validate(v)
    check(r.sha(data)==SHA,'Unexpected Clove cartridge')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent) as d:
            tmp=Path(d)/TARGET.name
            tmp.write_bytes(data)
            check(tmp.read_bytes()==data,'Incomplete write')
            os.link(tmp,TARGET)
    check(TARGET.read_bytes()==data,'Conflicting Clove file')
    return TARGET


def panels():
    sections=[]
    def pair(title,text,before,after,labels=('Control','Clove')):
        def picture(key,label):
            check((ROOT/(key+'.png')).is_file(),'Missing comparison '+key)
            return f'<figure><figcaption>{label}</figcaption><a href="{key}.png"><img loading="lazy" src="{key}.png" alt="{title} · {label}"></a></figure>'
        sections.append(f'<h2>{title}</h2><p>{text}</p><section>'+picture(before,labels[0])+picture(after,labels[1])+'</section>')
    for t,title,body in [
        (135415,'Thomas at the locked door','We renamed Thomas to Luna at character creation. The apology uses the name we typed.'),
        (136036,'A new lead','The same buttons reach all seven pauses and return the player to the street on the same frame.')]:
        prefix='../../thomas-pidona/complete/'
        pair(title,body,prefix+f'cinnamon/t{t}',prefix+f'snow/t{t}',('Cinnamon','Clove'))
    pair('Testing the full name field','A separate test places the party upstairs and checks 17 name cases. The period stays attached even at the maximum width.',
         'door/test/default-Sarah/t1490','door/test/typed-WWWWWWWW/t1490',('Default · Sarah','Typed · eight Ws'))
    pair('Shop equipment values','The right edge stays fixed as the digits move from 16 to 10 pixels apart. The shop tests cover 60 visible fields.',
         'shop/scan/control/1875','shop/scan/trial/1875')
    for mode,title,body in [('empty','At the forge','We used “Preparing stock.” for a Super Famicom message with no matching Steam text.'),
                            ('ready','Buying a Falchion','Steam supplies “required.” The number at the right shows how many blades the party has.')]:
        pair(title,body,f'forge/control/{mode}/1035',f'forge/trial/{mode}/1035')
    pair('Impale in the palace','The upper title stays in English. The lower enemy name still needs work. The revised attack check also restores the original forest battle results on the Thomas route.',
         'battle/control/68671','battle/wide/68671',('Without the two English titles','Clove'))
    return ''.join(sections)


def gallery(v=None):
    if v is not None:
        validate(v)
        (ROOT/'results.json').write_text(json.dumps(v,indent=2)+'\n')
    old,current=[json.loads((r.WORK/'story-map'/key/'records.json').read_text()) for key in ('nutmeg','clove')]
    check(current['sha256']==SHA and old['sha256']==n.SHA,'Wrong story report')
    rows=[]
    for k,title in [('records','Steam records used'),('scripts','Scripts with English'),('observed','Scripts reached by controller'),('both','Reached and containing English')]:
        a,b=old['stats'][k],current['stats'][k]
        rows.append(f'<tr><th>{title}</th><td>{a}</td><td>{b}</td><td>{b-a:+d}</td></tr>')
    status=('Private trial · emulator checks passed' if v else 'Candidate · checks in progress')
    detail=('<a href="results.json">Regression results</a><a href="../../../docs/hardware-clove.md">FXPak Pro checklist</a>' if v else '')
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clove · Translation progress</title><style>
body{{font:17px/1.55 system-ui;background:#10292d;color:#fff4de;max-width:1100px;margin:auto;padding:4%}}
h1,h2{{font:normal 2em Georgia}}h1{{font-size:clamp(3em,7vw,5em);margin:.2em 0}}h2{{border-top:1px solid #486964;padding-top:.75em}}
small,figcaption,a{{color:#97ddcc}}strong,td:last-child{{color:#ffcf94}}p{{max-width:76ch}}figure{{margin:0}}
nav{{display:flex;flex-wrap:wrap;gap:1em}}section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,392px),1fr));gap:1em}}
table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}}th,td{{padding:.5em;border-bottom:1px solid #486964;text-align:right}}th:first-child{{text-align:left}}
img{{width:100%;image-rendering:pixelated}}code{{overflow-wrap:anywhere}}</style>
<main><small>ROMANCING SAGA 3 / {status}</small><h1>Nutmeg to Clove</h1>
<p>Thomas now reaches Pidona from power-on with controller input alone. He wins <strong>13 battles</strong>, buys the jewel for 500 aurums and leaves the inn with 2,620 aurums. The run covers 137,415 frames. Our previous test supplied a quest flag to reach this scene.</p>
<nav><a href="../../thomas-pidona/complete/index.html">Thomas’s journey</a><a href="../../story-map/clove/index.html">Story tracker</a><a href="shop/index.html">Shop</a><a href="forge/index.html">Forge</a><a href="spells/index.html">42 spells</a>{detail}</nav>
<h2>Where we are</h2><table><tr><th>Story coverage</th><th>Nutmeg</th><th>Clove</th><th>Change</th></tr>{''.join(rows)}</table>
<p>The two new records finish a conversation that was already partly in English. Thomas’s route grew from 21 to 64 scripts. Some overlap other routes, yielding 21 new visits across the eight openings. A script can include untranslated branches or game logic. These counts cannot tell us what fraction of the game is finished.</p>
{panels()}
<h2>What remains</h2><p>Many scenes before Pidona are still in Japanese, including Castle Leonid. Other work includes battle graphics, shops and menus, army battles, the business game, editing and console testing. The solo price at the inn needs a grammar review.</p>
<p><a href="../../../PLAN.md">Project plan</a> · <a href="../../nutmeg/progress.html">Previous progress report</a></p><code>{SHA}</code></main></html>'''
    (ROOT/'index.html').write_text(page)


if __name__=='__main__':
    import argparse
    from . import clove_forge, thomas_pidona
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=suite.verify()
    suite.prior.prev.spells.gallery(ROOT/'spells',candidate=SHA)
    data=c.read(root=ROOT)
    c.shop.gallery(ROOT/'shop',c.read('no-shop',ROOT),data,source=n.read(),label='Clove')
    clove_forge.gallery(ROOT/'forge',path=ROOT)
    thomas_pidona.gallery()
    gallery(result)
    if args.stage:
        print(stage(data,result))
