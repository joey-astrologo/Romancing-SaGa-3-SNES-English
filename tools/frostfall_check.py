"""Check Frostburg, the challenge and all three inventory outcomes at Castle Leonid."""
from . import frostfall as u,field_samples,court,residents_check
from .trade_actions_check import trace,image
from .remaster import check


def grant(cart,a,b):
    # C0:2E90 interprets a pair below 0C00 as a transfer. Check success,
    # full bag (skip the cap pair) and the original 99-copy destination.
    opcode=u.h('36380040004f4200')
    body=cart[a:b]
    check(body.count(opcode)==1,'Grail grant count')
    site=body.index(opcode)+len(opcode)
    check(body[site:site+14]==u.h('04e84e0201234f1d3c0001224f30'),'Grail destinations')


def inventory(key,account):
    start,end=map(bytes.fromhex,account)
    expected=bytearray(start)
    check(len(start)==336,'Bag record')
    if key=='grail':
        check(start[16:18]==u.h('ff00'),'Expected room in bag')
        expected[16:18]=u.h('4f01')
    if key=='full':
        check(start[16:80:2]==bytes(range(1,33)),'Expected full bag')
    if key=='cap':
        check(start[16:18]==bytes([79,99]),'Expected capped Grail')
    check(expected==end,'Changed Grail outcome '+key)


def screens():
    shots={('snow','page1'):[(71007,16,31),(71017,96,135)],('snow','page2'):[(71027,88,135)],
           ('snow','page3'):[(71035,48,47)],('snow','page4'):[(71042,80,39)],('snow','end'):[(71069,96,47)],
           ('return','page1'):[(39442,16,15)],('return','page2'):[(39447,16,15)],
           ('grail','page4'):[(46296,56,15)],('full','page4'):[(46241,16,15)],
           ('full','page5'):[(46241,16,15),(46241,16,47,2)]}
    for k in ('duel','return'):
        shots[k,'beat1']=[(39416,16,15)]
        shots[k,'wait']=[(39416,16,15)]
    for k in ('grail','full','cap'):
        shots[k,'page1']=[(46204,56,15)]
        shots[k,'page2']=[(46226,16,15)]
        shots[k,'page3']=[(46226,16,15),(46226,16,31,2)]
    return shots


def verify(cart):
    before=u.base.read()
    groups=u.groups(before)
    lines,data=u.voices.directory(u,cart,groups,relocated={0x4e6:grant})
    for i,(_,tail)in groups.items():
        _,stop=residents_check.bounds(cart,i)
        check(cart[stop-len(tail):stop]==tail,'Changed scene exit')
    data['records']=len(lines)
    lines[46296]=court.groups(court.base.read())[0x4e8][0][0]
    changes=dict.fromkeys(('grail','full','cap'),[(0xf486,32,0)])
    changes['snow']=[(0xf491,23,16),(0xf4e8,0,6),(0xf546,41,13)]
    changes['duel']=[(0xf4a2,0,17),(0xf4a4,77,65)]
    changes['return']=changes['duel']+[(0xf4b5,192,240),(0xf546,41,0)]
    field_samples.verify(u,cart,lines,data,screens(),dict(grail='4E8',cap='123'),changes,
                         waits=dict.fromkeys(u.CASES,1),stops={k:v[:2].upper()for k,v in u.STOPS.items()})
    check(data['captured_records']==len(lines),'Unsampled line')
    for k in u.CASES:
        logs=[trace(c,u.folder(c,k)) for c in (before,cart)]
        for t in ('fixture','account'):
            a,b=[[v for _,kind,v in log if kind==t]for log in logs]
            check(a==b,'Changed '+t+' '+k)
            if t=='account' and k in ('grail','full','cap'):
                inventory(k,b)
        for j,log in enumerate(logs):
            beats=[int(v) for _,kind,v in log if kind=='beat']
            goal=[16,16,64]if k=='snow'else [72+48*j,16]if k in ('duel','return')else [128]
            check(beats==goal,'Delay '+k)
    for j,c in enumerate((before,cart)):
        test=trace(c,u.folder(c,'fight'))
        direct=trace(c,u.folder(c,'duel'))
        check(test[:-3]==direct[:-3] and test[-3][1]=='battle' and test[-3][2]==direct[-3][2]
              and test[-2]==direct[-2],'Different battle handoff')
        start=next(f for f,t,_ in test if t=='beat')
        close=next(f for f,t,v in test if f>start and t=='op' and v.endswith(' 17'))
        check(close-start==147+96*j,'Challenge hold')
    for name in ('entrance','command'):
        a,b=[image(u.folder(c,'fight')/(name+'.png')) for c in (before,cart)]
        check(a.size==b.size==(256,224) and a.tobytes()==b.tobytes(),'Duel '+name)
    return data
