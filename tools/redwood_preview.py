"""Build and verify the private Redwood trial from the recorded emulator runs."""
import json
import os
import tempfile
from html import escape
from pathlib import Path
from . import redwood as w, myules_persistence
from .remaster import check

r,ROOT,SHA=w.r,w.ROOT,w.SHA
TARGET=r.WORK/'redwood-hardware/RS3-Redwood-ExHiROM.sfc'


def validate(v):
    a,b,f,k,p=v['safety'],v['batteries'],v['ferry'],v['kick'],v['palace']
    check(v['sha256']==a['routing']['sha256']==f['sha256']==k['candidate']==p['boss']['candidate']==SHA
          and f['parent']==w.CONTROLS['no-ferry'] and k['parent']==p['boss']['parent']==w.CONTROLS['no-kick']
          and f['routing']==p['routing']==dict(slots=3072,bank53=2438,bank55=391,samples=229379)
          and (a['routing']['arrival_marks'],a['routing']['audience_marks'])==(2438,391)
          and len(a['boot'])==12 and a['saves']['writes']==9 and a['saves']['reloads']==27
          and a['player']['imports']==6 and (b['writes'],b['imports'],b['restarts'])==(3,24,3)
          and b['cores']['snes9x']['battery']==myules_persistence.NATURAL
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and len(v['items'])==len(v['wallet']['forest'])==8 and v['routes']['army']==19700
          and v['spells']['distinct']==42 and v['spells']['casts']==57 and v['spells']['slots']==5
          and v['margins']==dict(centered=14,preserved=28) and v['spells']['shifts']==334
          and v['spells']['max_shift']==34 and v['pub']==45 and p['pictures']==88
          and p['boss']['video']==68 and p['boss']['kick']['margins']==[14,14]
          and k['forest']==54517 and k['snapshots']==40 and k['kick']['margins']==[14,14]
          and sum(len(row['kicks']) for row in k['camp'])==16
          and len(f['records'])==9 and sum(row['field']for row in f['records'].values())==37830
          and len(f['third'])==17 and sum(row['frames']for row in f['third'].values())==51006
          and tuple(v['sources'][key]for key in ('records','scripts','observed','both'))==(331,116,101,54)
          and set(map(str,v['exits']))=={'0','5','6'}
          and all(x['same']+x['neither']==120 for x in v['exits'].values()),'Incomplete Redwood evidence')


def verify():
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2)as pool:
        extra=pool.submit(w.additions)
        main=w.earlier()
        main.update(extra.result())
    validate(main)
    return main


