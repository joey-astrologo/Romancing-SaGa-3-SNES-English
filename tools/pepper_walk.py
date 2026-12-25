"""Julian leaves the forest and travels to Loanne on controller inputs alone."""
from . import pepper_check as pepper,cumin_walk_sisters as sisters,yew_rumors
from .remaster import check

walk=sisters.walk
r=walk.r
ROOT=r.WORK/'pepper-walk'
FOREST=('w12 @37000-37526 w16 @37561-38099 w12 @38181-38318 l40 u380 w89 '
        'p10000 u200 w720 w252 @54361-56209 p3000 w48 l32 @62512-63449 '
        'w72 @68307-69640')


def seed():
    opening=yew_rumors.yew.items.intro
    captures=(25112,25173,25238)
    def button(t):
        if 8550<=t<8850 or any(n-11<=t<n+4 for n in captures):
            return 255
        key=opening.f.inputs(t,'julian','wait')
        return 255 if key is None else key
    return bytes(button(t)for t in range(1,28601))


def road():
    tape=seed()+sisters.moves(FOREST)
    check(len(tape)==48798,'Wrong approach to Podorui')
    return tape


def castle():
    tape=road()+sisters.moves('@69641-71040 w82 @71041-73139 p18000 w90 u8 @71915-73139')
    check(len(tape)==71702,'Different castle')
    return tape


def snow():
    tape=castle()+sisters.moves('@73140-85458 r26 @84065-87870 p13500 w99')
    check(len(tape)==101452,'Different return through snow')
    return tape


def bridge():
    tape=snow()+sisters.moves('w1 r312 u208 l260 u379 r110 u215 r75 u658 w120 p12000 w100 r24 u208')
    check(len(tape)==116122,'Wrong mountain pass')
    return tape


def pub():
    approach=bridge()+sisters.moves('l260 u379 r110 u215 r75 u658 w120 p10500 w100 u360 r110 u215 r75 u658 w120')
    check(len(approach)==130077,'Wrong return to Leonid')
    keys=approach+sisters.moves('p2880 w90 w180 a3 w560 w60 '+('a3 w147 '*4)+'a3 w97 d3 w47 a3 w147 a3 w97 d3 w47 a3 w350')
    check(len(keys)==135253,'Wrong Princess Guard decision')
    return keys+sisters.moves('d160 l80 u118 w115 u65 l45 w15')


TABLE={'ellen':'u41 l10 w10','sarah':'d18 l65 u68 r18 w20','khalid':'u53 r24 u20 w15'}


def approach(hero):
    return pub()+sisters.moves(TABLE[hero])


def schedule(hero,trial):
    count=11 if hero=='ellen'else 4
    start=len(approach(hero))
    presses=[start+i*150 for i in range(count+1)]
    if not trial:
        presses.pop(-3)
    return presses


def tape(hero,trial):
    start=approach(hero)
    steps=schedule(hero,trial)
    data=bytearray(start+b'\xff'*(steps[-1]+240-len(start)))
    for n in steps:
        data[n:n+3]=bytes([8])*3
    return bytes(data)


def shots(hero):
    presses=schedule(hero,True)
    return (3300,25112,28600,30354,46374,48798,69379,71702,73302,84022,
            101453,115890,130078,131367,133967,134585,134883,135254,135852,
            *(tick-15 for tick in presses[1:]))


PAIRED=ROOT/'paired'


def record(root=PAIRED):
    from concurrent.futures import ThreadPoolExecutor
    control=pepper.p.c.parent()
    trial=pepper.p.build(pepper.p.parent())
    check(r.sha(control)==pepper.p.c.mint.SHA and r.sha(trial)==pepper.SHA,'Wrong route cartridge')
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for hero in ('sarah','ellen'):
            for side,cart in (('control',control),('trial',trial)):
                english=side=='trial'
                points=list(shots(hero))
                if not english:
                    points.pop(-3)
                jobs.append(pool.submit(walk.capture,root/hero/side,cart,tape(hero,english),points,
                                        ram=[28600,48798,71702,130077,134600,134900,135253,135851,len(approach(hero))]))
        for job in jobs:
            job.result()
