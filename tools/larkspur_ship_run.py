"""Walk from the prior Monika fixture to four separate conversations on the ship."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from . import larkspur_ship as s,larkspur_dark_run as prior
from .remaster import check

r,walk,move=s.r,prior.walk,prior.v.q.u.move
START=162434
ROOM=s.FINAL/'approach'/f's{START}.bin'
STATE='3ccb06a7690baeffd1d6772d4048405964b4d8e4f5f41049c99cafbb712f9001'
RAM='e71d6162321a0600b928d045dc6a57fbf2411453db29b35b962a27fb80dd3efd'
PALACE='d120 w150 l132 d77 w200 l16 u140 w125 u160 l16 u30 r50 a3 w108 p2200 u89 p4000 w850'
DECK='l56 u20 l188 w123 d20 r43 d125 w180 u17 l90 w180 '
ROUTES={
    'crew':DECK+'l100 u220 w100 r80 u205 w125 l220 w90 d17 l450 w75 d62 a3 w117 d8 l41 a3',
    'cabin':'l20 u67 w180 d110 w180 d42 r125 a3 w100 d49 a3',
    'guard':DECK+'l100 d87 l320 w100 u24 r225 w90 u121 r145 u115 a3 w116 l47 u105 w60 r57 a3 w125 u9 a3',
    'stairs':DECK+'l25 d48 u28 r82 w220',
    'repeat':DECK+'l25 d55 a3',
    'hold':DECK+'l25 d55 a3'}


@lru_cache(maxsize=1)
def start():
    tape=prior.plan('monika',True)[0]+move(PALACE)
    check(len(tape)==START and r.sha(ROOM.read_bytes())==STATE,'Changed ship start')
    return tape


def plan(route,en=True,*,aligned=False):
    tape=start()+move(ROUTES[route])
    if route=='stairs':
        return tape+move('u45 w60'),[len(tape)]
    if route not in ('hold','repeat'):
        return tape+move('w172 a3 w90 l25 w90'),[len(tape)+122]
    tape+=move('w357 a3 w177 a3')
    shots=[163875,164082,164135]
    if route=='repeat':
        return tape+move('w177 a3 w357 a3 w177 a3 w220'),shots+[164537,164804]
    tape+=move('w362 u28 r82 w130')
    extra=[len(tape)+i for i in (380,615,886,1024,1740)]
    timing='w223 a3 w1152'if aligned else 'w235 a3 w1140'
    return tape+move('w430 a3 '+timing+' a3 w220'),shots+extra


def capture(folder,cart,route,en,*,aligned=False):
    tape,shots=plan(route,en,aligned=aligned)
    walk.capture(folder,cart,tape,shots,state=ROOM,ram=shots+[START]+([164215,164276,166365] if route=='hold'else []))


def record(folder,cart,en=True):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,folder/route,cart,route,en)for route in ROUTES]
        for job in jobs:job.result()


def paired(root,base,cart):
    record(root/'control',base,False)
    record(root/'trial',cart)


def approach(root=s.FINAL):
    """Resume the established assisted cave route, then use only the controller."""
    import json
    cart=s.parent.read()
    folder=root/'approach'
    path=folder.with_suffix('.keys')
    tape=prior.plan('monika',True)[0]+move(PALACE)+b'\xff'*10
    with path.open('xb')as out:
        out.write(tape)
    state=prior.v.state('julian','stock')
    opts=dict(lo=prior.START,state=str(state.resolve()),shots=[153968,155295,157694,START+10],
              ram=[],checkpoints=[START],sha=r.sha(tape))
    walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),'monika','stock',
                            str(prior.choice_pc()),module='tools.larkspur_dark_run')
