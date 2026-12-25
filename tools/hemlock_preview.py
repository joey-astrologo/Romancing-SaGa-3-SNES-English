"""Verify the Myules and Sylvan Dart cartridge before copying a private trial."""
import json
import os
import tempfile
from pathlib import Path
from . import hemlock as h, hemlock_actions, chestnut_spells as matrix
from .remaster import check

r,g=h.r,h.g
ROOT=h.FINAL
SHA=h.BALANCED
TARGET=r.WORK/'hemlock-hardware/RS3-Hemlock-ExHiROM.sfc'


def build():
    image=h.build(h.previous.build(),early=True)
    check(r.sha(image)==SHA and (ROOT/'test.sfc').read_bytes()==image,'Wrong Hemlock image')
    return image


def margins(evidence):
    """Maintain the user's ten-pixel threshold across each cast and position."""
    changed=set()
    other=set()
    for case in evidence['cases']+evidence['extra']:
        if not case['cast']:
            continue
        slot=int(case['slot'],16)
        left,right=case['margins']
        if slot in matrix.titles.LABELS:
            check(right-left in (0,1),'Missed centering '+case['name'])
            changed.add(slot)
        else:
            check(abs(right-left)<10,'Unbalanced spell '+case['name'])
            other.add(slot)
        if case['name']=='Sunshine':
            check((left,right)==(36,31),'Sunshine moved')
    check(changed==set(matrix.titles.LABELS) and len(changed)==14 and len(other)==28,
          'Wrong spell selection')
    return dict(centered=len(changed),preserved=len(other))


def verify(image):
    check(r.sha(image)==SHA,'Unexpected Hemlock cartridge')
    report=dict(sha256=SHA,palace=h.palace(),town=h.myules.verify(ROOT/'town',candidate=SHA),
                actions=hemlock_actions.verify(ROOT/'actions',image),
                wallet=g.wallet(ROOT,image,candidate=SHA),menus=g.b.c.check_menus(ROOT,image,candidate=SHA),
                keyboard=g.b.camp(ROOT,image,candidate=SHA),
                safety=g.m.s.safety(ROOT/'safety',image,audience='myules'))
    report.update(g.m.campaign_results(ROOT,image,candidate=SHA))
    evidence=matrix.verify(ROOT/'spells',candidate=SHA)
    report['margins']=margins(evidence)
    report['spells']=evidence['summary']
    report['exits']=h.exits()
    report['sources']=h.tracker()
    validate(report)
    return report


def validate(v):
    safety=v['safety']
    check(v['sha256']==safety['routing']['sha256']==v['town']['sha256']==v['actions']['candidate']==SHA
          and v['town']['routing']==v['palace']['routing']==dict(slots=3072,bank53=2023,bank55=391,samples=229379)
          and v['town']['frames']==81280 and v['town']['pictures']==123
          and v['palace']['pictures']==88 and v['sources']['records']==298 and v['sources']['scripts']==92
          and (v['sources']['observed'],v['sources']['both'])==(90,48)
          and (safety['routing']['arrival_marks'],safety['routing']['audience_marks'])==(2023,391)
          and len(safety['boot'])==12 and safety['saves']['reloads']==27 and safety['player']['imports']==6
          and v['routes']['army']==19700 and v['keyboard']['joins']==64 and v['keyboard']['screens']==238
          and v['actions']['sylvan']['frames']==54517 and v['actions']['sylvan']['snapshots']==40
          and v['actions']['sylvan']['actions']==18 and v['actions']['faye']['cases']==3
          and v['actions']['faye']['frames']==20276 and v['actions']['monika']['frames']==35900
          and v['actions']['faye']['mesen']['delta']==0 and v['actions']['sylvan']['mesen']['sylvan']==-2
          and len(v['items'])==len(v['wallet']['forest'])==8 and v['spells']['distinct']==42
          and v['spells']['casts']==57 and v['spells']['slots']==5
          and v['margins']==dict(centered=14,preserved=28)
          and set(v['exits'])=={0,5,6} and all(row['same']+row['neither']==120 for row in v['exits'].values()),
          'Incomplete Hemlock checks')


