"""Phase 4 information screens, partner prompts and funding paths."""
from html import escape
from . import trade_panels as panels,trade_panels_check as tests,checkpoint
from .fennel_preview import pic
from .remaster import check
r,base=panels.r,panels.base
ROOT=r.WORK/'calathea'
SHA='0991d22570b4e843fb13d63b6266d19b58455930224ba2e169550b9bf497fb40'


def read():
    return checkpoint.staged('Calathea',SHA)


def review(cart):
    rows=tests.inventory(cart)
    proof=tests.verify(cart)
    proof['open']=sum(src.startswith('Review') for *_,src in rows)
    check(proof['open']==120,'Outstanding business entries')
    left,right=[panels.ROOT/h[:8]for h in (base.SHA,SHA)]
    body="""<h2>Business · the information and funding menus</h2>
    <aside>253 new entries and a separate live-name question. These include 46 group names
    and their descriptions, 15 negotiation skills and their descriptions, 26 town descriptions,
    53 industry descriptions and 52 labels or sentence fragments.</aside>
    <section><div><h3>What changed on screen</h3><p>All six choices light up in full.
    The business and goods tables use the original tile budgets. The pointer clears the lettering.
    The partner question stays in English when you return from Change Asst.</p></div>
    <div><h3>What stayed the same</h3><p>The group raises 601,056. Providing your own capital adds 40,800.
    Both ending bids match Impatiens. At one sample the animated totals were one increment ahead.
    The normal and long-name requests still return 83,076 and 92,532.</p></div></section>
    <p>Eight paired Mesen replays cover 77 samples. All start from the assisted Pidona entrance.
    Two set learned flags for the full skill lists. Each label is checked offline. The emulator checks
    a selection of the text, including the longest descriptions. Natural progression and a full purchase
    remain unverified.</p><details><summary>Display limits · injected values</summary>
    <p>Test-only display substitutions put the player in first place, fill the name with eight W’s,
    and show the longest town and industry descriptions. These do not represent normal game progress.</p><section>"""
    for i,caption in [(2,'The wide company title'),(6,'Iskar River · two lines'),
                      (7,'The second line clears'),(10,'Glass · widest industry description')]:
        body+=pic(ROOT,right/'test-bounds'/f'{i}.png',caption)
    body+='</section></details><p>Search for “Review” to see the 120 remaining directory entries. Some are units or placeholders. A translated entry can still have untested callers.</p>'
    body+=checkpoint.search_table('Business inventory',['Table','Slot','SFC','English','Evidence'],
        ['<tr>'+''.join('<td>'+escape(str(v))+'</td>'for v in row)+'</tr>'for row in rows])
    shots=[('learned',2,'See Info · full selection highlight'),('info',1,'Owned businesses and amounts'),
           ('info',2,'Trade item and quantity'),('list',4,'Group skills · Claudius'),
           ('groups',2,'Full group list · assisted flags'),('learned',3,'All 15 negotiation skills · assisted flags'),
           ('learned',9,'Negotiation cost and help'),('towns',2,'Quarterly ranking'),
           ('towns',6,'Town information'),('towns',10,'Trading goods'),
           ('options',1,'Partners and assistant options'),('options',3,'Change Asst.'),
           ('options',4,'Back to the live question'),('options',6,'Give Up · prompt only'),
           ('group',3,'Request from Group'),('group',8,'Group call'),('group',10,'Contribution settled'),
           ('capital',5,'Provide Funds'),('capital',8,'Rival response'),('capital',11,'Own funding settled')]
    pairs=[(name,left/('test-'+mode)/f'{n}.png',right/('test-'+mode)/f'{n}.png') for mode,n,name in shots]
    return 'Business menus and funding',body,pairs,[('Notes',r.ROOT/'docs/calathea.md'),
        ('Progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Calathea',ROOT,base,panels.changes,SHA,review))
