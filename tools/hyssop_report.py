"""Private highlights from the verified Hyssop replays."""
import json
from . import hyssop_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['sha256']==u.SHA==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==stage.entries()and data['parent']==u.parent.SHA
          and data['ship']==dict(visits=6,frames=16330,screens=23)
          and data['standalone']['frames']==16330
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=1307,prior=7069),'Wrong Hyssop results')
    return data


def render():
    evidence()
    out=[header('Monika’s wedding voyage','PRIVATE PLAYTEST').replace('FENNEL','HYSSOP'),'''
<nav><a href="#deck">Deck</a><a href="#guard">Julian</a><a href="#hold">Cargo hold</a>
<a href="../../docs/hyssop.md">Timing and evidence</a></nav>
<aside>Each pair shows the earlier text in Purslane and the same moment in Hyssop. The ship route resumes from Monika’s checkpoint. All six routes use recorded controller inputs.</aside>''']
    def pair(key,t,label):
        a=u.ship.FINAL/'control'/key/f't{t}.png'
        b=F/'ship'/key/f't{t}.png'
        out.append('<h3>'+label+'</h3><section>'+pic(root,a,'Before')+pic(root,b,'After')+'</section>')
    out.append('''<h2 id="deck">The deck and the cabin</h2>
<p>Both attendants follow Steam. Its reference to the sea replaces a compliment to Monika in the SFC script. Both changes are marked for editing review.</p>''')
    pair('crew',165514,'Bound for Zweig')
    pair('guard',165453,'The attendant’s wish')
    pair('cabin',163435,'A view of the sea')
    out.append('''<h2 id="guard">Julian checks the crew</h2>
<p>Julian’s report stays together on four lines. This preserves the original number of button presses and keeps him close enough for a second conversation.</p>''')
    pair('hold',163875,'Report on deck')
    pair('hold',164082,'Monika starts to reply')
    pair('hold',164135,'Excuse me, Milady! · 37 ticks')
    pair('repeat',164537,'A second conversation')
    out.append('''<h2 id="hold">Something below deck</h2>
<p>The longest automatic line stays visible for about 2.25 seconds. The map change happens 12 ticks later, and control returns on the same tick. The last pair shows two lamps at different points in their animation.</p>''')
    for t,title in [(165081,'First page'),(165316,'The charter'),(165587,'The wager · 135 ticks'),
                    (165725,'Whoa! · 71 ticks'),(166441,'A noise'),(166735,'Back in the cabin')]:
        pair('hold',t,title)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
