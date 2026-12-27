"""Read back Samphire and check both payment and recruitment paths."""
from . import captain as u,field_samples,town_choices_check as town,residents_check,voyages
from .remaster import check

WAIT={'stairs':1,'room':6,'missing':7,'found':4,'found0':4,'hiring':2}
GENBU=[(0xf46d,0,64),(0xf493,0,16),(0xf4e4,0,16)]
FOUND=[(0xf4e4,0,32),(0xf546,41,11)]
DELTAS={'stairs':[(0xf4b5,4,5)],'genbu':GENBU,'room':GENBU+[(0xf546,41,11)],
        'missing':[(0xf4b8,0,1),*FOUND],'found':FOUND,'found0':FOUND,
        'hiring':[(0xf46f,0,128),(0xf48d,0,160),(0xf4d4,0,64),(0xf546,41,44)]}
REQUESTS={'stairs':'5E0','room':'5E1 5E9 5E3','missing':'5E1 5E9 5EA',
          'found':'5E1 5E9 5E2','found0':'5E1 5E9 5E2'}
ORIGINAL={'stairs':'5E0 B85','missing':'5E1 5E9 BAC BAD 5EA','found':'5E1 5E9 5E2 BE3','found0':'5E1 5E9 5E2 BE3'}
OFFERS={}
for key,(event,picks,_,_) in u.CASES.items():
    k=u.role(key)
    if event==0x5d8:
        repeat=key.startswith('again')
        high=repeat or picks=='1 1'
        OFFERS[key]=[5000] if repeat else ([0,3000,5000] if high else [0,3000] if picks=='1 0' else [0])
        changed=[] if repeat or picks=='0' else [(0xf4c6,0,48 if high else 32)]
        DELTAS[key]=[(0xf4b5,3,4),*changed,(0xf546,41,45)]
        REQUESTS[key]='5DB BF8'+(' 5DC' if repeat else '')+(' 5DD' if high else '')+' 5DE'
        ending=' B8B'+(' B8C' if k>=4 else '')
        guess=' B85'+(' B86' if k==7 else '')
        ORIGINAL[key]=('5DB BBD'+(' BBE' if k>=6 else '')+ending+
            (' 5DC B80'+guess if repeat else '')+
            (' 5DD BBF'+(' BC0' if k<4 else '')+ending if high else '')+' 5DE'+guess)
    if event==0x678:
        tail={'hiring':' 764 B39 B3A B3B 688','full':' 67A'}.get(key,'')
        REQUESTS[key]='679 BF7 BF6'+tail
        ORIGINAL[key]=('679 B7D'+{2:' B7E',4:' B7F',7:' B7F'}.get(k,'')+' BB6 BAE'+
                       (' BAF' if k>=4 else '')+' BB8'+(' BB9' if k in (2,7) else '')+' BB7 B80 BB6'+tail)


