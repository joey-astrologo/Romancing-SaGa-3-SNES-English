"""Read back the Moses branches, quest state, money and actual Mesen screens."""
from . import moses as u,town_choices_check as town,residents_check,field_samples
from .remaster import check

REQUESTS={'northRequest':'649 7A0 7A1','southRequest':'658 7A0 7A1','students':'7A0 7A1'}
ORIGINAL={'northRequest':'649 B8B B8C BB7 BB6','southRequest':'658 B8B BB7 BB6',
          'students':'B8B B8C BB7 BB6'}
DELTAS={'students':[(0xf493,0,32),(0xf4b5,7,8)],'past':[(0xf4c1,0,4)],'present':[(0xf4c1,0,4)]}
WAIT={}
MONEY={}
for side,no,yes,attack,fight,wait,b in [('north','7A2','63E','63F','643','648',1),
                                         ('south','7A3','64E','64F','653','657',2)]:
    REQUESTS[side+'Yes']=no+' '+yes
    REQUESTS[side+'No']=no
    REQUESTS[side+'Attack']=no+' '+attack+(' 7A4' if b==2 else '')
    REQUESTS[side+'Fight']=fight
    REQUESTS[side+'Wait']=wait
    REQUESTS[side+'Aid']='7A0 7A1'
    ORIGINAL[side+'Yes']=yes
    ORIGINAL[side+'No']=''
    ORIGINAL[side+'Attack']=attack+' B7A B8B'+(' B8C' if b==2 else '')
    ORIGINAL[side+'Wait']=wait+' BC2'
    ORIGINAL[side+'Aid']='B8B B8C BB7 BB6' if b==1 else 'B8B BB7 BB6'
    ORIGINAL[side+'Pass']='BC1 BB5'
    MONEY[side+'Yes']=2000
    MONEY[side+'Pay']=4000+1000*b
    for suffix in ('No','Yes','Attack','Pass'):
        WAIT[side+suffix]=1 if suffix in ('No','Pass') else 2
    DELTAS[side+'No']=[(0xf4a2,0,16)]
    DELTAS[side+'Yes']=DELTAS[side+'No']+[(0xf4c7,112,112+b)]
    DELTAS[side+'Attack']=DELTAS[side+'No']+[(0xf4b6,0,16 if b==1 else 1)]
    DELTAS[side+'Pay']=[(0xf4e3,0,2)]
    DELTAS[side+'Fight']=[(0xf4a2,0,17)]
    DELTAS[side+'Aid']=DELTAS['students']
for key in ('shield0','shield7'):
    REQUESTS[key]='7A5'
    ORIGINAL[key]='BCA'
    WAIT[key]=1
    DELTAS[key]=[(0xf4a2,0,17),(0xf4a4,77,65),(0xf4b6,0,204)]


def pictures():
    shots={}
    def put(key,page,*items):
        shots[key,f'page{page}' if isinstance(page,int) else page]=items
    for side,top,num,question,yes,no,pay,refuse,challenge,money,ask,opt,role,reply in [
        ('north',[(56076,64,39),(56084,96,15),(56084,96,15,2),(56114,96,15),(56121,16,23)],
         7,56134,56157,56159,56177,56168,(56203,0),56614,56342,56346,0,56407),
        ('south',[(56673,96,15),(56681,32,47),(56681,32,47,2),(56708,32,47),(56715,16,23)],
         5,56731,56753,56755,56774,56764,(56800,7),56639,56936,56940,5,56981)]:
        north=side=='north'
        for j,item in enumerate(top,1):
            put(side+'Yes',j,item)
        for j in range(1,num+1):
            put(side+'Yes',5+j,(question,16,15,j))
        for suffix in ('Yes','No','Attack'):
            put(side+suffix,'menu',(question,16,15,num),(yes,16,47),(no,16,63))
        for j in range(1,5 if north else 4):
            put(side+'Yes',5+num+j,(pay,16,15,j))
        put(side+'No',6+num,(refuse,16,15))
        if not north:
            put('southNo',12,(refuse,16,15,2))
        put(side+'Attack',6+num,(challenge,96,119))
        put(side+'Pay',1,(money,16,15))
        put(side+'Pay','end',(money,16,15,2))
        for suffix in ('Wait','Fight'):
            put(side+suffix,'menu',(ask,16,135),(opt,16,151),(opt+2,16,167))
        put(side+'Wait',1,(reply,16,31))
        put(side+'Wait','end',(reply,16,31),((reply+10,role),96,135))
        put(side+'Request',1,(reply,16,31))
        put(side+'Request',2,(reply,16,31),((56440,7 if north else 2),16,135))
        put(side+'Request','end',(56510 if north else 57084,16,15))
        n=56592 if north else 57173
        put(side+'Aid',1,((56440,6 if north else 3),16,135))
        put(side+'Aid',2,(n,16,15))
        put(side+'Aid','end',(n,16,15,2))
    put('northPass',1,((57199,1),64,135))
    put('southPass',1,((57270,4),48,39))
    put('look',1,(57347,64,135))
    put('past',1,(57624,16,15))
    put('past','end',(57624,16,15,2))
    put('present','end',(57641,16,15))
    put('alone','end',(57838,16,31))
    put('students',1,(57838,16,31))
    put('students',2,(57838,16,31),((56440,4),16,135))
    put('students','end',(57908,16,15))
    for key in ('stay','shield0','shield7'):
        put(key,'menu',(57383,64,135),(57385,64,151))
    for key,role in [('shield0',0),('shield7',4)]:
        for j,item in enumerate([(57418,56,71),(57427,64,63),(57434,56,71),(57444,16,47),
                                 (57444,16,47,2),(57458,56,71),(57489,64,47),(57494,56,55),
                                 ((57498,role),48,55),((57498,role),48,55,2)],1):
            put(key,j,item)
    return shots


