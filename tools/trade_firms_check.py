"""Check the business reader, assisted Pidona route and all company cells."""
from contextlib import closing
import sqlite3
from PIL import Image
from . import trade_firms as t,business,teak_names,teak_suffix
from .remaster import check

r=t.r


def directory(cart):
    names=t.source(cart)
    towns=t.towns(cart)
    labels=t.messages(cart)
    for start,limit,rows in ((0x1800,203,names),(0x19a0,73,towns),(0x6240,536,labels)):
        for i in range(limit):
            a=0x6c0000+start+2*i
            ptr=int.from_bytes(cart[a:a+2],'little')
            if i not in rows:
                check(not ptr,'Unexpected English pointer')
                continue
            raw=t.encoded(rows[i][1])
            pos=0x6c0000+ptr
            check(ptr and cart[pos:pos+len(raw)]==raw,'Business text '+str(i))
    check(cart[0x6c2d00:0x6c3260]==t.glyphs(),'Company font')
    for rows,budget in [(names,116),(towns,96),(labels,256)]:
        for _,s,_ in rows.values():
            check(t.batch.width(s)<=budget,'Business width '+s)
    for i in range(7,13):
        check(t.batch.width(labels[i][1])<=110,'Negotiation width')
    check(t.batch.width(labels[18][1])<=128,'Forecast tile')
    return names,towns,labels


def inventory(cart):
    names,towns,messages=directory(cart)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        data=db.execute("select slot,decoded,raw from descriptions where section='business' order by slot").fetchall()
        prior=dict(db.execute("select id-947,en from strings where category='system' and id between 960 and 962"))
    rows=[]
    for kind,records in [('Company',names),('Town',towns)]:
        rows.extend((kind,i,jp,en,origin)for i,(jp,en,origin) in records.items())
    for i,jp,raw in data:
        if i in messages:
            _,en,source=messages[i]
        elif i in prior:
            en,source=prior[i],'Opening menu'
        elif 173<=i<=186:
            en,source=teak_suffix.LABELS[i-173],'Live title only'
        elif i==293:
            en,source=teak_suffix.proof.t.question('{hero}'),'First prompt'
        elif not raw:
            en,source='','Empty'
        else:
            en,source='','Review caller'
        rows.append(('Message',i,jp,en,source))
    return rows


def ink(im,label,x,y,width,color=(0,0,0),scale=1):
    fg=t.latin.compose(label,t.batch.FONT)[0] if label else set()
    expected={(x+(u-1)*scale+dx,y+2*v+dy)for u,v in fg for dx in range(scale)for dy in (0,1)}
    got={(u,v)for u in range(x,x+width)for v in range(y,y+32)if im.getpixel((u,v))==color}
    check(expected==got,f'Business lettering {label} at {x},{y} missing {len(expected-got)} extra {len(got-expected)}')


