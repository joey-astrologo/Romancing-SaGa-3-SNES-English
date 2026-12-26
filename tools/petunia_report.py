"""Private paired review of the Loanne lead-in and Yarmouth battle labels."""
import json
from . import petunia_stage as stage
from .remaster import check
from .fennel_preview import header,pic

p,root=stage.p,stage.root


def evidence():
    data=json.loads((root/'verified.json').read_text())
    combat=data['battle']
    check(data['parent']==p.a.SHA and data['sha256']==data['safety']['routing']['sha256']==p.SHA
          and data['patch']==p.IPS and data['fields']==stage.entries()
          and data['sinon']==dict(walk=214724,cpu=dict(samples=824,active=3,legacy=765),
                                  marks=15,frames=dict(solo=577,thomas=2955,khalid=2535))
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==604677
          and (combat['control'],combat['trial'])==(p.s.SHA,p.SHA)and combat['cpu']['samples']==78
          and [combat['tapes'][k]['changed']for k in ('matador','pierce')]==[68,132],'Changed Petunia trial')
    return data


def render():
    evidence()
    out=[header('Loanne and Yarmouth','PRIVATE PLAYTEST').replace('FENNEL','PETUNIA'),f'''
    <nav><a href="{p.SHA[:8]}/sinon/index.html">All three visits</a>
    <a href="{p.SHA[:8]}/battle/index.html">Battle details</a>
    <a href="../cumin/progress.html">Progress</a><a href="verified.json">Checks</a></nav>
    <aside><strong>942 Steam records · 342 field scripts</strong>
    <p>Two more records finish the lead-in to Sarah’s invitation. Seven battle labels now
    appear in English in the Soilfish and Warbat encounters.</p>
    <a href="../../build/latest-build/RS3-English-Petunia-ExHiROM.sfc">Private 8 MiB ROM</a> ·
    <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Petunia-ExHiROM.ips">IPS for Japanese v1.1</a></aside>
    <h2>At Ellen’s table</h2>
    <p>Sarah uses the keyboard name Luna. Travelling alone reveals a separate reply.
    With a companion, the next speaker can start while the town name remains visible.
    <a href="../aster/index.html">See the invitation and both outcomes.</a></p>''']
    for case,title in [('solo','Alone'),('thomas','With Thomas'),('khalid','With Khalid')]:
        path=p.FINAL/'sinon'/case
        filename=f't{stage.sinon.TICKS[case][1]}.png'
        out.append('<h3>'+title+'</h3><section>'+pic(root,path/'base'/filename,'Aster')+
                   pic(root,path/'trial'/filename,'Petunia')+'</section>')
    out.append('''<h2 id="battle">Yarmouth</h2><p>The left column uses the same English
    dialogue with the previous battle graphics. The original lower window still covers part
    of the other Warbat. Select any image for its native size.</p>''')
    for tick,title in [(52244,'Tumble'),(52400,'Poison Strike and Soilfish'),(53090,'First Warbat'),
                       (53412,'Poison Fangs and second Warbat'),(54079,'Kick'),(54264,'Warbat during Ultrasonic Wave')]:
        path=p.FINAL/'battle'
        out.append('<h3>'+title+'</h3><section>'+pic(root,path/f'{tick}-control.png','Before')+
                   pic(root,path/f'{tick}-trial.png','Petunia')+'</section>')
    out.append('''<p>Two earlier timing differences in the palace and forest were fixed before
    this build. Some deliberately mismatched battle requests can still finish one scanline later.
    <a href="../../docs/bluebell-battle.md">Timing details</a> ·
    <a href="../../docs/spacing-review.md">Spacing for polish</a></p></main>''')
    return ''.join(out)


if __name__=='__main__':
    (root/'index.html').write_text(render())
