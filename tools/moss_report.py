"""Private paired gallery of the two dark-room conversations and the court return."""
import json
from . import moss_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F,v=stage.u,stage.F,stage.room.u
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['isolated']==dict(probes=147912,hits=804,legacy=6002,selectors=3072,frames=175660,
                                     panels=510,pairs=20,offsets=7,initials=31)
          and data['room_trials']==dict(routes=20,frames=175660,screens=630,snapshots=651,stack=251)
          and data['reader']['pool']==dict(probes=147912,marks=804,prior=6744)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==735749,
          'Changed Moss results')
    return data


def render():
    evidence()
    out=[header('A voice in the dark','PRIVATE PLAYTEST').replace('FENNEL','MOSS'),'''
<nav><a href="#alone">Julian and Monika</a><a href="#names">Edited names</a>
<a href="#bard">With the Minstrel</a><a href="#return">Back in Loanne</a>
<a href="verified.json">Checks</a><a href="../../docs/moss.md">Build notes</a></nav>
<aside>These scenes take place in darkness. The black background is intentional. The left side shows the partially translated control on Daisy with the new storage enabled. The right shows Moss. All screens come from Snes9x. The visits begin at a rescue checkpoint and use assisted lead, spelling and party variants.</aside>''']
    def compare(route,tick,label,first=None):
        before=u.dark.FINAL/'control'/route/'stock'/f't{first or tick}.png'
        after=F/'room'/route/'stock'/f't{tick}.png'
        out.append('<section>'+pic(root,before,'Before · '+label)+pic(root,after,'Moss · '+label)+'</section>')
    def scene(route,entries):
        times=v.steps(route)
        for k,j,label in entries:
            tick=times[k,j]-40
            previous=times[k,0]-40 if (k,j)in ((47635,0),(47692,1),(47866,0)) else tick
            if (k,j)in ((47635,0),(47866,0)):
                previous=times[k,1]-40
            elif (k,j)==(47692,1):
                previous=times[k,2]-40
            compare(route,tick,label,previous)
    out.append('''<h2 id="alone">Just the two of them</h2>
<p>Julian and Monika call back and forth. Both voices can remain on screen. Where Steam adds a pause, the comparison uses the same Japanese page twice.</p>''')
    scene('julian',[(47527,0,'Over here'),(47547,0,'Follow my voice'),(47577,1,'In the dark'),
                    (47615,1,'A hand to hold'),(47635,0,'Reassurance'),(47635,1,'Someone will come'),
                    (47678,0,'Formalities'),(47692,1,'Her given name'),(47713,0,'One more time')])
    out.append('''<h2 id="names">Monika as the lead</h2>
<p>The first letter follows the spelling on the save. The first two captures match pixel for pixel. The last two show short and wide names. Each pair below uses the same English build.</p>''')
    for route,k,heading in [('monika',47713,'The first letter'),('monika',47678,'Three visible lines'),
                             ('julian',47648,'Addressing Julian')]:
        tick=v.steps(route)[k,0]-40
        out.append(f'<h3>{heading}</h3>')
        for group in [(('stock','Default'),('typed','Typed copy')),(('Luna','Luna'),('WWWWWWWW','Eight W’s'))]:
            out.append('<section>'+''.join(pic(root,F/'room'/route/name/f't{tick}.png',label)
                                           for name,label in group)+'</section>')
    out.append('''<h2 id="bard">The Minstrel joins in</h2><p>An assisted party check takes the three-person branch. Both routes return to the original palace event.</p>''')
    scene('julian3',[(47784,0,'A song'),(47826,0,'An interruption'),(47850,1,'Acoustics'),
                     (47866,1,'Nobility'),(47917,0,'The Minstrel’s reply'),(47917,1,'Holding hands')])
    out.append('''<h2 id="return">The audience</h2>
<p>On default names the court and return pictures match. Seven edited-name tests also compare the Japanese advance adjusted for name length. This removes the differences in the torch and arrow animations and the one play-clock tick seen in three Julian tests. Both sets of inputs return control at the same time.</p>''')
    for route in ('julian','monika3'):
        compare(route,v.palace(route)[0]-40,'Two travelers' if route=='julian'else 'Three travelers')
        compare(route,len(v.plan(route,True)[0]),'After dismissal')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
