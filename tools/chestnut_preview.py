"""Recheck and stage only the independently verified Chestnut journal build."""
import json
from . import chestnut as c, chestnut_promise as palace, battle_shortcuts as shortcuts
from . import sycamore_events as journal, story_map
from .remaster import check

b=c.b
r=c.r
ROOT=c.ROOT/'restored'
SHA=c.RESTORED
COMMAND_PARENT='6c3be61e248d2e97a712a6e1984819cfa4787d1f5b84ea43f60bd5f6125a3e8e'


def build():
    early=c.exile(c.combine(b.build())[1])
    check(early==(c.ROOT/'exile/test.sfc').read_bytes(),'Unexpected exile input')
    image=journal.apply(c.promise(c.inputs()[1]))
    check(r.sha(image)==SHA and image==palace.images()[1],'Unexpected Chestnut composition')
    return image


def control(image):
    check(r.sha(image)==SHA,'Wrong command candidate')
    source=shortcuts.CART.read_bytes()
    edits=shortcuts.edits(source)
    reverse=[(p,source[p:p+len(blob)])for p,blob in edits]
    join=b.c.m.s.h.join
    parent=join(image,image,reverse)
    check(r.sha(parent)==COMMAND_PARENT and join(parent,source,edits)==image,'Unexpected commands')
    return parent


def commands(root,image,*,capture=False):
    folder=root/'commands'
    if capture:
        for side,data in (('control',control(image)),('trial',image)):
            shortcuts.record(folder/side,data)
        shortcuts.gallery(folder,parent=COMMAND_PARENT,candidate=SHA)
    check((folder/'trial/test.sfc').read_bytes()==image,'Wrong shortcut evidence')
    return shortcuts.verify(folder,parent=COMMAND_PARENT,candidate=SHA)['summary']


def story(root):
    for hero in story_map.EXTRA:
        old,new=[(root/part/hero/'opening.tsv').read_text().splitlines()for part in ('extra','limits')]
        check(old==[q.rsplit(' ',1)[0] for q in new],'Changed controller movie '+hero)
    return story_map.write(root,root/'limits',SHA,'Chestnut-Restored',
                           throne=True,audience='promise',palace=palace.ROOT)


def wallet(root,image):
    check(r.sha(image)==SHA,'Wrong wallet candidate')
    f=b.c.funds
    result=f._verify_mesen((f.ROOT/'before',root/'after'),image,torch=True)
    f._verify_saves(root,image)
    rows=[]
    for i in range(8):
        old,new=[folder/'forest'/str(i) for folder in (b.TRIAL,root)]
        left=f.forest_outcome.record(old,b.FINAL,i)
        right=f.forest_outcome.record(new,SHA,i)
        check(left==right,'New forest difference for item '+str(i))
        rows.append(f.forest_outcome.compare(left,right,i))
        for label in f.item_forest.frames(i,True,None).values():
            f._same((old,new),label+'.png')
    return dict(result,forest=rows)


def spells(folder,image):
    from . import chestnut_spells as matrix
    check(r.sha(image)==SHA,'Unexpected spell build')
    result=matrix.audit(folder,candidate=SHA)
    counts=result['summary']
    check(counts['shifts']==0 and counts['writes']==125830,'Different spell timing')
    return dict(counts,frames=counts['frames']+counts['extra_frames'],
                cases=result['cases']+result['extra'])


def verify(root=ROOT):
    image=build()
    check(image==(root/'test.sfc').read_bytes(),'Unverified Chestnut recording')
    result=dict(sha256=SHA,palace=palace.verify(),commands=commands(root,image),
                spells=spells(root/'spells',image),wallet=wallet(root,image),
                camp=b.camp(root,image,candidate=SHA),menus=b.c.check_menus(root,image,candidate=SHA),
                safety=b.c.m.s.safety(root/'safety',image,audience='promise'))
    result.update(journal.verify_joined(root,image))
    result.update(b.c.m.campaign_results(root,image,candidate=SHA))
    result['sources']=story(root)
    return result


