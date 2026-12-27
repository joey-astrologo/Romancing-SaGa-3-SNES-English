"""Reconcile the announcement slots and compare the paired Mesen results."""
from . import trade_results as t,impatiens
from .remaster import check
r,f=t.r,t.f
ink=t.base.tests.previous.ink
image=t.base.tests.image
NEWS=(326,328,351,329,337,338,339,335,336,340,341,345,346,347,348,349,350,342,343,344)


def inventory(cart):
    parent=t.base.read()
    parts,edits=t.layout(parent)
    for a,raw in parts.items():
        check(cart[0x6c0000+a:0x6c0000+a+len(raw)]==raw,'Quarter text')
    for a,_,ptr in edits:
        check(cart[a:a+2]==ptr,'Quarter pointer')
    labels=t.messages()
    rows=[]
    for kind,i,jp,en,src in t.base.tests.inventory(parent):
        if kind=='Message' and i in labels:
            en,src=labels[i]
            if i==70:
                en=t.SALE+'{ART_SELL}'+en
            if i in (71,74):
                en=t.CALL+'{GL_NAME}'+en
            if i==84:
                en+=' {T_SKILL}.'
        rows.append((kind,i,jp,en,src))
    check(sum(src.startswith('Review')for *_,src in rows)==36,'Business slot count')
    return rows


def limits(cart):
    check(tuple(325+n for n in cart[0x2f0a00:0x2f0a80] if n)==NEWS,'Quarter order')
    labels=t.messages()
    for i,(label,_)in labels.items():
        if 347<=i<=351:
            first,last=lines(label,i)
            check(f.batch.width(first)<=256 and f.batch.width(last)<=240,'Long notice')
        else:
            limit={45:256,46:128,47:64,48:128,52:8,56:24,82:128,84:128}.get(i,256)
            check(f.batch.width(label)<=limit,'Notice '+str(i))
    for i,(_,en,_)in t.base.base.panels.messages(cart).items():
        if 187<=i<=232:
            for n in (71,74):
                check(f.batch.width(t.CALL+en+labels[n][0])<=480,'Group request')
        if 85<=i<=106:
            check(f.batch.width(en+'.')<=128,'Learned skill')
    check(f.batch.width(t.SALE+labels[70][0])+16*8+5*4<=480,'Sale')
    check(f.batch.width(labels[333][0]+labels[334][0])+24<=256,'Abyss count')
    check(f.batch.width(labels[56][0])*10<=240,'Leader')


def lines(label,i):
    if i<347:
        return label,''
    cut=label.rindex('Pidona' if i!=351 else 'Dophore')
    return label[:cut].rstrip(),label[cut:]


def compare(left,right,mode):
    def values(data,tag):
        return [s for _,key,s in data if key==tag]
    if mode=='partners':
        def samples(data):
            return [(i,s.split()[:7])for i,k,s in data if k=='state']
        check(samples(left)==samples(right) and len(samples(left))==6 and
              values(left,'render')==values(right,'render'),'Partner list and return')
        return 6
    expected={'purchase':['acquired','initial','final'],
        'news':['acquired','learned','initial','final','gain','loss','abyss']+['news-'+str(i)for i in NEWS],
        'funding':['sale','second','partner']}[mode]
    check(values(left,'capture')==values(right,'capture')==expected,'Notice sequence')
    if mode=='funding':
        return 0
    quarter='439942 38 5 2 2 0' if mode=='purchase' else '541830 39 5 2 2 16'
    check(values(left,'quarter')==values(right,'quarter')==[quarter],'Quarter balance, rank, skills or ownership')
    check(values(left,'settled')==values(right,'settled')==['1056 60 1516'],'Unsettled bids')
    def states(data):
        return [(i,s.split())for i,k,s in data if k=='state']
    a,b=states(left),states(right)
    check(len(a)==len(b)==(27 if mode=='purchase' else 66),'Result samples')
    for (i,x),(j,y) in zip(a,b):
        check(i==j and x[:6]==y[:6],'Selection, fee, capital or rival bid')
        if i==2460:
            check(x[6:]==['00274197','00326802'] and y[6:]==['00287254','00313802'],'Funding animation')
        else:
            check(x[6]==y[6] and (i>=2700 or x[7]==y[7]),'Different contribution')
    return len(a)


def visuals(cart):
    purchase,news,funding=[t.folder(cart,m)for m in ('purchase','news','funding')]
    labels=t.messages()
    im=image(t.folder(cart,'partners')/'3.png')
    ink(im,'Funds /',128,126,46)
    for x,name in [(60,'Pidona Fisheries'),(220,'Messana-Bent Farms'),(380,'Huang Products')]:
        ink(im,name,x,254,116)
    for i in NEWS:
        first,last=lines(labels[i][0],i)
        im=image(news/f'news-{i}.png')
        ink(im,first,128,94,256)
        ink(im,last,128,126,240)
    for name,i,company in [('gain',330,'Huang Products'),('loss',331,'Messana-Bent Farms')]:
        im=image(news/(name+'.png'))
        ink(im,labels[i][0],128,94,256)
        ink(im,company,160,126,208)
    im=image(news/'abyss.png')
    ink(im,labels[333][0],128,94,147)
    impatiens.amount(im,12,291,94)
    ink(im,labels[334][0],291,94,93)
    for path,top,bottom in [(news/'learned.png','You learned','Advocate Justice.'),
                            (purchase/'acquired.png','You acquired:','Pidona Fisheries')]:
        im=image(path)
        ink(im,top,112,144,256,scale=2)
        ink(im,bottom,144,176,240,scale=2)
    for name,numbers,rank in [('initial',[1954000,79600,0],40),('final',[2535942,439942,0,360342],38)]:
        im=image(purchase/(name+'.png'))
        for label,x,y,width in [('These are the final numbers.',128,94,256),('Julian Company',48,222,150),
                ('Assets / Rank',64,254,81),('Capital',64,286,80),('Funds /',64,318,46),
                ('Current Earnings',64,350,128),('Operates in',96,382,63),('towns.',173,382,36),
                ('Businesses:',352,382,62)]:
            ink(im,label,x,y,width)
        for i,n in enumerate(numbers):
            impatiens.amount(im,n,432,254+32*i)
        impatiens.amount(im,rank,162,254)
        if name=='initial':
            ink(im,labels[56][0]*10,212,350,220)
    for path,i in [(purchase/'8.png',71),(funding/'second.png',74)]:
        t.base.tests.banner(path,t.CALL+'Claudius'+labels[i][0],True)
    t.base.tests.banner(funding/'partner.png',labels[76][0],True)
    im=image(funding/'sale.png')
    end=497-f.batch.width(labels[70][0])
    start=end-128-f.batch.width(t.SALE)+1
    ink(im,t.SALE,start,38,end-128-start)
    impatiens.amount(im,99999999999999,end,38)
    ink(im,labels[70][0],end,38,496-end)


def verify(cart):
    before=t.base.read()
    samples={}
    for mode in ('purchase','news','funding','partners'):
        a,b=(t.base.tests.trace(c,t.folder(c,mode))for c in (before,cart))
        samples[mode]=compare(a,b,mode)
    for a,b in [(0x44c09,0x44c3c),(0x45000,0x47745),(0x2f0000,0x300000),(0x3d7800,0x3d9800)]:
        check(cart[a:b]==before[a:b],'Unexpected rules or data change')
    limits(cart)
    visuals(cart)
    return dict(samples=samples,news=len(NEWS),slots=48,open=36)
