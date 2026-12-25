"""Cross-check the four Cumin changes against their individual controls."""
import json
import re
from . import cumin as c, pidona_home_cpu as cpu, parsley_dialogue_check as gate
from .remaster import check

r,t,root=c.r,c.targets,c.ROOT
LEDGERS=dict(t.LEDGERS,khalid=('44f80ab414141f64640ec530bce0d5f386c61527dec07929d464c327639480db',
                              '58c1e3eccb96ee845eef8e86250a6f94cbd0e296ab5f0f7631a44df96f6f64c2'))
MEMORY=dict(t.MEMORY,khalid='90c4fcb86fc52f0b5e903461297348d83136f6e3a6659e80712645e34fb3f9ff')


def victory():
    d=root/'army'
    a=c.orders
    base,cart=c.read('no_army'),c.read()
    check(c.army(base)==cart,'Unrelated award comparison')
    count,phase=a.matrix(d)
    return dict(assisted=count,phase=phase,pictures=a.pages(d,base,cart),
                default=a.campaign(d,'default'),luna=a.campaign(d,'luna'))


def doorstep():
    d=root/'home'
    base,cart=c.read('no_home'),c.read()
    ref=root/'thomas-before'
    check((d/'test.sfc').read_bytes()==cart==c.home.build(base) and
          (ref/'sha256.txt').read_text().strip()==r.sha(base),'Different doorman comparison')
    return dict(cpu=cpu.verify(d/'cpu',base,cart),switches=gate.verify_probe(d/'command',cart,inn=True,home=True),
                markers=c.door.routing(d,base,cart,c.home.event(base),reference=root/'native'),
                doors=c.door.compare(d,base,cart),routes=c.door.routes(d,cart,reference=ref,trace=c.TRACE))


def army_memory():
    """Tie both Khalid recordings to the separate army replay, including its last frame."""
    for side in t.SIDES:
        old=t.ROOT/'proof'/side/'khalid'
        new=root/'targets'/side/'khalid'
        for recording,award in [(old,'control'),(new,'trial')]:
            tail=(recording/'field.tsv').read_bytes().splitlines()[0].split()
            check((recording/'battle.tsv').read_bytes().splitlines()+[tail[0]+b' '+tail[12]]==
                  (root/'army'/award/'default/battle.tsv').read_bytes().splitlines(),'Detached army recording')
        for name in ('turns.tsv','frames.tsv'):
            check((old/name).read_bytes()==(new/name).read_bytes(),'Different selection or video')
        stamps=t.steps('khalid')
        streams=[t.s.z.stream(p/'memory.z',131072,stamps)for p in (old,new)]
        for k in stamps:
            (i,a),(j,b)=[next(stream)for stream in streams]
            check(i==j==k and (a==b or (k>=35890 and a[:0x3db]==b[:0x3db] and a[0x458:]==b[0x458:])),
                  'Different memory outside victory data')
    return 19700


def verify(write=False):
    check(c.images()=={key:c.read(key)for key in c.HASHES},'Detached Cumin check')
    report=dict(sha256=c.SHA,controls=c.HASHES,army=victory(),home=doorstep(),army_samples=army_memory())
    pub=c.visit.verify(root/'julian',c.read('no_julian'),c.read(),reference=root/'ellen')
    if write:
        c.visit.gallery(root/'julian',pub)
    check(json.loads((root/'julian/results.json').read_text())==json.loads(json.dumps(pub)),'Stale Julian report')
    report['pub']=pub
    report['targets']=t.verify(root/'targets',c.read('no_target'),c.read(),write=write,ledgers=LEDGERS,memory_pins=MEMORY)
    return report


def gallery(data):
    from .fennel_preview import STYLE,pic
    check(data['sha256']==c.SHA and data['controls']==c.HASHES,'Different Cumin results')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Four changes in Cumin</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / PRIVATE EMULATOR TRIAL / {c.SHA[:8]}</small>
