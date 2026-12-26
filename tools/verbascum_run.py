"""Controller-only branches of the Pidona round trips."""
from concurrent.futures import ThreadPoolExecutor
from . import verbascum as t,hyacinth_run as u
from .remaster import check

r,c,decode=t.r,u.c,u.decode
PORT,ARRIVAL=25200,27780
ROOT=t.ROOT/'trial'
PREFIX=u.prior.q.route(True)[:PORT]
PORTS=tuple(t.EVENTS)


def voyage(i):
    keys=(t.fares.keys(n+1,None,str(i))for n in range(PORT,ARRIVAL))
    return PREFIX+bytes(255 if k is None else k for k in keys)


def commands(i,option):
    extra=i in (6,7)
    if i in (0,2):
        walk='U54 w13 '
    elif i==7:
        walk='D14 R7 w43 A3 '
    else:
        walk='D54 w10 A3 '
    if extra:
        walk+='w153 A3 '
    walk+='w153 A3 '
    pos=ARRIVAL+len(decode(walk))
    last=len(t.CHOICES[i])-1
    check(option in ('cancel','leave','ride')or i in (5,7)and option=='other','Unexpected option')
    index=last if option=='leave'else int((option=='ride'and i==5)or(option=='other'and i==7))
    arrows='w44 '+('D3 w23 '*index)+'w'+str(107-26*index)+' '
    end=('B' if option=='cancel'else 'A')+'3 '+('w150'if option in ('leave','cancel')else'w2520')
    keys=decode(walk+arrows+end)
    check(pos in (28003,28159),'Unexpected press')
    shots=[27980,pos+130]
    if extra:
        shots.insert(1,28138)
    if i==7 and option=='other':
        shots.append(pos+290)
    elif option in ('ride','other'):
        shots.extend([pos+630,pos+1400,pos+2470])
    return keys,shots


def cases(i):
    return ('ride','leave','cancel')+(('other',)if i in (5,7)else())


def run(path,cart,i,key,*,seed=None):
    k,shots=commands(i,key)
    c.capture(path,cart,voyage(i)+k,shots,state=seed,ram=shots)


def record(folder,cart):
    c.capture(folder/'walk',cart,PREFIX+bytes([255])*65,[21950,PORT],checkpoints=[PORT],ram=[21950,PORT])
    for i in PORTS:
        dest=folder/str(i)
        c.capture(dest/'arrive',cart,voyage(i)+bytes([255])*30,[25780,27140,ARRIVAL],state=folder/'walk/s25200.bin',
                  ram=[PORT,25780,27140,ARRIVAL],checkpoints=[ARRIVAL])
        for key in cases(i):
            run(dest/case_name(i,key),cart,i,key,seed=dest/'arrive/s27780.bin')


def paired(root,control,image):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(record,root/name,cart)for name,cart in [('base',control),('trial',image)]]
        for job in jobs:
            job.result()



def case_name(i,key):
    return 'ache'if i==7 and key=='other'else key


def fast_tape(i,tick):
    keys=bytearray(voyage(i)+commands(i,'ride')[0][:170])
    check(keys[tick]==255,'Input collision')
    keys[tick]=8
    return bytes(keys)


def boundaries(root,control,image):
    for i in (5,7):
        for side,cart in [('base',control),('trial',image)]:
            folder=root/side/str(i)
            for tick in range(27851,27860):
                c.capture(folder/f'fast{tick}',cart,fast_tape(i,tick),[],state=folder/'arrive/s27780.bin')
