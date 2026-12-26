"""Compare all eight protagonist replies and the three palace exits."""
import json
from . import anemone_stage as stage
from .fennel_preview import header,pic
from .remaster import check

a,c=stage.a,stage.proof
root=a.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==a.petunia.SHA and data['sha256']==data['safety']['routing']['sha256']==a.SHA
          and data['patch']==a.IPS and data['fields']==stage.entries()
          and data['gon']==dict(walk=281193,mitch=998,rescue=16704,exits=4314,roles=8,panels=36,marks=201)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==604677
          and data['reader']==dict(branches=276,bank=74184),'Changed Anemone trial')
    return data


def gallery():
    def pair(group,first,second,title):
        folder=a.FINAL/group
        before=(c.u.PAIR/group if group.startswith('role')else folder)/'base'
        return '<h3>'+title+'</h3><section>'+pic(root,before/f't{first}.png','Petunia')+pic(
            root,folder/'trial'/f't{second}.png','Anemone')+'</section>'
    out=[header('Finding Gon','PRIVATE PLAYTEST').replace('FENNEL','ANEMONE'),
         '''<nav><a href="#gate">Palace gate</a><a href="#gon">Gon and Mitch</a>
         <a href="#voices">Eight replies</a><a href="../cumin/progress.html">Overall progress</a></nav>
         <h2 id="gate">Leaving the Archfiend Palace</h2>
         <p>Thomas walks here from power-on. The ordinary exit shows no dialogue.
         Two assisted returns change the quest stage before Thomas walks out.
         All three replays agree on every frame of movement and the return of control.</p>''',
         pair('exit4',142200,142200,'Ordinary exit'),
         pair('exit6',141170,141170,'Leaving too soon'),
         '''<p>The game steps Thomas back inside. The English line finishes drawing while
         he moves. His first step begins on the same frame as in Japanese.</p>''',
         pair('exit7',141170,141170,'Charl at the gate'),
         '<section>'+''.join(pic(root,a.FINAL/f'exit7/trial/t{tick}.png',label)for tick,label in
                  [(141350,'Charl · second page'),(141530,'Charl · last page')])+'</section>',
         '''<p>Two additional advances preserve the three Steam pauses.
         The last press and the return to play stay on their original frames.</p>
         <h2 id="gon">Gon asks about Mitch</h2>
         <aside>These are assisted text checks in Muse’s house. The test gives a child
         Gon’s interaction and sets the quest and speaker flags. Thomas remains the visible
         party leader. The complete dungeon route still needs a playthrough.</aside>''']
    for tick,title in [(140380,'Gon’s question'),(140560,'Mitch is safe'),(140740,'Gon starts crying')]:
        out.append(pair('role1',tick,tick,title))
    out.append('''<h2 id="voices">Eight ways to comfort Gon</h2>
    <p>The protagonist determines the reply. Each pair uses the same buttons.
    The quest advances to the next stage and control returns at frame 140,970 in all eight tests.</p>''')
    for i,name in enumerate(c.HEROES):
        out.append(pair(f'role{i}',140920,140920,name))
    return ''.join(out)


def render():
    evidence()
    return gallery().replace('</nav>','''</nav>
    <aside><strong>949 Steam records · 345 field scripts</strong>
    <p>Seven new records in three scripts. The eight replies share one Steam record.</p>
    <a href="../../build/latest-build/RS3-English-Anemone-ExHiROM.sfc">Private 8 MiB ROM</a> ·
    <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Anemone-ExHiROM.ips">IPS for Japanese v1.1</a> ·
    <a href="verified.json">Verification</a></aside>''')+'</main>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
