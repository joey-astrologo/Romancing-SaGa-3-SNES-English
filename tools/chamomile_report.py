"""Use the retained paired galleries with the verified cartridge captures."""
import json
from . import chamomile_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['sha256']==u.SHA==data['safety']['routing']['sha256']and data['patch']==u.IPS
          and data['fields']==stage.entries()and data['parent']==u.parent.SHA
          and data['shore']==dict(visits=2,frames=24445,screens=18)
          and data['stairs']==dict(visits=2,frames=3381,screens=4) and data['edited']==3381
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749
          and data['reader']['pool']==dict(probes=147912,marks=3467,prior=7069),'Wrong Chamomile results')
    return data


def render():
    evidence()
    out=[header('Two routes to Faros','PRIVATE PLAYTEST').replace('FENNEL','CHAMOMILE'),
         '<nav><a href="#stairs">Going alone</a><a href="#shore">Arrival</a><a href="../../docs/chamomile.md">Checks</a></nav>']
    for module,key,title,details,shots in [
        (u.stairs,'stairs','Going back for the other passenger','Both warnings still refer to the missing passenger when the player is named Luna.',[('julian',159395),('monika',168614)]),
        (u.shore,'shore','Washed ashore','The test lowers enemy HP and raises party HP during the deck fight to reach both landings. The cartridge preserves the original battle values.',[('julian',167883),('monika',179799),('monika',180217),('monika',180626),('monika',181135),('monika',181781)])]:
        out.append(f'<h2 id="{key}">{title}</h2><p>{details} <a href="../{module.ROOT.name}/{module.FINAL.name}/index.html">View the complete replay comparison</a>.</p>')
        for lead,t in shots:
            out.append('<section>'+pic(root,module.FINAL/'control'/lead/f't{t}.png',lead.title()+' · Before')
                       +pic(root,F/key/lead/f't{t}.png',lead.title()+' · After')+'</section>')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
