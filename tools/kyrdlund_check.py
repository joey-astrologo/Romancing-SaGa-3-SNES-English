"""Check the cave voices, both Paul branches and Nina's introduction."""
from itertools import groupby
from . import kyrdlund as u,field_samples,town_choices_check as town,residents_check,cartridge_audit
from .trade_actions_check import trace
from .remaster import check

# The original requests include Japanese word endings and honorifics.
ORIGINAL={
    'again':'BB0 B85','chewing':'BB3 B7A B7C','danger':'BB0 B85 B86 01D BB1 BB2','door':'B9B',
    'ellen':'B91 B93 B75 B74 B94 B95 B98','escape':'BB0 B85 01D BB1',
    'friends':'B9B B9D 020 B77 B9E B9F BA0 BA1 022 BAE BA5 BA6 BA7 021 B77 BA9 BAA BAB BAC BAD',
    'group':'B91 B75 B74 B94 B95 B9A','khalid':'B9B 020 B77 B9E B9F BA1 022 B78 BAE BA5 BA6 BA7 B9E',
    'known':'B9B B9C 020 B77 B9E B9F BA1 022 BAE BAF BA5 BA8 B9E','lady':'B91 B93 B75 B74 B94 B95 B99',
    'lord':'B91 B92 B75 B74 B94 B95 B96','mayor':'B91 B92 B75 B74 B94 B95',
    'paul':'B9B B9C 020 B77 B9E B9F BA1 BA2 022 B78 BAE BAF BA5 021 B77 BA9 BAA BAB BAC BAD',
    'quiet':'','rats':'BB3 B7A B7C','rescue':'B9B 020 B77 B9E B9F BA1 022 B78 BAE BA5 BA6 B9E',
    'sarah':'B91 B75 B74 B94 B95 B97',
}


def directory(cart):
    groups=u.groups(u.base.read())
    survey=cartridge_audit.survey(cart)
    lines={}
    regions={}
    gates=0
    checked=set()
    for i,(rows,tail) in groups.items():
        pc,end=residents_check.bounds(cart,i)
        for n,items in groupby(rows,key=lambda x:x['number']):
            block=list(items),b''
            gates+=u.voices.check_gates(cart,pc,block,shared_male=n in u.SHARED)
            pc+=len(u.town.compile_group(block).data)
        check(pc+len(tail)==end,'Cave size')
        if i in (0x1b,0x1d):
            # The two original skips over Japanese glyphs are wholly
            # inside voiced text. Verify their replacements above.
            checked.add(residents_check.bounds(cart,i))
    def relocated(image,a,b):
        check((a,b)in checked,'Unverified skip')
    for bank,ids in u.BANKS.items():
        subset={i:groups[i]for i in ids}
        rows,stats=town.directory(cart,subset,bank=bank,survey=survey,
                                  relocated={i:relocated for i in (0x1b,0x1d)})
        check(not rows.keys()&lines.keys(),'Repeated cave line')
        lines.update(rows)
        regions[bank]=stats
    numbers=set(sum(u.LINES.values(),()))
    check({row['source']for row in lines.values()}==numbers and gates==len(u.VOICED),'Missing cave voice')
    data=dict(regions=regions,records=len(numbers),versions=len(lines),gates=gates,scripts=len(u.LINES))
    for k in ('size','blocks','pages'):
        data[k]=sum(v[k]for v in regions.values())
    return lines,data


def screens(k):
    event,role,rat,met,_=u.ROUTES[k]
    male=0 if role<4 else role
    if event==0x1b:
        if rat!=6:
            return {'end':[]}
        parts=[((43173,male),16,135),(43194,16,151),((43196,role),16,167),(43247,16,183)]
        return {'beat'+str(j):parts[:j] for j in range(1,5)}
    if event==0x1c:
        if rat!=3:
            return {'end':[((43263,role),16,135)]}
        count=3 if role==0 else 2
        return {('end' if j==count else f'page{j}'):[((43305,role),16,135,j)]for j in range(1,count+1)}
    if event==0x1e:
        shots={'page1':[((43439,male),16,135)],'page5':[((43467,role),16,135)],'end':[((43556,role),16,135)]}
        for n,start,count in ((43458,2,3),(43540,6,4)):
            for j in range(count):
                shots[f'page{start+j}']=[(n,16,23,j+1)]
        return shots
    door=[((43570,min(role,4)),64,135)]
    if rat!=4:
        return {'end':door}
    shots=dict(page1=door,page2=[(43598,48,39)],page3=[((43606,role),64,135)],
               beat1=[(43639,48,39)],page4=[((43664,role),24,15)])
    j=5
    def add(*parts):
        nonlocal j
        shots[f'page{j}']=list(parts)
        j+=1
    if not met&1:
        add(((43976,male),24,15))
        add(((44002,0x22),64,39))
    add(((44002,0x20),64,39))
    add(((43710,role),24,15))
    for p in (1,2,3):
        add((43758,16,23,p))
    reply=((36910,role),16,135)
    add((43758,16,23,3),reply)
    add(reply,(43782,16,23))
    if met&2:
        add((43782,16,23),(43864,16,135))
        add((43864,16,135),(43870,16,23))
        add(((43883,role),16,135))
        add((43958,16,23))
        shots['end']=[(43958,16,23,2)]
    else:
        add(((43791,role),16,135))
        shots['end']=[(43859,64,39)]
    return shots


def paths():
    calls,waits,deltas={},{},{}
    for k,(event,role,rat,met,count) in u.ROUTES.items():
        if event==0x1b:
            if rat==6:
                deltas[k]=[(0xf4a2,0,1),(0xf4a4,77,65)]
                waits[k]=4
            else:
                deltas[k]=[(0xf4a4,77,78)]
        if event==0x1c:
            waits[k]=1
            if rat==3:
                calls[k]='01D'
                deltas[k]=[(0xf4ad,48,64)]
        if event==0x1e:
            deltas[k]=[(0xf4ad,32,48)]
        if event==0x1f and rat==4:
            waits[k]=3
            calls[k]='020 A41 022 A43 '+('021' if met&2 else 'A45')
            deltas[k]=[(0xf4ad,64,80)]
            if not met&1:
                deltas[k].append((0xf4c1,met*16,met*16+16))
    return calls,waits,deltas


def verify(cart):
    lines,data=directory(cart)
    shots={(k,shot):v for k in u.ROUTES for shot,v in screens(k).items()}
    calls,waits,deltas=paths()
    check({lines[n]['source']for parts in shots.values()for n,*_ in parts}==set(sum(u.LINES.values(),())),'Unseen record')
    data=field_samples.verify(u,cart,lines,data,shots,calls,deltas,original=ORIGINAL,waits=waits)
    before=u.base.read()
    for k,(event,role,rat,met,count)in u.ROUTES.items():
        logs=[trace(c,u.folder(c,k))for c in (before,cart)]
        def same(kind):
            a,b=([v for _,t,v in log if t==kind]for log in logs)
            check(a==b,'Changed '+kind+' '+k)
            return a
        jumps=['1002'] if event==0x1c else ['1001'] if event==0x1f and rat==4 else []
        check(same('fixture')==jumps and same('leader')==[str(u.voices.ACTORS[role])],'Cave setup')
        check(len([v for _,t,v in logs[1]if t=='op' and v.endswith(' 2C')])==
              sum(s.startswith('page')for s in screens(k)),'Missing pause '+k)
        data['samples'][k].update(beats=same('beat'),jumps=jumps)
    return data
