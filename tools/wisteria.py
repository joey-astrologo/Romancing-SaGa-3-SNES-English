"""Publish the paired business quarter and notification comparisons."""
from html import escape
from . import trade_results as results,trade_results_check as tests,checkpoint
r,base=results.r,results.base
ROOT=r.WORK/'wisteria'
SHA='5bd958bbffee73534bf5c3fadd3ff70eecfd02d1859071511dc8edbc59779eb7'


def read():
    return checkpoint.staged('Wisteria',SHA)


def review(cart):
    proof=tests.verify(cart)
    rows=tests.inventory(cart)
    body="""<h2>From a winning bid to the next quarter</h2>
    <aside>The group pledged 601,056 aurums. The rival bid 151,516.
    The replay then sets the win flag. The game records Pidona Fisheries as the fifth property,
    deducts 20,400 and moves Julian from rank 40 to rank 38.</aside>
    <section><div><h3>Quarterly results</h3><p>Both versions end with 439,942 in capital.
    During funding, one sample shows the coin animation one step ahead. The settled bids and
    all sampled balances match. The earnings row shows dots during calculation.</p></div>
    <div><h3>Assisted examples</h3><p>Another run triggers Advocate Justice, changes to the
    partnership and all 20 news notices. It finishes the quarter with 541,830 in both versions.
    The sale amount, partner list and alternate funding messages are separate display tests.</p></div></section>
    <p>The first group request now uses the shorter Steam call. The SFC text links the longer call to
    the second request. The SFC warning about cutting ties disappears automatically, so it ends with a period.</p>
    <p>Of 536 business message slots, 482 have English handling, 18 have no content and 36 remain for review.
    Search for “Review” or “SFC draft” in the directory. Company setup and the acquisition warning still need work.</p>"""
    body+=checkpoint.search_table('Business inventory',['Table','Slot','SFC','English','Evidence'],
        ['<tr>'+''.join('<td>'+escape(str(v))+'</td>'for v in row)+'</tr>'for row in rows])
    shots=[('purchase','acquired','A new property'),('news','learned','Advocate Justice'),
           ('purchase','initial','Results before the calculation'),('purchase','final','Results after the calculation'),
           ('partners','3','Partner list with three names'),('purchase','8','First group request'),
           ('funding','second','Second group request'),('funding','partner','Partner request'),
           ('funding','sale','Sale at the fourteen-digit limit'),('news','gain','Partner gains a property'),
           ('news','loss','Partner loses a property'),('news','abyss','Abyss League size')]
    texts=results.messages()
    shots.extend(('news','news-'+str(i),texts[i][0])for i in tests.NEWS)
    dirs={mode:(results.folder(base.read(),mode),results.folder(cart,mode))for mode in proof['samples']}
    pairs=[(caption,dirs[mode][0]/(n+'.png'),dirs[mode][1]/(n+'.png'))for mode,n,caption in shots]
    return 'Quarterly results and trade news',body,pairs,[('Notes',r.ROOT/'docs/wisteria.md'),
        ('Progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Wisteria',ROOT,base,results.changes,SHA,review))
