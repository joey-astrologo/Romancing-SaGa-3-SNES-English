"""Controller branches from a cold Pidona ticket to Ryblov and the tavern."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import foxglove_ryblov as t,verbascum_run as u
from .remaster import check

r,c,decode=t.r,u.c,u.decode
ROOT=t.ROOT/'second'
SHA='92f44dfd87381a7217a0e45f60662c3b0de51674ccdc66ee50679a0bf6a11d2b'
WALK=u.voyage(0)+decode('D18 R82 D155 w30 L40 D200 w88 D85 R176 D170 w13 R156 D65 L48 w4 '
                       'R95 D140 w70 L65 U32 w178 L56 U40 w198 U188 R90 U29 w168')
STOPS=(27780,28837,29110,29984,30459)
STREET={0x701:(28837,'L47 D56 L12'),0x702:(28837,'R20'),
        0x706:(29110,''),0x707:(29110,'R95 D155 L3 w3')}
PUB={0x6ff:(29984,'U98 R55 D24'),0x700:(30459,'R24 D40 L128 D23 R33'),
     0x703:(30459,'R24 D58 L68'),0x704:(30459,'R24 D81 L67'),0x705:(30459,'R24 D40 L128 D58 R67')}
MOVES={f'{n:03X}':(n,*args)for n,args in {**STREET,**PUB}.items()}
BAR=29984
OPTIONS=('news','part','banter','back')
ALL=('walk',*MOVES,*OPTIONS,'firm')
OLD_PAGES={0x6ff:2,0x700:2,0x704:2}
READ=218


def inputs(key,en):
    check(key in ALL and len(WALK)==30459,'Unexpected Ryblov visit')
    if key=='walk':
        return 0,WALK+bytes([255])*29,[21950,25200,25780,27780,28033,*STOPS[1:]]
    if key=='firm':
        lo,tape,_=inputs('703',en)
        return lo,tape[:30613]+bytes([255])*260,[30608]
    if key in MOVES:
        n,lo,move=MOVES[key]
        prefix=WALK[:lo]+(decode(move)if move else b'')
        pages=len(t.PAGES[t.LINES[n][0]])
        count=pages if en else OLD_PAGES.get(n,1)
        start=len(prefix)
        turns=[start+i*READ for i in range(count)]+[start+pages*READ]
        shots=[end-36 for end in turns[1:]]
    else:
        lo=BAR
        prefix=WALK[:lo]+decode('U98 R46 D2 w3')
        start=len(prefix)
        choose=start+READ
        turns=[start,choose]
        shots=[choose-36]
        if key=='news':
            if en:
                turns.append(choose+READ)
                shots.append(choose+READ-36)
            turns.append(choose+READ*2)
            shots.append(choose+READ*2-36)
        elif key in ('part','banter','back'):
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
    side='trial'if en else'base'
    folder=root/side
    lo,tape,shots=inputs(key,en)
    if key=='firm':
        path=folder/key
        file=path.with_suffix('.keys')
        with file.open('xb')as out:
            out.write(tape)
        state=folder/'walk'/f's{lo}.bin'
        opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],ram=[lo,*shots],
                  checkpoints=[],sha=r.sha(tape))
        return c.road.g.h._capture(path,cart,r.sha(cart),str(file.resolve()),json.dumps(opts),
                                   module='tools.foxglove_ryblov_run')
    c.capture(folder/key,cart,tape,shots,state=folder/'walk'/f's{lo}.bin'if lo else None,
              checkpoints=STOPS if not lo else(),ram=[lo,*shots])


def paired(root,control,trial,keys=ALL):
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import ctypes,sys
    def assist(tick,ptr):
        if tick==30459:
            check(ctypes.string_at(ptr+0xf4d6,1)==bytes(1),'Unexpected business state')
            ctypes.memmove(ptr+0xf4d6,b'\x02',1)
    c.worker(*sys.argv[1:],before_sample=assist)
