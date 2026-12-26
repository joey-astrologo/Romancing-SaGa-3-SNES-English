"""Sarah's controller route from power-on to the Loanne tavern."""
from . import crocus_sisters as g, cumin_walk_sisters as s
from .remaster import check
from functools import lru_cache

r,c=g.r,s.walk
ROOT=g.ROOT/'paired'
SHA='ef9e833cca40e79bf3b472dc25104840b3661ba599e0e98da036d8cbf0445a9d'
ENTRY=214674
SHOTS=[37000,63000,64000,110889,122770,124660,147483,163550,
       178150,181050,209300,211750,213030,214505]


@lru_cache(maxsize=2)
def approach(classic=False):
    t=s.approach('sarah')
    if classic:
        return t
    # Preserve the original camp. Resynchronize the forest, snow and castle
    # walks after the changed encounter pattern in the later cartridge.
    tape=(t[:99000]+t[92280:114980]+t[122940:123850]+s.moves('d5 w9 r132')+t[115008:115022]
          +s.moves('w300')+t[115027:137649]+s.moves('p1350 w100 r236 u212')+t[137926:142216]
          +t[138112:164382]+s.moves('d128')+t[164510:195532]+s.moves('r24 u208')+t[191850:])
    check(len(tape)==ENTRY,'Incorrect Loanne approach')
    return tape


def cold(root,cart,trial,classic=False):
    path=root/'walk'/('trial'if trial else'base')
    entry=len(approach(classic))
    shots=walk_shots(classic)
    c.capture(path,cart,approach(classic)+s.moves('w50'),shots,checkpoints=[63000,entry-169,entry],ram=shots)


def walk_shots(classic):
    return list(s.shots('sarah',True)[:9])if classic else SHOTS


ORDER={'thomas':'d24 r56 u72 l10 w20','khalid':'d32 l27 w20'}
NAMES=('stock','I','Li','WW','typed','WWWWWWWW')
CASES=[(role,answer,gap,'walk')for role in ORDER for answer in (0,1)for gap in (150,225)]
CASES.extend(('thomas',1,150,name)for name in NAMES)


def folder(root,key,trial):
    role,answer,gap,name=key
    return root/role/str(answer)/str(gap)/name/('trial'if trial else'base')


def schedule(key,trial,classic=False):
    from . import pepper_orders as po
    role,answer,gap,name=key
    check(key in CASES,'Unknown sister case')
    turn=len(approach(classic))+len(s.moves(po.FIRST[role]))
    start=turn+903+len(s.moves(ORDER[role]))
    steps=[start+i*gap for i in range(1,11 if answer else 9)]
    extra=[start+4*gap-gap//2]
    if answer:
        extra.append(start+6*gap-gap//2)
    return turn,start,steps,extra if trial else []


def inputs(key,trial,classic=False):
    from . import pepper_orders as po
    role,answer,gap,name=key
    turn,start,steps,extra=schedule(key,trial,classic)
    intro=po.FIRST[role]+' '+'a3 w147 '*4+'a3 w300 '+ORDER[role]
    tape=bytearray(approach(classic)+s.moves(intro))
    check(len(tape)==start,'Changed visit')
    tape.extend(b'\xff'*(steps[-1]+241-start))
    for at in (start,*steps,*extra):
        tape[at:at+3]=b'\x08'*3
    if answer:
        tape[steps[4]-50:steps[4]-47]=b'\x05'*3
    shots=[turn-5,turn+400,turn+880,start-5]+sorted(t-15 for t in steps+extra)
    return bytes(tape),shots


def record(root,image,trial,key,classic=False):
    import json
    lo=len(approach(classic))
    path=folder(root,key,trial)
    state=root/'walk'/path.name/f's{lo}.bin'
    tape,shots=inputs(key,trial,classic)
    if key[3]=='walk':
        c.capture(path,image,tape,shots,state=state,ram=shots)
        return
    flags=path.with_suffix('.keys')
    flags.parent.mkdir(parents=True,exist_ok=True)
    with flags.open('xb')as f:
        f.write(tape)
    opts=dict(lo=lo,state=str(state),shots=shots+[len(tape)],checkpoints=[],ram=shots,
              sha=r.sha(tape),name=key[3])
    c.road.g.h._capture(path,image,r.sha(image),str(flags.resolve()),json.dumps(opts),
                        module='tools.crocus_sisters_run')


def paired(root,base,image,classic=False,*,walk=True,cases=CASES):
    from concurrent.futures import ThreadPoolExecutor
    def side(trial):
        cart=image if trial else base
        if walk:
            cold(root,cart,trial,classic)
        for key in cases:
            record(root,cart,trial,key,classic)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes,json
    from . import cumin_sisters_run as living
    opts=json.loads(sys.argv[3])
    def before(tick,ptr):
        if tick==opts['lo']:
            check(opts['name']in NAMES and ctypes.string_at(ptr+0xf300,8)==living.encoded('Sarah','Luna'),
                  'Expected Luna')
            ctypes.memmove(ptr+0xf300,living.encoded('Sarah',opts['name']),8)
    c.worker(*sys.argv[1:],before_sample=before)