def stage(image,v):
    validate(v)
    check(r.sha(image)==SHA,'Unexpected Redwood image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with tempfile.TemporaryDirectory(dir=TARGET.parent)as d:
            tmp=Path(d)/TARGET.name
            tmp.write_bytes(image)
            check(tmp.read_bytes()==image,'Incomplete write')
            os.link(tmp,TARGET)
    check(TARGET.read_bytes()==image,'Another cartridge already occupies this path')
    return TARGET


def gallery(v):
    validate(v)
    def link(path):
        check(path.is_file(),'Missing report link '+str(path))
        return escape(os.path.relpath(path,ROOT),quote=True)
    def pair(title,before,after,label):
        def photo(file,side):
            name=link(file)
            return f'<figure><figcaption>{side}</figcaption><a href="{name}"><img loading="lazy" src="{name}" alt="{title} · {side}"></a></figure>'
        return f'<h3>{title}</h3><section>'+photo(before,label)+photo(after,'Redwood')+'</section>'
    c=ROOT/'ferry'
    d=ROOT/'kick-boss'
    n='snes9x/1/party.png'
    a=ROOT/'kick'
    title='camp/monika/WWWWWWWW/kick1.png'
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Redwood · From Myules to Pidona</title><style>
body{{background:#102427;color:#faf2dc;max-width:1090px;margin:auto;padding:4%;font:17px/1.55 system-ui}}
small,figcaption,a{{color:#95e2c5}}strong{{color:#ffd78b}}h1,h2{{font:normal 2.1em Georgia}}h1{{font-size:clamp(3em,8vw,5em);margin:.2em auto}}
h2{{border-top:1px solid #476365;padding-top:.9em}}section{{display:grid;gap:1em;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr))}}
figure{{margin:0}}img{{width:100%;image-rendering:pixelated}}p{{max-width:78ch}}nav{{display:flex;flex-wrap:wrap;gap:1em}}
td,th{{padding:.5em 1em;border-bottom:1px solid #476365;text-align:right}}td:first-child,th:first-child{{text-align:left;padding-left:0}}code{{overflow-wrap:anywhere}}
</style><main><small>PRIVATE EXHIROM TRIAL &nbsp; / &nbsp; 8 MiB &nbsp; / &nbsp; EMULATOR CAPTURES</small>
<h1>Redwood</h1>
<p>Katarina meets Tatyana a third time on the steps in Myules. She joins under a name the game chooses. You can save, reload and take the ferry to Pidona or Zweig.</p>
<nav><a href="{link(c/'index.html')}">Ferry and townspeople</a>
<a href="{link(myules_persistence.ROOT/'index.html')}">All eight aliases</a>
<a href="{link(a/'index.html')}">Kick</a><a href="{link(ROOT/'spells/index.html')}">42 spell calls</a>
<a href="{link(r.WORK/'story-map/redwood/index.html')}">Story tracker</a><a href="results.json">Checks</a></nav>
<h2>The third meeting</h2>
{pair('What Tatyana calls herself',w.contact.third.ROOT/'paired/base/cold/t21590.png',c/'third/cold/t21590.png','Japanese dialogue')}
<p>Souffle came up on Snes9x with controller input alone. Eight assisted rolls check every spelling. Mikhail’s refusal leaves the party at one in a separate speaker test.</p>
{pair('The longest name after a restart',myules_persistence.ROOT/'previous/hemlock/1/party.png',ROOT/'batteries'/n,'Hemlock')}
<p>Both menus loaded the same save. The game keeps the original name ID. HP and LP now use ten pixels per digit for Tatyana too.</p>
<h2>Bound for Pidona</h2>
{pair('Choosing a destination',c/'base/pidona/t23475.png',c/'edit/pidona/t23475.png','Japanese menu')}
<p>Both arrivals preserved the party of two and 2,100 aurums. Pidona returned control at frame 25,163 and Zweig at 25,132. The girl rumor keeps the extra pause from Steam.</p>
<h2>Kick</h2>
{pair('Monika’s opening',a/'control'/title,a/'final'/title,'Japanese action')}
{pair('The Evil Ogre in the throne room',d/'control/kick69348.png',d/'trial/kick69348.png','Japanese action')}
<p>The title has 14 pixels on each side. In the throne fight the only visible changes were the title itself on two turns, each lasting 34 frames. The <a href="{link(d/'index.html')}">boss comparison</a> covers both turns.</p>
<h2>Story coverage</h2><table><tr><th>Measure</th><th>Hemlock</th><th>Redwood</th></tr>
<tr><td>Steam text records</td><td>298</td><td>331</td></tr>
<tr><td>Scripts with English</td><td>92</td><td>116</td></tr>
<tr><td>Scripts reached by controller</td><td>90</td><td>101</td></tr>
<tr><td>Reached scripts with English</td><td>48</td><td>54</td></tr></table>
<p>The tracker excludes assisted branches and empty Steam records. A recorded visit can cover only part of a script.</p>
<p>All 360 paired forest exits agreed. All 42 spells kept the approved spacing. Fourteen are centered. Sunshine and 27 others retain their original English positions.</p>
<h2>Still open</h2><p><strong>Equipment can leave part of Skills unreadable.</strong> See the <a href="{link(w.names.ROOT/'matrix/roll1/control/1740.png')}">earlier control</a>. See the <a href="{link(ROOT.parent/'skills/index.html')}">separate repair</a>. Some Formation labels, battle actions and towns still have Japanese. Physical validation is pending.</p>
<p><a href="{link(r.ROOT/'docs/hardware-redwood.md')}">Hardware checklist</a> · <a href="{link(r.ROOT/'docs/redwood.md')}">Measurements and limits</a></p>
<small>SHA-256 <code>{SHA}</code></small></main></html>'''


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    v=verify()
    page=gallery(v)
    (ROOT/'results.json').write_text(json.dumps(v,indent=2)+'\n')
    (ROOT/'index.html').write_text(page)
    print(stage((ROOT/'test.sfc').read_bytes(),v) if args.stage else ROOT/'index.html')


if __name__=='__main__':
    main()
