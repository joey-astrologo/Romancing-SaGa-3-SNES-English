"""Local comparison galleries and guarded private staging for Fennel."""
from html import escape
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from . import fennel_checks as suite
from .remaster import check

f,r,root,room=suite.f,suite.r,suite.root,suite.room
TARGET=r.WORK/'fennel-hardware/RS3-Fennel-ExHiROM.sfc'
STYLE="""body{margin:auto;padding:4%;max-width:1080px;background:#0e222a;color:#f2f0e6;font:17px/1.55 system-ui}
a,small,figcaption{color:#95ded6}b,strong,h1,h2{color:#ffdaa1}h1,h2{font:normal 2rem Georgia}
h1{font-size:clamp(2.5rem,6vw,5rem);margin:.3em 0}h2{margin:1.3em 0 .4em;border-top:1px solid #43616b;padding-top:.6em}
p{max-width:78ch}nav{display:flex;gap:1em;flex-wrap:wrap}figure{margin:0}
section{display:grid;gap:1.1em;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr))}
img{display:block;width:100%;image-rendering:pixelated;margin-top:.4em}aside{padding:1em;background:#1c373f}
figcaption{font-variant-numeric:tabular-nums}code{overflow-wrap:anywhere}summary{cursor:pointer;color:#ffd99e;padding:.65em 0}"""


def header(title,tag):
    return f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · {title}</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / FENNEL / {tag}</small><h1>{title}</h1>'''


def pic(folder,path,label):
    url=Path(os.path.relpath(path,folder)).as_posix()
    check(path.is_file(),'Missing capture '+url)
    return f'<figure><figcaption>{escape(label)}</figcaption><a href="{url}"><img src="{url}" loading="lazy" alt="{escape(label)}"></a></figure>'


def bedroom():
    proof=suite.bedroom()
    folder=root/'bedroom'
    check(proof['markers']==328 and len(proof['cases'])==10,'Incomplete bedroom evidence')
    html=[header('A decoy in Loanne','PALACE · 842'),'''<p>Both opening routes start from power-on. Katarina keeps her default name. On Monika’s route the controller types Luna during character creation. The game supplies the name when the conversation reaches it.</p>
<nav><a href="#shared">The plan</a><a href="#decoy">The decoy</a><a href="#names">Name tests</a><a href="../../../fennel-route/index.html">Japanese scene</a></nav>
<h2 id="shared">A secret meeting</h2>
<p>The left column shows the previous trial. A previous screen may appear twice where Steam uses additional pauses. Use the disclosure under a pair to follow the same moment from Luna’s side.</p>''']
    lines=[(key,rows)for key,pages in f.palace.PAGES.items()for rows in pages]
    check(len(lines)==len(room.NATIVE_PAGE)==24,'Wrong page count')
    for i,(key,rows)in enumerate(lines):
        if i==16:
            html.append('''<h2 id="decoy">Katarina stays behind</h2>
<p>Monika has left for Sinon. These seven passages appear on Katarina’s route. The maid’s first question advances automatically. The final “Y-yes, Milady.” uses the original wait for a button press.</p>''')
        html.append(f'<p><small>STEAM {key}</small><br>{escape(" ".join(rows))}</p>')
        for hero in room.HEROES:
            if i>=len(room.translated(hero)):
                continue
            if hero=='monika':
                html.append('<details><summary>See Monika’s route with the name Luna</summary>')
            prev=room.STAMPS[room.NATIVE_PAGE[i]]
            tick=room.translated(hero)[i]
            offset=room.OFFSETS[hero]
            html.extend(['<section>',pic(folder,room.CONTROL/hero/f't{prev}.png',f'Dill · {prev+offset:,}'),
                         pic(folder,folder/'normal'/hero/f't{tick}.png',f'Fennel · {tick+offset:,}'),'</section>'])
            if hero=='monika':
                html.append('</details>')
    html.append('''<h2 id="names">Names and punctuation</h2>
