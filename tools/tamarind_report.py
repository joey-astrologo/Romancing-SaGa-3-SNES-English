"""Private highlights from the verified Tamarind replays."""
import json
from . import tamarind_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['sha256']==u.SHA==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==stage.entries()and data['parent']==u.parent.SHA
          and data['town']==dict(pairs=25,ticks=66097,panels=27,marks=306,scripts=12,records=16)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=1110,prior=7069),'Wrong Tamarind results')
    return data


def render():
    evidence()
    out=[header('Stanley and the war with Faros','PRIVATE PLAYTEST').replace('FENNEL','TAMARIND'),f'''
<nav><a href="{F.name}/stanley/index.html">All visits</a><a href="../../docs/tamarind.md">Build notes</a></nav>
<aside>Follow Katarina from Faros to Stanley. Each pair shows the same encounter with and without the new Steam dialogue in Snes9x.</aside>
<h2 id="town">Stanley’s side of the war</h2>
<p>The road from Faros opens up a new pub and six conversations in town. The last three examples use assisted story flags. <a href="{F.name}/stanley/index.html">Compare the alternate responses and map discoveries</a>.</p>''']
    def pair(paths,label):
        out.append('<section>'+''.join(pic(root,path,side+' · '+label)
                   for side,path in zip(('Before','After'),paths))+'</section>')
    for key,i,label in [('024',0,'The accusation'),('028',0,'A sister in Faros'),('029',1,'Trouble in town'),('banter',1,'The Stanley Ovation'),
                        ('temple',0,'Temple Ruins'),('024-2',0,'Victory'),('02F-1',0,'Defeat')]:
        paths=[]
        for en,side in enumerate(('base','trial')):
            shots=stage.town.u.inputs(key,en)[2]
            paths.append(F/'stanley'/side/key/f't{shots[min(i,len(shots)-1)]}.png')
        pair(paths,label)
    out.append(f'''<p>One extra pause in a house leaves the fireplace 14 pixels out of phase. The map discoveries still happen on the original game ticks.</p>
<p>The final three examples set the story state at a checkpoint. <a href="{F.name}/stanley/index.html">See the full route and branches</a>.</p>''')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
