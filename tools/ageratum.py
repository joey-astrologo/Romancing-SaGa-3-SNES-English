"""Phase 4. Company lists, board labels, confirmation and initial bids."""
from html import escape
from . import checkpoint,trade_firms as firms,trade_firms_check as tests
from .fennel_preview import pic

r,base=firms.r,firms.base
ROOT=r.WORK/'ageratum'
SHA='d72129a47cd46b57fdde4f749b4b72bd5d04461bcad6328d853ffc0c9b662cd6'


def read():
    return checkpoint.staged('Ageratum',SHA)


def review(cart):
    proof=tests.verify(cart)
    data=tests.inventory(cart)
    left,right=[firms.ROOT/h[:8]for h in (base.SHA,SHA)]
    body="""<h2>Pidona · first business checkpoint</h2>
    <aside>All 203 company records passed an in-game lettering check. The new reader covers 26 trading towns and
    120 of the 536 business messages. Filter by “SFC draft” to see nine local names or “Review caller” for
    380 unclassified records. These include number fragments, repeated labels and dialogue.</aside>
    <section><div><h3>Company names</h3>
    <p>159 direct Steam pairs · 3 terms from other Steam entries · 9 drafts · 32 numbered slots.
    The picker leaves 12 pixels for the hand cursor. The first and third rows move one scanline inward.
    The widest Steam name is Messana-Bent Farms.</p></div>
    <div><h3>First funding action</h3>
    <p>Capital 100,000 · fee 20,400 · rival 141,688 · estimate 86,000. Julian receives 83,076.
    The wide name run receives 92,532. Each result matches the corresponding Polyanthus replay.
    The business entrance is assisted. The fixture leaves all bids to the game.</p></div></section>
    <p>The displayed Japanese amounts, market value and forecast labels, contribution sentence,
    remaining menus and later negotiations are still in progress. No purchase or natural unlock is claimed.</p>"""
    body+=checkpoint.search_table('Search the business inventory',['Table','Slot','SFC','English','Evidence'],
        ['<tr>'+''.join('<td>'+escape(str(value))+'</td>'for value in row)+'</tr>'for row in data])
    body+='<details><summary>All 23 assisted grid pages</summary><p>Only the displayed list IDs change. The selected property details stay on Messana Winery.</p><section>'
    for page in range(23):
        body+=pic(ROOT,right/'grid'/f'{page}.png',f'Companies {9*page}–{min(202,9*page+8)}')
    body+='</section></details>'
    pairs=[(title,left/key/(shot+'.png'),right/key/(shot+'.png'))for key,shot,title in [
        ('normal','board','Accounts · forecast and two towns'),
        ('normal','winery','Picker · Messana Winery'),('normal','sugar','Move right · Messana Sugar'),
        ('normal','fisheries','Pidona Fisheries'),('normal','confirm','Acquisition confirmation'),
        ('normal','bid','Day 1 · competing companies'),('normal','funds','Hans Trading and the funding menu'),
        ('normal','raised','First contribution · 83,076'),
        ('wide','board','Eight wide letters · one town'),('wide','raised','Long company title · 92,532')]]
    return 'Companies and first bids',body,pairs,[('Notes',r.ROOT/'docs/ageratum.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Ageratum',ROOT,base,firms.changes,SHA,review))
