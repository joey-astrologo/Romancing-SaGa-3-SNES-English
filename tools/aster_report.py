"""Private field review for the live-name recruitment branch."""
import json
from . import aster_stage as stage
from .remaster import check
from .fennel_preview import header,pic

a,root=stage.a,stage.root
study=a.FINAL/'sisters'


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==a.h.SHA and data['sha256']==data['safety']['routing']['sha256']==a.SHA
          and data['patch']==a.IPS and data['fields']==stage.entries() and
          data['sisters']==dict(pairs=14,natural=8,assisted=6,ticks=257114,panels=128,marks=144,waits=12)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==604677 and
          data['reader']==dict(branches=276,bank=74184),'Changed Aster trial')
    return data


def render():
    evidence()
    out=[header('Sarah and Ellen','PRIVATE PLAYTEST').replace('FENNEL','ASTER'),f'''
    <nav><a href="{a.SHA[:8]}/sisters/index.html">All dialogue and both outcomes</a>
    <a href="#names">Custom names</a><a href="../cumin/progress.html">Overall progress</a>
    <a href="verified.json">Recorded checks</a></nav>
    <aside><strong>940 Steam records · 341 field scripts</strong>
    <p>Eight records are new. Sarah can ask Ellen to join after inviting Thomas or Khalid.
    The preceding line about returning to Sinon still needs translating.</p>
    <a href="../../build/latest-build/RS3-English-Aster-ExHiROM.sfc">Private 8 MiB ROM</a> ·
    <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Aster-ExHiROM.ips">IPS for Japanese v1.1</a></aside>
    <h2>Loanne tavern</h2><p>The controller route uses the keyboard name Luna.
    Both images follow the same 214,724 frames from boot to the tavern. We tested both answers
    with each companion and two reading speeds. The longer English exchange uses two extra advances
    when Ellen joins. Select a picture to see its original size.</p>''']
    def frame(key,idx,trial,label):
        path=a.route.folder(study,key,trial)
        tick=a.route.inputs(key,trial)[1][idx]
        return pic(root,path/f't{tick}.png',label)
    for title,role,answer,x,y in [('Ellen objects','thomas',1,6,6),('The decision','thomas',0,8,9),
                                 ('The invitation','khalid',1,9,10),('Ellen agrees','thomas',1,11,13),
                                 ('Sarah’s thanks','thomas',1,13,15)]:
        key=(role,answer,150,'walk')
        out.append('<h3>'+title+'</h3><section>'+frame(key,x,False,'Heather')+frame(key,y,True,'Aster')+'</section>')
    out.append('''<h2 id="names">Name spacing</h2>
    <p>Six extra runs changed only the stored name. The question mark stays on the same line
    for a single letter and eight wide letters. Both spellings of Sarah must give identical text.</p>''')
    for pair in [(('stock','Default Sarah'),('typed','Typed Sarah')),(('I','One letter'),('WWWWWWWW','Eight W’s'))]:
        out.append('<section>'+''.join(frame(('thomas',1,150,n),13,True,label)for n,label in pair)+'</section>')
    out.append('''<p><a href="../primula/final/index.html">Storage trial</a> ·
    <a href="../../docs/spacing-review.md">Saved for final polish</a></p></main>''')
    return ''.join(out)


if __name__=='__main__':
    (root/'index.html').write_text(render())
