"""Paired captures of the search for Gon and palace conversations."""
import json
from . import nigella_stage as stage
from .fennel_preview import header,pic
from .remaster import check

n=stage.n
root,F=n.ROOT,n.FINAL


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==n.a.SHA and data['sha256']==data['safety']['routing']['sha256']==n.SHA
          and data['patch']==n.IPS and data['fields']==stage.entries()and
          data['journey']==dict(ticks=19711,captures=24,panels=7,battles=3,aurums=2624)and
          data['muse']==dict(pairs=17,ticks=216945,panels=280,marks=528)and
          data['staff']==dict(visits=17,screens=57,frames=13095)and
          data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==604677
          and data['reader']==dict(branches=276,bank=74184),'Changed Nigella trial')
    return data


def render():
    evidence()
    out=[header('The search for Gon','PRIVATE PLAYTEST').replace('FENNEL','NIGELLA'),'''
<p><a href="#house">Muse’s house</a> · <a href="#palace">The rescue</a> ·
<a href="#staff">Loanne</a> · <a href="#battle">Untranslated battle labels</a> ·
<a href="verified.json">Test results</a></p>
<aside>Thomas uses the custom name Luna. Both builds start at power-on and receive the same
controller inputs through three fights and the return to Old Town. The full-party and
palace staff comparisons use separate test setups.</aside>
<h2 id="house">The missing children</h2><p>Each pair shows Anemone on the left and Nigella on the right.
<a href="../foxglove/paired/index.html">All eight voices and both party sizes</a></p>''']
    def compare(left,right,title):
        out.append('<h3>'+title+'</h3><section>'+pic(root,left,'Anemone')+pic(root,right,'Nigella')+'</section>')
    for t,label in [(146320,'Mitch is missing'),(146540,'Gon went looking for her'),(147420,'Thomas offers help'),
                    (148080,'Mitch returns'),(149840,'A warning at the entrance'),(147640,'No space for Charl · assisted')]:
        path=F/'muse'/('full1'if t==147640 else 'walk')
        compare(path/f'base/t{t}.png',path/f'trial/t{t}.png',label)
    def frames(items):
        out.append('<section>'+''.join(pic(root,F/f'journey/trial/t{t}.png',title)for t,title in items)+'</section>')
    out.append('''<h2 id="palace">The Archfiend Palace</h2>
<p>The previous <a href="../anemone/index.html">eight-speaker check</a> used a substitute actor.
Here Thomas reaches Gon in his own room. All 24 captures on this leg match Anemone.
The images below show Nigella.</p>''')
    frames([(151515,'Inside the palace'),(159148,'Dash to the east balcony'),
            (159646,'Gon asks about Mitch'),(159826,'Thomas answers'),
            (160006,'Gon breaks down'),(160186,'Thomas reassures him'),
            (160681,'Back across the gap'),(167943,'Return to the gate'),
            (168850,'Charl · 1 of 3'),(169030,'Charl · 2 of 3'),
            (169210,'Charl · 3 of 3'),(169771,'Old Town · Thomas alone · 2,624 aurums')])
    out.append('''<h2 id="staff">Loanne palace</h2>
<p>The longer reply takes two more button presses. The speaker uses the leader’s current name.
<a href="../orchid/staff/paired/index.html">All staff comparisons</a></p>''')
    for key,t,title in [('salute',135615,'On duty'),('rest',136395,'Taking a break'),('lady',137830,'Julian'),
                        ('first',137560,'A question'),('second',137940,'Choosing the second answer'),
                        ('third',138060,'The response')]:
        compare(n.s.FINAL/f'control/{key}/t{t}.png',F/f'staff/trial/{key}/t{t}.png',title)
    out.append('''<h2 id="battle">Still in Japanese</h2>
<p>The dungeon run exposed two enemy targets, Charl’s name and a spear command. The
battle graphics are unchanged in this build.</p>''')
    frames([(154060,'Target · かまいたち'),(154126,'Charl · シャール and エイミング'),
            (157430,'Target · 鬼火'),(162292,'Command selected on the return trip')])
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
