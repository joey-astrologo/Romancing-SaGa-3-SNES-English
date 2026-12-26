"""Walk from a Faros discovery to Stanley, with separate outcome fixtures."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import foxglove_stanley as t,foxglove_faros_run as faros
from .remaster import check

r,c,decode=t.r,faros.c,faros.decode
ROOT=t.ROOT/'timed'
SHA='64b0a1b471a24e3c54168409898e65270e2dff35bb2c13420373d172618b61f5'
ARRIVE,HOUSE=34056,36362
ROAD=('L22 U94 R161 w142 R24 D101 L53 D142 w154 R75 U124 R75 U190 L260 D22 L310 '
      'w217 L12 w151 A3 w276 L18 D8 w26 A3 w259')
UP='U208 L34 U132 L231 U64 w107 U112 '
HOME=UP+'L92 D40 L84 D189 L38 U92 w170 D121 L102 U59 w176 L22 U52 w181'
WALK=faros.inputs('71A',True)[0]+decode(ROAD+' '+HOME)
INN='U132 L44 U34 A3 w140 '
MOVES={
 '024':UP+'L92 D40 L84 D200',
 '025':'U237 L181 w78 D65',
 '026':UP+'L100 w161 D44 L106',
 '027':INN+'L66 A3 w142 U7 L17 D9',
 '028':'U59 R29 U116 A3 w138 D17 L19',
 '029':'U132 A3 w140 L24 U50'}
BAR=INN+'L173 U113 w231 '
PUB=BAR+'U85'
COMMANDER=BAR+'U62 L85 U88 w170 R31 U86 R50'
OPTIONS=('news','part','banter','back')
# Source NPC, WRAM byte, new low nibble, eventual speech
STATES={f'{n:03X}-{flag}':(f'{n:03X}',0xf4d9,flag,0x2e-flag)
        for n in (*range(0x24,0x28),0x2f) for flag in (1,2)}
STATES.update({'temple':('029',0xf4b4,8,0x2a),'hideout':('029',0xf4b4,13,0x2b),
               'unmapped':('028',0xf471,0x20,0x28),'firm':('028',0xf4d6,2,None)})
ALL=('walk',*MOVES,*OPTIONS,*STATES)
READ=218


def inputs(key,en):
    check(key in ALL and len(WALK)==HOUSE,'Unexpected Stanley visit')
    if key=='walk':
        return 0,WALK+bytes([255])*24,[21950,25200,27780,28740,30946,33261,33788,ARRIVE,34430,35350,HOUSE]
    which,_,_,event=STATES.get(key,(key,None,None,int(key,16) if key in MOVES else 0x37))
    lo=HOUSE if which in ('028','029') else ARRIVE
    prefix=WALK[:lo]+decode(COMMANDER if which=='02F' else MOVES.get(which,PUB))
    start=len(prefix)
    if which in MOVES or which=='02F':
        pages=len(t.PAGES[t.LINES[event][0]]) if event else 1
        turns=[start+i*READ for i in range(pages if en else 1)]
        if event:
            turns.append(start+pages*READ)
        shots=[end-36 for end in turns[1:]]
    else:
        choose=start+READ
        turns=[start,choose]
        shots=[choose-36]
        if which!='part':
            turns.append(choose+READ)
            shots.append(choose+READ-36)
    tape=bytearray(prefix+bytes([255])*(turns[-1]+152-start))
    for idx,tick in enumerate(turns):
        press=0 if idx==1 and key=='back'else 8
        tape[tick:tick+3]=bytes([press])*3
    if key in ('part','banter'):
        for i in range(1 if key=='part'else 2):
            tick=start+112+i*32
            tape[tick:tick+3]=bytes([5])*3
    return lo,bytes(tape),shots


def record(root,cart,en,key):
    folder=root/('trial'if en else'base')
    lo,tape,shots=inputs(key,en)
    if key=='walk':
        return c.capture(folder/key,cart,tape,shots,checkpoints=[ARRIVE,HOUSE],ram=[0,*shots])
    state=folder/'walk'/f's{lo}.bin'
    if key in STATES:
        path=folder/key
        file=path.with_suffix('.keys')
        with file.open('xb')as out:
            out.write(tape)
        opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],ram=[lo,*shots],
                  checkpoints=[],sha=r.sha(tape),key=key)
        return c.road.g.h._capture(path,cart,r.sha(cart),str(file.resolve()),json.dumps(opts),
                                   module='tools.foxglove_stanley_run')
    c.capture(folder/key,cart,tape,shots,state=state,ram=[lo,*shots])


def paired(root,control,trial,keys=ALL):
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import ctypes,sys
    opts=json.loads(sys.argv[3])
    _,addr,flag,_=STATES[opts['key']]
    def assist(tick,ptr):
        if tick==opts['lo']:
            check(ctypes.string_at(ptr+addr,1)==bytes([0x30 if addr==0xf471 else 0]),'Unexpected Stanley progress')
            ctypes.memmove(ptr+addr,bytes([flag]),1)
    c.worker(*sys.argv[1:],before_sample=assist)
