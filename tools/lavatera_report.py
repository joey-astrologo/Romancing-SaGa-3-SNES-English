"""The Taftan square, visitors to Muse and Sarah's forest encounters."""
import json
from . import lavatera_stage as stage
from .fennel_preview import header,pic
from .remaster import check

u=stage.u
root,F=u.ROOT,u.FINAL


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==u.n.SHA and data['sha256']==data['safety']['routing']['sha256']==u.SHA
          and data['patch']==u.IPS and data['fields']==stage.entries()and
          data['square']==dict(visits=32,screens=95,frames=35149)and
          data['visitors']==dict(pairs=14,ticks=85242,panels=76,marks=256)and
          data['names']==dict(guard=2502,hits=45,prior=4713)and
          data['battle']['walk']==dict(frames=214724,changes=2375,first=56594,last=208257)and
          sum(d['visible']for d in data['battle']['movies'].values())==612 and
          data['safety']['saves']['reloads']==27 and data['safety']['routing']['probes']==604677 and
          data['reader']==dict(branches=276,bank=74184),'Changed Lavatera results')
    return data


def render():
    evidence()
    out=[header('News from Loanne','PRIVATE PLAYTEST').replace('FENNEL','LAVATERA'),'''
<p><a href="#town">Town square</a> · <a href="#visits">Muse’s visitors</a> ·
<a href="#battle">Sarah in battle</a> · <a href="verified.json">Test results</a></p>
<aside>18 more Steam records in 13 field scripts. The comparison images are native emulator captures.
Open an image for its original size.</aside>
<h2 id="town">Loanne and Mt. Taftan</h2>
<p>Eight visits use controller inputs from Ellen’s route. The other 24 set up specific roles,
names or story conditions. The mountain unlocks on the same frame in both builds.
<a href="../taftan-square/paired/index.html">Review the 32 cases and the name comparisons</a>.</p>''']
    def pair(left,right,title,control='Nigella'):
        out.append('<h3>'+title+'</h3><section>'+pic(root,left,control)+pic(root,right,'Lavatera')+'</section>')
    for key,t in [('459',224424),('45A',224424),('45B',224384),('45C',224709),('45C',224889),('45C',225069),
                  ('45D',224618),('45E',225348),('45F',224424),('460',224424),('461',224604),
                  ('462',225768),('463',224384),('464',225694)]:
        pair(u.square.FINAL/f'control/{key}/t{t}.png',F/f'town/trial/{key}/t{t}.png',f'{key} · {t:,}')
    out.append('''<h2 id="visits">At Muse’s door</h2>
<p>Thomas skips this branch. These seven speakers use an assisted setup at the same door.
<a href="../foxglove/visitors/index.html">All replies and edited names</a>.</p>''')
    for key,t,label in [('0stock',140160,'Julian'),('2stock',140160,'Mikhail'),('4stock',140380,'Sarah'),
                        ('7stock',140160,'Monika'),('7WWWWWWWW',140160,'Eight wide letters')]:
        folder=F/'visitors'/key
        pair(folder/f'base/t{t}.png',folder/f'trial/t{t}.png',label)
    out.append('''<h2 id="battle">Wrapper and Acid</h2>
<p>Both images include the new dialogue. The left one stops before the battle changes.
Across the three clips, 612 of 11,547 frames changed within the label areas.
<a href="'''+u.SHA[:8]+'''/battle/index.html">Zoom in on the target cursors and both encounters</a>.</p>''')
    for t in (56604,56964,59836,61534,81125,207633):
        pair(F/f'battle/{t}-base.png',F/f'battle/{t}-trial.png',f'Frame {t:,}','Before the battle changes')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
