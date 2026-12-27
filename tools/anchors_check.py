"""Verify the successful launch, menu branches and exact battle destinations."""
from . import anchors as u,field_samples,town_choices_check as town,residents_check,launch
from .remaster import check

LAUNCH=[(0xf46d,0,128),(0xf4b5,8,10),(0xf4b7,0,16),(0xf546,41,62)]
DELTAS={'west0':LAUNCH,'sail7':LAUNCH}
REQUESTS={'west0':'5FD 5FF 619','sail7':'5FD 5FF 619 5FE'}
ORIGINAL={k:v.replace('619','BC1 BF3 619') for k,v in REQUESTS.items()}
WAIT={'west0':35,'sail7':36}
STOPS={}
BATTLES={}
FIRST=set()
for key,(event,picks,flags,_) in u.CASES.items():
    if key.startswith('closed'):
        REQUESTS[key]='75B'
        ORIGINAL[key]='75B BB4'
    if not picks:
        continue
    prefix='740 741 B4B 742 '
    if picks=='1':
        REQUESTS[key]=prefix+'B49'
        WAIT[key]=1 if key=='earthwait' else 2
        continue
    k=int(key[-1])
    first='8c=0' in flags
    if first:
        FIRST.add(key)
    WAIT[key]=4 if first else 5
    STOPS[key]='19'
    BATTLES[key]={0x61a:0x18,0x69b:0x16 if key=='inferno5' else 0x15,0x57f:0x17,0x6c3:0x13}[event]
    prefix+=f'{event+1:03X} 743 '+('' if first else '744 745 ')
    REQUESTS[key]=prefix+'747'
    native=('BCC BCD' if k==2 else 'BCC') if first else 'BCE'+{3:' BCF',5:' BD0',6:' BD0',7:' BD1'}.get(k,'')
    ORIGINAL[key]=prefix+native+' 747'
    delta=[(0xf4a2,0,17),(0xf4a4,77,83)]
    if first:
        delta.append((0xf4b0,0,16))
    if event==0x61a:
        delta.append((0xf4b7,0,80))
    DELTAS[key]=delta


def pictures():
    shots={('again','end'):[]}
    for key in ('west0','sail7'):
        for j,part in [(2,(78087,96,151)),(4,(78094,96,135)),(6,(78103,32,63)),
                       (8,(77895,32,63)),(11,(77921,96,135)),(14,(77960,16,111))]:
            shots[key,'beat'+str(j)]=[part]
        parts=[(77987,96,151),(77989,96,167),(77989,176,167,2)]
        for j in range(3):
            shots[key,'beat'+str(j+22)]=parts[:j+1]
    shots['west0','page1']=[(78008,40,39)]
    shots['west0','page2']=[(78014,56,135)]
    shots['west0','beat25']=[(78014,56,135,2)]
    for j in range(3):
        shots['sail7','page'+str(j+1)]=[(78055,64,31)]+([(78062,24,135,j)] if j else [])
    shots['sail7','beat26']=[(78062,24,135,2),(78071,64,47)]
    for key,(event,picks,_,_) in u.CASES.items():
        if key.startswith('closed'):
            shots[key,'end']=[((35546,int(key[-1])),64,135)]
        if not picks:
            continue
        _,_,yes,no,taunt=next(g for g in u.GATES.values() if g[0]==event)
        header=key in FIRST or picks=='1'
        if header:
            shots[key,'page1']=[(34743,16,135)]
        y=151 if header else 135
        shots[key,'menu']=([(34743,16,135)] if header else [])+[(yes,16,y),(no,16,y+16)]
        if picks=='0':
            k=int(key[-1])
            if key in FIRST:
                shots[key,'page2']=[((34760,k),96,151)]
            else:
                shots[key,'beat2']=[((37460,k),96,151)]
            shots[key,'taunt']=[(taunt,16,87)]
    return shots


def path(cart,key):
    log=u.r.read_trace(u.folder(cart,key))
    if key in BATTLES:
        address,=[int(v,16) for _,k,v in log if k=='handoff']
        pos=address-0xc00000 if address>=0xc00000 else address
        check(cart[pos:pos+2]==bytes([0x19,BATTLES[key]]),'Wrong battle '+key)
    # Compare the full sequence of delays and the animation interpreter PCs.
    return [(k,v) for _,k,v in log if k in ('beat','done','taunt') or
            (k=='op' and 0xfbac2e<=int(v[:6],16)<0xfbac53)]


def verify(cart,groups):
    lines,proof=town.directory(cart,groups,bank='4F')
    for i in (0x743,0x744,0x75b):
        a,_=residents_check.bounds(cart,i)
        check(u.voices.check_gates(cart,a,groups[i])==1,'Gate speaker')
    before=u.base.read()
    check(residents_check.bounds(cart,0x619)==(0xfbac2e,0xfbac53),'Launch animation moved')
    for key in u.CASES:
        check(path(before,key)==path(cart,key),'Animation or delay '+key)
    lines.update((row['line'],row) for row in launch.groups(launch.base.read())[0x5ff][0])
    return field_samples.verify(u,cart,lines,proof,pictures(),REQUESTS,DELTAS,original=ORIGINAL,
                                waits=WAIT,stops=STOPS)
