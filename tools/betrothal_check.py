"""Palace source, script and assisted screen checks."""
from . import betrothal as u,field_samples,residents_check,larkspur_quarters as quarters,larkspur_guardian as guardian
from .trade_actions_check import trace
from .remaster import check


def shared(cart,a,b):
    prefix=u.h('33be072e2e2a2a4f1d4f243330cc4e')
    check(cart[a:a+len(prefix)]==prefix,'Changed affinity test')
    pc=a+len(prefix)
    target=pc+1+cart[pc]
    check(a+len(prefix)+3<target<b and cart[pc+1]==0x28 and cart[target-2]==0x4e and
          target+cart[target-1]==b,'Thanks branch')
    check(b'\xff\xff'not in cart[pc+1:target] and b'\xff\xff'in cart[target:b],'Julian name slot')


def directory(cart):
    before=u.base.read()
    groups=u.groups(before)
    shared(cart,*residents_check.bounds(cart,0x431))
    def skip(image,a,b):
        i=0x428 if (a,b)==residents_check.bounds(image,0x428)else 0x432
        prefix=u.h('33bd074e'if i==0x428 else '272a2a2f4e')
        pc=image.index(prefix,a,b)+len(prefix)
        target=pc+1+image[pc]
        check(pc+2<target<b and image[target-1]==0x2e and
              image[target]==(0x33 if i==0x428 else 0x50),'Palace skip')
    lines,data=u.voices.directory(u,cart,groups,relocated={0x428:skip,0x432:skip})
    numbers=set(sum(u.LINES.values(),()))
    check({row['number']for row in lines.values()}==numbers and data['gates']==2,'Palace voices')
    data['records']=len(numbers)
    for i in (0x424,0x426,0x430,0x432,0x436):
        _,_,tail,_=list(u.captain.passages(i,before,u.INDEX))[-1]
        _,b=residents_check.bounds(cart,i)
        check(tail and cart[b-len(tail):b]==tail,'Changed palace transition')
    return lines,data


def screens(k):
    if k in ('duke','visit'):
        def top(n,j=1):return (n,16,15,j)
        monika=(51328,16,143)
        return dict(page1=[top(51236)],page2=[top(51236,2)],page3=[top(51236,2),(51245,16,135)],
                    page4=[top(51251)],page5=[top(51251,2)],page6=[top(51261),(51259,16,135)],
                    beat1=[top(51261),(51266,16,135)],beat3=[(51281,16,143)],
                    page7=[top(51295)],page8=[top(51304)],page9=[top(51304,2)],page10=[top(51321)],
                    page11=[top(51321),monika],page12=[top(51336),monika],page13=[top(51336,2),monika],
                    page14=[top(51356)],end=[top(51356,2)])
    if k in ('wedding','bride'):
        first=(51376,16,31)
        return dict(page1=[first],menu=[first,(51380,96,135),(51382,96,151)],beat1=[(51400,32,55)],
                    page2=[(51412,16,15)],page3=[(51424,16,15)],page4=[(51424,16,15,2)],
                    page5=[(51424,16,15,3)],page6=[(51447,96,103)],beat2=[(51458,16,15)],
                    page7=[(51458,16,15),(51462,16,31)],page8=[(51462,16,15,2)],
                    page9=[(51486,16,15)],page10=[(51486,16,15,2)],beat4=[(51498,144,119)],
                    beat6=[(51511,96,151)],page11=[(51524,16,111)],page12=[(51524,16,111,2)],
                    page13=[(51546,96,95)],page14=[(51556,16,15)],beat7=[(51556,16,15,2)],
                    beat8=[(51556,16,15,2)],page15=[(51575,16,119)])
    if k in ('julian','both'):
        a,b=(52126,16,15),(52148,16,31)
        return dict(page1=[a],page2=[a,(52138,96,135)],page3=[a,(52138,96,135,2)],page4=[b],
                    beat1=[b],page5=[b,(52158,16,135)],page6=[b,(52158,16,135,2)],
                    page7=[((51901,True),16,15)],page8=[((51901,True),16,15,2)])
    if k in ('fate','escape','elope'):
        a,b=(51811,16,135),(51843,16,135)
        shots=dict(page1=[a],page2=[a,(51822,16,15)],page3=[a,(51822,16,15,2)],
                   menu=[(51835,16,135),(51837,16,151)])
        if k!='fate':
            shots.update(page4=[b],beat1=[b],page5=[b,(51853,16,15)],page6=[b,(51853,16,15,2)],
                         page7=[b,(51853,16,15,3)])
        if k=='escape':
            shots.update(page8=[((51901,False),16,135)],page9=[((51901,False),16,135,2)])
        return shots
    if k=='escort':
        return dict(page1=[(51691,16,15)])
    if k in ('quiet','guard'):
        return dict(end=[(51684,16,31)]if k=='quiet'else [(51680,16,15)])
    if k in ('greet','wait'):
        shots=dict(end=[(51796,16,31),(51801,16,47)])
        if k=='wait':
            shots.update(beat1=[(51796,16,31)])
        return shots
    if k in ('hair','short'):
        first=(52012,16,15)
        pause=[first]+([(52028,16,31)]if k=='hair'else [])
        return dict(page1=[first],beat1=pause,end=pause+[(52022,16,47 if k=='hair'else 31)])
    if k=='stay':
        return dict(end=[(52001,16,15)])
    if k in ('walk','strict','full'):
        ask=(52033,16,15)
        if k=='full':
            return dict(end=[ask])
        shots=dict(menu=[ask,(52047,16,135),(52049,16,151)])
        if k=='walk':
            shots.update(page1=[(52070,16,15)],page2=[(52070,16,15,2)],page3=[ask])
        else:
            shots.update(page1=[ask],end=[(52079,16,15)])
        return shots
    role=0 if u.ROUTES[k][1]<4 else 4
    greet,ask=((51920,role),16,15),((51942,role),16,15)
    if k in ('lord','party'):
        return dict(end=[greet])
    return dict(page1=[greet],page2=[ask],menu=[ask,(51966,16,135),(51968,16,151)],
                **({'page3':[(51981,16,15)]}if k=='yes'else {'end':[(51975,16,15)]}))


