"""Native before and after images of Thomas's audience and the walk back to Old Town."""
import json
from . import flax_stage as stage, firefly_run as run
from .fennel_preview import header,pic
from .remaster import check

u=stage.u
root,F=u.ROOT,u.FINAL


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.l.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['cold']==dict(frames=169771,screens=60,cross=39422)
          and data['thomas']==dict(pairs=4,frames=42332,panels=132)
          and data['town']==dict(pairs=6,ticks=37674,panels=10,marks=272)
          and data['craft']==dict(pairs=25,ticks=50111,panels=77,marks=531)
          and data['visitors']==dict(visits=13,frames=74659,panels=76)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213
          and data['reader']==dict(branches=276,bank=74184),'Changed Flax results')
    return data


def render():
    evidence()
    out=[header('Thomas meets Muse','PRIVATE PLAYTEST').replace('FENNEL','FLAX'),f'''
<aside>35 more Steam records across 13 additional field scripts. The gallery follows Thomas,
renamed Luna at character creation. Select any image to open the emulator capture.</aside>
<nav><a href="#story">Story</a><a href="#names">Name widths</a><a href="#return">Gon’s rescue</a>
<a href="{F.name}/town/index.html">Seven residents</a><a href="{F.name}/workshop/index.html">Workshop and guest room</a>
<a href="verified.json">Test results</a></nav>
<h2 id="story">At the front door</h2>
<p>Lavatera and Flax share the same entrance. Follow the conversation by scene.
Steam divides some replies differently, so a page can appear twice. Four extra
button presses leave room for all the words. Both recordings reach the interruption at the same time.</p>''']
    a,b=(run.inputs(en)[1]for en in (False,True))
    ref=(0,1,1,2,3,4,5,6,7,7,8,9,10,11,11,12,13,13,14,15,16,17,18,19,20,21,21,22,23,24,25,26,27,28)
    now=(*range(20),*range(19,33))
    check(len(ref)==len(now)and set(ref)==set(range(29))and set(now)==set(range(33)),'Missing page')
    titles={6:'A fairy tale',11:'Introductions',22:'The children return',28:'News from Loanne'}
    for i,j in zip(ref,now):
        if j in titles:
            out.append(f'<h2>{titles[j]}</h2>')
        out.append('<section>'+pic(root,F/f'thomas/Luna/base/t{a[i]}.png',f'Lavatera · {i+1} of 29')
                   +pic(root,F/f'return/t{b[j]}.png',f'Flax · {j+1} of 33')+'</section>')
    out.append('''<h2 id="names">A name that fits</h2>
<p>The first example uses the name entered on the power-on walk. The others
substitute only the name in memory at the entrance. Each case checks all 33 panels.</p>''')
    for key,label in [('Luna','Luna'),('stock','Thomas'),('I','I'),('WWWWWWWW','Eight wide letters')]:
        out.append('<section>'+''.join(pic(root,F/f'thomas/{key}/trial/t{b[j]}.png',label+where)
                   for j,where in [(1,' · At the door'),(13,' · With Muse')])+'</section>')
    out.append('''<h2 id="return">Three fights and the walk home</h2>
<p>These are consecutive stops on the same power-on journey. The second enemy met the group
34 frames later than on the old walk. Waiting at the stairs and turning earlier in the hall avoided
an extra fight. Replaying each route from its own entrance checkpoint on both cartridges reproduced
the same outcome. Some battle labels and the next workshop assignment still appear in Japanese.</p><section>''')
    for t in (151515,154126,156125,159148,159646,160186,162292,164836,165251,167943,168850,169030,169210,169771):
        out.append(pic(root,F/f'return/t{t}.png',f'Flax · {t:,}'))
    return ''.join(out)+'</section></main></html>'


if __name__=='__main__':
    for key,module in [('town',stage.foxglove_town_check),('workshop',stage.foxglove_craft_check)]:
        folder=F/key
        (folder/'index.html').write_text(module.gallery(folder))
    (root/'index.html').write_text(render())