def tense(cart,a,b):
    head=u.h('4f1d3c0001224f3009043398cc08b9 3398bf4e024e')
    jump=a+len(head)
    check(cart[a:jump]==head and cart[b-3:b]==u.h('35af84'),'Rumor gate')
    start=jump+1+cart[jump]
    check(cart[start-2]==78 and start+cart[start-1]==b-3,'Rumor branches')


def verify(cart,groups):
    lines={}
    proof={}
    for bank,rows in u.banks(groups).items():
        new,data=town.directory(cart,rows,bank=bank,relocated={0x665:tense})
        check(not new.keys()&lines.keys(),'Duplicate text')
        lines.update(new)
        for k,v in data.items():
            proof[k]=proof.get(k,0)+v
    for i in (0x63f,0x648,0x64f,0x657,0x65a,0x65b,0x65f,0x7a0,0x7a1,0x7a4):
        start,_=residents_check.bounds(cart,i)
        roles=range(4) if i in (0x64f,0x7a0) else range(4,8) if i in (0x7a4,0x7a1) else range(8)
        check(u.voices.check_gates(cart,start,groups[i],roles=roles)==1,'Hero dispatch')
    tense(cart,*residents_check.bounds(cart,0x665))
    shots=pictures()
    # An actor's white costume is visible at the top of the opening room.
    sprite={(x,y) for x in range(80,96) for y in range(11)}
    sprites={(k,p):sprite for k,p in shots if k.startswith('north')}
    sprites['northAttack','page13']=sprite|{(82,19),(93,19)}
    field_samples.verify(u,cart,lines,proof,shots,REQUESTS,DELTAS,original=ORIGINAL,waits=WAIT,
                         stops=u.STOPS,sprites=sprites)
    before=u.base.read()
    for key in u.CASES:
        event=u.CASES[key][0]
        for c in (before,cart):
            log=u.r.read_trace(u.folder(c,key))
            def values(tag):
                return [v for _,k,v in log if k==tag]
            flags={0x63d:['1921'],0x64d:['1001','1925']}
            fixture=['1003','1928'] if key.startswith('shield') else flags.get(event,[])
            check([v[:4] for v in values('fixture')]==fixture,'Assisted steps '+key)
            amount=MONEY.get(key,0)
            check(values('offer')==([str(amount)] if amount else []),'Offer '+key)
            wallet,=[int(v.split()[1]) for v in values('funds')]
            check(wallet==100+amount,'Wallet '+key)
            if key in u.STOPS:
                address=int(values('handoff')[0],16)
                if address>=0xc00000:
                    address-=0xc00000
                suffix={'northFight':'1920','southFight':'1924','shield0':'1607','shield7':'1607'}.get(key,'1002')
                check(c[address:address+2]==u.h(suffix),'Transfer '+key)
        proof['samples'][key]['wallet']=wallet
    return proof
