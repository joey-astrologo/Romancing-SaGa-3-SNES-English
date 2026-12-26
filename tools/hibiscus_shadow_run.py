"""Reach the two bedroom triggers on map 04D via Julian's palace route."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from . import cress_run as c,jonquil as j,salsify_run as p
from .remaster import check

r=j.r
ROOT=r.WORK/'hibiscus/shadow'
WALK='d30 w120 d50 w101 l95 u230 r162 w220 r40 d60 l125 d224 w75 u32 '
START=136817
TAPE=p.route('yes')[0][:c.START]+c.b.s.orders.w.sisters.moves(WALK)
SETTINGS={'stock':{},'order':{},'break':{0xf014:1,0xf01a:1},'away':{0xf4e3:128},'ryblov':{0xf4c3:1},
          'bune':{0xf4ae:32},'both':{0xf4c3:1,0xf4ae:32}}


def approach(root,cart):
    state=c.prior.ROOT/f'trial/yes/44B/s{c.START}.bin'
    check(r.sha(state.read_bytes())==c.prior.STATES['yes']and len(TAPE)==START,'Changed approach')
    c.walk.capture(root,cart,TAPE+b'\xff'*50,[135554,136294,136600],state=state,checkpoints=[START])


def worker(digest,path,settings,case):
    def prepare(tick,ptr):
        if tick==START:
            check(ctypes.string_at(ptr+0xf484,2)==bytes(2)and ctypes.string_at(ptr+0xf000,1)==b'\0','Wrong entrance')
            if case!='stock':
                ctypes.memmove(ptr+0xf484,b'\x0c',1)
                for address,value in SETTINGS[case].items():
                    ctypes.memmove(ptr+address,bytes([value]),1)
    c.walk.worker(digest,path,settings,before_sample=prepare)


def capture(root,cart,case,tape,shots):
    state=ROOT/'entrance'/f's{START}.bin'
    check(r.sha(state.read_bytes())=='6b13383666c7cd22f5b1e29ce300904b48bc378ca4118ebc7a6c383eafd962cb','Wrong approach')
    path=root.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=START,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[START,*shots],sha=r.sha(tape))
    c.walk.road.g.h._capture(root,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),case,
                            module='tools.hibiscus_shadow_run')


def keys(left,end,steps):
    tape=bytearray(TAPE+c.b.s.orders.w.sisters.moves('l140 u40'if left else'l62 u36'))
    tape.extend(b'\xff'*(end-len(tape)))
    for t,k in steps:
        tape[t:t+3]=bytes([k])*3
    return bytes(tape)


def plans(translated):
    for name,case,left in [('walk-west','stock',True),('walk-east','stock',False),('away','away',False)]:
        yield name,case,keys(left,137510,[]),[136860]
    for case,left,end,n,shots in [('break',True,138280,1,[137265]),('order',False,138600,4,[137210,137510,137845,138230])]:
        taps=[(137320+i*340,8)for i in range(n)]
        if translated and case=='order':
            taps.insert(2,(137885,8))
            shots.insert(3,137959)
        yield case,case,keys(left,end,taps),shots
        yield case+'-second',case,keys(left,137570,[(137240,5),(137320,8)]),[137210,137290]
        yield case+'-cancel',case,keys(left,137570,[(137320,0)]),[137210]
    yield 'bune','bune',keys(False,137995,[(137320,8),(137660,8)]),[137250,137555]
    full=[(137320+i*340,8)for i in range(9)]
    yield 'ryblov','ryblov',keys(False,140370,full),[137265,*([137540]if translated else[]),
                                                  137880,138510,139200,139530,139965]
    yield 'both','both',keys(False,140370,full),[137265,140073]


def capture_all(root,cart,*,control=None):
    sides=[('trial',cart)]
    if control is not None:
        sides.append(('control',control))
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/side/name,image,case,tape,shots)
              for side,image in sides for name,case,tape,shots in plans(side=='trial')]
        for job in jobs:
            job.result()


def boundaries():
    for tick,count in [(t,1)for t in range(137145,137158)]+[(137139,81)]:
        name={137145:'early',137151:'late',137139:'held'}.get(tick,str(tick-137000))
        tape=bytearray(keys(True,138200,[]))
        tape[tick:tick+count]=bytes([8])*count
        yield name,tick,bytes(tape),[136910]


def taps(root,base,cart):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/'boundary'/side/name,image,'break',tape,shots)
              for side,image in [('control',base),('trial',cart)]for name,_,tape,shots in boundaries()]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
