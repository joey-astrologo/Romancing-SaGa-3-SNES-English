"""Private highlights from the verified Purslane replays."""
import json
from . import purslane_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    battle=data['battle']
    check(data['sha256']==u.SHA==battle['trial']==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==stage.entries()and data['parent']==u.parent.SHA
          and data['town']==dict(pairs=23,ticks=65537,panels=41,marks=325,scripts=11,records=15)
          and battle['journey']==169771 and battle['ordinary_lists']==18 and battle['video']==2455
          and battle['changed_video']==1382 and battle['changed_ram']==529
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=804,prior=7069),'Wrong Purslane results')
    return data


def render():
    evidence()
    out=[header('Faros and the Longsword','PRIVATE PLAYTEST').replace('FENNEL','PURSLANE'),f'''
<nav><a href="#town">Faros</a><a href="#skills">Sword commands</a>
<a href="{F.name}/battle/results.json">Sword replay</a><a href="../../docs/purslane.md">Build notes</a></nav>
<aside>Follow Katarina from Pidona to Faros, then switch to Thomas’s route and see Julian’s sword commands. Each pair shows the same moment in Snes9x with and without the indicated translation.</aside>
<h2 id="town">The war with Stanley</h2>
<p>Ask at the pub and listen to the townspeople. The last two pairs set the outcome of the war at arrival to reveal the alternate responses. <a href="{F.name}/faros/index.html">See all 41 panels and the alternate business prompt</a>.</p>''']
    def pair(paths,label):
        out.append('<section>'+''.join(pic(root,path,side+' · '+label)
                   for side,path in zip(('Before','After'),paths))+'</section>')
    for key,i,label in [('71A',0,'A brother in Stanley'),('news',0,'At the Fiery Faros'),('banter',2,'Ludwig'),
                        ('716-1',2,'After the war'),('716-2',0,'After defeat')]:
        paths=[]
        for en,side in enumerate(('base','trial')):
            shots=stage.town.u.inputs(key,en)[1]
            paths.append(F/'faros'/side/key/f't{shots[min(i,len(shots)-1)]}.png')
        pair(paths,label)
    out.append(f'''<p>The extra reading pauses reuse the last Japanese screen in this comparison. A character pose and fire animation phases can shift after dismissal.</p>
<h2 id="skills">Julian’s sword commands</h2>
<p>Brusque Slice and Artful Slash share a left edge. Watch the cursor and cost when switching commands.
<a href="{F.name}/battle/index.html">Enlarge the lists and compare all 18 appearances</a>.</p>''')
    for name,tick,label in [('39022',39043,'Open the list'),('fast',39088,'Rapid selection'),('steady',39220,'Normal selection')]:
        pair([F/'battle'/f'{name}-{tick}-{s}.png'for s in ('base','trial')],label)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
