"""Compare the rescue and the guard's two replies on Violet."""
import json
from . import violet_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['gate']==dict(pairs=8,ticks=36624,marks=134,panels=8)
          and data['rescue']==dict(routes=10,frames=18117,screens=50)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Violet results')
    return data


def render():
    evidence()
    out=[header('You came for me!','PRIVATE PLAYTEST').replace('FENNEL','VIOLET'),'''
<aside>Find Monika in the caves, follow two conversations with Godwin and hear about the tournament in Zweig. All pictures are Snes9x captures.</aside>
<nav><a href="#rescue">Rescue</a><a href="#boss">Godwin</a><a href="#gate">Zweig</a>
<a href="verified.json">Verification</a><a href="../../docs/violet.md">Build notes</a></nav>
<h2 id="rescue">Julian finds Monika</h2>
<p>The first visit uses controller input from a cave checkpoint. Steam fits this exchange into two windows. The original needs three. Recruitment begins at the same time.</p>''']
    def pair(a,b,caption):
        out.append('<section>'+pic(root,a,'Before · '+caption)+pic(root,b,'Violet · '+caption)+'</section>')
    def cave(route,name,tick,caption):
        path=f'{route}/{name}/t{tick}.png'
        pair(stage.rescue.ROOT/'control'/path,F/'rescue'/path,caption)
    for tick in (143360,143720,143995):
        cave('rescue','stock',tick,f'Frame {tick:,}')
    out.append('<h3>The live name</h3><p>These tests replace the name in the same checkpoint. Compare the exclamation mark and the second line.</p>')
    for name,label in [('typed','Typed Julian'),('Luna','Luna'),('I','I'),('WWWWWWWW','Eight W’s')]:
        cave('rescue',name,143360,label)
    out.append('''<h2 id="boss">Confronting Godwin</h2>
<p>Assisted visits move a blocking flame two tiles in test memory. The Monika and paired visits use role flags with Julian’s original sprite. The cartridge retains the fight on the stairs.</p>''')
    for route,caption in [('julian','Julian'),('monika_pair','Monika and Julian')]:
        for tick in stage.rescue.u.plan(route)[1]:
            cave(route,'stock',tick,caption+f' · {tick:,}')
    out.append(f'''<h2 id="gate">At the castle in Zweig</h2>
<p>The four-page explanation uses Steam’s wording. The other conversation uses Monika’s role flag in a test outside the castle. The registration menu and tournament bracket remain Japanese.
<a href="{F.name}/gate/index.html">See the full comparison and the unchanged draw</a>.</p>''')
    for key,tick in [('help',30280),('help',30680),('monika',30440),('monika',30554)]:
        pair(F/f'gate/base/{key}/t{tick}.png',F/f'gate/trial/{key}/t{tick}.png',f'Frame {tick:,}')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
