"""Private highlights from the verified Lily replays."""
import json
from . import lily_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((F/'battle/results.json').read_text())
    check(data['trial']==u.SHA and data['control']==u.r.sha(u.build('battle')) and
          data['ordinary_lists']==18 and data['journey']==169771,'Wrong trial')
    return data


def render():
    evidence()
    out=[header('Ryblov and the Longsword','UNRELEASED EXPERIMENT').replace('FENNEL','LILY'),f'''
<nav><a href="#town">Ryblov</a><a href="#skills">Sword commands</a>
<a href="{F.name}/battle/results.json">Sword replay</a><a href="../../docs/lily.md">Build notes</a></nav>
<aside>This preview failed the separate Katarina timing check. Follow Katarina from Pidona to Ryblov, then switch to Thomas’s route and see Julian’s sword commands. Each pair shows the same moment in Snes9x with and without the indicated translation.</aside>
<h2 id="town">A missing daughter</h2>
<p>Ask at the pub and listen to the townspeople. The heir’s story uses a wider panel so the first line remains visible. <a href="{F.name}/ryblov/index.html">See all 21 panels and the alternate business prompt</a>.</p>''']
    def pair(paths,label):
        out.append('<section>'+''.join(pic(root,path,side+' · '+label)
                   for side,path in zip(('Before','After'),paths))+'</section>')
    for key,i,label in [('707',0,'The Rzhyev heir'),('news',0,'At the counter'),('news',1,'The rumor'),
                        ('news',2,'The reply'),('704',2,'The Battle of Hamar Oasis')]:
        paths=[]
        for en,side in enumerate(('base','trial')):
            shots=stage.town.u.inputs(key,en)[2]
            paths.append(F/'ryblov'/side/key/f't{shots[min(i,len(shots)-1)]}.png')
        pair(paths,label)
    out.append(f'''<p>The extra reading pauses reuse the last Japanese screen in this comparison. Candle and fire animation phases can shift after dismissal.</p>
<h2 id="skills">Julian’s sword commands</h2>
<p>Brusque Slice and Artful Slash share a left edge. Watch the cursor and cost when switching commands.
<a href="{F.name}/battle/index.html">Enlarge the lists and compare all 18 appearances</a>.</p>''')
    for name,tick,label in [('39022',39043,'Open the list'),('fast',39088,'Rapid selection'),('steady',39220,'Normal selection')]:
        pair([F/'battle'/f'{name}-{tick}-{s}.png'for s in ('base','trial')],label)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
