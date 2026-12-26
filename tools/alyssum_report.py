"""Private comparisons for both pubs and Fullbright's first offer."""
import json
from . import alyssum_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u,F=stage.u,stage.F
root=u.ROOT


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.parent.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()
          and data['town']==dict(pairs=13,frames=38900,panels=17,marks=295)
          and data['loanne']==dict(routes=11,frames=6587,screens=34)
          and data['firm']==dict(pairs=9,ticks=52960,panels=176,marks=718,fireplaces=4)
          and data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==670213,
          'Changed Alyssum results')
    return data


def render():
    evidence()
    out=[header('Two pubs and a business offer','PRIVATE PLAYTEST').replace('FENNEL','ALYSSUM'),f'''
<aside>Compare the Steam text in 18 field scripts. The full galleries include the longer conversations,
the decisions and their outcomes. Open any picture to see the native frame.</aside>
<nav><a href="#contract">Fullbright</a><a href="#loanne">Loanne</a><a href="#town">Yarmouth</a>
<a href="verified.json">Verification</a><a href="../../docs/alyssum.md">Build notes</a></nav>
<h2 id="contract">After Gon’s rescue</h2>
<p>Thomas returns to the house in Pidona. The name Luna comes from the controller at character creation.
The left cartridge already includes both pubs. <a href="{F.name}/firm/index.html">Follow the full offer,
both refusals and the return visit</a>.</p>''']
    def pair(a,b,caption):
        out.append('<section>'+pic(root,a,'Before · '+caption)+pic(root,b,'Alyssum · '+caption)+'</section>')
    for t in (175041,177921,180321,181281,181666):
        key=F/'firm/accept'
        pair(key/f'base/t{t}.png',key/f'trial/t{t}.png',f'Frame {t:,}')
    out.append('''<h2 id="loanne">At the Brewing Loanne</h2>
<p>These are the Flax control and the combined image. The two decisions about Khalid keep the original party outcomes.
<a href="../larkspur-pub/6508997b/index.html">Review all three patrons and the Myules discovery</a>.</p>''')
    for key,t,caption in [('palace',224806,'Near Pidona'),('Sarah',197342,'A warning for Sarah'),
                          ('news',234676,'Three options'),('news',234820,'Myules'),
                          ('dismiss',234743,'Khalid'),('keep',235128,'Changing your mind')]:
        pair(stage.pub.ROOT/f'control/{key}/t{t}.png',F/f'loanne/{key}/t{t}.png',caption)
    out.append(f'''<h2 id="town">Yarmouth and the Seahawk</h2>
<p>The left cartridge already contains the other two locations. The right includes six residents,
two assisted later replies and all three bartender choices. Tatyana refuses to leave.
<a href="{F.name}/seahawk/index.html">Compare all 17 panels</a>.</p>''')
    for key,t,caption in [('east',29755,'The talk of the town'),('trade',29830,'Trade'),
                          ('table',29976,'The Dophore Group'),('latetable',29976,'Later reply'),
                          ('rumor',29900,'The Seahawk'),('rumor',30520,'Robin')]:
        pair(F/f'seahawk/base/{key}/t{t}.png',F/f'seahawk/trial/{key}/t{t}.png',caption)
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