def verify(cart):
    lines,data=directory(cart)
    before=u.base.read()
    shots={(k,shot):parts for k in u.ROUTES for shot,parts in screens(k).items()}
    check(lines.keys()<={n for parts in shots.values()for n,*_ in parts},'Unseen palace variant')
    lines.update({row['line']:row for row in u.town.groups(u.town.base.read())[0x425][0]})
    for n in (52126,52138,52148,52158):
        lines[n]=dict(mode='w',pages=quarters.PAGES[n])
    lines[51691]=dict(mode='w',pages=(tuple(guardian.TEXT[51691].rstrip('/').split('|')),))
    calls={'escort':'429','greet':'42F','wait':'42F','stay':'433 437','strict':'433 436 437 438',
           'walk':'433 436 437','full':'433 436 437'}
    waits={'wait':1}
    original,deltas={},{}
    for k in ('duke','visit'):
        calls[k]='A4D'
        original[k]=''
        waits[k]=4
        deltas[k]=[(0xf484,160,161),(0xf4aa,0,12),(0xf4c8,0,1)]
    for k in ('wedding','bride'):
        calls[k]='426'
        waits[k]=7
        deltas[k]=[(0xf492,0,64)]
    for k in ('fate','escape','elope','julian','both'):
        other=k in ('julian','both')
        calls[k]='43A 43C 431' if other else '42F 430'+(''if k=='fate'else ' 431')
        if k!='fate':
            waits[k]=1
            deltas[k]=[(0xf4c8,int(not other),8),(0xf4c9,0,32)if k=='elope'else (0xf4c9,96,128)]
    for k in ('hair','short'):
        calls[k]='433 434 435'
        waits[k]=1
        deltas[k]=[(0xf4b9,0,48 if k=='hair'else 16)]
    deltas['walk']=[(0xf4b9,16,48)]
    for k,(_,role,*_) in u.ROUTES.items():
        logs=[trace(c,u.folder(c,k))for c in (before,cart)]
        def same(kind):
            a,b=([v for _,t,v in log if t==kind]for log in logs)
            check(a==b,'Changed '+kind+' '+k)
            return a
        jumps=['112e','112d']if k in ('duke','visit')else []
        check(same('fixture')==jumps and same('leader')==[str(u.voices.ACTORS[role])],'Palace setup')
        same('beat')
        check(sum(v.endswith(' 2C')for _,t,v in logs[1]if t=='op')==
              sum(s.startswith('page')for s in screens(k)),'Missing pause '+k)
    stops={k:v[:2].upper()for k,v in u.STOPS.items()}
    return field_samples.verify(u,cart,lines,data,shots,calls,deltas,original=original,waits=waits,stops=stops,names=u.NAMES)
