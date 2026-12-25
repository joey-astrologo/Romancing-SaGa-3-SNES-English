"""Build the private Sage report and stage only the verified image."""
import json
from pathlib import Path
import os
from tempfile import TemporaryDirectory
from . import sage_checks as suite
from .remaster import check

s,t,r=suite.s,suite.t,suite.r
b=t.b
root=s.FINAL
TARGET=r.WORK/'sage-hardware/RS3-Sage-ExHiROM.sfc'


def validate(v):
    journey=v['journey']
    routing=v['safety']['routing']
    check(v['sha256']==journey['sha256']==routing['sha256']==
          v['formation']['sha256']==v['guest']['sha256']==s.SHA,
          'Unexpected Sage image')
    check(tuple(v['sources'][k]for k in ('records','scripts','observed','both','leads'))==
          (394,142,154,80,1437) and len(v['sources']['routes'])==8 and
          v['sources']['routes']['thomas']==66 and
          v['town']['routing']==v['palace']['routing']==dict(slots=3072,bank53=4055,bank55=391,samples=229379)
          and tuple(routing[k]for k in ('probes','arrival_marks','audience_marks'))==(244226,4055,391),
          'Incomplete Sage routing or text')
    check(tuple(journey['wins'])==b.s.t.RESULTS and tuple(map(tuple,journey['money']))==b.s.t.PURSE and
          (journey['frames'],journey['samples'],journey['stills'])==(137415,24,68) and
          journey['buttons']==[] and v['guest']['controller']==80100 and
          (v['town']['rooms'],v['town']['clue'],v['palace']['pictures'])==(9,4,88) and
          v['town']['frames']==dict(inn=24135,party=27398,port=50800,funds=28160),
          'Incomplete field run')
    check(v['inn']=={'inn/1':dict(frames=995,first=19869,changed=351,cursor=[]),
                     'party/short':dict(frames=992,first=22580,changed=361,cursor=[22597,22605])},
          'Missing inn timing controls')
    cases=v['guest']['cases']
    check(set(cases)==set(suite.sage_guest.CASES) and all(
        c['gap']==5 and len(c['spans'])==10 and c['spans'][3][1]-c['spans'][3][0]==132 for c in cases.values()),
        'Incomplete guest checks')
    wh=v['warehouse']
    check(set(wh)==set(s.menu.MODES) and
          [sum(z[k]for z in wh.values())for k in ('states','beam','call','panels','ppu')]==[11631,21736,10716,37,157],
          'Warehouse coverage')
    battle=v['battle']
    check(battle['prior']==dict(thomas=4150,khalid=3470) and len(battle['mesen'])==5 and
          [battle['julian'][k]for k in ('field','video','visible')]==[25300,25301,68] and
          v['sarah']==dict(samples=35870,battle_exit=24996,rejected_exit=27132)
          and len(v['formation']['formations'])==8 and v['formation']['skills']['equipment']['dma']==787
          and v['keyboard']==dict(screens=238,joins=64) and set(v['menus'])=={'skills','spells','wide'}
          and v['wallet']['forest']==8 and len(v['items'])==8 and v['routes']['army']==19700
          and v['pub']==45 and v['spells']['distinct']==42 and
          v['spells']['writes']==125830 and v['margins']==dict(centered=14,preserved=28),
          'Incomplete menus or battles')
    check(len(v['safety']['boot'])==12 and v['safety']['saves']['writes']==9 and
          v['safety']['saves']['reloads']==27 and v['safety']['player']['imports']==6 and
          tuple(v['batteries'][k] for k in ('imports','writes','restarts'))==(24,3,3),
          'Missing save checks')
    exits={int(k):z for k,z in v['exits'].items()}
    for item,count in [(0,59),(5,107),(6,120)]:
        check(exits[item]==dict(pairs=120,before=count,after=count,earlier=0,later=0,same=count,
              neither=120-count,capped_delta_frames=0),'Different encounters from Basil')


def stage(data,v):
    validate(v)
    check(r.sha(data)==s.SHA,'Wrong Sage image')
    TARGET.parent.mkdir(exist_ok=True)
    if not TARGET.exists():
        with TemporaryDirectory(dir=TARGET.parent) as tmp:
            out=Path(tmp)/TARGET.name
            out.write_bytes(data)
            check(out.read_bytes()==data,'Incomplete ROM')
            os.link(out,TARGET)
    check(TARGET.read_bytes()==data,'Existing Sage differs')
    return TARGET


