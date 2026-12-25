"""Sarah and Ellen leave Sinon and walk to Leonid through different fights."""
from . import cumin_walk as walk
from .remaster import check

ROOT=walk.ROOT
# @ denotes an inclusive frame interval from the Thomas movie. P is the
# ordinary three-frame confirm press every thirty frames used in battles.
ROAD={
    'sarah':('w60 @37000-38099 w12 @38181-38318 l40 u380 w89 '
             'p15000 u200 w719 @54361-56209 p6750 w99 '
             'p3150 l35 @55449-56209 p12000 w44 '
             'l49 @55449-56209 p12000 w44 l32 @62512-63449 p10800 w124 '
             'd233 @68307-69640 w99 p9000 w100 r68 @68507-69639 '
             '@69641-71040 w36 @71041-73139'),
    'ellen':('w144 @37000-38099 w228 @38181-38318 l40 u380 w89 '
             'p15000 u200 w710 @54361-56209 p6750 w99 '
             'r18 @54789-56209 p7800 w79 u19 l52 @55449-56209 p12000 w44 '
             'd25 l65 @55449-56209 p12000 w44 p9000 w125 l32 @62512-63449 p10800 w124 '
             'l32 @62512-63449 @68307-69640 w99 p12000 w65 r120 w530 '
             '@69641-71040 w144 @71041-73139'),
}
HALL='p18000 w90 u160 @71915-73139 @73140-85458'


def moves(script):
    tape=bytearray()
    thomas=walk.thomas()
    for piece in script.split():
        if piece.startswith('@'):
            first,last=map(int,piece[1:].split('-'))
            check(1<=first<=last<=len(thomas),'Invalid Thomas interval')
            tape.extend(thomas[first-1:last])
        else:
            n=int(piece[1:])
            if piece[0]=='p':
                tape.extend(((bytes([8])*3+bytes([255])*27)*((n+29)//30))[:n])
            else:
                tape.extend(bytes([dict(u=4,d=5,l=6,r=7,a=8,w=255,x=9,b=0)[piece[0]]])*n)
    return bytes(tape)


CAVE={'sarah':'p15000 w100 u33 r33','ellen':'p18000 w100 r41'}
RETURN='@84065-87870 p13500 w99'
SNOW={'sarah':'p7200 w80 r320','ellen':'u40 r344 u208 l260 u379 p12000 w80'}
CASTLE='u208 l260 u379 r110 u215 r75 u658 w120'
LOANNE='p2880 w90 l17 u99 w115 u65 l45 w15'
TABLE={'sarah':196992,'ellen':224598}
EARLY={'sarah':(105841,141680,168252,192489,193668),
       'ellen':(122239,160600,190147,220095,221274)}


def approach(hero):
    route=' '.join((ROAD[hero],HALL,CAVE[hero],RETURN,SNOW[hero],CASTLE,LOANNE))
    tape=walk.sister(hero)+moves(route)
    check(len(tape)==TABLE[hero],'Wrong path to Julian')
    return tape


def pauses(hero,trial):
    from .cumin_sisters_run import times
    return [TABLE[hero]+1+n-79465 for n in times(hero.title(),150,trial)]


def tape(hero,trial):
    data=bytearray(approach(hero))
    steps=pauses(hero,trial)
    data.extend(b'\xff'*(steps[-1]+240-len(data)))
    for n in [TABLE[hero]+1,*steps]:
        data[n-1:n+2]=b'\x08'*3
    return bytes(data)


def shots(hero,trial):
    n=TABLE[hero]
    return (1490,37000,*EARLY[hero],n-376,n-131,n,*(p-15 for p in pauses(hero,trial)))


def record(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for hero,n in TABLE.items():
            for side,cart in [('control',walk.travel.t.c.read()),('trial',walk.image())]:
                trial=side=='trial'
                jobs.append(pool.submit(walk.capture,root/hero/'paired'/side,cart,tape(hero,trial),shots(hero,trial),
                                        ram=[37000,n,pauses(hero,trial)[-1]-10]))
        for job in jobs:
            job.result()
