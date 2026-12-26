"""Private before and after gallery for Daisy."""
import json
from . import daisy_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['chests']==dict(pairs=60,ticks=61680,panels=120,marks=504,full=24,capped=10,accepted=26)
          and data['palace']==dict(routes=14,frames=47057,screens=76)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Daisy results')
    return data


def render():
    evidence()
    out=[header('Back to Loanne','PRIVATE PLAYTEST').replace('FENNEL','DAISY'),'''
<aside>Return to the throne room with Monika or bring the Minstrel along. Then compare how the eight heroes react to the three treasures in Muse’s dream. All images are Snes9x captures.</aside>
<nav><a href="#pair">Julian and Monika</a><a href="#trio">With the Minstrel</a>
<a href="#names">Live names</a><a href="#rewards">Treasure</a>
<a href="verified.json">Verification</a><a href="../../docs/daisy.md">Build notes</a></nav>
<h2 id="pair">Julian and Monika</h2>
<p>Both routes begin at the cave checkpoint and use only the controller. The English keeps the pauses from Steam. A Japanese panel appears more than once where it covers several English pages.</p>''']
    def pair(a,b,caption):
        out.append('<section>'+pic(root,a,'Before · '+caption)+pic(root,b,'Daisy · '+caption)+'</section>')
    def palace(route,name,tick,caption):
        old=max(x for x in stage.palace.u.plan(route,False)[1]if x<=tick)
        pair(stage.palace.ROOT/f'control/{route}/{name}/t{old}.png',
             F/f'palace/{route}/{name}/t{tick}.png',caption)
    for route in ('pair','trio'):
        if route=='trio':
            out.append('<h2 id="trio">With the Minstrel</h2>')
        for tick in stage.palace.u.plan(route)[1]:
            palace(route,'stock',tick,f'Frame {tick:,}')
    out.append('<h2 id="names">Live names</h2><p>Here we change the player name in a checkpoint. The Monika cases also use assisted story roles.</p>')
    for route,tick in [('pair',146400),('monika',150793)]:
        for name in ['Luna','WWWWWWWW']:
            palace(route,name,tick,name)
    out.append(f'''<h2 id="rewards">Treasure in the dream</h2>
<p>The same chest can award a Tapir’s Teardrop, Dream Gem or Silver Glove. These assisted tests keep Thomas on screen while the voice, chest and inventory conditions vary.
<a href="{F.name}/chests/index.html">Compare each speaker and award</a>.</p>''')
    for key,label in [('awardbf0','Silver Glove'),('awardbf6','Katarina'),('full0-0','Full bag · Teardrop'),
                      ('full7-1','Full bag · Gem'),('fullbf5','Full bag · Glove'),('capbf1','99 Silver Gloves')]:
        p=F/'chests'/key
        pair(p/'base/t140360.png',p/'trial/t140360.png',label)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
