"""Check the five-gate conversation and the two remaining Anna replies."""
from itertools import groupby
from . import johannes as u,field_samples,town_choices_check as town,residents_check,fusion
from .trade_actions_check import trace
from .remaster import check

CALLS={k:'75D B49 75F' for k in u.ROLES}
CALLS.update(about='989',sister='985 989 98B',forecast='985 986 988')
ORIGINAL={k:'BC1 BDC '+('BDD ' if role==6 else '')+'75D B49 BA9 BAA 75F BCB' for k,role in u.ROLES.items()}
DELTAS={k:[(0xf546,41,58)] for k in u.ROLES}
DELTAS['about']=[(0xf4c7,0,16)]


def rescue(cart,start,end):
    # Flag 32 == 7 means Sarah is in the Abyss. A rejected test
    # skips a two-byte jump, then skips the entire first name and return.
    check(cart[start:start+6]==u.h('3332774e024e'),'Rescue flag')
    other=start+7+cart[start+6]
    check(start+7<other<end and cart[other-1]==46 and 80<=cart[other]<96,'Rescue return')
    return start+7,other


def directory(cart):
    groups=u.groups(u.base.read())
    lines,data=town.directory(cart,groups,bank=u.BANK,relocated={0x75f:rescue})
    numbers=set(sum(u.LINES.values(),()))
    check(numbers=={row['number']for row in lines.values()},'Missing record')
    gates=0
    for i in (0x75c,0x75d):
        pc,end=residents_check.bounds(cart,i)
        rows,tail=groups[i]
        for n,items in groupby(rows,key=lambda x:x['number']):
            group=list(items),b''
            gates+=u.voices.check_gates(cart,pc,group,shared_male=n in (35592,35782))
            pc+=len(u.town.compile_group(group).data)
        check(pc+len(tail)==end,'Johannes span')
    check(gates==3,'Speaker checks')
    data.update(versions=len(lines),records=len(numbers),gates=gates)
    return lines,data


def screens(lines):
    shots={}
    for k,role in u.ROLES.items():
        voice=0 if role<4 else role
        shots[k,'beat3']=[(35584,16,135)]
        shots[k,'page1']=shots[k,'beat3']+[(35586,16,151)]
        shots[k,'page2']=shots[k,'page1']+[((35592,voice),16,23)]
        shots[k,'page3']=[(35642,16,135)]
        shots[k,'page4']=[(35642,16,135,2)]
        shots[k,'page5']=shots[k,'page4']+[(35685,48,39)]
        shots[k,'page6']=[(35692,16,135),(35695,16,167)]
        shots[k,'page7']=[(35695,16,135,2)]
        shots[k,'page8']=shots[k,'page7']+[((35705,role),16,23)]
        y=135 if u.CASES[k][-1]==1 else 143
        shots[k,'beat4']=[(35769,16,y),(35842 if role==4 else 35837,16,y+16)]
        shots[k,'page9']=[((35782,voice),16,103)]
    # Check both existing menus in context without counting them as new work.
    lines['greeting']=dict(mode='w',pages=(fusion.GREETING,))
    lines['sister']=dict(mode='w',pages=(('Please call me Anna.',),
                          ('I live here with my brother,','who is a talented astronomer.')))
    for k in u.ANNA:
        short=k=='about'
        shots[k,'page1']=[('greeting',16,15)]
        menu=shots[k,'menu']=list(shots[k,'page1']) if short else []
        for j,text in enumerate(fusion.SHORT if short else fusion.TOPICS):
            lines[text]=dict(mode='m',pages=((text,),))
            menu.append((text,96 if short else 40,(135 if short else 15)+16*j))
    shots['about','page2']=[(68859,16,31)]
    shots['about','end']=[(68859,16,31,2)]
    shots['forecast','end']=[(68847,16,31)]
    shots['sister','page2']=[('sister',16,15)]
    shots['sister','end']=[('sister',16,15,2)]
    return shots


def verify(cart):
    lines,data=directory(cart)
    added=set(lines)
    shots=screens(lines)
    check(added<={n for parts in shots.values() for n,*_ in parts},'Unseen English')
    data=field_samples.verify(u,cart,lines,data,shots,CALLS,DELTAS,original=ORIGINAL,
                              waits={k:5 for k in u.ROLES},stops={k:'4F' for k in u.ROLES})
    data['captured_versions']=len(added)
    targets=rescue(cart,*residents_check.bounds(cart,0x75f))
    before=u.base.read()
    for k,role in u.ROLES.items():
        for c in (before,cart):
            log=trace(c,u.folder(c,k))
            ops=[v for _,kind,v in log if kind=='op']
            beats=[int(v) for _,kind,v in log if kind=='beat']
            check(beats==[128,128,32,96,48] and sum(op.endswith(' 2C')for op in ops)==9,'Johannes timing')
            check([v for _,kind,v in log if kind=='leader']==[str(u.ACTORS[role])],'Gate leader')
            start,end=residents_check.bounds(c,0x75d)
            check(c[end-4:end]==u.h('4f521001') and int(ops[-1][:6],16)==end-4,'Map handoff')
            if c is cart:
                pcs={int(op[:6],16) for op in ops}
                check(pcs.intersection(targets)=={targets[role==4]},'Unexpected rescue path')
                data['samples'][k].update(beats=beats,target='boy' if role==4 else 'Sarah')
    return data
