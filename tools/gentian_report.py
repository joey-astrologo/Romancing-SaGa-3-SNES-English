"""Compare the private smiths and acquisition menu."""
import json
from . import gentian_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['sha256']==u.SHA==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==stage.entries()and data['parent']==u.parent.SHA
          and data['trade']==dict(control=u.r.sha(u.build('trade')),trial=u.SHA,rows=[187,73])
          and data['smiths']==dict(pairs=36,ticks=192540,panels=264,marks=688,restored=11494,scripts=4,records=12)
          and data['saved']['frames']==11735 and data['saved']['screens']==7
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=1995,prior=7069),'Wrong Gentian results')
    return data


def render():
    evidence()
    out=[header('The four smiths and the business menu','PRIVATE PLAYTEST').replace('FENNEL','GENTIAN'),f'''
<nav><a href="#smiths">The workshop</a><a href="#trade">Business</a>
<a href="../../docs/gentian.md">Build notes</a></nav>
<aside>Each pair shows the same moment with one translation enabled. The four workshop recruits have their own stories about the theft of the Matriarch’s Spear.</aside>
<h2 id="smiths">Returning to Pidona</h2>
<p>Katarina can speak with each smith. A separate test sets the recruitment flag to see every hero’s appeal. <a href="{F.name}/smiths/index.html">See all four conversations</a> or <a href="{F.name}/smiths/index.html#roles">compare the eight voices</a>.</p>''']
    def pair(paths,label):
        out.append('<h3>'+label+'</h3><section>'+''.join(pic(root,p,side)
                   for side,p in zip(('Before','After'),paths))+'</section>')
    for n,place in u.town.TOWNS.items():
        t=stage.town.u.inputs(n)[1][1]
        pair([F/'smiths'/side/f'{n:03X}/walk/t{t}.png'for side in ('base','trial')],place)
    for i,label in ((2,'Katarina’s request'),(5,'The smith’s answer'),(6,'Choosing an assignment')):
        t=stage.town.u.inputs(0x2e,6)[1][i]
        pair([F/'smiths'/side/f'02E/hire6/t{t}.png'for side in ('base','trial')],label)
    out.append('<p>The Stanley recruit also passed a fresh save and reload. The original and translated conversations produced identical save files.</p>')
    out.append(f'''<h2 id="trade">Pidona’s three choices</h2>
<p>The longer third option gets one tile from the shorter first option. The highlight follows the whole label. The assisted Mesen replay uses Julian and stops after the first contribution. <a href="{F.name}/trade/index.html">See the wrap, cancel and bid checks</a>.</p>''')
    for key,label in [('board','See Info'),('buy','Buy Business'),('partners','Partners &amp; More'),('back','Cancel from the submenu')]:
        pair([F/'trade/loop'/s/(key+'.png')for s in ('base','trial')],label)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
