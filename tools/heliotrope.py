"""Compare the final four army reports with Japanese v1.1 and Caladium."""
from . import army_totals as m,checkpoint
from .remaster import check

base,r,prior=m.base,m.r,m.base.prior
ROOT=r.WORK/'heliotrope'
SHA='1f898009c2dfbb014dba3b37b4d61130a088538ad83372d920a9077323fa7df9'
HASHES=base.SHA,SHA


def read():
    return checkpoint.staged('Heliotrope',SHA)


def expected(ident,j,key,players):
    h,i=divmod(ident,256)
    points=set()
    def put(ink,y,x=0):
        points.update((x+u,8*y-1+v)for u,v in ink)
    def line(text,y,x):
        put(m.w.lettering(text,x),y)
    def number(n,y,x,width=4,step=8):
        for k,d in enumerate(f'{n:{width}d}'):
            if d!=' ':
                line(d,y,x+k*step)
    if i==9:
        title='Survivors Match'
        line(title,18,m.p.center(title))
        for y in (20,22):
            line('/',y,124)
        for side,x in enumerate((8,134)):
            actor=48
            amount=40
            if key=='teams':
                actor=h-1 if side else h+47
                amount=h-1 if side else 100-h
            elif side:
                actor=h-16 if key=='allies' else 4
            if side and (h in prior.CUSTOM or actor==4 and key=='allies'):
                line(prior.CUSTOM.get(h,'Luna'),20,x+1)
            else:
                put(m.t.m.title(*players[actor]),20,x)
            line('Soldiers:',22,x-1)
            number(amount*100,22,x+50,4,10)
    elif i==42:
        if j:
            line(m.HEAD,3,m.p.center(m.HEAD))
        if j!=1:
            number(h,5,65,3)
            line('trebuchet' if j else 'enemies hit!',5,92)
        if j==2:
            line('soldiers down.',7,65)
    else:
        line(m.HEAD,3,m.p.center(m.HEAD))
        if j or key=='counts':
            line('Survivors:',5,59)
            number(4000 if key=='show' else (99-h)*100,5,161)
        if i==3 and j==1:
            # Frame 100 is midway through the first draws of this label.
            put({(x,y) for x,y in m.w.lettering(m.LABELS[i],59) if x<88},7)
        if j==2 or key=='counts':
            line(m.LABELS[i],7,59)
            number(h*100,7,161)
    return points


def verify(cart):
    check(r.sha(cart)==SHA,'Wrong Heliotrope cartridge')
    players=m.t.m.names(cart)
    counts={}
    pictures=0
    for key in ('show','counts','siege','hits','match','teams','allies'):
        before,after=prior.cleome.folders(key,m.ROOT,(prior.JP,SHA))
        data=(before/'samples.tsv').read_bytes()
        cases=m.samples(key)
        n=sum(times[-1]+1 for times in cases.values())
        check(len(data.splitlines())==n and data==(after/'samples.tsv').read_bytes(),'Different army state '+key)
        counts[key]=n
        for i,times in cases.items():
            area=(8,143,248,191) if i%256==9 else (56,23,200,71)
            for j,_ in enumerate(times):
                path=f'{i}-{j}.png'
                prior.check_letters(before/path,after/path,area,expected(i,j,key,players),key+'/'+path)
                pictures+=1
    return dict(samples=counts,pictures=pictures)


def previous():
    return prior.previous(HASHES,extra=[
        (m.a,'names',9880,48),(m.c.u,'names',4690,56),(m.b.c.live,'start',325,11),
        (m.c,'warning',422,4),(m.c,'show',204,2),(m.c,'wait',298,3),
        (m.p,'sides',1704,12),(m.p,'show',413,26)])


def review(cart):
    from .fennel_preview import pic
    proof=verify(cart)
    proof['earlier']=previous()
    body="""<p>All 153 army messages with text now have English. The last four show
    live soldier counts, two commanders and the results of the trebuchet attack.
    The game still selects the names, computes the totals and advances the pages.</p>
    <p>Assisted Snes9x checks matched 6,999 samples against Japanese v1.1 and checked
    all 69 captures for lettering and surrounding graphics. Earlier scenes matched
    Caladium in 38,961 samples and 607 pictures. Army tactics and the remaining
    battle inventory still need review.</p><h2>Counts and commander names</h2><section>"""
    root=m.ROOT/SHA[:8]
    for key,i,j,title in [('counts',99*256+3,0,'No survivors'),('counts',2562,0,'Four-digit totals'),
                          ('teams',2313,0,'Wide custom name'),('allies',4105,0,'Another captain'),
                          ('allies',69385,0,'Leaderless'),('hits',256+42,0,'Singular for editing'),
                          ('hits',255*256+42,2,'Three-digit siege result')]:
        body+=pic(ROOT,root/key/f'{i}-{j}.png',title)
    items=[]
    for key,i,j,title in [('show',2,2,'Soldiers defeated'),('show',3,2,'Casualties'),
                          ('match',9,0,'Survivors Match'),('siege',42,0,'Hits'),('siege',42,2,'Trebuchet losses')]:
        dirs=prior.cleome.folders(key,m.ROOT,HASHES)
        items.append((title,*(d/f'{i}-{j}.png' for d in dirs)))
    return 'Army battle reports',body+'</section>',items,[('Technical notes',r.ROOT/'docs/heliotrope.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Heliotrope',ROOT,base,m.changes,SHA,review))
