"""A forest conversation, Muse and five repeated battle graphics."""
import json
from . import dianthus_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['muse']==dict(pairs=15,ticks=40686,panels=129,marks=343)
          and data['forest']==dict(routes=8,frames=32575,screens=96)
          and data['battle']['trial']==u.SHA
          and data['battle']['field']==dict(frames=169771,cpu=9,changed=1436,early=600)
          and sum(x['visible']for x in data['battle']['battle'].values())==844
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Dianthus results')
    return data


def render():
    evidence()
    out=[header('Into the forest','PRIVATE PLAYTEST').replace('FENNEL','DIANTHUS'),f'''
<aside>Julian and Monika leave the castle. Muse tells the party about the Dream Eater.
The battle gallery follows five translated labels across 35 appearances.</aside>
<nav><a href="#walk">The forest</a><a href="#dream">Muse</a><a href="#battle">Battle</a>
<a href="verified.json">Verification</a><a href="../../docs/dianthus.md">Build notes</a></nav>
<h2 id="walk">On the way to the cave</h2>
<p>Julian keeps the name the player entered. The left side uses the earlier quarters trial.
The opening three lines and both cave lines are new.
<a href="../larkspur-forest/48b51b53/index.html">Compare the alternate caller and custom names</a>.</p>''']
    def pair(a,b,caption):
        out.append('<section>'+pic(root,a,'Before · '+caption)+pic(root,b,'Dianthus · '+caption)+'</section>')
    for t in (138249,138429,138609,139944,140465):
        path=f'julian/stock/t{t}.png'
        pair(stage.forest.ROOT/'journey/control'/path,F/'forest-complete'/path,f'Frame {t:,}')
    out.append(f'''<h2 id="dream">Finding Muse</h2>
<p>These are assisted visits. Thomas stays on screen while each of the eight voice settings is checked.
The dream uses the original high-resolution display. <a href="{F.name}/muse/index.html">See every reply,
the invitation after the quest and the full-party result</a>.</p>''')
    for key,t in [('dream1',140090),('dream1',140760),('dream1',141130),('dream1',141560),
                  ('dream1',142950),('join',140070),('join',140800)]:
        path=F/'muse'/key
        pair(path/f'base/t{t}.png',path/f'trial/t{t}.png',f'Frame {t:,}')
    out.append(f'''<h2 id="battle">The Goblins on the road</h2>
<p>Five turns early in Thomas’s route account for 25 of the Goblin targets. The other two are in the palace.
Both cartridges use the same dialogue and inputs. <a href="{F.name}/battle/index.html">Inspect the 31 pairs</a>.</p>''')
    for t in (38985,154220,161832,162392):
        path=F/'battle'
        pair(path/f'{t}-control.png',path/f'{t}-trial.png',f'Frame {t:,}')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
