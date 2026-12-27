"""Verify the rat battle branches, actor-dependent speeches and return to town."""
from itertools import groupby
from . import nina as u,field_samples,town_choices_check as town,residents_check,cartridge_audit
from . import kyrdlund
from .trade_actions_check import trace
from .remaster import check

BATTLE='4f09104e1a022b4048000380670017202b4035708117382b084f0ff04e024e0419094e0219080b450b424f3a'
VICTORY='337233001c3386054e024e0536860f4e0336860e100135b6073685023386ee4e022e2e48000470101f03172e4b0028'


def directory(cart):
    before=u.base.read()
    groups=u.groups(before)
    survey=cartridge_audit.survey(cart)
    lines={}
    regions={}
    gates=0
    checked=set()
    for i,(rows,tail) in groups.items():
        pc,end=residents_check.bounds(cart,i)
        if i==0x19:
            head=u.h('001b'+BATTLE+VICTORY)
            native,_=residents_check.bounds(before,i)
            check(cart[pc:pc+len(head)]==before[native-0xc00000:native-0xc00000+len(head)]==head,
                  'Changed battle or victory controls')
            check(cart[end-5:end]==u.h('36870011aa'),'Changed quest handoff')
        for n,items in groupby(rows,key=lambda x:x['number']):
            block=list(items),b''
            gates+=u.voices.check_gates(cart,pc,block,shared_male=n in u.SHARED)
            pc+=len(u.town.compile_group(block).data)
        check(pc+len(tail)==end,'Nina size')
        checked.add(residents_check.bounds(cart,i))
    def relocated(image,a,b):
        check((a,b)in checked,'Unverified skip')
    for bank,ids in u.BANKS.items():
        subset={i:groups[i]for i in ids}
        rows,stats=town.directory(cart,subset,bank=bank,survey=survey,
                                  relocated={i:relocated for i in (0x12,0x19)})
        check(not rows.keys()&lines.keys(),'Repeated Nina line')
        lines.update(rows)
        regions[bank]=stats
    numbers=set(sum(u.LINES.values(),()))
    check({row['number']for row in lines.values()}|{42875}==numbers and gates==len(u.VOICED),'Missing Nina voice')
    data=dict(regions=regions,records=len(numbers),versions=len(lines),gates=gates,scripts=len(u.LINES))
    for k in ('size','blocks','pages'):
        data[k]=sum(v[k]for v in regions.values())
    return lines,data


def screens(k,lines):
    event,role,_,_=u.ROUTES[k]
    male=0 if role<4 else role
    if event==0x0e:
        return {'page1':[(42461,16,31)],'end':[(42471,64,39)]}
    if event==0x0f:
        shots={f'page{j}':[(42483,16,31,j)]for j in (1,2,3)}
        answer=[(42521,16,135),((37897,min(role,4)),16,151)]
        for j,name in enumerate(('page4','page5','end'),1):
            shots[name]=answer+[(42533,16,15,j)]
        return shots
    if event==0x12:
        return {'page1':[(42547,16,31)],'end':[(42547,16,31),((42552,male),96,135)]}
    if k=='saved':
        return {'end':[]}
    if k=='flee':
        return {shot:[((43305,0),16,135,j)]for j,shot in enumerate(('page1','page2','end'),1)}
    rats=[((43173,male),16,135),(43194,16,151),((43196,role),16,167),(43247,16,183)]
    shots={f'beat{j}':rats[:j]for j in range(1,5)}
    def after(n,voice,y):
        return y+16*len(lines[n,voice]['pages'][0])
    shots['beat5']=[((42765,role),16,135),((42800,role),16,after(42765,role,135))]
    if k=='hold':
        shots['reading']=shots['beat5']
    shots['beat6']=[(42946,96,143),((42953,min(role,4)),48,39)]
    shots['beat7']=[(42992,72,63)]
    greeting=((43001,male),16,23)
    shots['page1']=[greeting]
    for j in (1,2,3):
        shots[f'page{j+1}']=[greeting,(43047,16,127,j)]
    genius=((43059,male),16,23)
    shots['beat8']=[genius,(43047,16,127,3)]
    relief=[genius,(43081,16,after(43059,male,23))]
    shots['page5']=relief+[(43047,16,127,3)]
    for j in (1,2):
        shots[f'page{j+5}']=relief+[(43087,16,127,j)]
    shots['page8']=shots['end']=[((43110,role),16,23),(43087,16,127,2)]
    return shots


def verify(cart):
    before=u.base.read()
    lines,data=directory(cart)
    # The caller's question and earlier rat reactions are already English.
    lines[42483]=u.town.groups(u.town.base.read())[0x0f][0][0]
    for rows,_ in kyrdlund.groups(kyrdlund.base.read()).values():
        lines.update({s['line']:s for s in rows if s['number']in (43173,43194,43196,43247,43305)})
    calls,waits,deltas,stops,original,shots={},{},{},{},{},{}
    for k,(i,role,count,flags) in u.ROUTES.items():
        parts=screens(k,lines)
        shots.update({(k,name):v for name,v in parts.items()})
        if i==0x0e:
            deltas[k]=[(0xf474,0,4),(0xf4ab,0,240),(0xf4ac,0,1)]
        elif i==0x0f:
            original[k]='011 B77 BAA'
            calls[k]='011'
            deltas[k]=[(0xf4c1,32,48)]
        elif i==0x12:
            original[k]='B78'
        elif k=='saved':
            calls[k]='01B'
            deltas[k]=[(0xf4a4,77,78),(0xf4ac,0,2),(0xf4ad,80,240)]
        elif k=='flee':
            waits[k]=1
            calls[k]='01B 01C 01D'
            deltas[k]=[(0xf4a4,77,78),(0xf4ad,48,64)]
        else:
            stops[k]='11'
            waits[k]=9
            calls[k]='01B A47 A49'
            original[k]='01B B8E '+('B8F ' if role==7 else 'B90 ' if role>=4 else '')+'B75 B74 B78 BB4 BB5 B78 BB0'
            deltas[k]=[(0xf4a2,0,1),(0xf4a4,77,65),(0xf4ac,0,2),(0xf4ad,99,224)]
        logs=[trace(c,u.folder(c,k))for c in (before,cart)]
        def same(kind):
            a,b=([v for _,t,v in log if t==kind]for log in logs)
            check(a==b,'Changed '+kind+' '+k)
            return a
        jumps=[BATTLE,'1002' if k=='flee'else '1001']if i==0x19 else ['1002']if i==0x0e else []
        check(same('fixture')==jumps and same('leader')==[str(u.voices.ACTORS[role])],'Nina setup')
        check(same('held')==(['120']if k=='hold'else []),'Reading delay')
        check(same('beat')==(['32','64','64','32','64','64','32','32']if k in stops
                             else ['32']if k=='flee'else []),'Nina timing')
        check(sum(v.endswith(' 2C')for _,t,v in logs[1]if t=='op')==
              sum(s.startswith('page')for s in parts),'Missing pause '+k)
    captured={n for parts in shots.values()for n,*_ in parts if lines[n].get('number')in sum(u.LINES.values(),())}
    check(len(captured)==data['versions'],'Unseen Nina speech')
    data=field_samples.verify(u,cart,lines,data,shots,calls,deltas,original=original,waits=waits,stops=stops,names=u.NAMES)
    data['captured_versions']=len(captured)
    return data
