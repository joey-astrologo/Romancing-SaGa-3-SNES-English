"""Review Pidona at the verified Crocus checkpoint."""
import json
from . import crocus_stage as stage
from .remaster import check
from .fennel_preview import header,pic

c,root=stage.c,stage.root


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==c.j.SHA and data['sha256']==data['safety']['routing']['sha256']==c.SHA
          and data['patch']==c.IPS and data['fields']==stage.entries()
          and data['watch']==dict(pairs=6,ticks=188100,panels=115,marks=297)
          and data['safety']['saves']['reloads']==27 and data['probes']['marks']==4604 and
          data['outpost']['restored']==142578,'Changed Crocus evidence')
    return data


def render():
    evidence()
    out=[header('Staying with Muse','PRIVATE PLAYTEST').replace('FENNEL','CROCUS'),'''
    <nav><a href="../pidona-watch/paired/index.html">All pages and alternate branches</a>
    <a href="../cumin/progress.html">Overall progress</a><a href="verified.json">Recorded checks</a></nav>
    <aside><strong>918 Steam records · 334 field scripts</strong>
    <p>This visit adds 15 lines across two scripts. One script already had a line in English.
    We excluded the pause that has no words. Select a screenshot for its original size.</p>
    <a href="../../build/latest-build/RS3-English-Crocus-ExHiROM.sfc">Private 8 MiB ROM</a> ·
    <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Crocus-ExHiROM.ips">IPS for Japanese v1.1</a></aside>
    <h2>Thomas in Old Town</h2>
    <p>Both recordings follow the same route from power-on. At the door, the test sets three quest values
    for the later visit. Thomas chooses to stay behind. The first warning now has four pages
    so the full Steam wording fits.</p>''']
    for label,tick in [('A warning about the Dream Eater',142280),('The news reaches the children',143450),
                       ('The interrupted reply',143910),('At the bedside',144920),
                       ('Muse wakes',146275),('A question about Maximus',147875),('The last question',148275)]:
        out.append('<h3>'+label+'</h3><section>'+''.join(
            pic(root,c.w.ROOT/'remain'/tag/f't{tick}.png',name)
            for tag,name in [('base','Jonquil'),('trial','Crocus')])+'</section>')
    out.append('''<h2>Returning to play</h2><p>The translated route uses five extra page advances.
    Both games give control back on frame 148,306. The report covers 115 text panels,
    a delayed response and two assisted calls from other scripts. A full trip through the dream is still open.</p>
    <p><a href="../primula/final/index.html">Separate storage test</a> ·
    <a href="../../docs/spacing-review.md">Spacing decisions for polish</a></p></main>''')
    return ''.join(out)


if __name__=='__main__':
    (root/'index.html').write_text(render())
