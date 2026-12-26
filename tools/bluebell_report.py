"""Local pairs for Loanne and both Yarmouth encounters."""
import json
from . import bluebell_stage as stage
from .fennel_preview import header,pic
from .remaster import check

b,root,folder=stage.b,stage.root,stage.folder


def evidence():
    data=json.loads((root/'diagnostic.json').read_text())
    check(data['parent']==b.c.SHA and data['sha256']==data['safety']['routing']['sha256']
          ==data['battle']['trial']==data['outpost']['sha256']==b.SHA and
          data['palace']['route']['different']==226 and data['guard']['total']==4713 and
          sum(t['changed']for t in data['battle']['tapes'].values())==200,'Wrong held trial')
    return data


def render():
    evidence()
    out=[header('A summons for Shadow','PRIVATE PLAYTEST').replace('FENNEL','BLUEBELL'),f'''
    <nav><a href="../hibiscus/shadow/final/index.html">All room visits</a>
    <a href="#battle">Yarmouth</a><a href="{b.SHA[:8]}/battle/index.html">Enlarged battle frames</a>
    <a href="../cumin/progress.html">Progress</a><a href="diagnostic.json">Checks</a></nav>
    <aside><strong>Held for timing review · excluded from the playable builds</strong>
    <p>Both palace replays differ in working memory on frames 27,211 through 27,436. Party, position,
    inputs and outcome agree on that route. A later forest replay with Sarah also needs review.
    The images below are from the experimental combination.</p></aside>
    <h2>Loanne Palace</h2><p>Julian still walks through both doors without a prompt.
    We supplied Mikhail’s access and quest flags to see the branches below.
    The rest prompt takes six more frames to draw. Both versions accept a tap three frames after it finishes.
    Calling Shadow takes one more button press. All 12 visits return on the original frames.</p>''']
    def pair(title,a,z,label):
        out.append('<h3>'+title+'</h3><section>'+pic(root,a,label)+pic(root,z,'Bluebell')+'</section>')
    for title,key,tick in [('Take a break','break',137265),('Calling Shadow','order',137210),
                           ('The request','order',137845),('The full reply','order',138230),
                           ('The Ryblov Army','ryblov',137265),('The order before the delay','ryblov',139965),
                           ('Mt. Taftan','bune',137250)]:
        pair(title,stage.room.ROOT/'control'/key/f't{tick}.png',
             folder/'shadow/trial'/key/f't{tick}.png','Original event')
    out.append('''<h2 id="battle">Yarmouth</h2><p>These paired controller routes use Matador and Piercing Lightning.
    All 200 changed frames stay inside the action or enemy panels. The lower Warbat window still covers
    part of a second enemy as in the original. Select a picture to see its original size.</p>''')
    for title,n in [('Tumble',52244),('Poison Strike and Soilfish',52400),('Warbat',53090),
                    ('Poison Fangs and Warbat',53412),('Kick',54079),('Warbat again',54264)]:
        pair(title,folder/f'battle/{n}-control.png',folder/f'battle/{n}-trial.png','Before')
    return ''.join(out)+'</main>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