def stage(image,result):
    import os,tempfile
    from pathlib import Path
    safety=result['safety']
    check(r.sha(image)==result['sha256']==safety['routing']['sha256']==result['palace']['sha256']==SHA
          and safety['saves']['reloads']==27 and safety['routing']['audience_marks']==391
          and safety['routing']['arrival_marks']==1752 and result['sources']['records']==277
          and result['palace']['katarina']['field']==18070 and result['routes']['army']==19700
          and len(result['items'])==8 and len(result['wallet']['forest'])==8
          and len(result['profile']['routes'])==34 and result['journal']['shots']==27
          and result['commands']['frames']==9460 and result['camp']['joins']==64
          and result['spells']['casts']==57 and result['spells']['slots']==5,
          'Incomplete Chestnut checks')
    target=r.WORK/'chestnut-hardware/RS3-Chestnut-ExHiROM.sfc'
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=target.parent)as tmp:
            trial=Path(tmp)/target.name
            trial.write_bytes(image)
            check(trial.read_bytes()==image,'Changed bytes')
            os.link(trial,target)
    check(target.read_bytes()==image,'Conflicting test image')
    return target


def gallery(root):
    from html import escape
    from os.path import relpath
    from . import magnolia_center as t
    check(r.sha((root/'test.sfc').read_bytes())==SHA,'Different gallery ROM')
    def url(p):
        check(p.is_file(),'Missing comparison '+str(p))
        return escape(relpath(p,root),quote=True)
    def frame(path,label):
        link=url(path)
        return (f'<figure><figcaption>{escape(label)}</figcaption><a href="{link}">'
                f'<img loading="lazy" src="{link}" alt="{escape(label)}"></a></figure>')
    def pair(title,a,before,z,after):
        return f'<h3>{escape(title)}</h3><section>'+frame(a,before)+frame(z,after)+'</section>'
    narrative=palace.ROOT
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Romancing SaGa 3 · Chestnut</title>
<style>
:root{color-scheme:dark}body{max-width:1080px;margin:auto;padding:3vw;background:#111c23;color:#f3efe4;font:17px/1.55 system-ui}
small,a{color:#9fe2d2}a{text-underline-offset:.24em}h1,h2,strong{color:#ffdb96}h3{margin:1.7em 0 0}
h1{font:clamp(3rem,8vw,5.8rem) Georgia;margin:.2em 0}h2{font:2.1rem Georgia;border-top:1px solid #53626a;padding-top:1em;margin-top:1.5em}
p{max-width:78ch}nav{display:flex;gap:1.2em;flex-wrap:wrap}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:1em}
figure{margin:0}figcaption{padding:.6em 0;color:#bacfd4}img{display:block;width:100%;image-rendering:pixelated}
button{border:1px solid #53736d;background:#1b363a;color:#d0f6e9;border-radius:5px;padding:.5em .9em;font:inherit;cursor:pointer}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;text-align:right}th,td{border-bottom:1px solid #385156;padding:.55em .25em}th:first-child,td:first-child{text-align:left}
@media(max-width:580px){table{font-size:.8em}}
</style>
<small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE EMULATOR REVIEW &nbsp; / &nbsp; 8 MiB</small>
<h1>Chestnut</h1>
<nav><a href="#palace">The promise</a><a href="#setup">Setup</a><a href="#battle">Battle</a><a href="#events">Journal</a><a href="#coverage">Progress</a></nav>
<p>Each pair isolates one change. The right side shows the combined trial. Tap any picture to open its original capture.</p>
<h2 id="palace">Katarina’s promise</h2>
<p>Monika challenges Mikhail’s decision. Katarina promises to return with the Masquerade. Both runs start at power-on and reach the same next scene at frame 17,230. The following scene still has Japanese dialogue.</p>''']
    for name,title in (('talk','Monika speaks up'),('farewell','Katarina’s reply')):
        out.append(pair(title,narrative/f'Katarina-control/{name}.png','Before the final exchange',
                        narrative/f'Katarina-trial/{name}.png','Chestnut'))
    out.append(f'<p><a href="{url(narrative/"index.html")}">Full scene and branches</a> · '
               f'<a href="{url(c.ROOT/"exile/index.html")}">Earlier haircut and confession study</a></p>')
    out.append('<h2 id="setup">The confirmation screen</h2><p>The right panel now uses the same compact fixed-width digits as the left. The original formatter still handles starting values.</p>')
    out.append(pair('Julian',root/'profile/control/Julian/profile.png','Previous spacing',
                    root/'profile/trial/Julian/profile.png','Ten pixels per digit'))
    out.append(f'<p><a href="{url(root/"profile/index.html")}">All eight characters and alternate choices</a></p>')
    out.append('<h2 id="battle">Shortcuts and spell announcements</h2><p>Thomas can defend or flee with the shoulder buttons. Canceling restores the prior command. Three later action labels remain Japanese in this trial.</p>')
    for key in ('defend','flee'):
        out.append(pair(key.title(),root/f'commands/control/{key}/01.png','Previous command',
                        root/f'commands/trial/{key}/01.png','Chestnut'))
    out.append(f'<p><a href="{url(root/"commands/index.html")}">Defending, fleeing and canceling</a></p>')
    out.append('<p>Fourteen spells had a difference of at least ten pixels between margins. The other 28 keep their original position. The two examples below use an assisted spell list for Thomas.</p>')
    for key,title,left,right in (('c8','Star Fixer','56 left · 17 right','36 left · 37 right'),
                                 ('ad','Binding Thorns','17 left · 31 right','24 left · 24 right')):
        name=f'assisted/{key}/speech.png'
        out.append(pair(title,t.CONTROL/name,left,root/'spells'/name,right))
    out.append(pair('Sunshine · Julian chooses no signature weapon',t.matrix.slots.PROOF/'trial/none/speech.png',
                    '36 left · 31 right',root/'spells/none/speech.png','Unchanged · five pixels apart'))
    out.append(f'<p><a href="{url(t.ROOT/"index.html")}">All 42 margins and the threshold</a></p>')
    out.append('<h2 id="events">One quest on the list</h2><p>The false Maximus row is gone. The legitimate Godwin quest remains. This correction also appears in the standard Juniper Events build. The journal still needs English text.</p>')
    out.append(pair('Katarina in Loanne',root/'journal/control/8520.png','Incorrect second row',
                    root/'journal/trial/8520.png','Original quest conditions restored'))
    out.append(f'<p><a href="{url(root/"journal/index.html")}">Check the full journal and scrolling test</a></p>')
    out.append('<h2 id="coverage">Since Sycamore</h2><p>Chestnut adds 23 Steam records across eight additional scripts compared with Sycamore. The longer Katarina recording also lets us check more scripts from power-on. These totals count records once, even if a line appears in multiple scenes.</p><table><tr><th>Build</th><th>Records</th><th>Scripts with English</th></tr>')
    for key in ('Sycamore','Magnolia','Catalpa','Beech','Chestnut-Restored'):
        path=story_map.ROOT/key.lower()
        stats=json.loads((path/'records.json').read_text())['stats']
        out.append(f'<tr><td><a href="{url(path/"index.html")}">{key.split("-")[0]}</a></td>'
                   +''.join(f'<td>{stats[k]}</td>'for k in ('records','scripts'))+'</tr>')
    out.append('</table><p>The updated recordings reached 74 scripts, including 36 with English. The tracker now excludes a pointer parked at a script’s end. Older reports counted some adjacent scripts in that situation. Branches and individual lines need their own checks. These counts do not measure the fraction of the whole game translated.</p></html>')
    (root/'index.html').write_text('\n'.join(out))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    gallery(ROOT)
    (ROOT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(stage((ROOT/'test.sfc').read_bytes(),result))
    print(result['sha256'],result['sources'])
