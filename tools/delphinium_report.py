"""Loanne travel plans, a port clue and the route to Lance."""
import json
from . import delphinium_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['town']==dict(pairs=6,frames=44307,panels=7,marks=65,grant=41460)
          and data['lance']==dict(routes=15,frames=19590,screens=105)
          and data['cross']==dict(routes=21,frames=30826,screens=161)
          and data['pub']==dict(pairs=7,ticks=32706,panels=13,marks=87)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Delphinium results')
    return data


def render():
    evidence()
    out=[header('Who’s coming to Lance?','PRIVATE PLAYTEST').replace('FENNEL','DELPHINIUM'),f'''
<aside>Compare the new dialogue in 12 field scripts. Follow the two invitations, hear Pidona’s specialties
and find Lance on the world map. Open a picture to see the native frame.</aside>
<nav><a href="#lance">Sarah and Khalid</a><a href="#plans">Thomas and Ellen</a><a href="#pub">Pidona</a>
<a href="#town">Yarmouth</a><a href="verified.json">Verification</a><a href="../../docs/delphinium.md">Build notes</a></nav>
<h2 id="lance">Khalid speaks to Sarah first</h2>
<p>Both sisters can join him. The Japanese images here are from the Flax control. The final “Definitely!”
gets a separate page in English. <a href="../larkspur-lance/{stage.lance.ROOT.name}/index.html">See all three outcomes
and compare narrow and wide custom names</a>.</p>''']
    def pair(a,b,caption):
        out.append('<section>'+pic(root,a,'Before · '+caption)+pic(root,b,'Delphinium · '+caption)+'</section>')
    for case,t in [('accept',77338),('accept',77488),('accept',77670),('cancel',77760),
                   ('decline',77820),('accept',78120),('accept',78570),('accept',78900)]:
        path=f'stock/{case}/t{t}.png'
        pair(stage.lance.ROOT/'control'/path,F/'lance'/path,f'Frame {t:,}')
    out.append('''<h2 id="plans">Thomas, Khalid and Ellen</h2>
<p>The left side uses Carnation. Luna is Thomas’s name on the controller route. The English keeps the
other speaker’s most recent words visible.</p>''')
    for case,caption,indices in [('khalid','Thomas invites Khalid',[0,2]),('thomas','Khalid invites Thomas',[0,2,4]),
                                 ('accept','Ellen decides',[2,4,5]),('decline','Farewell',[3])]:
        name=stage.cross.u.NATURAL[case]
        shots=stage.cross.u.plan(case)[-1]
        for i in indices:
            path=f'{case}/{name}/t{shots[i]}.png'
            pair(stage.cross.ROOT/'control'/path,F/'cross'/path,caption)
    out.append(f'''<h2 id="pub">Pidona’s specialties</h2>
<p>The first passage keeps Steam’s unusual greeting. B still selects Banter.
<a href="{F.name}/pub/index.html">See the bartender, the ferry and an assisted Maximus clue</a>.</p>''')
    for t in [27745,27793,27960,28142]:
        path=F/'pub/banter'
        pair(path/f'base/t{t}.png',path/f'trial/t{t}.png',f'Frame {t:,}')
    out.append(f'''<h2 id="town">A return to Yarmouth</h2>
<p>Walking up to the bed triggers the child’s reply. The second trader unlocks Lance on the same frame
in both cartridges. <a href="{F.name}/yarmouth/index.html">See both pages and the later replies</a>.</p>''')
    for key,t in [('bed',40614),('merchant',41530),('trade',41742)]:
        path=F/'yarmouth'
        pair(path/f'base/{key}/t{t}.png',path/f'trial/{key}/t{t}.png',f'Frame {t:,}')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
