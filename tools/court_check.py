"""Check the changed field scripts and both sides of the assisted conversations."""
from . import court as u,field_samples,residents_check
from .trade_actions_check import trace
from .remaster import check


def directory(cart):
    before=u.base.read()
    groups=u.groups(before)
    lines,data=u.voices.directory(u,cart,groups)
    numbers=set(sum(u.LINES.values(),()))
    check({row['number']for row in lines.values()}==numbers and data['gates']==2,'Court speakers')
    data['records']=len(numbers)
    for i in u.LINES:
        _,_,tail,_=list(u.captain.passages(i,before,u.INDEX))[-1]
        if i==0x50a:
            tail=u.h('2b70')+tail[2:]
        _,end=residents_check.bounds(cart,i)
        check(cart[end-len(tail):end]==tail,'Changed exit '+hex(i))
    return lines,data


def screens():
    shots={('nora','beat1'):[(64356,16,135)],('ring','page1'):[(52963,56,47)],
           ('intercept','page1'):[(50952,16,31)],('intercept','page2'):[(50952,16,31,2)],
           ('intercept','end'):[(50974,64,39)],('yo','end'):[(49541,32,55)],
           ('advice','page1'):[(58387,16,31)],('grail','page1'):[(46296,56,15)]}
    for key in ('sister','wide'):
        shots[key,'page1']=[(51157,16,15)]
        shots[key,'end']=[(51157,16,15,2)]
    for key in ('male','female'):
        for j in (1,2):
            shots[key,f'page{j}']=[((48698,0 if key=='male'else 4),16,15,j)]
    for key in ('gate','door','princess'):
        shots[key,'page1']=[(45501,120,143)]
        shots[key,'page2']=[((45514,0 if key=='gate'else 4),16,31)]
    return shots


def verify(cart):
    lines,data=directory(cart)
    before=u.base.read()
    shots=screens()
    check(set(lines)=={n for parts in shots.values()for n,*_ in parts},'Unseen text')
    for key,(_,role,*_)in u.ROUTES.items():
        for c in (before,cart):
            log=trace(c,u.folder(c,key))
            check([v for _,t,v in log if t=='leader']==[str(u.voices.ACTORS[role])],'Court lead')
            beats=[(f,int(v))for f,t,v in log if t=='beat']
            if key=='nora':
                first=32 if c is before else 112
                check([v for _,v in beats]==[first,32],'Departure holds')
                close,=[f for f,t,v in log if t=='op' and v.endswith(' 2A')]
                handoff,=[f for f,t,v in log if t=='handoff']
                check(close-beats[0][0]==2*first+3 and handoff-beats[1][0]==67,'Nora timing')
            else:
                check([v for _,v in beats]==([32]if key in ('gate','door','princess')else []),'Changed wait')
    original={'gate':'BE1','door':'BE1','princess':'BE1 BE2'}
    changes={'nora':[(0xf48e,16,19),(0xf4ca,1,17)]}
    stops={k:v[:2].upper()for k,v in u.STOPS.items()}
    return field_samples.verify(u,cart,lines,data,shots,{},changes,original=original,
        waits=dict(nora=2,gate=1,door=1,princess=1),stops=stops,names=u.NAMES)
