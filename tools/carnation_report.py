"""Sarah's choice, the way to the harbor and two battle calls."""
import json
from . import carnation_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    d=json.loads((root/'verified.json').read_text())
    b=d['battle']
    check(d['parent']==u.parent.SHA and d['sha256']==d['safety']['routing']['sha256']==b['trial']==u.SHA
          and d['patch']==u.IPS and d['fields']==stage.entries()
          and d['streets']==dict(pairs=7,ticks=34168,panels=9,marks=106)
          and d['table']==dict(names=5,screens=125,frames=24590)
          and b==json.loads((F/'battle/results.json').read_text())
          and b['field']==dict(frames=169771,residual=1391,camp=2068,cpu=7)
          and b['battle']['visible']==260 and b['battle']['turns']==8 and len(b['calls'])==29
          and d['safety']['saves']['reloads']==27 and d['safety']['routing']['probes']==670213,
          'Changed Carnation results')
    return d


def render():
    evidence()
    out=[header('Sarah wants to see Pidona','PRIVATE PLAYTEST').replace('FENNEL','CARNATION'),f'''
<aside>Compare the argument at the pub, four residents in Pidona and the battle announcements
on the search for Gon. Select any image to see it at its original size.</aside>
<nav><a href="#sarah">Sarah</a><a href="#streets">Pidona</a><a href="#battle">Battles</a>
<a href="verified.json">Results</a><a href="../../docs/carnation.md">Build details</a></nav>
<h2 id="sarah">Around the table</h2>
<p>As Thomas, approach Sarah at the Brewing Loanne. The player named Thomas “Luna” on this walk.
The left column comes from the earlier Flax control. The right shows the new build.
<a href="../larkspur-table/1b30d496/index.html">Follow the complete exchange and see all five name tests</a>.</p>''']
    def pair(a,b,title):
        out.append('<h3>'+title+'</h3><section>'+pic(root,a,'Before')+pic(root,b,'Carnation')+'</section>')
    v=stage.table.u
    for a,b,title in [(0,0,'A visit to Pidona'),(2,2,'Ellen objects'),(5,5,'The wider world'),
                      (7,9,'Ellen’s warning'),(13,15,'Sarah hesitates'),(13,16,'The next thought'),
                      (16,23,'A thank-you'),(17,24,'A new party member')]:
        def tick(en,i):
            tape,frames=v.plan(en)
            return (*frames,len(tape))[i]
        pair(stage.table.ROOT/f'Luna/control/t{tick(False,a)}.png',F/f'table/Luna/t{tick(True,b)}.png',title)
    out.append(f'''<h2 id="streets">Directions and rumors</h2>
<p>The first four residents use the original walk from the ferry. The last example changes the
story stage to hear a later reply. <a href="{F.name}/streets/index.html">See all three later routes</a>.</p>''')
    for key,t,label in [('535',27392,'Town directions'),('536',27268,'Ludwig'),('537',27350,'The palace'),
                        ('539',27102,'The Divine Order'),('535-late',27272,'Later · At the port')]:
        p=F/'streets'/key
        pair(p/f'base/t{t}.png',p/f'trial/t{t}.png',label)
    out.append(f'''<h2 id="battle">Archfiend Palace</h2><p>Both cartridges include the new dialogue.
The speech bubbles appear eight times in three battles. <a href="{F.name}/battle/index.html">See every turn enlarged</a>.</p>''')
    for t,name in [(154460,'Id Break!'),(154760,'Aim!')]:
        pair(F/f'battle/{t}-control.png',F/f'battle/{t}-trial.png',name)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
