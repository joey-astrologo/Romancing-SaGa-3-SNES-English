"""Private before and after comparisons for Periwinkle."""
import json
from . import periwinkle_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['ports']==dict(pairs=31,frames=78078,panels=53,marks=90)
          and data['rooms']==dict(routes=18,frames=28246,screens=93)
          and data['news']==dict(pairs=12,ticks=49184,panels=23,marks=111)
          and data['thresholds']==[27855,27858,27855,27856]
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Periwinkle results')
    return data


def render():
    evidence()
    out=[header('Ferry tickets and palace visits','PRIVATE PLAYTEST').replace('FENNEL','PERIWINKLE'),f'''
<aside>Travel out of Pidona, ask about the latest news and visit Monika. These are controller captures
from Snes9x. Later story conditions set up for testing are labeled below.</aside>
<nav><a href="#ferry">Ferries</a><a href="#palace">Monika</a><a href="#news">News</a>
<a href="verified.json">Verification</a><a href="../../docs/periwinkle.md">Build notes</a></nav>
<h2 id="ferry">A return ticket</h2>
<p>Each pair shares a departure from Pidona. The left cartridge has the two other changes in this build.
<a href="{F.name}/ports/index.html">Compare all seven ports, both alternate destinations and Leave</a>.</p>''']
    def pair(a,b,caption):
        out.append('<section>'+pic(root,a,'Before · '+caption)+pic(root,b,'Periwinkle · '+caption)+'</section>')
    for i,key,t,caption in [(0,'ride',28133,'Ryblov'),(2,'ride',28133,'Wilmington'),
                              (3,'ride',28133,'Yarmouth'),(4,'leave',28133,'Faros'),
                              (5,'ride',28133,'Zweig'),(6,'ride',28289,'Vanguard'),(7,'ache',28289,'Great Arch')]:
        path=f'{i}/{key}/t{t}.png'
        pair(F/'ports/base'/path,F/'ports/trial'/path,caption)
    out.append('''<h2 id="palace">Julian at Monika’s door</h2>
<p>The first two conversations are ordinary visits on Julian’s route. The later scenes use assisted story conditions.
The left side uses Delphinium. <a href="../larkspur-quarters/07f8d794/index.html">Review the complete trial
including custom names</a>. The following forest scene has more lines to translate.</p>''')
    for key,t,caption in [('guard',137894,'The attendant'),('guard',138074,'Second page'),
                          ('lady',137919,'Monika asks for an escort'),('brother',137919,'Assisted · advice'),
                          ('name',137919,'Assisted · Julian'),('escape',137919,'Assisted · an arranged marriage'),
                          ('escape',138459,'Assisted · leaving'),('escape',138999,'Assisted · a condition')]:
        path=f'{key}/stock/t{t}.png'
        pair(stage.rooms.ROOT/'control'/path,F/'palace'/path,caption)
    out.append(f'''<h2 id="news">What’s new?</h2>
<p>Start with the everyday answer in Pidona. Later reports use assisted story flags.
<a href="{F.name}/news/index.html">Check the other pubs, the second conversation and the return to play</a>.</p>''')
    for key,t,caption in [('new',27900,'Pidona'),('pirate',27938,'Black Sparrow'),('coral',27938,'Red coral'),
                          ('attack',27938,'Loanne'),('dragon',28138,'Gwayne'),('dragon',28338,'Last page')]:
        path=F/'news'/key
        pair(path/f'base/t{t}.png',path/f'trial/t{t}.png',caption)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
