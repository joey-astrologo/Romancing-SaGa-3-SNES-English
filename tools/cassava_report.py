"""Compare the private Wilmington and escort routes."""
import json
from . import cassava_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['sha256']==u.SHA==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==stage.entries()and data['parent']==u.parent.SHA
          and data['town']==dict(pairs=18,ticks=58218,panels=57,marks=587,scripts=8,records=18)
          and data['ship']==dict(visits=6,frames=33379,screens=35)
          and data['standalone']['panels']==22
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=2781,prior=7069),'Wrong Cassava results')
    return data


def render():
    evidence()
    out=[header('Wilmington and the voyage to Zweig','PRIVATE PLAYTEST').replace('FENNEL','CASSAVA'),f'''
<nav><a href="#town">Wilmington</a><a href="#ship">Julian and Monika</a>
<a href="../../docs/cassava.md">Build notes</a></nav>
<aside>Katarina takes the ferry from Pidona. Julian accepts an assignment at the palace and sets sail with Monika. Each pair shows a frame before and after the indicated translation.</aside>
<h2 id="town">Fullbright’s offers</h2>
<p>The first visits to the residents use ordinary play from power-on. The office is locked on this route. Separate tests set business progress at the door for the other conversations.
<a href="{F.name}/town/index.html">See the townspeople, recruitment and both outcomes for each proposal</a>.</p>''']
    def pair(paths,label):
        out.append('<h3>'+label+'</h3><section>'+''.join(pic(root,p,side)
                   for side,p in zip(('Before','After'),paths))+'</section>')
    for key,i,label in [('72C',0,'Fullbright’s reputation'),('72F',0,'An agent in town'),('hire',0,'Inside the office'),
                        ('dophore',2,'The Dophore Group'),('league',2,'The Abyss League')]:
        ref=stage.town.u.inputs(key,True)[2][i]
        paths=[]
        for en,side in enumerate(('base','trial')):
            shots=stage.town.u.inputs(key,en)[2]
            frame=min(shots,key=lambda x:abs(x-ref))
            paths.append(F/'town'/side/key/f't{frame}.png')
        pair(paths,label)
    out.append('''<h2 id="ship">A farewell shared by two routes</h2>
<p>Both routes show the full farewell, including Monika’s smaller original window. Julian’s name stays live in the captain’s quarters. <a href="../larkspur-guardian/c470f25f/index.html">Compare all name tests and the route to the hold</a>.</p>''')
    for key,tick,label in [('stock',149352,'The assignment'),('stock',149902,'Julian’s route'),
                           ('farewell',159580,'Monika’s route'),('stock',154930,'Default Julian'),
                           ('WWWWWWWW',154930,'Eight W’s'),('stock',158260,'The hold')]:
        file=f't{tick}.png'
        pair([u.ship.FINAL/'control'/key/file,F/'ship'/key/file],label)
    out.append('<p>A rapid tap can arrive two ticks before the longer English farewell finishes drawing. The next press works, with the same destination, money and random cursor.</p>')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
