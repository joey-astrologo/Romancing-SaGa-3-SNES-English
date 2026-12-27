"""Check all voices and both reunion paths up to their original preparation sequences."""
from . import abyss as u,field_samples,town_choices_check as town,residents_check,cartridge_audit
from .trade_actions_check import trace
from .remaster import check

PARTY='000 B4B A0D A37 A3B A3D'
CALLS={k:PARTY for k in ('julian','khalid','monika')}
CALLS.update(sarah='A22 000 B4B',solo=PARTY.replace('A3B','A39'))
BASE='000 B4B BC1 BD2 B8B BD3 BD4 BD5 B75 B74 BC1 BCC'
ORIGINAL=dict(julian=BASE,khalid=BASE,solo=BASE+' BCD',monika='000 B4B BC1 BD2 B8B B8C BD3 BD4 B74 BC1 BCC')
NAMES={k:u.voices.NAMES[role] if name=='stock' else name for k,(role,name,_) in u.ROLES.items()}


def screens():
    shots={}
    for k,(role,_,_) in u.ROLES.items():
        def add(j,n,x=16,y=15,p=1):
            shots[k,'page'+str(j)]=[(n,x,y,p)]
        if k=='sarah':
            add(1,44431,48,127)
            add(2,44437)
            add(3,44444)
            for j in range(2):
                add(4+j,44454,48,127,1+j)
            for j in range(3):
                add(6+j,44465,96,15,1+j)
            add(9,44479)
            continue
        add(1,44134,48,143)
        add(2,44143)
        text=[(44143,16,15,2),(44151,16,31),(44153,16,47),(44156,16,63)]
        shots[k,'page3']=text
        for j in range(1,4):
            shots[k,'beat'+str(j+1)]=text[:j]
        add(4,44160)
        for j in range(3):
            add(j+5,44168,p=j+1)
        shots[k,'beat6']=[(44186,16,15)]
        shots[k,'page8']=[(44186,16,15),(44189,16,47)]
        add(9,(44195,min(4,role)))
        offset=int(k=='khalid')
        if offset:
            add(10,(44195,role),p=2)
        text=[(44242,16,15),(44244,16,31),(44248,16,63)]
        for j in range(1,4):
            shots[k,'beat'+str(j+6)]=text[:j]
        add(10+offset,44242)
        add(11+offset,(44256,role))
        add(12+offset,(37514 if k=='solo' else 37551,role))
        for j in range(2):
            add(13+j+offset,(44304,min(4,role)),80,15,j+1)
    return shots


def directory(cart):
    groups=u.groups(u.base.read())
    survey=cartridge_audit.survey(cart)
    lines={}
    data=dict(regions={})
    gates=0
    for bank,ids in u.BANKS.items():
        subset={i:groups[i] for i in ids}
        rows,stats=town.directory(cart,subset,bank=bank,survey=survey)
        data['regions'][bank]=stats
        check(not (rows.keys()&lines.keys()),'Repeated Abyss voice')
        lines.update(rows)
        for i,group in subset.items():
            start,end=residents_check.bounds(cart,i)
            roles=u.SPEAKERS if i in (0xa39,0xa3b) else range(8)
            gates+=u.voices.check_gates(cart,start,group,roles=roles)
            if i==0xa20:
                # Each outcome skips exactly one call. Return after the shared pause.
                check(cart[start:end].count(u.h('0a372c4f4041f019f34500014e024e040a394e020a3b2c2a2b044d280a3d2c2a'))==1,
                      'Wrong party response branch')
    numbers=set(sum(u.LINES.values(),()))
    check(gates==5 and {row['number'] for row in lines.values()}==numbers,'Abyss dialogue')
    data.update(records=len(numbers),versions=len(lines),gates=gates,scripts=len(u.LINES))
    for key in ('size','blocks','pages'):
        data[key]=sum(stats[key] for stats in data['regions'].values())
    return lines,data


def verify(cart):
    lines,data=directory(cart)
    shots=screens()
    check({lines[n]['number']for parts in shots.values() for n,*_ in parts}==set(sum(u.LINES.values(),())),
          'Unseen record')
    data=field_samples.verify(u,cart,lines,data,shots,CALLS,{k:[(0xf546,41,19)] for k in u.CASES},
          original=ORIGINAL,waits={k:4 if k=='sarah' else 10 for k in u.CASES},
          stops={k:v[:2].upper()for k,v in u.STOPS.items()},names=NAMES)
    for k in u.CASES:
        logs=[trace(c,u.folder(c,k)) for c in (u.base.read(),cart)]
        def values(name):
            a,b=([v for _,kind,v in log if kind==name] for log in logs)
            check(a==b,'Changed '+name+' '+k)
            return a
        check(values('door')==['1000'] and len(values('name'))==1,'Abyss entrance')
        check(values('count')==([] if k=='sarah' else ['F319 1'] if k=='solo' else ['0100 0']),'Party branch')
        data['samples'][k].update(beats=values('beat'),leader=values('leader'))
        check([int(v)for v in values('beat')]==([64,128,64] if k=='sarah' else [64,32,64,64,32,32,64,64,64]),
              'Reunion timing')
    return data
