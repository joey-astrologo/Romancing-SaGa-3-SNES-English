"""Compare the Vanguard and unarmed changes in Pomelo."""
import json
from . import pomelo_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    battle=data['battle']
    check(data['sha256']==u.SHA==battle['trial']==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==stage.entries()and data['parent']==u.parent.SHA
          and data['town']==dict(pairs=26,ticks=59681,panels=29,marks=393,scripts=15,records=18)
          and battle['frames']==4615 and battle['changed']==1256 and data['thomas']==137415
          and data['later']==[66609,60] and battle['control']==u.r.sha(u.build('battle'))
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=3271,prior=7069),'Wrong Pomelo results')
    return data


def render():
    evidence()
    out=[header('Vanguard and Julian’s unarmed commands','PRIVATE PLAYTEST').replace('FENNEL','POMELO'),f'''
<nav><a href="#town">Vanguard</a><a href="#battle">Godwin’s cave</a>
<a href="../../docs/pomelo.md">Test notes</a></nav>
<h2 id="town">Vanguard</h2>
<p>We took the ferry from Pidona and checked both map discoveries and the bartender’s choices. Separate tests set story flags for the murder reports and the moving city. <a href="{F.name}/town/index.html">Visit the residents and compare alternate scenes</a>.</p>''']
    def pair(paths,label):
        out.append('<h3>'+label+'</h3><section>'+''.join(pic(root,p,side)
                   for side,p in zip(('Before','After'),paths))+'</section>')
    for key,label in [('608','The mayor'),('60A','Mahzoz'),('60C','Mount Louv'),('news','Ordering at the bar'),
                      ('603','After the murders · assisted'),('60D','Vanguard in motion · assisted')]:
        t=stage.town.u.inputs(key,True)[2][0]
        pair([F/'town'/s/key/f't{t}.png'for s in ('base','trial')],label)
    out.append(f'''<h2 id="battle">Punch and Eye Gouge</h2>
<p>Julian can switch from his sword to the unarmed list and back. We checked the two rows through the sliding window, both cancellations and rapid inputs. <a href="{F.name}/battle/index.html">See the close-ups and both attacks</a>.</p>''')
    for key,t,label in [('entry',145699,'First list'),('steady',146277,'Switch from the sword'),
                        ('steady',146579,'Cancel Defend'),('quick',146311,'Cancel Flee')]:
        pair([F/'battle'/f'{key}-{t}-{side}.png'for side in ('base','trial')],label)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
