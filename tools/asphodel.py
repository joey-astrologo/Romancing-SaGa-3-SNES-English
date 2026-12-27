"""Phase 4 negotiation messages and full cartridge property table."""
from html import escape
from . import trade_actions as actions,trade_actions_check as tests,checkpoint
from .fennel_preview import pic
r,base=actions.r,actions.base
ROOT=r.WORK/'asphodel'
SHA='f69dac070715bc83f9c368793a34862ffac66dec4046cdd9a7beec8b88244215'


def read():
    return checkpoint.staged('Asphodel',SHA)


def review(cart):
    proof=tests.verify(cart)
    rows=tests.inventory(cart)
    body="""<h2>Business negotiations</h2>
    <aside>Julian can smile, make an offer or spread a rumor. The opponent can respond by name.
    The English follows Steam’s word order and the game still decides who acts and whether it works.</aside>
    <p>Both Pidona replays end with the opponent at 161,059. Providing capital puts Julian at 40,800.
    A failed Smile leaves him at zero. All 25 samples match the previous bids, selections and fees.
    We enabled the learned skills for Smile.</p>
    <h3>What we found beyond the first 203 properties</h3>
    <p>Four rival IDs pointed past the end of the original export. The next 52 names fill the rest of the
    cartridge table. The final blank cell stays blank. The grid and the message examples below use display
    substitutions in Mesen. They show lettering and spacing. The game may never offer some of these properties.</p>
    <section>"""
    for mode,i,caption in [('owners','24','Rashkuta Cartel and the Mung businesses'),
            ('owners','27','Three potential rivals, including Huang Products'),
            ('matrix','case-3','Eight wide letters and the full rumor'),
            ('matrix','case-28','Company Meeting with a live company title'),
            ('matrix','case-83','A failed skill names the parent company'),
            ('matrix','case-84','A repeated skill has no further effect')]:
        body+=pic(ROOT,actions.folder(cart,mode)/(i+'.png'),caption)
    body+='</section><p>All 255 names and 68 message patterns passed the lettering check. Of 536 message slots, 436 have English handling, 18 are empty and 82 still need review. Search for “Review” or “SFC draft” below.</p>'
    body+=checkpoint.search_table('Business inventory',['Table','Slot','SFC','English','Evidence'],
        ['<tr>'+''.join('<td>'+escape(str(v))+'</td>'for v in row)+'</tr>'for row in rows])
    pairs=[(caption,tests.before(mode)/f'{i}.png',actions.folder(cart,mode)/f'{i}.png')
           for mode,i,caption in [('smile',7,'Julian uses Smile'),('smile','resisted','The business resists'),
           ('capital',5,'The rival calls a meeting'),('capital',8,'The representatives calm down'),
           ('capital',12,'Same ending bid after providing capital')]]
    return 'Negotiations and property names',body,pairs,[('Notes',r.ROOT/'docs/asphodel.md'),
        ('Progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Asphodel',ROOT,base,actions.changes,SHA,review))
