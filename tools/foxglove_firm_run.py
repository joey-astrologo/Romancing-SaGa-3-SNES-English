"""Walk from the palace exit to the other guest, including both decisions."""
import json
from . import foxglove_firm as t, gon_run as g, firefly_run as names
from .remaster import check

ROOT,r=t.ROOT/'paired',t.r
SHA='fbb4d1868a0c84735e826033d49332c7e33992b9ab1dd37568901d50a8a734a4'
START,MEET=169770,174801
SEED=t.flax.FINAL/'return'
WALK=('D614 R35 D220 L20 D120 R200 D188 R220 L10 U60 R84 U84 R122 .200 D139 R72 U119 R24 D40 '
      'R145 U232 .95 U76 L57 U249 .124 L78 A3 .180 L20 A3 .180 A3 .165 A3 .98 R83 U88 L16 U202 R96 U132 .132')
FIRST=175056
EXTRA=(3,5,15,17,18,19,20)
ORDINARY=('accept','first','second','slow','depart')
ASSISTED=('stock','I','WWWWWWWW','guest')
ALL=ORDINARY+ASSISTED


def setup(key):
    if key in ORDINARY:
        return {}
    prev=names.prev
    if key=='guest':
        # Switch to Katarina as protagonist. Thomas is the recruited party member.
        out=prev.setup('6stock')
        old,new=out[0xf482]
        out[0xf482]=(old,new[:1]+b'\x0a'+new[2:])
        w=(SEED/f'w{START}.bin').read_bytes()
        out[0xf080]=(bytes(128),w[0xf000:0xf080])
        out[0xf319]=(b'\1',b'\2')
        return out
    encode=prev.staff.c.b.prior.assist.encoded
    return {0xf300:(encode(3,'Luna'),encode(3,key))}


def schedule(key,en):
    check(key in ALL,'Wrong merchant replay')
    stop={'first':13,'second':23}.get(key,13 if key in ASSISTED else 0)
    spacing=360 if key=='slow'else 240
    count=stop+1 if stop else 27
    for index in range(1,count+1):
        tick=FIRST+(index-1)*spacing
        if en and index in EXTRA:
            yield index,True,tick-spacing//2
        # Match both flag-setting commands after their English replies draw.
        if en and index==stop:
            tick-=2
        if en and index==26:
            tick-=9
        yield index,False,tick


def inputs(key,en):
    start=START if key=='accept'else MEET
    tape=bytearray(SEED.with_suffix('.keys').read_bytes()[:START])
    for entry in WALK.split():
        tape.extend(bytes([255 if entry.startswith('.')else'B...UDLRA'.index(entry[0])])*int(entry[1:]))
    check(len(tape)==MEET,'Changed return route')
    tape.extend(bytes([7])*12+bytes([4])*3+bytes([8])*3)
    shots=[170979,171947,173319,173783,173951,MEET]if key=='accept'else[]
    for n,extra,tick in schedule(key,en):
        tape.extend(b'\xff'*(tick-len(tape)))
        if n not in(2,6,8,12,22):
            shots.append(tick-15)
        if n==13 and (key=='first'or key in ASSISTED)or n==23 and key=='second':
            tape[tick-42:tick-39]=bytes([5])*3
        tape.extend(bytes([8])*3)
    tape.extend(b'\xff'*141)
    if key in ('accept','slow','depart'):
        tape.extend(bytes([7])*16+bytes([4])*39+bytes([6])*16+bytes([8])*3+bytes([255])*152)
        shots.append(len(tape))
        tape.extend(bytes([8])*3+bytes([255])*130)
    if key=='depart':
        shots.append(len(tape))
        tape.extend(bytes([7])*24+bytes([5])*165+bytes([255])*112)
    return start,bytes(tape),shots


def record(root,cart,en,key):
    side='trial'if en else'base'
    folder=root/key/side
    lo,tape,shots=inputs(key,en)
    if key=='accept':
        return g.capture(folder,cart,tape,shots,state=SEED/f's{START}.bin',ram=shots+[START],checkpoints=[MEET])
    seed=root/'accept'/side/f's{MEET}.bin'
    if key in ORDINARY:
        return g.capture(folder,cart,tape,shots,state=seed,ram=shots+[MEET])
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(seed.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=[lo,*shots],
              sha=r.sha(tape),key=key)
    g.c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                          module='tools.foxglove_firm_run')


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==MEET:
            for addr,(old,new)in setup(opts['key']).items():
                check(ctypes.string_at(ptr+addr,len(old))==old and len(old)==len(new),f'Wrong load {addr:04X}')
                ctypes.memmove(ptr+addr,new,len(new))
    g.c.worker(*sys.argv[1:],before_sample=before,decode=g.decode)
