"""Validate and stage Sequoia locally with its paired screenshots."""
import json
import os
import tempfile
from html import escape
from pathlib import Path
from . import sequoia as s
from .remaster import check

r,ROOT,SHA=s.r,s.FINAL,s.COMBINED
TARGET=r.WORK/'sequoia-hardware/RS3-Sequoia-ExHiROM.sfc'


def validate(v):
    a,b,t,p=v['safety'],v['batteries'],v['town'],v['battle']['palace']
    check(v['sha256']==SHA==a['routing']['sha256']
          and t['routing']==p['routing']==dict(slots=3072,bank53=2540,bank55=391,samples=229379)
          and t['frames']==dict(inn=24135,party=27398,port=50800,funds=28160) and t['aligned']==1116
          and (a['routing']['arrival_marks'],a['routing']['audience_marks'])==(2540,391)
          and len(a['boot'])==12 and a['saves']['writes']==9 and a['saves']['reloads']==27
          and a['player']['imports']==6 and (b['writes'],b['imports'],b['restarts'])==(3,24,3)
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and v['repairs']['skills']['six']['frames']==1481
          and v['repairs']['formation']['other']['selected']=='Vivifier'
          and len(v['items'])==len(v['wallet']['forest'])==8 and v['routes']['army']==19700
          and v['spells']['distinct']==42 and v['spells']['writes']==125830
          and v['margins']==dict(centered=14,preserved=28) and v['pub']==45 and p['pictures']==88
          and len(v['battle']['routes'])==6
          and [x['margins'] for x in v['battle']['panels']]==[[20,21],[36,36]]
          and tuple(v['sources'][key] for key in ('records','scripts','observed','both'))==(347,121,115,58)
          and set(map(str,v['exits']))=={'0','5','6'}
          and all(x['same']+x['neither']==120 for x in v['exits'].values()),'Incomplete Sequoia evidence')


def stage(image,v):
    validate(v)
    check(r.sha(image)==SHA,'Unexpected Sequoia cartridge')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with tempfile.TemporaryDirectory(dir=TARGET.parent) as d:
            tmp=Path(d)/TARGET.name
            tmp.write_bytes(image)
            check(tmp.read_bytes()==image,'Incomplete write')
            os.link(tmp,TARGET)
    check(TARGET.read_bytes()==image,'Conflicting Sequoia file')
    return TARGET


def gallery(v):
    validate(v)
    def link(path):
        check(path.is_file(),'Missing comparison '+str(path))
        return escape(os.path.relpath(path,ROOT),quote=True)
    def panel(title,note,a,b,left='Before'):
        def figure(file,label):
            url=link(file)
            return f'<figure><figcaption>{label}</figcaption><a href="{url}"><img loading="lazy" src="{url}" alt="{title} · {label}"></a></figure>'
        return f'<h2>{title}</h2><p>{note}</p><section>'+figure(a,left)+figure(ROOT/b,'Sequoia')+'</section>'
    port=s.port.ROOT/'paired/base'
    before=s.forms.ROOT/'balanced/other/base'
    camp='camp/monika/WWWWWWWW/'
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sequoia · Myules and Pidona</title>
<style>body{{font:17px/1.55 system-ui;color:#fff2da;background:#112c30;margin:auto;max-width:1100px;padding:3%}}
a,small,figcaption{{color:#91e6cc}}h1,h2{{font:normal 2.1em Georgia}}h1{{font-size:clamp(3em,8vw,5em);margin:.2em 0}}
h2{{border-top:1px solid #446466;margin:1.3em auto .1em;padding-top:.7em}}p{{max-width:76ch}}
section{{display:grid;gap:1em;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr))}}img{{width:100%;image-rendering:pixelated}}
figure{{margin:0}}nav{{display:flex;gap:1em;flex-wrap:wrap}}code{{overflow-wrap:anywhere}}</style>
<main><small>PRIVATE 8 MiB TRIAL / EMULATOR COMPARISONS</small>
<h1>Sequoia</h1><p>Katarina and Tatyana return to the inn in Myules, then try the eight routes from Pidona. The captures on the right all use the combined cartridge.</p>
<p><strong>Known issue.</strong> Opening Formation after Equipment and Skills can leave the active formation heading in Japanese. <a href="#heading">Compare both routes</a>.</p>
<nav><a href="{link(r.WORK/'story-map/sequoia/index.html')}">Story tracker</a><a href="{link(ROOT/'skills/index.html')}">Skills repair</a>
<a href="{link(ROOT/'spells/index.html')}">42 spells</a><a href="results.json">Verification</a></nav>
{panel('A room for two','The guest count and price share the same units column. Both numbers come from the original game.',s.party.ROOT/'base/cold/quote.png','party/cold/quote.png')}
{panel('Two different numbers','The test substitutes a quote of 24 aurums and presses B. The actual price for this party in Myules is two.',s.party.ROOT/'base/price24/quote.png','party/price24/quote.png','Assisted price')}
<p><a href="{link(s.party.ROOT/'index.html')}">Compare the inn payments and weapon point recovery</a></p>
{panel('Pidona tickets','The English menu preserves all 1,116 price and punctuation pixels. The greeting takes nine extra frames. The eight voyages use the same controls.',port/'0/t25785.png','port/0/t25785.png')}
{panel('One aurum short','Katarina cannot pay. The ticket office and inn now have separate replies. This test sets the balance to 99 before selecting Vanguard.',port/'poor/t25935.png','port/poor/t25935.png','Assisted balance')}
{panel('Ryblov','Tatyana objects to this destination. She leaves on a paid trip to Ryblov. The other seven routes keep both party members.',port/'0/t25935.png','port/0/t25935.png')}
{panel('Skills after Equipment','The game restores the five lower labels before displaying the list. A forced transfer collision is still a separate diagnostic.',ROOT/'skills/equipment/before/1680.png','skills/equipment/after/1680.png','Same build without repair')}
{panel('Two-person Formation','Both choices and the active heading fit when entering directly. The larger party lists remain a separate trial.',before/'2100.png','formation/other/trial/2100.png')}
<div id="heading"></div>
{panel('Heading after Equipment and Skills','The two list entries are English on both routes. The top line still uses Japanese after the longer route. This is an open bug.',ROOT/'formation/normal/trial/1380.png','skills/equipment/after/2940.png','Direct route · Sequoia')}
{panel('Peck','The title leaves 20 pixels on one side and 21 on the other. The lower enemy name is still Japanese here.',s.ROOT/'battle/control'/camp/'peck1.png',camp+'peck1.png')}
{panel('Crossbolt','Both margins measure 36 pixels.',s.ROOT/'battle/control'/camp/'crossbolt.png',camp+'crossbolt.png')}
<h2>Coverage</h2><p>The tracker grew from 331 to 347 Steam records and from 116 to 121 scripts. Recorded controller routes reached 115 scripts, including 58 with English. Some text in the game remains Japanese. Physical testing is pending.</p><code>{SHA}</code></main></html>'''
    (ROOT/'results.json').write_text(json.dumps(v,indent=2)+'\n')
    (ROOT/'index.html').write_text(page)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    options=parser.parse_args()
    result=s.verify()
    gallery(result)
    if options.stage:
        print(stage(s.checked(),result))