<p>Each “Lady” leaves five clear pixels before the name. The test compares every visible white pixel with the Bold font. Each assisted case temporarily substitutes a name in memory for this exchange.</p>''')
    for hero,tick in [('katarina',6960),('monika',6418)]:
        html.append(f'<p><b>{hero.title()}’s route</b></p><section>')
        for case in room.CASES:
            tag='Default · Katarina' if case=='normal' and hero=='katarina' else 'Keyboard · Luna' if case=='normal' else 'Assisted · '+room.spelling(case,hero)
            html.append(pic(folder,folder/case/hero/f't{tick}.png',tag))
        html.append('</section>')
    html.append('<p>Ten replays checked 200 page captures, 780 visible rows including repeated lines, and 75 word gaps. All 57 later screenshots matched on the two unassisted routes.</p></main></html>')
    (folder/'index.html').write_text(''.join(html))


def validate(report):
    j,stats,cases=report['journey'],report['sources'],report['bedroom']['cases']
    check(report['sha256']==j['sha256']==report['bedroom']['sha256']==report['mastery']['trial']
          ==report['formation']['sha256']==report['safety']['routing']['sha256']==report['guest']['sha256']==f.SHA
          and report['mastery']['control']==f.DIGESTS['no_mastery'],'Wrong Fennel image')
    check([stats[k]for k in ('records','scripts','observed','both','leads')]==[428,145,154,83,1420]
          and len(stats['routes'])==8 and stats['routes']['thomas']==66
          and report['routing']==[dict(slots=3072,bank53=4823,bank55=391,samples=229379)]*2
          and [report['safety']['routing'][k]for k in ('probes','arrival_marks','audience_marks')]==[244226,4823,391],
          'Incomplete routing checks')
    check(set(cases)=={f'{case}/{hero}' for case in room.CASES for hero in room.HEROES} and
          report['bedroom']['markers']==328 and [sum(c[k]for c in cases.values())for k in ('live','visible','gaps')]==[90,780,75],
          'Missing bedroom checks')
    check(report['rows']==dict(titles=10,rows=13,menus=15,visible=403,video=11137,field=24851,memory=5974,frames=76480)
          and [report['mastery'][h]['visible']for h in ('thomas','khalid')]==[42,85]
          and report['comparison']['thomas']==f.mastery.TRACE and report['spells']['distinct']==42
          and report['spells']['writes']==125830 and report['margins']==dict(centered=14,preserved=28),
          'Missing battle checks')
    check(tuple(j['wins'])==f.t.b.s.t.RESULTS and tuple(map(tuple,j['money']))==f.t.b.s.t.PURSE and
          (j['frames'],j['samples'],j['stills'],j['buttons'])==(137415,24,68,[]) and
          (report['guest']['controller'],len(report['guest']['cases']))==(80100,11)
          and report['palette']==25299 and {k:(v['runs'],v['pictures'],v['frames'])for k,v in report['town'].items()}==suite.old.TOTALS,
          'Incomplete journeys')
    check(report['keyboard']==dict(screens=238,joins=64) and report['sarah']['samples']==35870
          and set(report['menus'])=={'skills','spells','wide'} and len(report['items'])==8
          and report['wallet']['forest']==8 and report['wallet']['snapshots']==90
          and len(report['formation']['formations'])==8 and report['routes']['army']==19700,'Incomplete menu or army tests')
    for name,count in [(0,59),(5,107),(6,120)]:
        check({int(k):v for k,v in report['exits'].items()}[name]==dict(pairs=120,before=count,after=count,
              earlier=0,later=0,same=count,neither=120-count,capped_delta_frames=0),'Encounter mismatch')
    safety=report['safety']
    check(len(safety['boot'])==12 and safety['saves']['writes']==9 and safety['saves']['reloads']==27
          and safety['player']['imports']==6 and [report['batteries'][k]for k in ('imports','writes','restarts')]==[24,3,3],
          'Incomplete save checks')


def stage(image,report):
    validate(report)
    check(r.sha(image)==f.SHA,'Wrong Fennel image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent)as tmp:
            out=Path(tmp)/TARGET.name
            out.write_bytes(image)
            check(out.read_bytes()==image,'Truncated cartridge')
            os.link(out,TARGET)
    check(TARGET.read_bytes()==image,'Existing Fennel trial differs')
    return TARGET


def gallery(report):
    validate(report)
    page=[header('A decoy in Loanne','PRIVATE 8 MiB TRIAL'),
          '''<p>The next scene after the storm is in English on both routes. Monika asks Katarina to buy her time. If you play as Katarina, the scene continues with a decoy.</p>