def gallery(v):
    validate(v)
    contents=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Sage · Standing guard</title>
<style>
body{font:17px/1.57 system-ui;background:#102b28;color:#eaeede;max-width:1090px;margin:auto;padding:4%}
h1,h2{font:normal 2em Georgia;color:#ffda99}h1{font-size:clamp(3em,7vw,5em);margin:.2em 0}
h2{border-top:1px solid #54716d;padding-top:.8em}a,figcaption,small{color:#98ddc8}p{max-width:76ch}
nav{display:flex;gap:1.2em;flex-wrap:wrap}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(416px,100%),1fr));gap:1em}
figure{margin:0}img{width:100%;image-rendering:pixelated}code{overflow-wrap:anywhere}
strong{color:#ffda99}summary{cursor:pointer}details{padding:1em 0}
</style><main><small>ROMANCING SAGA 3 / PRIVATE 8 MiB TRIAL</small>
<h1>Standing guard</h1>
<p>Five Steam entries complete the bedroom conversation at Castle Leonid. Julian gets two English battle announcements and the Warehouse now has English commands, headings and stat labels.</p>
<nav><a href="../progress.html">Six batches compared</a><a href="guest/index.html">All ten pages</a>
<a href="combat/index.html">Battle actions</a><a href="warehouse/index.html">Warehouse</a>
<a href="spells/index.html">42 spells</a><a href="../../story-map/sage/index.html">Story tracker</a>
<a href="../../../docs/hardware-sage.md">Console checklist</a></nav>''']

    def pair(title,caption,images):
        contents.append(f'<h2>{title}</h2><p>{caption}</p><section>')
        for label,path in images:
            check((root/path).is_file(),'Missing Sage capture '+path)
            contents.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img loading="lazy" alt="{title} · {label}" src="{path}"></a></figure>')
        contents.append('</section>')

    for frame,name,note in [(77697,'A knock at the door','The introduction still runs for 132 frames.'),
                            (77973,'A place to sleep','Steam’s longer request fits across two pages.'),
                            (78033,'Lady Monika','The comma follows the name, with five pixels of space after Lady.'),
                            (78153,'Standing guard','The last exchange uses Julian’s current name.')]:
        pair(name,note,[('Thyme',f'../../sage-guest/control/walk/t{frame}.png'),
                        ('Sage',f'guest/walk/t{frame}.png')])
    pair('Short and wide names','These assisted checks put the shortest and widest names into the same line.',
         [('One letter','guest/m-short/t78033.png'),('Eight letters','guest/m-wide/t78033.png')])
    for frame,action in [(21098,'Brusque Slice'),(23180,'Headsplitter')]:
        pair(action,'The announcement stays up for 34 frames. The two panels account for all 68 changed frames in the Julian comparison.',
             [(label,f'combat/{side}/julian/{frame}.png')for label,side in [('Before','control'),('Sage','trial')]])
    pair('At the Warehouse','Store, Retrieve and paging were checked with assisted entry. The item transfers and exit screens agree with the original.',
         [(label,f'warehouse/many/{side}/1335.png')for label,side in [('Before','control'),('Sage','trial')]])
    pair('Back in Myules','An earlier trial changed the inn price replay. The corrected code restores the full inn and party traces.',
         [('Thyme','../../thyme/aligned/party/short/quote.png'),('Sage','party/short/quote.png')])
    contents.append(f'''<h2>What passed and what remains</h2>
<p>The Pidona route matched all 68 screenshots and 13 victory times. The 360 forest comparisons and 27 save reloads passed. Physical testing is open. Other scenes, including the opening storm, still contain Japanese.</p>
<p><a href="../../../docs/sage.md">Test notes</a> · <a href="results.json">Measurements</a> · <a href="../../thyme/aligned/index.html">Previous batch</a></p>
<code>{s.SHA}</code></main></html>''')
    (root/'index.html').write_text(''.join(contents))
    (root/'results.json').write_text(json.dumps(v,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    from . import chestnut_spells
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=suite.verify()
    validate(report)
    chestnut_spells.gallery(root/'spells',candidate=s.SHA)
    gallery(report)
    from . import sage_progress
    sage_progress.write(verified=True)
    if args.stage:
        print(stage(s.read(),report))