def stage(image,v):
    validate(v)
    check(r.sha(image)==SHA,'Wrong staging image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with tempfile.TemporaryDirectory(dir=TARGET.parent)as tmp:
            path=Path(tmp)/TARGET.name
            path.write_bytes(image)
            check(path.read_bytes()==image,'Incomplete staging copy')
            os.link(path,TARGET)
    check(TARGET.read_bytes()==image,'Conflicting Hemlock image')
    return TARGET


def gallery(v):
    from html import escape
    validate(v)
    def link(path):
        check(path.is_file(),'Missing Hemlock reference '+str(path))
        return escape(os.path.relpath(path,ROOT),quote=True)
    def compare(title,before,after):
        def photo(path,label):
            url=link(path)
            return f'<figure><figcaption>{label}</figcaption><a href="{url}"><img src="{url}" alt="{title} · {label}" loading="lazy"></a></figure>'
        return f'<h3>{title}</h3><section>'+photo(before,'Dogwood')+photo(after,'Hemlock')+'</section>'
    before=h.myules.pub.ROOT/'evidence/Katarina-control'
    stairs=h.myules.second.ROOT/'evidence/base/cold'
    town=ROOT/'town'
    old=h.dart.f.ROOT/'control'
    new=ROOT/'actions/trial'
    tracker=g.previous.story_map.ROOT/'hemlock/index.html'
    result=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hemlock · Myules and Faye</title>
<style>body{{background:#102021;color:#f9f1da;font:17px/1.55 system-ui;max-width:1080px;margin:auto;padding:4%}}
small,figcaption,a{{color:#8de0cb}}h1,h2{{font:normal clamp(2em,5vw,4em) Georgia;margin:.5em 0}}
h2{{font-size:2em;border-top:1px solid #45625d;padding-top:1em;margin-top:1.5em}}
section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,375px),1fr));gap:1em}}
figure{{margin:0}}img{{width:100%;image-rendering:pixelated}}figcaption{{margin-bottom:.55em}}
table{{border-collapse:collapse}}td,th{{padding:.45em 1em;text-align:right;border-bottom:1px solid #45625d}}th:first-child{{text-align:left;padding-left:0}}
nav{{display:flex;gap:1em;flex-wrap:wrap}}p{{max-width:78ch}}code{{overflow-wrap:anywhere}}strong{{color:#ffda8a}}</style>
<main><small>ROMANCING SAGA 3 &nbsp; / &nbsp; 8 MiB EXHIROM &nbsp; / &nbsp; PRIVATE TEST</small>
<h1>Hemlock</h1>
<p>Katarina can ask the bartender about a stranger or meet Tatyana on the stairs. Both routes start from power on. In battle, the third enemy now shows Faye and both observed attackers can show Sylvan Dart.</p>
<nav><a href="{link(town/'index.html')}">Myules</a><a href="{link(ROOT/'actions/index.html')}">Faye and Sylvan Dart</a>
<a href="{link(ROOT/'spells/index.html')}">42 spells</a><a href="{link(tracker)}">Story tracker</a>
<a href="results.json">Test results</a></nav>
<h2>What changed since Dogwood</h2>
<table><tr><th>Story coverage</th><th>Dogwood</th><th>Hemlock</th></tr>
<tr><th>Steam records installed</th><td>282</td><td>{v['sources']['records']}</td></tr>
<tr><th>Scripts with English</th><td>79</td><td>{v['sources']['scripts']}</td></tr>
<tr><th>Scripts reached by controller</th><td>75</td><td>{v['sources']['observed']}</td></tr>
<tr><th>Reached scripts with English</th><td>40</td><td>{v['sources']['both']}</td></tr></table>
<p>Visits include partial scripts. Some are branch selectors. The seven assisted replies are left out of the controller count.</p>
{compare('A lead on the Masquerade',before/'rumor.png',town/'pub/cold/rumor.png')}
{compare('Tatyana on the stairs',stairs/'response.png',town/'second/cold/response.png')}
{compare('The second meeting',stairs/'reply.png',town/'second/cold/reply.png')}
<p>The pub clue takes 12 more frames to draw. Julian’s second reply takes three more.
The <a href="{link(town/'second/cold/third.png')}">third exchange</a> is still Japanese.</p>
<h2>Battle labels</h2>
{compare('Wind Dart · the third attacker',old/'wind/wind.png',new/'wind/wind.png')}
{compare('Sylvan Dart · both panels',old/'0/wind.png',new/'0/wind.png')}
<p>The Faye label has 17 pixels on each side. Sylvan Dart has 14 and 15. Both are English in the same frame.
The spell review keeps the ten-pixel threshold. Fourteen announcements were centered and 28 retained their earlier positions.</p>
<p>In the separate Mesen probe, Sylvan Dart finishes two master clocks earlier on the same scanline. A later screenshot catches a different phase of the forest lighting. <a href="{link(r.ROOT/'docs/hemlock-actions.md')}">Probe details</a></p>
<h2>What passed</h2>
<ul><li>57 Myules recordings and 123 pictures, with separate single-button checks for the two longer replies.</li>
<li>All 88 palace and gate pictures, 238 camp screens and 64 joins around names.</li>
<li>12 boots, nine save writes, 27 reloads and six name imports.</li>
<li>54,517 item-route samples and 40 full memory snapshots across all eight items. All 360 paired menu exits agreed.</li>
<li>140,260 spell samples. Of 125,830 brightness writes, {v['spells']['shifts']} moved by up to {v['spells']['max_shift']} horizontal clocks within blanking.</li></ul>
<p>Hardware testing is still pending. Use a separate save and the <a href="{link(r.ROOT/'docs/hardware-hemlock.md')}">hardware checklist</a>. The 4 MiB Juniper Events preview is unchanged.</p>
<small>SHA-256 <code>{SHA}</code></small></main></html>'''
    return result


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    image=build()
    v=verify(image)
    h.myules.write(ROOT/'town',candidate=SHA)
    matrix.gallery(ROOT/'spells',candidate=SHA)
    hemlock_actions.gallery(ROOT/'actions',image)
    page=gallery(v)
    (ROOT/'results.json').write_text(json.dumps(v,indent=2)+'\n')
    (ROOT/'index.html').write_text(page)
    print(stage(image,v) if args.stage else ROOT/'index.html')


if __name__=='__main__':
    main()
