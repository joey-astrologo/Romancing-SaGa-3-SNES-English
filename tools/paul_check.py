"""Validate the size test, rescue flags and Paul’s dialogue in the hideout."""
from . import paul as u,field_samples,residents_check
from .trade_actions_check import trace
from .remaster import check


def party(cart,start,end):
    test=cart.index(u.PARTY,start,end)+len(u.PARTY)
    solo=test+2+cart[test+1]
    check(cart[test]==0x4e and test+4<solo<end and cart[solo:solo+2]==u.h('33a9')
          and cart[solo-2]==0x4e,'Bad solo skip')
    finish=solo+cart[solo-1]
    check(finish<end and cart[finish:finish+2]==u.h('2c2a'),'Bad group skip')
    pc=solo
    for voice in (0x03,0x47):
        check(cart[pc:pc+6]==bytes([0x33,0xa9,voice,0x4e,2,0x4e]),'Solo speaker')
        pc+=7+cart[pc+6]
    check(pc==finish,'Group skips past both solo voices')


def directory(cart):
    before=u.base.read()
    groups=u.groups(before)
    # The rescue tests and both party updates must survive byte for byte.
    flags=b''.join(bytes([0x33,i,0xac,0,0x42])for i in (0x31,0x32,0x36,0x37,0x3f,0x42))
    a,b=residents_check.bounds(cart,0x41)
    check(cart[a:b].count(flags)==1,'Changed rescue conditions')
    for i in u.INDEX:
        _,_,tail,_=list(u.captain.passages(i,before,u.INDEX))[-1]
        a,b=residents_check.bounds(cart,i)
        check(tail and cart[b-len(tail):b]==tail,'Changed bandit ending')
    def speech(image,start,end):
        check((start,end)==residents_check.bounds(image,0x48),'Unexpected Paul skip')
        # The only skipped character is the honorific in 37940. All eight
        # voice paths are checked independently in field_voices.directory.
    lines,data=u.voices.directory(u,cart,groups,shared=(37940,),relocated={0x41:party,0x48:speech})
    numbers=set(sum(u.LINES.values(),()))
    check({row['number']for row in lines.values()}==numbers and data['gates']==len(u.VOICED),'Missing Paul voice')
    data['records']=len(numbers)
    return lines,data


def screens(k,lines):
    event,role,count,_=u.ROUTES[k]
    if event==0x41:
        first=(73706,4*(role//4))if count==1 else 73700
        pages=[[(first,72,135)]]
        if k in ('solo','group'):
            question=((73757,role),16,143)
            pages.extend([[(73754,16,15)],[(73754,16,15),question],[(73779,16,15),question]])
        else:
            question=((73802,role),16,143)
            pages.extend([[(73796,16,15)],[(73796,16,15,2)],[(73796,16,15,2),question],
                          [(73844,16,15),question],[(73844,16,15,2),question]])
    elif event==0x47:
        pages=[[(74048,16,15)],[(74048,16,15,2)]]
        if k=='stranger':
            pages.extend([[(74056,16,15)],[(74056,16,15),((37625,role),16,135)]])
        else:
            n=(37940,role if role>=4 else 0)
            for j in range(1,len(lines[n]['pages'])+1):
                question=(n,96,135,j)
                pages.append([(74048,16,15,2),question])
            pages.extend([[(74093,16,15),question],[(74093,16,15),((37625,role),96,135)]])
    elif k=='alarm':
        return {'beat1':[(74124,72,151)],'beat2':[]}
    elif k=='parting':
        pages=[[(74158,56,95)]]
    else:
        return {'end':[]}
    return {f'page{j}':p for j,p in enumerate(pages,1)}


def verify(cart):
    lines,data=directory(cart)
    calls,waits,deltas,original,shots={},{},{},{},{}
    before=u.base.read()
    for k,(i,role,count,_) in u.ROUTES.items():
        parts=screens(k,lines)
        shots.update({(k,name):v for name,v in parts.items()})
        beats=[]
        if i==0x41:
            beats=['32','128','64']
            waits[k]=3
            if k in ('solo','group'):
                original[k]='B8B'
                deltas[k]=[(0xf488,16,240),(0xf4b4,0,16),(0xf4d0,0,16),(0xf546,41,2)]
            else:
                last='043' if k=='full'else 'B4D'
                calls[k]='042 '+last
                original[k]='042 B8B '+('B8C 'if role>=4 else '')+last
                deltas[k]=[(0xf488,16,240 if k=='full'else 0),(0xf4b4,0,32),(0xf4c1,0,32)]
                if k=='full':
                    deltas[k].append((0xf546,41,2))
            if k not in u.STOPS:
                beats.append('32')
                waits[k]+=2
        elif i==0x47:
            stranger=k=='stranger'
            calls[k]='A4B' if stranger else '048 A4B'
            original[k]=(''if stranger else '048 B79 BCB ')+'BDA'+(' BDB'if role>=4 else '')
            beats=['16']
            met=0 if stranger else 16
            deltas[k]=[(0xf488,16,240),(0xf4c1,met,met+32)]
        elif k=='alarm':
            calls[k]='B4C B4C B4C B4C'
            beats=['32','32']
            waits[k]=2
        logs=[trace(c,u.folder(c,k))for c in (before,cart)]
        def same(kind):
            a,b=([v for _,t,v in log if t==kind]for log in logs)
            check(a==b,'Changed '+kind+' '+k)
            return a
        jumps=['1140']if i==0x41 else ['1002']if i==0x49 else []
        check(same('fixture')==jumps and same('leader')==[str(u.voices.ACTORS[role])],'Bandit setup')
        check(same('beat')==beats,'Bandit timing')
        check(sum(v.endswith(' 2C')for _,t,v in logs[1]if t=='op')==
              sum(s.startswith('page')for s in parts),'Missing pause '+k)
    check({lines[n]['number']for parts in shots.values()for n,*_ in parts}==set(sum(u.LINES.values(),())),
          'Unseen Paul record')
    stops={k:v[:2].upper()for k,v in u.STOPS.items()}
    return field_samples.verify(u,cart,lines,data,shots,calls,deltas,original=original,waits=waits,stops=stops)