def grid(cart):
    folder=t.ROOT/r.sha(cart)[:8]/'grid'
    check((folder/'sha256.txt').read_text()==r.sha(cart),'Company image hash')
    trace=r.read_trace(folder)
    check(trace[-1][1:]==('done','grid'),'Grid sweep incomplete')
    companies=[business.render(cart,'japanese',s) for _,tag,s in trace if tag=='render' and s.startswith('company ')]
    names=t.source(cart)
    for page in range(23):
        with Image.open(folder/f'{page}.png') as image:
            im=image.convert('RGB')
        for cell in range(9):
            i=page*9+cell
            check(companies[page*12+cell]=='c'+str(i if i<203 else 255),'Wrong displayed company')
            ink(im,names[i][1] if i<203 else '',60+160*(cell%3),208+30*(cell//3),116)
    return len(names)


def compare(left,right,wide):
    removed={53,55,178 if wide else 175}
    def renders(rows,skip):
        return [s for _,key,s in rows if key=='render' and not
                (skip and s.startswith('message ') and int(s.split()[1]) in removed)]
    check(renders(left,True)==renders(right,False),'Company, goods or bidding calls')
    check([row for row in left if row[1]=='screen']==[row for row in right if row[1]=='screen']
          ==[(i,'screen',shot)for i,shot in business.SHOTS.items()],'Trade input timeline')
    def sample(rows):
        return [(i,s.split())for i,key,s in rows if key=='state']
    check(len(sample(left))==len(sample(right))==9,'Trade samples')
    for (i,a),(j,b) in zip(sample(left),sample(right)):
        # $0A00 is direct-page scratch. It holds the estimate on the funding list.
        check(i==j and len(a)==len(b)==8 and a[:7]==b[:7],'Different trade state')
        if i in (1200,1260,1920):
            check((a[7],b[7])==(('00000600','00000100')if i==1920 else ('000002D5','000005ED')),'Unexpected scratch')
        else:
            check(a[7]==b[7],'Different company estimate')
    check(right[-1]==left[-1]==(2220,'done','raised'),'Incomplete trade')
    check(sample(right)[-1][1][6]==('00092532' if wide else '00083076'),'Contribution')
    return len(sample(right))


def visuals(folder,wide):
    def shot(key):
        with Image.open(folder/(key+'.png'))as image:
            return image.convert('RGB')
    name='WWWWWWWW'if wide else 'Julian'
    title=teak_suffix.title(name,5 if wide else 2)
    teak_names.check_name(folder/'board.png',name,label=title)
    board=shot('board')
    for args in [('Q',348,30,10),('Points',424,30,45),('Co.: Pidona',404,222,72),
                 ('Capital',64,286,80),('Funds /',64,318,46),('Assets / Rank',64,254,81),
                 ('Next Earnings Forecast',64,350,128),('Operates in',96,382,63),
                 ('town.'if wide else 'towns.',177,382,36),('Businesses:',352,382,62)]:
        ink(board,*args)
    for key,company,item in [('winery','Messana Winery','Wine'),('sugar','Messana Sugar','Sugar'),
                             ('fisheries','Pidona Fisheries','Fish')]:
        im=shot(key)
        ink(im,'Which property would you like to acquire?',128,94,256)
        ink(im,company,80,334,128)
        s='Item: '+item
        ink(im,s,96,398,t.batch.width(s)-1)
    im=shot('confirm')
    for args in [('You sure?',128,94,88),('Other Party: Pidona Fisheries',80,208,175),
                 ('Co.: Pidona',404,208,72),('Assets/Rank',224,238,74),('Businesses:',96,238,64),
                 ('A local and trustworthy company.',96,268,280),('Pidona Fisheries Company',327,334,142)]:
        ink(im,*args)
    for key in ('bid','raised'):
        im=shot(key)
        ink(im,'Pidona Fisheries',85,350,94)
        ink(im,title,310 if wide else 343,350,161)
        ink(im,'Bid',248,382,26)
    im=shot('funds')
    ink(im,'Hans Trading',60,318,116,(0,0,198))
    ink(im,'Messana-Bent Farms',220,318,116)
    ink(im,'Estimate',304,286,50)
    ink(im,'Request Funds',280,112,198,(198,0,0),2)
    ink(im,'Request from Group',280,144,214,scale=2)
    ink(im,'Provide Funds',280,176,189,scale=2)


def verify(cart):
    rows=inventory(cart)
    results={'grid':grid(cart),'towns':len(t.towns(cart)),'messages':len(t.messages(cart)),
             'unresolved':sum(row[-1]=='Review caller'for row in rows)}
    for mode in ('normal','wide'):
        left,right=[t.ROOT/h[:8]/mode for h in (t.base.SHA,r.sha(cart))]
        check((left/'sha256.txt').read_text()==t.base.SHA and (right/'sha256.txt').read_text()==r.sha(cart),'Trade recording')
        before,after=r.read_trace(left),r.read_trace(right)
        if mode=='normal':
            for _,key,s in after:
                if key=='render':
                    business.render(cart,'japanese',s)
            for i,key,s in after:
                if key=='state':
                    business.state(business.SHOTS[i],s,'japanese')
        results[mode]=compare(before,after,mode=='wide')
        visuals(right,mode=='wide')
    return results
