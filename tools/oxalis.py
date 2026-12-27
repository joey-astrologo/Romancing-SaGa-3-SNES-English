"""Private opening graphic and Phase 4 inventory checkpoint."""
from html import escape
from . import checkpoint,prologue,prologue_check as tests
base,r=prologue.base,prologue.r
ROOT=r.WORK/'oxalis'
SHA='883fbc988c4d3654ef944a452def7e8b770b5cf33e415860048106589481eeb7'


def read():
    return checkpoint.staged('Oxalis',SHA)


def review(cart):
    proof=tests.verify(cart)
    before,after=[prologue.folder(c)for c in (base.read(),cart)]
    body="""<h2>The Rise of Morastrum</h2>
    <aside>Let the opening run without touching the controller. Four panels tell the story
    before the castle appears. These captures use the original animated backgrounds.
    The words come from the matching Steam event script, including the em dashes.</aside>
    <p>All four panels fit in their original scene. The third starts two frames earlier
    and the fourth one frame earlier. The castle sequence starts on frame 6,827 in both runs.
    Pressing Start during the eclipse leads to the same title image.</p>
    <h2>Phase 4 inventory</h2>
    <section><div><h3>Implemented</h3><p><a href="../mimosa/index.html">Business</a> covers
    536 directory entries, 255 company names and 26 towns. The four automatic opening panels
    now use Bold. The title menu already shows New Game and Continue in English.</p></div>
    <div><h3>Next checks</h3><p>The tournament bracket has its own reader and 16 team names.
    Check both copies of the Goblins slot. The remaster uses different English names for them.
    Locate the original staff roll separately from the remaster’s credits and inspect remaining
    graphics, map names and tutorial windows.</p></div></section>"""
    shots=[]
    for i,title,line,page in zip(prologue.IDS,('The eclipse','The Archfiend','The Matriarch','The child of destiny'),
                                  prologue.LINES,prologue.PAGES):
        body+=f'<details><summary>{title} · Steam line {line}</summary><p>'+escape(page).replace('\n','<br>')+'</p></details>'
        shots.append((title,before/f'{i:X}.png',after/f'{i:X}.png'))
    shots.extend([('Next scene',before/'next.png',after/'next.png'),
                  ('Start during the eclipse',before.parent/'1460/skip.png',after.parent/'1460/skip.png')])
    return 'The opening prologue',body,shots,[('Notes',r.ROOT/'docs/oxalis.md'),('Playtest progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Oxalis',ROOT,base,prologue.changes,SHA,review))
