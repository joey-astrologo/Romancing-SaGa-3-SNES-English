"""Grouped business amounts and funding responses."""
from PIL import Image
from . import checkpoint,trade_money as m
from .remaster import check
from .fennel_preview import pic

r,f,base=m.r,m.f,m.base
ROOT=r.WORK/'impatiens'
SHA='7251ab2c1c20e3dd468a8e7cdb03877cbf3a055758b7658e9c12bea2a7034959'


def read():
    return checkpoint.staged('Impatiens',SHA)


def compare(before,after,wide):
    def calls(trace):
        return [s for _,tag,s in trace if tag=='render' and not s.startswith('message 1 ')]
    check(calls(before)==calls(after),'Business calls changed')
    check(sum(s.startswith('message 1 ') for _,_,s in after)==1,'Expected only the template unit')
    def samples(trace):
        return [(i,s.split()) for i,k,s in trace if k=='state']
    def screens(trace):
        return [(i,s) for i,k,s in trace if k=='screen']
    check(screens(before)==screens(after)==list(base.tests.business.SHOTS.items()),'Input timeline')
    check(before[-1]==after[-1]==(2220,'done','raised'),'Incomplete trade')
    left,right=samples(before),samples(after)
    check(len(left)==len(right)==9,'Sample count')
    for (i,a),(j,b) in zip(left,right):
        check(i==j and a[:7]==b[:7] and len(a)==len(b)==8,'Bid, balance or selection changed')
        if i in (1920,2220):
            check((a[7],b[7])==('00000100' if i==1920 else '00000200','00000000'),'Auction scratch')
        else:
            check(a[7]==b[7],'Estimate changed')
    check(right[-1][1][6]==('00092532' if wide else '00083076'),'Funding result')
    return len(right)


def amount(im,value,end,y):
    text=f'{value:,}'
    x=end-8*len(text)+4*text.count(',')
    actual={(u,v) for u in range(x,end) for v in range(y,y+32) if im.getpixel((u,v))==(0,0,0)}
    expected=set()
    for char in text:
        glyph,advance=f.latin.letter(char,f.batch.FONT)
        expected.update((x+1+u,y+2*v+i) for u,v in glyph for i in (0,1))
        x+=advance+1
    check(expected==actual,f'{text} ending at {end},{y} missing {len(expected-actual)}, extra {len(actual-expected)}')


def figures(folder,wide=False,limits=False):
    def shot(label):
        with Image.open(folder/(label+'.png')) as im:
            return im.convert('RGB')
    ink=base.tests.ink
    board=shot('board')
    totals=(999,1000,10000,12345678901234) if limits else (1954000,100000,0,300000)
    for i,n in enumerate(totals):
        amount(board,n,432,254+32*i)
    bid=shot('bid')
    if limits:
        amount(bid,99999999999999,192,382)
        amount(bid,1234567890123,464,382)
        ink(bid,'Day',32,38,22)
        amount(bid,99,72,38)
        return
    amount(board,40,162,254)
    amount(board,1 if wide else 2,169,382)
    amount(board,4,426,382)
    ink(board,'town.' if wide else 'towns.',173,382,36)
    for key,fee,value,forecast,qty,x in [('winery',204000,2040000,182000,6,163),
            ('sugar',10400,104000,46000,5,169),('fisheries',20400,204000,80000,3,161)]:
        im=shot(key)
        amount(im,100000,480,30)
        amount(im,fee,368,126)
        ink(im,'Value:',96,366,40)
        ink(im,'Forecast:',280,366,56)
        amount(im,value,240,366)
        amount(im,forecast,464,366)
        amount(im,qty,x,398)
    im=shot('confirm')
    amount(im,20400,368,126)
    amount(im,80,314,238)
    amount(im,204000,464,238)
    amount(shot('funds'),86000,464,286)
    raised=shot('raised')
    n=92532 if wide else 83076
    for im,total in [(bid,0),(raised,n)]:
        amount(im,141688,192,382)
        amount(im,total,464,382)
    ink(raised,'You received',336,38,72)
    amount(raised,n,452,38)
    ink(raised,'aurums.',456,38,40)


def verify(cart):
    results={}
    check(r.sha(cart)==SHA,'Trade money build')
    for mode in ('normal','wide','boundaries'):
        folder=f.ROOT/SHA[:8]/mode
        check((folder/'sha256.txt').read_text()==SHA,'Amount recording')
        trace=r.read_trace(folder)
        if mode=='boundaries':
            check(trace[-1][1:]==('done','limits'),'Amount boundaries')
            figures(folder,limits=True)
            results[mode]='999, 1000, 10000, 13 and 14 digits, Day 99'
        else:
            parent=f.ROOT/base.SHA[:8]/mode
            check((parent/'sha256.txt').read_text()==base.SHA,'Parent recording')
            results[mode]=compare(r.read_trace(parent),trace,mode=='wide')
            figures(folder,wide=mode=='wide')
    return results


def review(cart):
    proof=verify(cart)
    left,right=[f.ROOT/h[:8] for h in (base.SHA,SHA)]
    body="""<h2>Pidona · from accounts to the first contribution</h2>
    <aside>Two Mesen replays use the same buttons on both builds. The fee remains 20,400,
    the rival bids 141,688 and Hans Trading estimates 86,000. Julian receives 83,076.
    The eight-letter test company receives 92,532 on both builds.</aside>
    <p>Amounts keep the original rounding. For example, Messana Winery displays 2,040,000
    and a fee of 204,000. The underlying value is still 2,060,000. The mark beside the
    amounts is the game’s currency icon. The two short captions are queued for editing.</p>
    <p>These are assisted starts. Later days, other account panels, purchasing and saving
    still need separate coverage.</p><details><summary>Display tests with injected values</summary>
    <p>These two screenshots use temporary values during drawing only. They check the comma
    boundaries and both ends of the bid area. The gameplay comparison below uses real balances.</p><section>"""
    for key,title in [('board','999 to 1,000 and 14 digits'),('bid','Day 99 and the maximum bid')]:
        body+=pic(ROOT,right/'boundaries'/(key+'.png'),title)
    body+='</section></details>'
    pairs=[(title,left/mode/(key+'.png'),right/mode/(key+'.png')) for mode,key,title in [
        ('normal','board','Accounts and rank'),('normal','winery','Messana Winery'),
        ('normal','sugar','Messana Sugar'),('normal','fisheries','Pidona Fisheries'),
        ('normal','confirm','Fee and rival assets'),('normal','bid','Day 1 · live bids'),
        ('normal','funds','Hans Trading · estimate'),('normal','raised','Julian · 83,076'),
        ('wide','raised','Wide name · 92,532')]]
    return 'Business amounts and bids',body,pairs,[('Notes',r.ROOT/'docs/impatiens.md'),
        ('Pace',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Impatiens',ROOT,base,m.changes,SHA,review))
