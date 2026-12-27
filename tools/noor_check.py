"""Verify Khalid's controller routes and the City of Kings conversation."""
from . import noor as u,field_samples,town_choices_check as town,residents_check
from .chicory_assist import encoded
from .trade_actions_check import trace
from .remaster import check

NAMES={k:'Khalid' if v=='stock' else v for k,v in {**u.OPENING,**u.NAMES}.items()}


def memory(key):
    shots={}
    # Only the active speaker clears at a page boundary. The other
    # speaker's last page must stay intact until both windows close.
    def dialogue(first,left,right,sequence):
        panels={}
        for j,(side,n,pages) in enumerate(sequence):
            x,y=right if side else left
            for page in range(1,pages+1):
                panels[side]=(n,x,y,page)
                shots['page'+str(first)]=list(panels.values())
                first+=1
    dialogue(1,(16,15),(16,119),[(0,59306,1),(1,59313,3),(0,59332,1),(1,59339,2),(0,59352,1)])
    dialogue(9,(48,39),(88,135),[(0,59454,1),(1,59460,3),(0,59470,1),(1,59476,2),
                                 (0,59488,2),(1,59502,3),(1,59512,2),(0,59526,1)])
    dialogue(24,(72,135),None,[(0,59534,2),(0,59541,1),(0,59545,1)])
    if key=='edited':
        for j in range(24,28):
            shots['hold'+str(j)]=shots['page'+str(j)]
    # The first bubble moves with Khalid. The three keyboard routes
    # start walking on different frames.
    x={'khalid':34,'edited':30,'wide':31}[key]
    shots.update(beat2=[(59384,x,71)],beat3=[(59384,61,71),(59386,61,87)],
                 beat4=[(59392,32,71)],beat5=[(59399,56,79)],beat6=[(59405,16,79)],
                 beat7=[(59412,64,159)],beat8=[(59418,112,47)],beat9=[(59418,112,47),(59420,112,63)],
                 beat10=[(59425,16,135)],beat11=[(59430,88,63)],beat13=[(59437,80,135)],beat15=[(59445,96,135)])
    return shots


def rumor():
    shots={('again','end'):[(14738,16,31)]}
    for k in ('rumor','long','short'):
        shots[k,'page1']=[(46762,16,31)]
        shots[k,'page2']=shots[k,'page1']+[(46767,96,135)]
        shots[k,'page3']=[(46775,16,15)]
        shots[k,'page4']=[(46775,16,15,2)]
        cry=[(46789,96,135),(46791,96,151)]
        shots[k,'beat1']=shots[k,'page4']+cry[:1]
        shots[k,'page5']=shots[k,'page4']+cry
        shots[k,'page6']=cry+[(46796,16,15)]
        shots[k,'page7']=cry+[(46796,16,15,2)]
        shots[k,'page8']=[(46796,16,15,2),(46814,96,135)]
        shots[k,'end']=[(46796,16,15,2),(46814,96,135,2)]
    return shots


def route(before,cart,key):
    logs=[trace(c,u.folder(c,key))for c in (before,cart)]
    def same(kind):
        a,b=([v for _,t,v in log if t==kind]for log in logs)
        check(a==b,'Changed '+kind+' for '+key)
        return a
    check(same('name')==[encoded(4,u.OPENING[key]).hex().upper()],'Typed name')
    check(same('request')==['84A'] and same('next')==['FCE400'],'Return to Sinon')
    check(same('map')==['000 0000 0000','24A 0078 0110'],'Map coordinates')
    # The clock is excluded. Each snapshot covers the party, inventory
    # and flags, including the name typed through the creation screen.
    for kind in ('start','state'):
        state,=same(kind)
        check(len(bytes.fromhex(state))==0x566,'Party length')
    for c,log,count in zip((before,cart),logs,(21,27)):
        ops=[(f,int(v[:6],16),int(v[7:],16))for f,t,v in log if t=='op']
        start,end=residents_check.bounds(c,0x847)
        check(ops[0][1]==start and ops[-1][1]==end-3 and c[end-3:end]==u.h('32084a'),'847 bounds')
        taps=[int(v)for _,t,v in log if t=='tap']
        pauses=[(f,ops[j+1][0])for j,(f,pc,cmd)in enumerate(ops)if cmd==44]
        check(len(pauses)==len(taps)==count==int(log[-1][2]),'Manual pages')
        for j,((wait,resume),tap) in enumerate(zip(pauses,taps),1):
            check(tap-wait==(136 if key=='edited' and j>=24 else 36) and tap<=resume<=tap+5,'Missed input')
    beats=[int(v) for _,t,v in logs[1] if t=='beat']
    check(beats==[32,16,32,32,56,16,16,16,32,16,32,32,56,16,16,44],'Call sequence')
    return dict(frames=[next(f for f,t,v in log if t=='next')for log in logs],beats=beats,
                closing=[b-a for a,b in pauses[-4:]],name=NAMES[key])


def verify(cart):
    before=u.base.read()
    groups=u.groups(before)
    lines,data=town.directory(cart,groups,bank=u.BANK)
    numbers=set(sum(u.LINES.values(),()))
    check(numbers=={row['number']for row in lines.values()},'Missing record')
    lines[14738]=dict(pages=(('Go to the City of Kings!',),),mode='s')
    shots=rumor()
    for key in u.OPENING:
        shots.update({(key,shot):parts for shot,parts in memory(key).items()})
    pixels,seen,menus=field_samples.lettering(u,cart,lines,shots,names=NAMES)
    check(seen==set(lines) and not any(menus.values()),'Missing screen')
    data.update(segments=data['records'],records=len(numbers),screens=len(shots),pixels=pixels)
    data['routes']={k:route(before,cart,k)for k in u.OPENING}
    changes={k:[(0xf477,0,32)] for k in u.CASES if k!='again'}
    waits={k:1 for k in changes}
    data['samples']={k:field_samples.compare(u,before,cart,k,[],dict(again='760'),changes,{},waits,{})
                     for k in u.CASES}
    return data
