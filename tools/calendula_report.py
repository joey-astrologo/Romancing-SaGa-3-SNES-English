"""Compare workshop orders, enemy targets and Charl's panel on the private image."""
import json
from . import calendula_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    b=data['battle']
    check(data['parent']==u.f.SHA and data['sha256']==data['safety']['routing']['sha256']==b['trial']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['orders']==dict(pairs=9,ticks=41248,panels=16,marks=80)
          and b==json.loads((F/'battle/results.json').read_text())
          and b['route']==dict(fields=169771,workspace=15732,cpu=dict(count=6,active=[]))
          and b['battles']['visible']==314 and b['undo']['visible']==481
          and b['recruit']==dict(cases=2,matches=0,clock_offsets=[40,46])
          and sum(b[k]['cases']for k in ('names','recruit','primary','back','aliases','alt'))==111
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Calendula results')
    return data


def render():
    evidence()
    out=[header('A job for the artisan','PRIVATE PLAYTEST').replace('FENNEL','CALENDULA'),f'''
<aside>Six new Steam records across four field scripts. The rescue route also gains two enemy names,
Charl’s header and his Aim command. Open any image for the original emulator frame.</aside>
<nav><a href="#workshop">Workshop</a><a href="#battle">Archfiend Palace</a>
<a href="verified.json">Tests</a><a href="../../docs/calendula.md">Build notes</a></nav>
<h2 id="workshop">Weapons or armor</h2>
<p>Both images include the battle changes. The English menu opens on the same frame.
We replayed the ordinary visit and used the recruitment flag and workshop counts to check all four outcomes,
including slower button presses. <a href="{F.name}/orders/index.html">Review all cases</a>.</p>''']
    for key,t,title in [('weapon',29497,'The choice'),('weapon',29642,'Weapons'),('armor',29642,'Armor'),
                        ('weapons-full',29642,'Weapons full'),('armor-full',29642,'Armor full')]:
        out.append('<h3>'+title+'</h3><section>'+''.join(pic(root,F/f'orders/{key}/{side}/t{t}.png',label)
                   for side,label in [('base','Before'),('trial','Calendula')])+'</section>')
    out.append(f'''<h2 id="battle">Charl joins the search for Gon</h2>
<p>These captures come from two power-on walks with the workshop changes installed.
The narrower Firespit box preserves the tip of the flame. Only the labels change in 314 of the 11,290 frames
we compared across the three fights. <a href="{F.name}/battle/index.html">Zoom in and check the two returns from Defend</a>.</p>''')
    for t,title in [(154060,'Kamaitachi'),(154126,'Charl and Aim'),(161178,'Firespit'),(162490,'The later encounter')]:
        out.append('<h3>'+title+'</h3><section>'+''.join(pic(root,F/f'battle/{t}-{side}.png',label)
                   for side,label in [('base','Before'),('trial','Calendula')])+'</section>')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
