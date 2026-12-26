"""Local pairs for Loanne."""
import json
from . import heather_stage as stage
from .fennel_preview import header,pic
from .remaster import check

b,root,folder=stage.b,stage.root,stage.folder


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==b.c.SHA and data['fields']==stage.entries() and data['patch']==b.IPS and
          data['layers']==stage.LAYERS and data['sha256']==data['safety']['routing']['sha256']
          ==data['outpost']['sha256']==b.SHA and
          data['guard']['total']==4713 and data['room']['visits']==12 and data['government']['visits']==91 and
          data['safety']['saves']['reloads']==27,'Wrong Heather report')
    return data


def render():
    evidence()
    out=[header('A summons for Shadow','PRIVATE PLAYTEST').replace('FENNEL','HEATHER'),f'''
    <nav><a href="../hibiscus/shadow/final/index.html">All room visits</a>
    <a href="../crocus/index.html">Staying with Muse</a>
    <a href="../cumin/progress.html">Progress</a><a href="verified.json">Checks</a></nav>
    <aside><strong>932 Steam records · 339 field scripts</strong>
    <p>The two bedroom doors and Shadow’s reports add 14 records in five scripts.
    The experimental Yarmouth labels remain under review.</p>
    <a href="../../build/latest-build/RS3-English-Heather-ExHiROM.sfc">Private 8 MiB ROM</a> ·
    <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Heather-ExHiROM.ips">IPS for Japanese v1.1</a></aside>
    <h2>Loanne Palace</h2><p>Julian still walks through both doors without a prompt.
    We supplied Mikhail’s access and quest flags to see the branches below.
    The rest prompt takes six more frames to draw. Both versions accept a tap three frames after it finishes.
    Calling Shadow takes one more button press. All 12 visits return on the original frames.</p>''']
    def pair(title,a,z,label):
        out.append('<h3>'+title+'</h3><section>'+pic(root,a,label)+pic(root,z,'Heather')+'</section>')
    for title,key,tick in [('Take a break','break',137265),('Calling Shadow','order',137210),
                           ('The request','order',137845),('The full reply','order',138230),
                           ('The Ryblov Army','ryblov',137265),('The order before the delay','ryblov',139965),
                           ('Mt. Taftan','bune',137250)]:
        pair(title,stage.room.ROOT/'control'/key/f't{tick}.png',
             folder/'shadow/trial'/key/f't{tick}.png','Original event')
    out.append('''<h2>Palace checks</h2><p>All earlier palace recordings match Crocus.
    The two doors still run their original tests before showing any translated text.
    A separate <a href="../bluebell/046863d9/battle/index.html">battle trial</a> changed an earlier
    fight’s timing and is excluded from this build.</p>''')
    return ''.join(out)+'</main>'


if __name__=='__main__':
    (root/'index.html').write_text(render())
