"""Review the repaired Loanne calls and Robin speech in the combined image."""
import json
import re
from . import jonquil_stage as stage
from .fennel_preview import header,pic
from .remaster import check

root,folder,j=stage.root,stage.folder,stage.j


def evidence():
    data=json.loads((root/'verified.json').read_text())
    check(data['parent']==j.s.SHA and data['layers']==stage.LAYERS and data['fields']==stage.entries()
          and data['patch']==j.IPS and data['sha256']==data['speech']['trial']==data['government']['trial']
          ==data['outpost']['sha256']==data['safety']['routing']['sha256']==j.SHA and
          data['outpost']['restored']==142578 and data['guard']['probes']==3667 and
          data['government']['visits']==91 and data['speech']['positions']==27 and
          data['safety']['routing']['probes']==539141,'Jonquil evidence mismatch')
    return data


def render():
    evidence()
    out=[header('Letters to the throne','PRIVATE PLAYTEST').replace('FENNEL','JONQUIL'),
         '''<nav><a href="#letters">Loanne</a><a href="#orders">Workshop</a>
         <a href="#battle">Robin</a><a href="#checks">Outpost</a><a href="../cumin/progress.html">Overall progress</a></nav>
         <aside><strong>21 new Steam records · English in eight more scripts</strong>
         <p>Jonquil reaches 903 distinct Steam records across 333 field scripts.
         The three battle bubbles and 43 product names count separately. Select a picture for its original size.</p>
         <a href="../../build/latest-build/RS3-English-Jonquil-ExHiROM.sfc">Private ROM · 8 MiB</a> ·
         <a href="../../build/latest-build/RS3-JP-v1.1-to-English-Jonquil-ExHiROM.ips">IPS · Japanese v1.1</a></aside>
         <h2 id="letters">Crisis decisions in Loanne</h2>
         <p>These are assisted throne visits. We supplied the access, funds and flags needed to reach
         each message. The letters also use a forced lottery outcome. The four decisions open at the same
         time. The bandit warning has Steam’s second page. The tax refusal needs ten more frames to draw.</p>''']
    def pair(title,a,b,left='Before'):
        out.append('<h3>'+title+'</h3><section>'+pic(root,a,left)+pic(root,b,'Jonquil')+'</section>')
    gov=folder/'government'
    for title,key,tick in [('A letter from the mercenaries','mercenaries-8',136890),
                           ('A demand for payment','mercenaries-8',138012),('Edwin’s claim','edwin-8',137150),
                           ('The bandits','bandits-5',137232),('Mt. Taftan','bune',136630),
                           ('The Abyss','abyss-8',137232),('The tax limit','social',137150)]:
        pair(title,stage.throne.crises.ROOT/'control'/key/f't{tick}.png',
             gov/'crisis/trial'/key/f't{tick}.png','Original event')
    out.append('''<h2 id="orders">When research finishes</h2>
    <p>Two copies of each completed product enter the warehouse. The notices now show the product
    in English. The pause starts 3–29 frames later, depending on the item. A press made two frames
    after the pause advances either version. A button held early still needs to be released.</p>''')
    for title,key,tick in [('First delivery · Partisan','first',136835),('Second delivery · Headband','first',137175),
                           ('Longest delay · Dragon Scale Coat','armor-6A',136835)]:
        pair(title,j.gate.ROOT/'products/control'/key/f't{tick}.png',gov/'products/trial'/key/f't{tick}.png','Sundew')
    out.append('''<p><a href="../hibiscus/gates/products/index.html">Compare 41 standard orders and the exceptions</a>.
    Two injected IDs outside the research list retain the original Japanese item lookup. Two exceptional
    completion IDs now show Faerie Stone and Depetrifier. The earlier proposal fallback still needs review.</p>
    <h2 id="battle">Robin in Yarmouth</h2><p>Each spoken move appears for 32 frames.
    The original exclamation mark follows the name after three clear pixels.</p>''')
    for title,stem in [('Feint · 36 pixels on each side','feint-50556'),
                       ('Piercing Lightning · 23 on each side','pierce-50615'),
                       ('Screwdriver · 46 on each side','pierce-52679')]:
        pair(title,*(folder/'speech'/f'{stem}-{tag}.png'for tag in ('control','trial')))
    out.append('''<p><a href="9853717c/speech/index.html">Compare all 13 casts</a>.
    The five previous palace recordings now match, including 27 CPU and memory samples.</p>
    <h2 id="checks">Keeping the outpost battle intact</h2>
    <p>The game now checks whether a warning is needed before switching to its translated text.
    The earlier trial reached the throne 533 frames early. Jonquil matches all 15,700 recorded
    frames and reaches the throne on frame 142,578.</p>''')
    pair('Frame 140,713 · same input',j.s.m.ROOT/'play/new/t140713.png',folder/'outpost/t140713.png','Held trial')
    out.append('''<aside>The checks include 3,667 tests of the new message routing, 91 government
    visits and input probes, 53 previous development visits, 12 starts, nine saves and 27 reloads.
    Physical testing is deferred.</aside>
    <nav><a href="../../docs/jonquil.md">Build notes</a><a href="verified.json">Measurements</a>
    <a href="../../docs/spacing-review.md">Polish log</a><a href="../sundew/index.html">Sundew</a></nav></main></html>''')
    page='\n'.join(out)
    for url in re.findall(r'(?:src|href)="([^"]+)"',page):
        check(f'id="{url[1:]}"' in page if url.startswith('#') else (root/url.split('#')[0]).is_file(),
              'Missing Jonquil link '+url)
    return page


if __name__=='__main__':
    (root/'index.html').write_text(render())