<h1>Four changes in Cumin</h1>
<aside>Every picture on the right comes from the same 8 MiB cartridge. For each comparison we switched off only the change on display. Select a picture to inspect its original pixels.</aside>
<nav><a href="#pub">Julian</a><a href="#door">Thomas’s house</a><a href="#army">Army victories</a>
<a href="#battle">Battle targets</a><a href="results.json">Test results</a></nav>''']
    def pair(study,path,title,after=None):
        first=root/study/'control'/(path+'.png')
        last=root/study/'trial'/((after or path)+'.png')
        check(first.read_bytes()!=last.read_bytes(),'Missing visible change '+path)
        out.append('<section>'+pic(c.FINAL,first,'Before · '+title)+pic(c.FINAL,last,'Cumin · '+title)+'</section>')
    out.append('''<h2 id="pub">Julian’s plans</h2>
<p>After Ellen joins, Khalid walks around the table. Julian tells him where he is headed. Steam folds the opening greeting into the announcement. Control returns on the same frame in both recordings.</p>''')
    for i,title in enumerate(('Princess Guard','Khalid’s reply','Looking after Monika','Julian’s farewell')):
        pair('julian',f'walk/page{i+1}',title,f'walk/page{i}')
    out.append('''<p><a href="../julian/index.html">See edited names and the other speakers</a>. The follow-up replies for Sarah, Ellen and Thomas still need English.</p>
<h2 id="door">At Thomas’s house in Pidona</h2>
<p>The doorman checks who you are and gives directions. The last example uses a temporary flag to show his other answer. We also checked the route where Thomas walks past him without a conversation.</p>''')
    for example,label in [('ordinary/t28480','A visitor'),('ordinary/t28590','The live name'),
                          ('ordinary/t28710','Directions'),('away/t28710','Away · assisted')]:
        pair('home',example,label)
    out.append('''<p>All 54 dialogue windows accepted the advance button. The route with Thomas in the lead matched the control across 137,415 samples. <a href="../../pidona-home/speaker/index.html">Earlier name and branch comparisons</a></p>
<h2 id="army">After the army battles</h2>
<p>Three of the eleven possible rewards occurred in the two controller runs. Luna is a name entered on the keyboard. We supplied the other eight reward IDs after selection to check their text.</p>''')
    for path,title in [('default/plain','Victory'),('luna/new2','Atk Wave with Luna'),
                       ('matrix/order-18','Longest line · assisted')]:
        pair('army',path,title)
    out.append('''<p><a href="../../oregano-menu/victory/edited/phase/awards/paired/index.html">Earlier comparison of all eleven awards</a></p>
<h2 id="battle">Choosing an enemy</h2>
<p>Thomas and Khalid targeted these enemies 144 times. The red panel, cursor and battle results stayed in place. The only visible differences in the comparison are the target names.</p>''')
    for label in t.LABELS:
        pair('targets','thomas/'+label,label)
    out.append(f'''<p><a href="../targets/index.html">Both battle routes</a> · <a href="../../nutmeg-ogre/index.html">Evil Ogre</a> still needs a wider panel.</p>
<aside>This trial includes two provisional layouts for <a href="../../chervil-scene/windows.html">Khalid and Ellen</a> and <a href="../../coriander-battle/layout.html">Spear and Shortsword</a>. <a href="../../chervil/progress.html">Chervil remains the playable trial.</a></aside>
<p>Private trial SHA-256 <code>{c.SHA}</code></p></main></html>''')
    return '\n'.join(out)


def validate(page):
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check((f'id="{url[1:]}"' in page if url.startswith('#') else (c.FINAL/url).is_file()),'Missing link '+url)


def run(write=False):
    report=verify(write)
    for name,content in [('results.json',json.dumps(report,indent=2)+'\n'),('index.html',gallery(report))]:
        path=c.FINAL/name
        if write:
            path.write_text(content)
        check(path.read_text()==content,'Stale Cumin report '+name)
    validate(content)
    return report


if __name__=='__main__':
    print(run(True)['sha256'])
