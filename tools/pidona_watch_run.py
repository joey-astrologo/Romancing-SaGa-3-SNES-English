"""Capture the original stay-behind answer and two alternate script callers."""
from . import pidona_watch as g, pidona_story_run as s
from .remaster import check
import json

c,r=s.c,s.r
ROOT=g.ROOT/'paired'
SHA='78d4b0f52185436f8640cd0834dd2a34740bd2a13fa721fbe501b3672f89ff9c'
ALL=('walk','remain','same','slow','nested','items')
BUTTONS=(142300,142900,143500,145100,145500,145900,146300,146700,147100,147500,147900,148300)
EXTRA=(142025,142600,146900,147240,147370)
SHOTS=(141660,142280,142880,143310,143450,143590,143690,143760,143910,144920,
       145090,145475,145875,146275,146675,147075,147475,147875,148275)
EN=(142010,142575,146875,147221,147347)
FLAGS=range(147919,147927)


def at(key,t):
    return t+(120 if t>=143500 and key=='slow'else 0)


def inputs(key,english):
    check(key in ALL,'Unknown watch')
    if key=='walk':
        return s.inputs('walk',True)
    start,tape,_=s.inputs('remain',True)
    end=at(key,149600 if key=='items'else 148960)
    data=bytearray(tape+b'\xff'*(end-len(tape)))
    presses=list(BUTTONS)
    shots=list(SHOTS)
    if english:
        if key!='same':
            presses[presses.index(147900)]=147893
        presses.extend(EXTRA)
        shots.extend(EN)
    if key=='slow':
        # Extra buttons during the timed sobs and the fade into the next event.
        presses.extend((143580,143720,143825,144130,144910))
    if key=='items':
        presses.append(149000)
        shots.extend((148450,148770))
    for tick in presses:
        t=at(key,tick)
        data[t:t+3]=b'\x08'*3
    return start,bytes(data),[at(key,t)for t in sorted(shots)]


def record(root,image,english=True,key='walk'):
    if key=='walk':
        return s.record(root,image,english,'walk')
    lo,tape,shots=inputs(key,english)
    side='trial'if english else'base'
    folder=root/key/side
    state=root/'walk'/side/f's{lo}.bin'
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    ram=shots+(list(FLAGS)if key=='same'else[])
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=ram,
              sha=r.sha(tape),key=key,english=english)
    c.road.g.h._capture(folder,image,r.sha(image),str(path.resolve()),json.dumps(opts),
                        module='tools.pidona_watch_run')


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(english):
        for key in keys:
            record(root,trial if english else control,english,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        def replace(a,old,new):
            check(ctypes.string_at(ptr+a,len(old))==old and len(old)==len(new),f'Wrong bytes at {a:04X}')
            ctypes.memmove(ptr+a,new,len(new))
        if tick==opts['lo']:
            for addr,(old,new)in s.flags('remain').items():
                replace(addr,bytes([old]),bytes([new]))
        # Both fixtures run the original caller's actual call opcode and continuation.
        if tick==141740 and opts['key']=='nested':
            replace(0x78,g.h('74cd4d0ad2'),g.h('2b7efb827e'))
            replace(0xd51b,g.h('5f05'),g.h('6805'))
        if tick==144853 and opts['key']=='items':
            replace(0x78,g.h('8f664d9466'if opts['english']else'4a7bfb4f7b'),g.h('ab7ffbb27f'))
            replace(0xd51b,g.h('6005'),g.h('6a05'))
    c.worker(*sys.argv[1:],before_sample=before)
