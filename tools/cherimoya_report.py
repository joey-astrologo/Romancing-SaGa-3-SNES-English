"""Compare the reunions and opening business board."""
import json
from . import cherimoya_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    titles=data['trade']
    check(data['sha256']==u.SHA==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==stage.entries()and data['parent']==u.parent.SHA
          and titles==dict(control=u.r.sha(u.build('trade')),image=u.SHA,settings=14,
                           combinations=28,loop=67,states=9,gaps=titles['gaps'])
          and len(titles['gaps'])==19 and data['ship']==dict(visits=10,frames=9876,screens=30)
          and data['standalone']['panels']==20
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=2878,prior=7069),'Wrong Cherimoya results')
    return data


def render():
    evidence()
    out=[header('Reunion at sea and company names','PRIVATE PLAYTEST').replace('FENNEL','CHERIMOYA'),f'''
<nav><a href="#ship">At sea</a><a href="#trade">Business</a>
<a href="../../docs/cherimoya.md">Build notes</a></nav>
<h2 id="ship">Two ways back to the party</h2>
<p>Julian heads to the captain’s cabin. Monika meets Julian on the lower deck. Each conversation keeps the original 130 frames of rumbling. The same button presses work in both versions. <a href="../larkspur-storm/{u.ship.FINAL.name}/index.html">Compare player names and the return to play</a>.</p>''']
    def pair(paths,label,sides=('Before','After')):
        out.append('<h3>'+label+'</h3><section>'+''.join(pic(root,p,side)
                   for side,p in zip(sides,paths))+'</section>')
    for lead in ('julian','monika'):
        _,shots=stage.ship.u.plan(lead,'stock')
        for tick,when in zip(shots,('The warning','Waiting for a button')):
            pair([p/lead/'stock'/f't{tick}.png'for p in (u.ship.FINAL/'control',F/'ship')],lead.title()+' · '+when)
    out.append(f'''<h2 id="trade">Julian’s company</h2>
<p>The heading uses the player’s name and the saved company setting. The president’s question uses the name alone. The account labels and setup menu still need translation. <a href="{F.name}/trade/index.html">Check all 14 titles, 19 names and the first contribution</a>.</p>''')
    pair([F/'trade/bid'/tag/'board.png'for tag in ('before','after')],'The opening board')
    pair([F/'trade/names'/k/'board.png'for k in ('extra','wide')],'Custom names',('JulianA','Eight W’s'))
    pair([F/'trade/selected'/nm/'05/board.png'for nm in ('Julian','WWWWWWWW')],'Longest ending · Conglomerate',('Default','Eight W’s'))
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
