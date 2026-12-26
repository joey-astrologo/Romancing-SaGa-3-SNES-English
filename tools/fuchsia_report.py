"""The Zestful Zweig, the door to Muse's home and Monika's role in the forest."""
import json
from . import fuchsia_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['streets']==dict(pairs=9,frames=38657,panels=15,marks=133)
          and data['door']==dict(pairs=12,ticks=19616,panels=22,marks=39)
          and data['monika']==dict(routes=10,frames=42935,screens=130)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Fuchsia results')
    return data


def render():
    evidence()
    out=[header('Local news in Zweig','PRIVATE PLAYTEST').replace('FENNEL','FUCHSIA'),f'''
<aside>Find Westos Forest and Kyrdlund, check the locked door in Pidona and follow Monika’s version of the
forest conversation. All comparisons use Snes9x captures.</aside>
<nav><a href="#town">Zweig</a><a href="#monika">Monika</a><a href="#door">Pidona</a>
<a href="verified.json">Verification</a><a href="../../docs/fuchsia.md">Build notes</a></nav>
<h2 id="town">Two new places on the map</h2>
<p>These walks start at power-on and branch after leaving the dock.
<a href="{F.name}/streets/index.html">See all the directions and the four pub choices</a>.</p>''']
    def pair(a,b,caption):
        out.append('<section>'+pic(root,a,'Before · '+caption)+pic(root,b,'Fuchsia · '+caption)+'</section>')
    for key,t0,caption in [('animals',29307,'Strange creatures'),('inventor',29464,'An inventor'),
                            ('village',29089,'The village'),('pride',29272,'Local pride'),('news',29474,'The Zestful Zweig'),
                            ('news',29741,'The bartender')]:
        path=F/'streets'
        pair(path/f'base/{key}/t{t0}.png',path/f'trial/{key}/t{t0}.png',caption)
    out.append('''<h2 id="monika">When Monika asks to leave</h2>
<p>This is an assisted visit with Monika’s role and the original palace sprites. The left cartridge is Dianthus.
<a href="../larkspur-monika/a82adffb/index.html">Review the entire conversation and compare custom names</a>.</p>''')
    for tick in [*stage.monika.u.plan('monika',True)[1][:8:2],141379,141559,141739,141919]:
        path=f'monika/stock/t{tick}.png'
        pair(stage.monika.ROOT/'control'/path,F/'monika'/path,f'Frame {tick:,}')
    out.append(f'''<h2 id="door">At Muse’s door</h2>
<p>Thomas remains on screen while the voice changes in these assisted comparisons.
<a href="{F.name}/door/index.html">Compare all eight speakers and the open door</a>.</p>''')
    for key,tick,caption in [('thomas',139810,'The question'),('thomas',140055,'Thomas'),
                             ('voice2',140055,'Mikhail'),('voice7',140055,'Monika')]:
        path=F/'door'/key
        pair(path/f'base/t{tick}.png',path/f'trial/t{tick}.png',caption)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
