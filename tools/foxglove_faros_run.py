"""Power-on ferry to Faros with controller and optional war-state visits."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import foxglove_faros as t, verbascum_run as u
from .remaster import check

r,c,decode=t.r,u.c,u.decode
ROOT=t.ROOT/'timed'
SHA='6f3e155af30ac267d12a9ef08d7786c5bc520c765d8670a076b196da052b6f26'
ARRIVE=28740
WALK=u.voyage(4)+decode('U38 L207 U284 w5 L270 w156')
NORTH='L124 U292 w71 L148 U77 L128 D60 '
SOUTH='L290 D67 L155 w91 '
MOVES={
 '715':NORTH+'L210 w145 L92 D3 U47',
 '716':'L127 w65 U27',
 '717':SOUTH+'U62 L85 U127 L28 D30',
 '718':'L397 U30 L187 w93 R105 U21 L18',
 '719':'L153',
 '71A':SOUTH+'R46 U105 w155 R13 U77 w161 U41 R60 U175 w149 L110 U49 w171 D86 R23',
 '721':'L397 U113 L212 w108 U150 w164 U27 R33',
}
COMMANDER=NORTH+'L85 R102 U43 w176 L7 U78 w160 U71 R191 U37 L68'
PUB=NORTH+'L85 R102 U43 w176 L7 U78 w160 U71 R225 U30 R32'
OPTIONS=('news','part','banter','back')
STATES={f'{n:03X}-{flag}':(f'{n:03X}',flag)for n in (*range(0x716,0x71a),0x71d)for flag in (1,2)}
ALL=('walk',*MOVES,*OPTIONS,*STATES,'firm')
READ=218


def inputs(key,en):
    check(key in ALL and len(WALK)==ARRIVE,'Unexpected Faros visit')
    if key=='walk':
        return WALK+bytes([255])*35,[21950,25200,25780,27780,28139,28314,ARRIVE]
    which,flag=STATES.get(key,(key,0))
    prefix=WALK+decode(COMMANDER if which=='71D'else MOVES.get(which,PUB))
    start=len(prefix)
    if which in MOVES or which=='71D':
        n=0x71a+flag if flag else int(which,16)
        pages=len(t.PAGES[t.LINES[n][0]])
        count=pages if en else 2 if n==0x71b else 1
        turns=[start+i*READ for i in range(count)]+[start+pages*READ]
        shots=[end-36 for end in turns[1:]]
    else:
        choose=start+READ
        turns=[start,choose]
        shots=[choose-36]
        if which in ('news','banter','back'):
            if en and which!='news':
                turns.append(choose+READ)
                shots.append(choose+READ-36)
            turns.append(choose+READ*(1 if which=='news' else 2))
            shots.append(turns[-1]-36)
        elif which=='part':
            shots.append(choose+121)
    tape=bytearray(prefix+bytes([255])*(turns[-1]+152-start))
    for idx,tick in enumerate(turns):
        press=0 if idx==1 and key=='back'else 8
        tape[tick:tick+3]=bytes([press])*3
    if key in ('part','banter'):
        for i in range(1 if key=='part'else 2):
            tick=start+112+i*32
            tape[tick:tick+3]=bytes([5])*3
    return bytes(tape),shots


def record(root,cart,en,key):
    folder=root/('trial'if en else'base')
    tape,shots=inputs(key,en)
    if key=='walk':
        return c.capture(folder/key,cart,tape,shots,checkpoints=[ARRIVE],ram=[0,*shots])
    state=folder/'walk'/f's{ARRIVE}.bin'
    if key in STATES or key=='firm':
        path=folder/key
        file=path.with_suffix('.keys')
        with file.open('xb')as out:
            out.write(tape)
        opts=dict(lo=ARRIVE,state=str(state.resolve()),shots=shots+[len(tape)],ram=[ARRIVE,*shots],
                  checkpoints=[],sha=r.sha(tape),key=key)
        return c.road.g.h._capture(path,cart,r.sha(cart),str(file.resolve()),json.dumps(opts),
                                   module='tools.foxglove_faros_run')
    c.capture(folder/key,cart,tape,shots,state=state,ram=[ARRIVE,*shots])


def paired(root,control,trial,keys=ALL):
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import ctypes,sys
    key=json.loads(sys.argv[3])['key']
    def assist(tick,ptr):
        if tick==ARRIVE:
            addr,flag=(0xf4d6,2) if key=='firm' else (0xf4d9,STATES[key][1])
            check(ctypes.string_at(ptr+addr,1)==bytes(1),'Unexpected Faros progress')
            ctypes.memmove(ptr+addr,bytes([flag]),1)
    c.worker(*sys.argv[1:],before_sample=assist)
