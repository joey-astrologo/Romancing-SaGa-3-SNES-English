"""Build a private comparison of the two Pidona overlays and title."""
import json
import re
from . import sundew_stage as s
from .fennel_preview import header,pic
from .remaster import check

m,root,folder=s.m,s.root,s.folder


def evidence():
    d=json.loads((root/'verified.json').read_text())
    check(d['parent']==m.v.SHA and d['sha256']==m.SHA and d['patch']==m.IPS and
          d['layers']==s.LAYERS and d['fields']==s.entries() and
          d['safety']['routing']['sha256']==d['speed']['trial']==d['menu']['sha256']==
          d['development']['trial']==d['repair']['sha256']==d['outpost']['sha256']==m.SHA and
          d['safety']['routing']['probes']==539141 and d['controls']['panels']==97 and
          d['scenes']['story']==dict(pairs=21,ticks=198576,panels=174,marks=737) and
          d['scenes']['dream']==dict(pairs=16,ticks=162802,panels=30,marks=372) and
          d['outpost']['frames']==15700 and d['speed']['control']==m.TEXT and
          d['speed']['changed']['rush']==34 and d['repair']['thomas']['frames']==137415,
          'Sundew evidence mismatch')
    return d


def render():
    evidence()
    out=[header('At Muse’s bedside','PRIVATE PLAYTEST').replace('FENNEL','SUNDEW'),
         '''<nav><a href="#old">Old Town</a><a href="#dream">The dream</a><a href="#battle">Robin</a>
         <a href="#checks">Checks</a><a href="../cumin/progress.html">Overall progress</a></nav>
         <aside><strong>33 new Steam records · English in 22 more scripts</strong>
         <p>Sundew brings the field total to 882 distinct Steam records in 325 scripts.
         The Lightspeed title counts separately. Select a picture for its original size.</p>
         <a href="../../build/latest-build/RS3-English-Sundew-ExHiROM.sfc">Private ROM · 8 MiB</a> ·
         <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Sundew-ExHiROM.ips">IPS · Japanese v1.1</a></aside>
         <h2 id="old">Thomas in Old Town</h2>
         <p>Thomas walks to Muse’s house from power-on. The first visit is unchanged.
         Both versions matched for all 140,400 frames. These are two points along his walk.</p>''']
    path=folder/'story'
    out.append('<section>'+pic(root,path/'walk/trial/t139185.png','Crossing the bridge')+
               pic(root,path/'walk/trial/t139572.png','At the door')+'</section>')
    out.append('''<p>The later Dream Eater scenes use assisted visits with the relevant quest flags set.
    These cover all three answers, eight speaker variants and the party limits.
    The full quest still needs a playthrough. The right side of each comparison shows Sundew.</p>''')
    def pair(title,a,b):
        out.append('<h3>'+title+'</h3><section>'+pic(root,a,'Before')+pic(root,b,'Sundew')+'</section>')
    for title,key,tick in [('A child at the bedside','mitch',140372),('Charl explains','role1',140475),
                           ('Staying behind','remain',141660),('A full party','six',142930)]:
        pair(title,*(path/key/side/f't{tick}.png'for side in ('base','trial')))
    out.append('''<p><a href="3c8607d7/story/index.html">All voices and replies</a></p>
    <h2 id="dream">From the streets into Muse’s dream</h2>
    <p>Thomas can talk to six residents using controller input alone. For the other visits
    we set the quest flags to hear news of the Divine Order, ask Charl to join, and enter the dream.
    The first question still advances automatically. Charl’s next two lines wait for input.</p>''')
    path=folder/'dream'
    from . import pidona_dream_check as dream
    for title,key in [('Old Town','town'),('A place to live','rent'),('Muse’s neighbor','neighbor')]:
        t=next(t for t in dream.screens(key)if t in dream.u.inputs(key,False)[2])
        pair(title,*(path/key/side/f't{t}.png'for side in ('base','trial')))
    for title,key,tick in [('Charl offers to help','join',140909),('Waking up','dream',144790),
                           ('Looking for Muse','dream',145805)]:
        pair(title,*(path/key/side/f't{tick}.png'for side in ('base','trial')))
    out.append('''<p><a href="3c8607d7/dream/index.html">All street, recruitment and dream visits</a></p>
    <h2 id="battle">Robin’s Lightspeed</h2><p>The title remains in the right-hand window for
    34 frames. It has 41 clear pixels on either side. The original title has no exclamation mark.</p>''')
    pair('Yarmouth · frame 53,132',*(folder/'speed'/f'53132-{k}.png'for k in ('control','trial')))
    out.append('''<h2 id="checks">Why the government messages are on hold</h2>
    <p>Two checks for crisis messages ran before the outpost fight even when neither message appeared.
    In the held trial, the army reached its next report early and returned to the throne
    533 frames ahead of the control. The right-hand picture shows the restored fight.
    Sundew matches Verbena through the full 15,700-frame replay.</p>''')
    out.append('<section>'+pic(root,m.m.ROOT/'play/new/t140713.png','Held trial · frame 140,713')+
               pic(root,folder/'outpost/t140713.png','Sundew · same frame and buttons')+'</section>')
    out.append('''<p><a href="../marigold/index.html">See both held trials</a>.
    These include the government warnings and three separate Robin speech bubbles.
    They do not contribute to Sundew’s totals.</p>
    <aside>Both bank sweeps found 3,676 active glyph positions in bank 4D. The combined checks
    include ten palace recordings, 12 workshop visits, earlier government menus, 12 startup cases,
    nine saves and 27 reloads. Physical testing is deferred.</aside>
    <nav><a href="../../docs/sundew.md">Build notes</a><a href="verified.json">Measurements</a>
    <a href="../../docs/spacing-review.md">Final polish</a><a href="../verbena/index.html">Verbena</a></nav></main></html>''')
    page='\n'.join(out)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check(f'id="{url[1:]}"' in page if url.startswith('#') else (root/url.split('#')[0]).is_file(),
              'Missing gallery link '+url)
    return page


if __name__=='__main__':
    (root/'index.html').write_text(render())
