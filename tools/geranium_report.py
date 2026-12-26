"""Private gallery of the Geranium cave and dream additions."""
import json
from . import geranium_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['chest']==dict(pairs=24,ticks=24672,panels=36,marks=107,refusals=5,
                                  fireplace=['thomas-0','mikhail-0','stack'])
          and data['cave']==dict(routes=7,frames=15582,screens=48)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Geranium results')
    return data


def render():
    evidence()
    out=[header('A song in the dark','PRIVATE PLAYTEST').replace('FENNEL','GERANIUM'),f'''
<aside>Julian finds the bard in Godwin’s cave. In Pidona, the party opens two kinds of treasure chest in Muse’s dream. These Snes9x captures include assisted visits.</aside>
<nav><a href="#bard">The bard</a><a href="#chest">Treasure</a>
<a href="verified.json">Verification</a><a href="../../docs/geranium.md">Build notes</a></nav>
<h2 id="bard">Care for a tune?</h2>
<p>Follow Julian from a cave checkpoint. The comparisons on the left use the earlier Monika trial.
The two longer introductions each take one more press. The selected song begins at the same time on both sides.
The first lines of the songs still need translation.</p>''']
    def pair(a,b,caption):
        out.append('<section>'+pic(root,a,'Before · '+caption)+pic(root,b,'Geranium · '+caption)+'</section>')
    for route,caption in [('exit','Before finding Monika'),('julian','Julian'),('monika','Monika'),('both','Together')]:
        if route=='monika':
            out.append('<h3>Assisted roles</h3><p>These branches change the story flags for Monika and for both characters. The sprites stay in their earlier positions.</p>')
        ticks=stage.cave.u.plan(route,True)[1]
        before=stage.cave.u.plan(route,False)[1]
        for tick in ticks:
            old=tick if tick in before else max(n for n in before if n<tick)
            tail=f'{route}/t{tick}.png'
            pair(stage.cave.ROOT/f'control/{route}/t{old}.png',F/'cave'/tail,caption+f' · {tick:,}')
    out.append(f'''<h2 id="chest">Treasure in a dream</h2>
<p>Thomas reaches the dream room through a redirected door. Changing the speaker and the chest stage lets us compare the English voices. The successful awards, item stacks and five refusals match. Three final images differ in the fireplace animation.</p>
<p><a href="{F.name}/chest/index.html">See all eight voices, the Silver Glove and the full bag tests</a></p>''')
    for key,caption in [('julian-0','Julian'),('thomas-1','Thomas'),('khalid-0','Khalid'),('monica-1','Monika')]:
        d=F/'chest'/key
        pair(d/'base/t140360.png',d/'trial/t140360.png',caption)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
