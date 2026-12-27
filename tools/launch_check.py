"""Check both sides of the figurine gate and the timed Vanguard lines."""
from . import launch as u,field_samples,town_choices_check as town,residents_check
from .remaster import check

WAIT={'night':8,'blood':7,'power':7}
ITEM=[(0xf4b8,5,15),(0xf546,41,76)]
DELTAS={'night':[(0xf546,41,54)],'blood':[(0xf4b5,0,1),(0xf546,41,19)],
        'power':[(0xf546,41,45)],'ready':ITEM}
REQUESTS={'power':'5FF'}
ORIGINAL={}
for i in range(8):
    key=f'item{i}'
    ORIGINAL[key]='BBA BBC' if i<4 else 'BBA BBB BBC'
    REQUESTS[key]='BF5'
    DELTAS[key]=ITEM
for i in range(5):
    ORIGINAL[f'bar{i}']='BB5'
    DELTAS[f'bar{i}']=[(0xf4b8,1,2),(0xf4c2,32,48)]


def pictures():
    shots={('night','beat4'):[(76544,40,119)],('blood','beat5'):[(76597,112,55)],
           ('empty','end'):[],('ready','end'):[],
           ('power','beat2'):[(78087,96,151)],('power','beat4'):[(78094,96,135)],
           ('power','beat6'):[(78103,32,63)],('power','beat8'):[(77726,32,47)],
           ('power','page1'):[(77735,64,135)]}
    for j in range(3):
        shots['blood',f'beat{j+2}']=[(n,88,31+k*16) for k,n in enumerate((76582,76584,76587)) if k<=j]
    for i in range(8):
        for j,label in enumerate(('page1','end'),1):
            shots[f'item{i}',label]=[((77618,i),96,135,j)]
    for i in range(5):
        key=f'bar{i}'
        reply=((77489,i),16,135)
        shots[key,'beat1']=[(77457,16,135)]
        shots[key,'page1']=[(77473,16,15)]
        shots[key,'page2']=[(77473,16,15,2)]
        shots[key,'page3']=[(77473,16,15,2),reply]
        shots[key,'end']=[(77521,16,15),reply]
    return shots


def verify(cart,groups):
    lines,proof=town.directory(cart,groups,bank='4F')
    for i,roles in ((0x5f1,range(8)),(0x5f2,range(4)),(0xbf5,range(4,8))):
        start,_=residents_check.bounds(cart,i)
        check(u.voices.check_gates(cart,start,groups[i],roles=roles)==1,'Voice dispatch')
    before=u.base.read()
    for key in u.CASES:
        outcomes=[]
        for c in (before,cart):
            log=u.r.read_trace(u.folder(c,key))
            item=[int(v) for _,k,v in log if k=='item']
            check(item==([0x1d7,0xff] if key.startswith('item') or key=='ready' else []),'Figurine '+key)
            outcomes.append([(k,v) for _,k,v in log if k in ('beat','done')])
        check(outcomes[0]==outcomes[1],'Pacing '+key)
    return field_samples.verify(u,cart,lines,proof,pictures(),REQUESTS,DELTAS,original=ORIGINAL,waits=WAIT)
