"""Katarina and Tatyana walk from the ferry to Yarmouth and the Seahawk."""
import ctypes
import json
from concurrent.futures import ThreadPoolExecutor
from . import lupine as m, freesia_run as q
from .remaster import check

r,c=m.r,q.c
TOWN,BAR=28610,29690
GATE='U100 R320 w10 U160 w10 R390 w12 D48'
WALK='D112 w18 R125 w5 L22 w3 D70 w10 R111 w4 U30 w10 R33 w7 U40 w320 U140 w20'
BARK='R68 w16 A3 w133 '
PATH={
 'east':'U130 w30 R120 w20 R160 L44 U96 R95 U26 w5 U30 R32 U36 w6 D22 L28 w8 R42 U27 w8',
 'trade':'U130 w30 R120 w20 R160 L44 U96 L77 U46 w1 L27 D56 w7 L6 w20',
 'boy':'U130 w30 R120 w20 L34 U60 w6 R4 w14 U34 w8',
 'west':'U130 w10 L111 D28 w6 L56 w4',
 'table':'R12 U65 w5 L14 w10',
 'lime':'D26 L5 w132 R8 w12 R54 w1 L14 w6'}
ALTERNATE={'latewest':'west','latetable':'table'}
AT={**{k:TOWN for k in ('east','trade','boy','west','latewest')},
    **{k:BAR for k in ('table','lime','latetable','banter','rumor','cancel','part')}}
KEYS=('walk',*AT)


def decode(moves):
    return b''.join(bytes([255 if t[0]=='w'else 'B...UDLRAXlr'.index(t[0])])*int(t[1:])for t in moves.split())


def inputs(key,en):
    prefix=q.route(True)[:27560]+decode(GATE+' '+WALK)
    check(len(prefix)==BAR,'Changed route')
    if key=='walk':
        return 0,prefix+b'\xff'*35,[28000,TOWN,29089,29530]
    lo=AT[key]
    which=ALTERNATE.get(key,key)
    if which in PATH:
        tape=prefix[:lo]+decode(PATH[which])
        n=2 if key=='trade'else 1
        shots=[len(tape)+180+200*i for i in range(n)]
        return lo,tape+decode('A3 w197 '*n+'A3 w94'),shots
    shots=[29900]
    if key=='rumor':
        path='U3 w21 A3 '+('w197 A3 w197 A3 w197 'if en else'w597 ')+'A3 w102'
        shots+=([30120,30320]if en else[])+[30520]
    elif key=='banter':
        path='A3 w175 A3 w102'
        shots.append(30075)
    else:
        path='D3 w21 A3 w156 '+('D3 w27 'if key=='cancel'else'w30 ')+'A3 w425'
        shots+=[30082,30115]
    return lo,prefix+decode(BARK+path),shots


def record(folder,image,key,en):
    lo,data,shots=inputs(key,en)
    path=folder/key
    if not lo:
        return c.capture(path,image,data,shots,checkpoints=[TOWN,BAR],ram=shots)
    state=folder/'walk'/f's{lo}.bin'
    if key not in ALTERNATE:
        return c.capture(path,image,data,shots,state=state,ram=shots)
    control=path.with_suffix('.keys')
    with control.open('xb')as w:
        w.write(data)
    opts=dict(lo=lo,state=str(state),shots=shots+[len(data)],checkpoints=[],ram=[lo,*shots],sha=r.sha(data))
    c.road.g.h._capture(path,image,r.sha(image),str(control),json.dumps(opts),module='tools.lupine_run')


def paired(root,base,trial):
    def side(cart,en):
        for key in KEYS:
            record(root/('trial'if en else'base'),cart,key,en)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,cart,en)for cart,en in [(base,False),(trial,True)]]
        for job in jobs:
            job.result()


def supplement(root,base,trial):
    for key,tag,en,delta in [('rumor','rumor-2',False,-2),('part','part0',False,0),('part','part0',True,0)]:
        folder=root/('trial'if en else'base')
        lo,tape,_=inputs(key,en)
        frames=[]if delta else [30177,30270,30355,30436]
        c.capture(folder/tag,trial if en else base,tape[:len(tape)+delta],frames,
                  state=folder/'walk'/f's{lo}.bin',ram=frames)


if __name__=='__main__':
    import sys
    config=json.loads(sys.argv[3])
    def change(t,ptr):
        if t==config['lo']:
            # Flag D9 is the low nibble at F46A + D9 // 2.
            check(ctypes.string_at(ptr+0xf4d6,1)==bytes(1),'Unexpected Robin progress')
            ctypes.memmove(ptr+0xf4d6,b'\x04',1)
    c.worker(*sys.argv[1:],before_sample=change)
