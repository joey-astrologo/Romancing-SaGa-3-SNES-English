"""Verify the expanded reader, all nine reports, outpost orders and both accounts."""
from . import campaign as u,army_orders,field_samples,minstrel_check,story_space_check,cartridge_audit
from .trade_actions_check import trace,image
from .remaster import check

OFFICERS=('balanced','collins','patton')
OUTCOMES=dict(war=(10000,10175),goods=(10000,175),league=(10000,175),peace=(175,500000),treaty=(175,0))


def screens(lines):
    shots={}
    for n,rows in army_orders.layout().items():
        if n!=18795:
            lines[n]=dict(mode='m' if n>=55976 else 's',pages=(tuple(rows),))
    for key in (*u.BRIEFS,'standby'):
        shots[key,'menu']=[(18759,16,31)]+[(55976+2*j,96,135+16*j)for j in range(4)]
        if key!='standby':
            n,=u.LINES[u.BRIEFS[key]]
            pages=len(lines[n]['pages'])
            for j in range(1,pages+1):
                shots[key,'end' if j==pages else f'page{j}']=[(n,16,15,j)]
    for k,n in [('reinforce',19071),('loss',19442),('victory',19442),('west',19431),('peace',19174)]:
        shots[k,'end']=[(n,16,135)]
    for k,n in [('charge',18958),('retreat',19124)]:
        shots[k,'page1']=[(n,16,135)]
    shots['charge','end']=[(18958,16,135,2)]
    shots['retreat','end']=[(19124,16,135),(19132,16,23)]
    shots['loanne','page1']=[(19220,64,135)]
    shots['treaty','end']=[]
    shots['standby','end']=[]
    for k in OFFICERS:
        shots[k,'page1']=[(19007,16,23)]
        shots[k,'menu']=shots[k,'page1']+[(n,16,135+16*j)for j,n in enumerate(u.CHOICES)]
    for k,ids in [('league',(76283,76287,76301)),('war',(76283,76251,76260)),('goods',(76324,76336))]:
        j=0
        for n in ids:
            for page in range(1,len(lines[n]['pages'])+1):
                j+=1
                shots[k,f'page{j}']=[(n,16,15 if n==ids[-1] else 135,page)]
    return shots


def account(key,pair):
    start,end=pair
    wallet,savings=OUTCOMES[key]
    check(len(start)==336 and start[:6]==(175).to_bytes(6,'little') and
          end==wallet.to_bytes(2,'little')+savings.to_bytes(4,'little')+start[6:],'Account '+key)


def earlier(before,cart):
    from . import maximus,minstrel
    count=0
    for scene,key in [(maximus,'hero0'),(minstrel,'recent')]:
        a,b=[scene.folder(c,key) for c in (before,cart)]
        check(trace(before,a)==trace(cart,b),'Earlier event timing '+key)
        files={p.name for p in a.glob('*.png')}
        check(files=={p.name for p in b.glob('*.png')} and 'page1.png' in files,'Earlier captures')
        for name in files:
            if (a/name).read_bytes()!=(b/name).read_bytes():
                # The tower shakes during the speech and the water animates.
                check((key,name) in {('hero0','page9.png'),('hero0','page13.png'),('recent','page4.png')},
                      'Earlier screen '+key+' '+name)
                masks=[{j for j,p in enumerate(image(d/name).getdata()) if p==(255,255,255)} for d in (a,b)]
                check(masks[0]==masks[1] and masks[0],'Earlier text '+name)
            count+=1
    return count


def verify(cart):
    before=u.base.read()
    lines,data=u.voices.directory(u,cart,u.groups(before))
    data.update(records=len(lines),selectors=minstrel_check.selectors(cart,u),**story_space_check.even_verify(cart))
    check(data['hits']=={k:v['blocks'] for k,v in data['regions'].items()},'Campaign marker count')
    check(cartridge_audit.paging(cart)=={1:61,2:84},'Help data')
    data['earlier']=earlier(before,cart)
    calls={k:f'{i:03X} 95F' for k,i in u.BRIEFS.items()}
    calls.update(standby='AB1 95F',peace='962',treaty='962',west='962',victory='ACA 962',loss='962',war='ADD')
    flag=(0xf546,41,19)
    reward=[(0xf4d6,15,13),(0xf4d8,16,32),flag]
    changes=dict(loss=[flag],victory=[flag],west=[(0xf4e2,100,120),flag],war=reward,league=reward,goods=reward,
                 peace=[(0xf4c3,0,2),(0xf4e2,100,110),flag],treaty=[(0xf4c3,0,7),flag],
                 loanne=[(0xf4aa,0,14),(0xf546,41,65)])
    for k in ('charge','reinforce','retreat'):
        changes[k]=[(0xf4c3,0,1),(0xf4e2,100,110)]
    for j,k in enumerate(OFFICERS,1):
        calls[k]='962 961'
        changes[k]=[(0xf4b9,0,j),(0xf4c3,0,1),(0xf4e2,100,120),flag]
    for key in u.CASES:
        logs=[trace(c,u.folder(c,key))for c in (before,cart)]
        for tag in ('fixture','beat','account'):
            a,b=[[v for _,t,v in log if t==tag]for log in logs]
            check(a==b,'Changed '+tag+' '+key)
            if tag=='beat':
                check(b==(['64','64']if key in OFFICERS else []),'Officer delays')
            if tag=='account' and key in OUTCOMES:
                account(key,list(map(bytes.fromhex,b)))
    shots=screens(lines)
    field_samples.verify(u,cart,lines,data,shots,calls,changes,waits=dict.fromkeys(OFFICERS,2),stops={'loanne':'35'})
    check({n for parts in shots.values() for n,*_ in parts}==set(lines),'Missing campaign record')
    return data
