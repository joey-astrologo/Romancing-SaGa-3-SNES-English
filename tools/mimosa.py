"""Private checkpoint for registration and the defensive auction."""
from html import escape
from . import trade_setup as setup,trade_setup_check as tests,checkpoint
r,base=setup.r,setup.base
ROOT=r.WORK/'mimosa'
SHA='f86236361d6bc8ed203db741d093382a0c6cbf9efeb618b5eaaca9d3ed4df829'


def read():
    return checkpoint.staged('Mimosa',SHA)


def review(cart):
    proof=tests.verify(cart)
    rows=tests.inventory(cart)
    body="""<h2>From starting a company to defending a purchase</h2>
    <aside>All 536 business message slots are accounted for. There are 467 English pointers,
    42 other English or live choices, one currency icon, eight superseded fragments and 18 empty slots.
    Search for “SFC placeholder” below to see the 19 numbered labels awaiting editing.</aside>
    <section><div><h3>Choose a name</h3>
    <p>Julian picks Group. The underline follows the suffix and disappears for the name alone.
    Another run uses eight W’s and Conglomerate. Backing out of assistant selection returns
    to Co. as it did in the previous build. We exercised all 14 suffixes in both directions around the ends.</p></div>
    <div><h3>Defend Pidona Fisheries</h3>
    <p>We forced a purchase and a challenge from Messana Caravan to reach the warning.
    The first and last rows now clear the edges of the window. Both runs finish the sample
    with 439,942 in capital and bids of 71,000 and 117,872. The rest of the auction and natural event triggers
    remain for playtesting.</p></div></section>
    <p>The inventory includes 255 properties and 26 trading towns. The message count includes
    slots reused across multiple screens. It measures implementation. The checks below cover selected
    assisted routes and do not establish that every entry occurs in play.</p>"""
    body+=checkpoint.search_table('Business inventory',['Table','Slot','SFC','English','Evidence'],
        ['<tr>'+''.join('<td>'+escape(str(v))+'</td>'for v in row)+'</tr>'for row in rows])
    shots=[('name',0,'Start a company in Pidona'),('cancel',1,'Decline the offer'),
           ('name',1,'First choice'),('name',4,'Julian chooses Group'),
           ('cycle',14,'No suffix'),('cycle',17,'Wrap back to Products'),
           ('wide',5,'Longest name and suffix'),('wide',6,'Assistant selection'),
           ('wide',8,'Back to the name'),('name',11,'Julian Group on the board'),
           ('raid',21,'A defensive takeover warning'),('raid',23,'First defensive bid'),
           ('raid',31,'Auction after the response')]
    before=base.read()
    pairs=[(caption,setup.folder(before,m)/f'{n}.png',setup.folder(cart,m)/f'{n}.png')for m,n,caption in shots]
    return 'Company setup and defense',body,pairs,[('Notes',r.ROOT/'docs/mimosa.md'),
        ('Progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Mimosa',ROOT,base,setup.changes,SHA,review))
