"""Verify the gate branches, retained speech windows and inventory transfers."""
from . import fourth as u,field_samples,town_choices_check as town,residents_check
from .trade_actions_check import trace
from .remaster import check

NAMES={k:u.voices.NAMES[role] if name=='stock' else name for k,(_,role,name,_,_) in u.ROUTES.items()}
DEPART=('julian','ellen','lord','monika')
BOY=('leave',*u.TRANSFER)
CALLS={'tyrese':'751','stranger':'750','shout':'755','sarah':'755',
       **{k:'759 759 75A 759 759 B35 B3A B3B B39 B3A B3C' for k in DEPART},
       **{k:'75A 759 75A 759 75A B35 B3A'+(' B3B' if k=='leave' else '') for k in BOY}}
WAITS=dict(shout=3,sarah=2,shock=2,destiny=1,**{k:7 for k in DEPART},**{k:8 for k in BOY})
DELTAS={**{k:[(0xf483,170,122),(0xf486,0,10),(0xf4d3,0,2),(0xf546,41,0)] for k in DEPART},
        **{k:[(0xf486,10,7),(0xf4c9,0,1),(0xf546,41,0)] for k in BOY}}


def screens():
    shots={}
    for k,n in zip(('call','sister','highness','lady'),(35045,35052,35059,35066)):
        shots[k,'page1']=[((35018,7 if k=='lady' else 0),88,143)]
        shots[k,'page2']=[(n,64,39)]
    for k,n,m in [('boy',35086,35091),('stranger',35097,35102),('tyrese',35108,35115)]:
        shots[k,'page1']=[(n,64,135)]
        shots[k,'page2']=[(m,64,39)]
    for k,n in zip(DEPART,(35375,35381,35389,35396)):
        shots[k,'page1']=[(35346,56,15)]
        shots[k,'page2']=[(35346,56,15,2)]
        shots[k,'page3']=[(n,56,15)]
    for k in BOY:
        shots[k,'page1']=[(35222,16,135)]
        shots[k,'page2']=[(35222,16,135,2)]
        shots[k,'page3']=shots[k,'page2']+[(35231,16,23)]
        shots[k,'page4']=[(35248,16,135)]
        shots[k,'beat2']=[(35248,16,135,2)]
        shots[k,'page5']=shots[k,'beat2']+[(35266,16,23)]
    for k,n in [('shout',34982),('shock',35138),('sarah',35157)]:
        shots[k,'beat4' if k=='shout' else 'beat2']=[(n,120,143)]
    shots['destiny','beat1']=[(35474,56,15)]
    return shots


def branches(cart,i,group):
    """Walk each native conditional and jump for all eight leader flags."""
    start,end=residents_check.bounds(cart,i)
    if i==0x74d:
        check(cart[start:end].count(u.h('4f1b0755'))==1 and group[0][0]['en']=='Sarah!','Shared shout')
        return
    pc=start
    bodies={}
    for row in group[0]:
        pc+=len(row['pre'])
        size=len(u.town.compile_group(([dict(row,pre=b'',post=b'')],b'')).data)
        bodies[pc]=(row['line'],pc+size)
        pc+=size+len(row['post'])
    for role,actor in enumerate(u.ACTORS):
        flags={0xa9:role,0x30+actor:12}
        emitted=[]
        pc=start+len(group[0][0]['pre'])-(7 if i==0x74e else 0)
        while pc<end:
            if pc in bodies:
                line,pc=bodies[pc]
                emitted.append(line)
                if isinstance(line,tuple):
                    continue
            elif cart[pc]==0x33:
                flag,span=cart[pc+1:pc+3]
                pc+=3 if span>>4<=flags.get(flag,0)<=span%16 else 5
            elif cart[pc]==0x4e:
                pc+=2+cart[pc+1]
            elif cart[pc]==0x2c:
                if pc==end-len(group[1])-1:
                    break
                intro=group[0][2 if i==0x74e else 1]['pre'][:-15]
                check(cart[pc+1:pc+1+len(intro)]==intro,'Call boundary')
                pc+=1+len(intro)
            elif cart[pc]==0x4d:
                pc+=1
            else:
                raise ValueError(f'Unexpected gate target {pc:06X}')
        main=35045 if i==0x74e else 35375
        table=dict(zip((1,5,6),u.ALTERNATES[main]))
        want=[(35018,7 if role==7 else 0) if i==0x74e else 35346,table.get(actor,main)]
        check(emitted==want and pc<end and cart[pc]==44,'Gate address '+str(role))


def directory(cart):
    groups=u.groups(u.base.read())
    for i in (0x74d,0x74e,0x757):
        branches(cart,i,groups[i])
    def checked(image,start,end):
        check((start,end) in verified,'Unexpected relocated address')
    verified={residents_check.bounds(cart,i)for i in (0x74d,0x74e,0x757)}
    lines,data=town.directory(cart,groups,bank=u.BANK,relocated={i:checked for i in (0x74d,0x74e,0x757)})
    numbers=set(sum(u.LINES.values(),()))
    check(numbers=={row['number'] for row in lines.values()},'Missing gate record')
    data.update(versions=len(lines),records=len(numbers))
    return lines,data


def inventory(key,old,new):
    check(len(old)==330 and old[:2]==bytes([1,9]) and old[10:12]==bytes([7,2]),'Transfer setup')
    expected=bytearray(old)
    expected[2:10]=bytes([255])*8
    expected[11]=4
    if key=='stow':
        check(old[2:10]==u.h('0714ffffffffff07') and old[12:14]==u.h('ff00'),'Free slot')
        expected[12:14]=u.h('1401')
    else:
        check(old[2:10]==u.h('071414ffffffff07') and 255 not in old[10:74:2] and old[94]==98,'Full bag')
        expected[94]=99
    check(expected==new,'Wrong equipment transfer')


def verify(cart):
    lines,data=directory(cart)
    shots=screens()
    data=field_samples.verify(u,cart,lines,data,shots,CALLS,DELTAS,waits=WAITS,
                              stops={k:v[:2] for k,v in u.STOPS.items()},names=NAMES)
    before=u.base.read()
    for k in u.CASES:
        logs=[trace(c,u.folder(c,k)) for c in (before,cart)]
        def match(kind):
            a,b=([v for _,t,v in log if t==kind]for log in logs)
            check(a==b,'Changed '+kind+' '+k)
            return a
        data['samples'][k]['beats']=match('beat')
        check(len(match('leader'))==len(match('name'))==1,'Missing leader')
        if k in u.TRANSFER:
            inventory(k,bytes.fromhex(match('before')[0]),bytes.fromhex(match('after')[0]))
    return data
