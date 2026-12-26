"""Compare the private battle and acquisition menus."""
import json
from . import bergamot_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    battle=data['battle']
    check(data['sha256']==u.SHA==battle['trial']==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==[]and data['parent']==u.parent.SHA
          and data['trade']==dict(control=u.r.sha(u.build('trade')),trial=u.SHA,rows=[187,73])
          and battle['video']==1643 and battle['changed']==461 and battle['thomas']==137415
          and battle['control']==u.r.sha(u.build('battle'))and battle['probes']['seven']['exact_prior']==6
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=1307,prior=7069),'Wrong Bergamot results')
    return data


def render():
    evidence()
    out=[header('Broadsword and the business menu','PRIVATE PLAYTEST').replace('FENNEL','BERGAMOT'),f'''
<nav><a href="#battle">Godwin’s cave</a><a href="#trade">Pidona</a>
<a href="../../docs/bergamot.md">Build notes</a></nav>
<aside>Each pair shows the same moment with one change enabled. Use the links for the complete comparisons.</aside>
<h2 id="battle">Julian’s Broadsword</h2>
<p>The weapon name starts in line with Parry. The guard for Thomas’s bow now leaves all 137,415 samples of his route unchanged. <a href="{F.name}/battle/index.html">Follow the switches and the attack</a>.</p>''']
    def pair(paths,label):
        out.append('<h3>'+label+'</h3><section>'+''.join(pic(root,p,side)
                   for side,p in zip(('Before','After'),paths))+'</section>')
    for key,tick,label in [('steady',145800,'First list'),('steady',145977,'Back from Defend')]:
        pair([F/'battle'/f'{key}-{tick}-{s}.png'for s in ('base','trial')],label)
    out.append(f'''<h2 id="trade">Pidona’s three choices</h2>
<p>The longer third option gets one tile from the shorter first option. The highlight follows the whole label. The assisted Mesen replay uses Julian and stops after the first contribution. <a href="{F.name}/trade/index.html">See the wrap, cancel and bid checks</a>.</p>''')
    for key,label in [('board','See Info'),('buy','Buy Business'),('partners','Partners &amp; More'),('back','Cancel from the submenu')]:
        pair([F/'trade/loop'/s/(key+'.png')for s in ('base','trial')],label)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
