"""Local English and Japanese comparisons for the two ports."""
import json
from . import acacia_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['town']==dict(pairs=15,ticks=40161,panels=21,marks=447,scripts=11,records=14)
          and data['family']==dict(pairs=5,ticks=33436,panels=6,marks=171,scripts=4,records=4)
          and data['buyer']==dict(pairs=27,ticks=92154,marks=124,panels=199,offers=76)
          and data['taps']==dict(pairs=52,first=[30008,30013],repeat=[30605,30611],accept_after_highlight=1)
          and data['earlier']==dict(pairs=93,frames=257128,pictures=386)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Acacia results')
    return data


def render():
    evidence()
    out=[header('The Rzhyev family and a buyer in Zweig','PRIVATE PLAYTEST').replace('FENNEL','ACACIA'),f'''
<nav><a href="#town">The rumor</a><a href="#family">House Rzhyev</a>
<a href="#buyer">Trading animals</a><a href="#timing">Controls</a><a href="#names">Names</a>
<a href="verified.json">Verification</a><a href="../../docs/acacia.md">Build notes</a></nav>
<aside>Follow Katarina on two ferry trips from Pidona. Each Snes9x pair keeps the other translations active. You can click either screen to enlarge it.</aside>
<h2 id="town">The missing daughter</h2>
<p>Start with a rumor in the pub. Back on the street, the wider window keeps the heir’s story in view. <a href="{F.name}/town/index.html">See all 21 panels and the alternate business prompt</a>.</p>''']
    def pair(paths,label,labels=('Before','After')):
        out.append('<section>'+''.join(pic(root,path,side+' · '+label)
                   for side,path in zip(labels,paths))+'</section>')
    def show(section,key,label,mod,i=0):
        paths=[]
        for en,side in enumerate(('base','trial')):
            shots=mod.u.inputs(key,en)[2]
            paths.append(F/section/side/key/f't{shots[min(i,len(shots)-1)]}.png')
        pair(paths,label)
    for key,i,label in [('news',0,'At the counter'),('news',1,'The rumor'),('news',2,'The reply'),
                        ('707',0,'The Rzhyev heir')]:
        show('town',key,label,stage.town,i)
    out.append(f'''<h2 id="family">At the family home</h2>
<p>Hear what Alexei and his children have to say. Boris speaks for three pages. Steam’s extra pauses use the same Japanese panel for comparison.
<a href="{F.name}/family/index.html">Meet all four family members</a>.</p>''')
    for key,i,label in [('709',0,'Alexei'),('70B',0,'Vera'),('70C',1,'Boris')]:
        show('family',key,label,stage.family,i)
    out.append('''<h2 id="buyer">Would you sell it?</h2>
<p>Start with an ordinary visit to the Zestful Zweig. The other visits set the animal count or bargaining stage at the door. The game calculates every offer. The tests check the displayed price, the money received and the flag that records the sale.</p>''')
    def buyer(key,tick,label):
        pair([F/'buyer'/side/key/f't{tick}.png'for side in ('base','trial')],label)
    buyer('rumor',29540,'The first visit')
    buyer('sale',29740,'One animal · 200 aurums')
    buyer('once',30140,'Ask for more')
    buyer('once',30340,'Second offer · 300')
    out.append('<h3>Fifteen animals</h3><p>Three counteroffers raise the total to 5,625 aurums. After the sale, speaking again brings back the invitation to catch more.</p>')
    for tick,label in [(29740,'First offer · 3,000'),(30340,'4,500'),(30940,'5,250'),
                       (31540,'5,625'),(31940,'Accept'),(32340,'Talk again')]:
        buyer('count15',tick,label)
    out.append('<details><summary>Other choices and a fourth refusal</summary>')
    for key,tick,label in [('short',30140,'Fixed offer'),('hard',30140,'No immediate sale'),('no',30140,'Decline'),
                           ('quit',32140,'Bargaining ends without a payment')]:
        buyer(key,tick,label)
    out.append('''</details><h2 id="timing">When can I press A?</h2>
<p>These pairs compare the first frame with a red option. In both versions Down and B work here. A works on the next frame. The first list takes five additional frames to appear in English and the next one takes six. The 52 pairs include taps during drawing and after the menu settles.</p>''')
    for key,delay,first,label in [('sell',-3,30011,'First offer'),('repeat',-4,30609,'Counteroffer')]:
        pair([F/'buyer'/side/f'{key}-{i}'/f't{first+i}.png'for side,i in [('base',delay),('trial',2)]],label)
    out.append('''<h2 id="names">Earlier dialogue</h2>
<p>The new number reader shares code with the name reader. All 386 pictures in the palace, kitchen and guard checks match the previous lettering. These four assisted comparisons cover the default spelling, a typed copy and both length extremes.</p>''')
    for name in ('stock','Julian','I','WWWWWWWW'):
        pair([F/'names'/s/'kitchen/0'/name/'t136845.png'for s in ('base','trial')],
             'Default Julian' if name=='stock'else 'Typed '+name)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
