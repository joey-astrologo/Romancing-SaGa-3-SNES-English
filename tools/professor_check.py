"""Check both Moses entrances, the timed introduction and the Professor's quests."""
from . import professor as u,field_samples,town_choices_check as town,residents_check
from .remaster import check

REQUESTS={'space':'7A9','cheer':'7A9 7AA','kind':'7A9 7AA','dance':'7A6 7A7 7A8',
          'star':'7A6 7A7 7A8 5B9','pet':'5BB','four':'5BB','job':'5B7 5AF',
          'machine':'5B7 5B0 7A9 7AA','meeting':'5B7','greeting':'5B7'}
ORIGINAL={'space':'','cheer':'BF0','kind':'BF0 BF1','dance':'','star':'5B9','machine':'5B7 5B0 BF0 BF2'}
for k in range(8):
    REQUESTS[f'gate{k}']='663'
    ORIGINAL[f'gate{k}']='663 B81 '+('B82 ' if k>=4 else '')+'B75 BC1 BB5'
for key in ('rat','rat5','rat7'):
    REQUESTS[key]='7AB'
    ORIGINAL[key]='BC7 BC7'
WAIT={'space':1,'cheer':6,'kind':6,'machine':6,'dance':9,'star':9,'four':1}
DELTAS={'reward':[(0xf4ac,5,6)],'cheer':[(0xf4ac,3,4)],'kind':[(0xf4ac,3,4)],
        'intro':[(0xf4ac,0,16)],'meeting':[(0xf4ac,0,16)],'machine':[(0xf4ac,51,52)],
        'pet':[(0xf4ab,16,17),(0xf4ac,32,48),(0xf4c2,0,16)],
        'four':[(0xf496,0,17),(0xf497,0,17),(0xf4ab,247,255),(0xf4ac,80,97),(0xf4c2,0,128)]}


def pictures():
    shots={}
    def put(key,page,*items):
        shots[key,f'page{page}' if isinstance(page,int) else page]=items
    for k in range(8):
        put(f'gate{k}',1,((38119,k),64,135))
    for j,n in enumerate((81272,81278,81280),1):
        put('room',j,(n,72,135))
    put('greeting','end',(81307,16,31))
    for k in ('secret','job'):
        put(k,1,(81312,16,31))
        put(k,2,(81312,16,31,2))
        put(k,'end',(81323,16,31))
    put('reward','end',(81490,16,15))
    put('cheer',1,(81331,16,15),(81333,16,31))
    for j in range(2,5):
        put('cheer',j,(81333,16,15,j))
    question=((81333,16,15,5),(81368,16,63))
    put('cheer',5,*question)
    for key in ('cheer','kind','machine','space'):
        put(key,'menu',*question,(81376,96,135),(81378,96,151))
    for key,role in [('cheer',1),('kind',4),('machine',2)]:
        put(key,6,((81387,role),96,135))
    put('cheer',7,((81387,1),96,135,2))
    put('cheer',8,(81424,16,31))
    put('cheer',9,(81424,16,31,2))
    for j in range(3):
        put('cheer','beat'+str(j+4),*[(n,16,15+16*k) for k,n in enumerate((81441,81443,81448)) if k<=j])
    put('cheer',10,(81455,16,15))
    put('cheer',11,(81462,16,15))
    put('cheer','end',(81462,16,15,2))
    for key in ('intro','meeting'):
        put(key,1,(81595,16,15))
        put(key,2,(81595,16,15,2))
        put(key,3,(81607,16,15))
        put(key,4,(81620,96,135),(81623,16,15))
    for shot,a,b in [('line1',0,1),('line2',0,2),('line3',0,3),('line5',2,5),('beat10',4,7),('beat16',5,8),(1,5,9)]:
        put('dance',shot,*[(u.DANCE[u.BREAKS[j]],16,15+16*(j-a)) for j in range(a,b)])
    put('dance',2,(81885,16,31))
    put('dance',3,(81885,16,31,2))
    put('dance',4,(81885,16,31,2),(81891,96,135))
    put('dance',5,(81906,16,15))
    put('dance',6,(81906,16,15,2))
    put('dance','beat24',(81906,16,15,3),(81916,16,31))
    put('dance','beat25',(81906,16,15,3),(81916,16,31),(81921,16,47))
    boast=((81916,16,15),(81921,16,31),(81926,16,63))
    put('dance','beat26',*boast)
    put('dance',7,*boast,(81936,96,135))
    put('dance',8,(81947,16,15))
    put('dance',9,(81954,16,15))
    put('dance',10,(81963,16,15))
    put('dance',11,(81963,16,15),(81971,16,135))
    put('star',10,(81980,16,15))
    put('star',11,(81980,16,15,2))
    put('star',12,(81980,16,15,2),(81992,16,135))
    put('star',13,(81980,16,15,2),(81992,16,135,2))
    put('pet',1,(82012,16,15))
    put('pet','end',(82012,16,15,2))
    put('four','beat1',(82012,16,15,2))
    put('four',2,(82044,16,15))
    put('four',3,(82044,16,15,2))
    put('four','end',(82044,16,15,3))
    put('hello','end',(82225,16,15))
    put('rat',1,(82225,16,15))
    put('rat',2,(82232,16,15))
    for key,role in [('rat',0),('rat5',5),('rat7',7)]:
        put(key,3,((82242,role),96,135))
        put(key,4,((82242,role),96,135),(82273,16,31))
        put(key,5,((82278,role),96,135))
        if role==7:
            put(key,6,((82278,7),96,135,2))
        reply=((82278,role),96,135,2 if role==7 else 1)
        put(key,6+int(role==7),reply,(82325,16,15))
        put(key,'end',reply,(82325,16,15,2))
    return shots


