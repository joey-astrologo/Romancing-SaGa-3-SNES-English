"""Explain the two held trials with paired captures and downstream failures."""
from . import marigold as m,marigold_council as c,marigold_trial as trial,sundew
from .fennel_preview import header,pic
from .remaster import check

root=m.ROOT


def render():
    result=c.verify(sundew.FINAL/'outpost',sundew.read())
    check(result['restored']-result['held']==533 and trial.robin.apply(m.read())==trial.read(),
          'Changed negative controls')
    out=[header('The outpost fight','HELD TRIALS').replace('FENNEL','MARIGOLD'),
        '''<aside><strong>These two trials stay out of the playable build.</strong>
        <p>They illustrate why we follow translated scenes into later battles.</p></aside>
        <h2>The warning that never appeared</h2>
        <p>In this assisted visit the government tests for two crises, then passes straight
        through both checks. The player accepts the outpost fight. Relocating the warnings
        changed the timing even though neither appeared. The same buttons first show a difference
        in the saved party and timer region on frame 139,830. The government trial alone reproduces it.</p>''']
    for tick,label in [(138479,'The opening still matches'),(140713,'Commands on the left, a report on the right'),
                       (152000,'Back in the palace')]:
        out.append(f'<h3>{label} · {tick:,}</h3><section>'+''.join(
            pic(root,root/'play'/name/f't{tick}.png',text)for name,text in
            [('old','Verbena · reference'),('new','Marigold · held')])+'</section>')
    out.append('''<p>The trial reaches script 962 on frame 142,045. Verbena and Sundew both reach
    it on frame 142,578. Their entire 15,700-frame traces agree, including every working memory hash.</p>
    <nav><a href="../hibiscus/threats/paired/index.html">The 19 government messages</a>
    <a href="363577c1/story/index.html">Original Pidona study</a></nav>
    <h2>Robin’s spoken techniques</h2><p>Adding the three bubbles changed stack and working memory
    in three earlier palace recordings. The captured screens still matched. This separate issue is
    covered by the five palace replays in the regression suite.</p>''')
    for name,key in [('Feint','feint-50556'),('Piercing Lightning','pierce-50615'),('Screwdriver','pierce-52679')]:
        out.append('<h3>'+name+'</h3><section>'+''.join(
            pic(root,trial.FINAL/'robin'/f'{key}-{tag}.png',label)for tag,label in
            [('control','Before'),('trial','Held speech trial')])+'</section>')
    out.append('''<nav><a href="4d5f1b84/battle-report/index.html">All 13 casts</a>
    <a href="../../docs/marigold.md">Investigation notes</a></nav></main></html>''')
    return '\n'.join(out)


if __name__=='__main__':
    (root/'index.html').write_text(render())
