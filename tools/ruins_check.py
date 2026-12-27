"""Verify the overlapping reunion entry, speakers, inventory and menu paths."""
from . import ruins as u,field_samples,residents_check
from .trade_actions_check import trace
from .remaster import check


def ship(cart,a,b):
    entry=u.town.archive()[0][0x8c]
    check(entry['alternate_edges']==[
        dict(source=0x3a2c2b,target=0x3a2c30,kind='glyph',op=[204,[]]),
        dict(source=0x3a2c2e,target=0x3a2c33,kind='destination',event=0xed)],'Ship alternate edges')
    # Validate both tests, including the impossible two-leader combination.
    for kat in (False,True):
        for ellen in (False,True):
            pc=a
            for _ in range(7):
                op=cart[pc]
                if op==0x33:
                    flag,test=cart[pc+1:pc+3]
                    check(flag in (0x37,0x31) and test==0xcc,'Ship flag')
                    pc+=3 if (kat if flag==0x37 else ellen)else 5
                elif op==0x4e:
                    pc+=2+cart[pc+1]
                else:
                    break
            if kat and not ellen:
                check(pc==a+12 and cart[pc:pc+2]==u.h('00ed'),'Katarina destination')
            else:
                check(pc==a+14 and pc<b and cart[pc:pc+3]==u.h('4d33a9'),'Reunion greeting')


def directory(cart):
    before=u.base.read()
    groups=u.groups(before)
    lines,data=u.voices.directory(u,cart,groups,relocated={0x8c:ship})
    numbers=set(sum(u.LINES.values(),()))
    check({row['number']for row in lines.values()}==numbers and data['gates']==6,'Reunion speakers')
    data['records']=len(numbers)
    for i in u.LINES:
        _,_,tail,_=list(u.captain.passages(i,before,u.INDEX))[-1]
        if i==0x588:
            tail=u.h('2b38')+tail[2:]
        _,end=residents_check.bounds(cart,i)
        check(cart[end-len(tail):end]==tail,'Changed exit '+hex(i))
    return lines,data


def screens():
    shots={('pub','end'):[(68409,56,15)],('kat','page1'):[(29962,16,31)],('kat','end'):[(29962,16,31,2)],
           ('party','end'):[((53209,6),16,31)]}
    for j,key in enumerate(('page1','page2','end'),1):
        shots['alloces',key]=[(52933,16,135,j)]
    for key in ('hunter','woods','lord'):
        shots[key,'end']=[(80553,16,31,2),((80701,u.ROUTES[key][1]),16,135)]
    for key in ('stone','empty','monika'):
        empty=((53020,u.ROUTES[key][1]),16,15)
        shots[key,'beat1']=[empty]
        shots[key,'page1']=[empty,(53048,16,31)]
        for j in (1,2,3):
            shots[key,'beat'+str(j+1)]=[(n,16,15+16*k) for k,n in enumerate((53057,53060,53063)[:j])]
    for key in ('sister','julian','sarah','ellen','elder'):
        i,role,*_=u.ROUTES[key]
        greet,yes,no=u.LINES[i]
        first=((greet,role),16,31)
        shots[key,'page1']=[first]
        shots[key,'menu']=[first,(yes,96,135),(no,96,151)]
    for key in ('ship','wreck','lost'):
        first=((53353,4 if key=='wreck'else 0),16,31)
        tale=(53373,16,15)
        reply=(53385,16,135)
        shots[key,'page1']=[first]
        shots[key,'page2']=[first,(53365,96,135)]
        shots[key,'page3']=[tale]
        shots[key,'end'if key=='lost'else 'page4']=[tale,reply]
        if key!='lost':
            shots[key,'menu']=[tale,reply,(53392,16,151),(53394,16,167)]
    for key in ('warm','cold'):
        first=((71096,u.ROUTES[key][1]),16,135)
        shots[key,'page1']=[first]
        shots[key,'menu']=[first,(71132,16,151),(71134,16,167)]
    for key in ('rest','skip'):
        shots[key,'menu']=[(71163,64,135),(71165,64,151)]
    return shots


def verify(cart):
    lines,data=directory(cart)
    before=u.base.read()
    shots=screens()
    check(set(u.LINES)=={0x590}|{i for i,*_ in u.CASES.values()}-{0x58c},'Unsampled event')
    check({lines[n]['number'] for parts in shots.values() for n,*_ in parts if n in lines}==
          set(sum(u.LINES.values(),())),'Unpictured source')
    lines[80553]=u.town.groups(u.town.base.read())[0x58c][0][0]
    lines[29962]=u.residents.source(u.residents.base.read())[0xed]
    calls=dict(kat='0ED',hunter='590',woods='590',lord='590')
    original=dict(warm='BB4',cold='BB4',stone='B85',monika='B85 B86',empty='B85',
                  sister='085 086',sarah='085',julian='085',ellen='088',elder='088',party='088',
                  hunter='590 B8B B8E',lord='590 B8B B8E',woods='590 B8B B8C B8E B8F')
    changes={k:[(0xf4fa,0,4)]for k in ('stone','monika','empty')}
    for key,(i,role,*_)in u.ROUTES.items():
        for c in (before,cart):
            log=trace(c,u.folder(c,key))
            check([v for _,t,v in log if t=='leader']==[str(u.voices.ACTORS[role])],'Ruins lead')
            fixture={0x581:['1157'],0x99:['1000'],0x9a:['1000']}.get(i,[])
            check([v for _,t,v in log if t=='fixture']==fixture,'Map fixture')
            beats=[(f,int(v))for f,t,v in log if t=='beat']
            if i==0x588:
                times=[32]*4 if c is before else [32,32,56,56]
                check([v for _,v in beats]==times,'Inscription timing')
                for tick,delay in beats:
                    resume=next(f for f,t,v in log if t=='op' and f>tick)
                    check(resume-tick==2*delay+3,'Inscription duration')
            else:
                check([v for _,v in beats]==([128]if i==0x581 else []),'Changed wait')
    stops={k:v[:2].upper()for k,v in u.STOPS.items()}
    return field_samples.verify(u,cart,lines,data,shots,calls,changes,original=original,
        waits=dict(alloces=1,stone=4,empty=4,monika=4),stops=stops,names=u.NAMES)