def performance(cart,group):
    # Strip only verified Bold blocks and line feeds. All timing, movement,
    # scene setup and the sole final input wait must match the Japanese script.
    a,b=residents_check.bounds(cart,0x7a6)
    marks={a+i for i in u.town.compile_group(group).marks}
    actual=bytearray()
    while a<b:
        if a in marks:
            a+=1
            while a<b and cart[a]>=128:
                a+=1
        else:
            if cart[a]!=36:
                actual.append(cart[a])
            a+=1
    entries,forms=u.town.archive()
    code,runs=u.town.split(entries[0x5b8],forms)
    check(actual==b''.join(code[:63])+u.h('2c') and runs[62][-1].code==44,'Dance commands')
    check(sum((r['ids'] for r in group[0]),())==u.DANCE,'Dance source order')


def verify(cart,groups):
    lines={}
    proof={}
    for bank in ('4F','4D'):
        rows={i:v for i,v in groups.items() if (bank=='4F')==(i==0x7a9)}
        new,data=town.directory(cart,rows,bank=bank)
        check(not lines.keys()&new.keys(),'Duplicate text')
        lines.update(new)
        for k,v in data.items():
            proof[k]=proof.get(k,0)+v
    performance(cart,groups[0x7a6])
    for i in (0x663,0x7aa,0x5c5,0x7ab):
        start,_=residents_check.bounds(cart,i)
        check(u.voices.check_gates(cart,start,groups[i],shared_male=i in (0x5c5,0x7ab))==1,'Voice count')
    shots=pictures()
    field_samples.verify(u,cart,lines,proof,shots,REQUESTS,DELTAS,original=ORIGINAL,waits=WAIT,stops=u.STOPS)
    before=u.base.read()
    for key in u.CASES:
        beats=[]
        for c in (before,cart):
            d=u.r.read_trace(u.folder(c,key))
            beats.append([v for _,t,v in d if t=='beat'])
        check(beats[0]==beats[1],'Changed delay '+key)
    for key in ('dance','star'):
        pauses=[]
        for c in (before,cart):
            d=u.r.read_trace(u.folder(c,key))
            pauses.append(next(f for f,t,v in d if t=='op' and v.endswith(' 2C')))
        check(pauses==[3601,3611],'Dance timing')
        proof['samples'][key]['first_pause']=pauses
    return proof
