"""Goldenrod · Stanley, Faros, the dolphin and the bank."""
from html import escape
from . import contracts as u,contracts_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'goldenrod'
SHA='59d48fe8e949c3463dbf9862a9848215207873ccfd503e340e277a9087342e2a'


def read():
    return checkpoint.staged('Goldenrod',SHA)


def comparisons():
    def pair(k,title,old,new=None):
        def page(v):
            return 'page'+str(v) if isinstance(v,int) else v
        return k,title,page(old),page(new or old)
    for side,pay in [('Stanley','1,500'),('Faros','1,000')]:
        k=side.lower()
        d=int(side=='Faros')
        yield pair(k+'victory',side+' · the offer',1)
        if d:
            yield pair(k+'victory',side+' · the terms',1,2)
        yield pair(k+'victory',side+' · accept','menu')
        yield pair(k+'pass',side+' · decline','menu')
        yield pair(k+'victory',side+' · '+pay+' aurums up front',2,2+d)
        yield pair(k+'victory',side+' · into battle',3,3+d)
        yield pair(k+'defeat',side+' · defeat','end')
        yield pair(k+'victory',side+' · victory',4,4+d)
        if not d:
            yield pair(k+'victory',side+' · the second payment',4,5)
        yield pair(k+'victory',side+' · celebration','end')
    yield pair('dolphin','A dolphin?',1)
    yield pair('dolphin','The shopkeeper’s condition',2)
    yield pair('poor','Below 1,000 aurums','end')
    yield pair('purchase','Return with money',1)
    yield pair('purchase','Buying a Gothic Axe','shop3')
    yield pair('purchase','The pirate clue after the purchase','end')
    yield pair('special','Special goods',1)
    yield pair('sold','Sold out','end')
    yield pair('anna','The storeroom keeper',1)
    yield pair('anna','Anna’s permission',2)
    yield pair('bank','Money over the limit',1)
    yield pair('bank','The treasury','end')
    yield pair('card','Savings reach 1,000',2,3)
    yield pair('card','A special card',3,4)
    yield pair('card','Where to use it','end')
    yield pair('full','No room for the card','end')
    yield pair('lord','An exception for Mikhail',3)
    yield pair('lord','The apology','end')
    yield pair('withdraw','Withdraw 9,500 aurums','menu')
    yield pair('decline','Leave the balance alone','menu')
    yield pair('limit','Wallet already full','end')


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            table.append(f"<tr><th>{i:03X}</th><td>{row['line']}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'])}</td></tr>")
    body="""<aside>Harebell on the left, Goldenrod on the right. Compare both mercenary contracts,
    the dolphin clue, the storeroom and the bank. These scenes use the opening room in Mesen.
    The tests supply the battle outcome and skip the army map. The game handles both payments.</aside>
    <p>We compared 20 pairs of runs and checked every new passage on screen.
    A Gothic Axe purchase took 1,600 aurums from 2,000 and revealed the pirate clue.
    Both versions issued the bank card with a free slot and refused it with full bags.
    The wallet reached 10,000 with 1,500 left in savings, or 1,200 when withdrawing the last 700.</p>
    <p>The shop and wallet limit already had English text. Repeated Japanese pictures show where
    an English passage takes an extra page.</p>"""
    body+=checkpoint.search_table('Find a passage',('Event','Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Mercenaries and money',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                              ('Verification',r.ROOT/'docs/goldenrod.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Goldenrod',ROOT,base,u.changes,SHA,review))