def pictures():
    shots={}
    def add(key,label,*parts):
        shots[key,'page'+str(label) if isinstance(label,int) else label]=list(parts)
    for key,amounts in OFFERS.items():
        k=u.role(key)
        add(key,3,(76654,16,15,2),((37158,k),16,135))
        add(key,4,(76654,16,15,2),((37185,k),16,135))
        if key.startswith('again'):
            add(key,7,((38078,k),96,135))
        else:
            add(key,'menu',(76702,96,135),(76704,96,151))
            if len(amounts)>1:
                add(key,'menu2',(76717,16,31),(76721,96,135),(76723,96,151))
        if amounts[-1]==5000:
            add(key,11,(76749,16,31,3),((76758,k),96,135))
            add(key,12,(76864,16,31),((76758,k),96,135,2))
        add(key,'end',(76876,16,31),((76880,k),96,135))
    add('bid0',1,(76654,16,15))
    add('bid0',2,(76654,16,15,2))
    for j in (1,2):
        add('bid0',4+j,(76686,16,15,j),((37185,0),16,135))
    for j in (1,2,3):
        add('bid0',7+j,(76749,16,31,j))
    add('bid0',13,(76864,16,31),(76872,96,135))
    add('bid0',14,(76876,16,31),(76872,96,135))
    add('stairs',1,(76945,16,31))
    add('stairs','wait',(76945,16,31),((76952,2),96,135))
    add('stairs',2,(76945,16,31),(76998,96,135))
    add('stairs',3,(77004,16,31),(76998,96,135))
    add('stairs',4,(77011,16,31),(76998,96,135))
    add('stairs',5,(77045,16,31))
    add('stairs','end',(77045,16,31,2))
    for key in ('room','missing','found','found0'):
        add(key,1,(77067,16,15))
        add(key,'menu',(77078,48,39),(77080,48,55))
    add('missing',2,((77091,7),16,23))
    add('missing',3,(77134,16,47))
    add('missing',4,(77284,16,47))
    add('found','end',((77143,4),48,39))
    add('found0','end',((77143,0),48,39))
    add('room',4,(77177,96,63))
    add('room','end',(77177,96,63,2))
    add('genbu',3,(77177,16,15),(77173,96,135))
    add('genbu','end',(77177,16,15,2),(77173,96,135))
    for key,(i,_,_,_) in u.CASES.items():
        if i!=0x678:
            continue
        k=u.role(key)
        add(key,2,(38269,16,15),((38014,k),16,135))
        add(key,5,((38323,k),16,135))
        add(key,6,((38323,k),16,135,2))
        add(key,9,((38430,k),96,135))
        if key!='full':
            add(key,'menu',(38464,16,31),(38474,96,135),(38476,96,151))
    add('full','end',(38497,16,31))
    for j in (1,2):
        add('hiring',2+j,(38312,16,15,j))
        add('hiring',6+j,(38419,16,15,j))
    add('hiring',11,(38484,16,31))
    return shots


def negotiation(cart,a,b):
    # The native 33 A9 13 skip over 様 becomes a complete remaster
    # sentence per protagonist in BF8. Both menu destinations stay fixed.
    data=cart[a:b]
    check(data.count(u.h('0bf8'))==1 and u.h('33b8ff05dc2526') in data and
          u.h('48010300000038b82f05de37b837b8') in data and
          data.endswith(u.h('480103b80b002f05de37b83205dd')),'Offer controls')


def directory(cart,groups):
    a={k:group for k,group in groups.items() if k!=0xbf6}
    b={0xbf6:groups[0xbf6],0x5e3:u.sorcerer_group()}
    lines,proof=town.directory(cart,a,bank='4F',relocated={0x5db:negotiation})
    other,delta=town.directory(cart,b,bank='73')
    lines.update(other)
    for key,v in delta.items():
        proof[key]=proof.get(key,0)+v
    count=0
    for i,group in groups.items():
        start,end=residents_check.bounds(cart,i)
        count+=u.voices.check_gates(cart,start,group)
        if i==0x679:
            check(u.h('4500064e024e054f4032067a282526') in cart[start:end],'Party menu')
    check(count==11,'Voice groups')
    return lines,proof


def verify(cart,groups):
    lines,proof=directory(cart,groups)
    originals=voyages.groups(voyages.base.read())
    for i in (0x5ea,0x678,0x67a):
        lines.update((row['line'],row) for row in originals[i][0])
    before=u.base.read()
    for key in u.CASES:
        for c in (before,cart):
            log=u.r.read_trace(u.folder(c,key))
            flags,=[bytes.fromhex(v) for _,k,v in log if k=='start']
            check(flags[0xa9//2]&15==u.role(key),'Speaker '+key)
            expected=OFFERS.get(key,[])
            check([int(v) for _,k,v in log if k=='offer']==expected,'Offers '+key)
            amount=expected[-1] if expected else 0
            funds,=[v.split() for _,k,v in log if k=='funds']
            check(int(funds[1])==100+amount and (not expected or int(funds[0])==amount),'Payment '+key)
    proof=field_samples.verify(u,cart,lines,proof,pictures(),REQUESTS,DELTAS,original=ORIGINAL,waits=WAIT)
    for key,offers in OFFERS.items():
        proof['samples'][key].update(offers=offers,wallet=100+offers[-1])
    return proof