<nav><a href="bedroom/index.html">All 24 pages</a><a href="rows/index.html">Throne battle</a>
<a href="mastery/index.html">Mastery notices</a><a href="spells/index.html">42 spells</a><a href="../../story-map/fennel/index.html">Story tracker</a></nav>
<h2>Progress since Dill</h2>
<aside><strong>412 → 428</strong> distinct Steam entries &nbsp; · &nbsp; <strong>144 → 145</strong> scripts with English</aside>
<p>Of 154 scripts visited across the eight opening routes, 83 now have some English. Some still have Japanese branches. The tracker counts each Steam record once even if it has several pages or appears in multiple scripts.</p>''']
    def pair(title,note,left,right,first='Dill',last='Fennel'):
        page.extend([f'<h2>{escape(title)}</h2><p>{escape(note)}</p><section>',
                     pic(root,left,first),pic(root,right,last),'</section>'])
    photos=root/'bedroom/normal'
    pair('A secret meeting','The text uses all 16 matched Steam entries in this scene. Each speaker keeps the original speech bubble.',
         room.CONTROL/'katarina/t4408.png',photos/'katarina/t4408.png')
    pair('The name you entered','The gap after “Lady” stays at five pixels. The following comma travels with the name.',
         photos/'katarina/t6418.png',photos/'monika/t6418.png','Default · Monika','Keyboard · Luna')
    pair('The maid','The question is automatic and stays for about 1.1 seconds. This is one of the reading times to check on hardware.',
         room.CONTROL/'katarina/t6960.png',photos/'katarina/t6960.png')
    for case,title,note in [('khalid','Khalid learns Knee Split','Demilune moves down one row. The menu now handles that position.'),
                            ('katarina','Katarina’s choices','The command check covers 13 placements and 15 menu appearances for three characters.')]:
        pair(title,note,root/'rows/control'/f'{case}.png',root/'rows/trial'/f'{case}.png','Before the command change')
    for actor,n,label in [('thomas',25565,'Shadow Weave'),('khalid',71712,'Lightspeed'),('khalid',71752,'Blunt Strike')]:
        pair(label,'The mastery notice uses the victory font and the Steam skill name.',
             root/'mastery/control'/actor/f'{n}.png',root/'mastery/trial'/actor/f'{n}.png','Before the notice change')
    page.append('''<h2>What the tests cover</h2>
<p>Both routes through the palace passed all 200 page captures. The battle checks cover 42 spell announcements and 360 forest exits. Thomas reached the Pidona Jewel from power-on with the same 13 victories. The save suite includes nine writes, 27 reloads and three more cold restarts after recruiting Tatyana.</p>
<p>Other mastery messages and some skill positions remain Japanese. On Ellen’s route one transition runs a frame later. The <a href="../../fennel-rows/wide/endpoints/index.html">long-name Monika test</a> can meet a roaming enemy at a different time after camp. Physical testing is pending.</p>
<nav><a href="../../../docs/fennel.md">Verification notes</a><a href="../../../docs/hardware-fennel.md">Hardware checklist</a>
<a href="results.json">Measurements</a><a href="../progress.html">Eight-batch progress</a></nav>''')
    page.append(f'<p>SHA-256 <code>{f.SHA}</code></p></main></html>')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify()
    validate(report)
    bedroom()
    f.rows.gallery(root/'rows')
    f.mastery.gallery(root/'mastery')
    from . import fennel_spells,fennel_wide
    fennel_spells.gallery()
    fennel_wide.gallery()
    gallery(report)
    if args.stage:
        print(stage(f.read(),report))
