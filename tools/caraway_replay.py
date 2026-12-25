"""Compare the complete Loanne controller tapes against the travel trial."""
from concurrent.futures import ThreadPoolExecutor
from . import caraway_commands as q,cumin_walk_sisters as sisters,cumin_walk_thomas as thomas

walk=q.walk
ROOT=q.ROOT/'joined'


def route(hero):
    if hero=='thomas':
        return thomas.tape(),thomas.SHOTS+(40853,56315,)
    shots=sisters.shots(hero,True)
    if hero=='ellen':
        shots+=(15708,18684)
    if hero=='sarah':
        shots+= (104830,170172,184042)
    return sisters.tape(hero,True),shots


def capture(root=ROOT,sides=('control','trial')):
    base=walk.image()
    trial=q.build(base)
    root.mkdir(parents=True,exist_ok=True)
    if 'trial'in sides:
        with (root/'test.sfc').open('xb')as f:
            f.write(trial)
    with ThreadPoolExecutor(5)as pool:
        jobs=[]
        for hero in ('sarah','ellen','thomas'):
            keys,shots=route(hero)
            for side,img in [('trial',trial),('control',base)]:
                if side not in sides:
                    continue
                jobs.append(pool.submit(walk.capture,root/hero/side,img,keys,shots))
        for j in jobs:
            j.result()

# B restores the highlighted row through a separate renderer. Resume at
# a common pre-fight checkpoint and follow the normal walk up to the menu.
BACK={
    'river':('river',104407,105840,(10,0,5,11,0)),
    'shadow':('cave',168251,170172,(5,5,5,10,0)),
    'knee':('cave',168251,184041,(5,5,10,0)),
}


def resume(case):
    source,start,at,buttons=BACK[case]
    state=walk.ROOT/'sarah'/source/f's{start}.bin'
    keys=route('sarah')[0][:at]+b''.join(bytes([key])*4+b'\xff'*56 for key in buttons)
    shots=tuple(range(at+43,len(keys),60))
    return keys[:-17],shots if case=='river'else shots[-2:],state


def shortcuts(root=ROOT):
    base=walk.image()
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for case in BACK:
            keys,shots,state=resume(case)
            for side,img in [('trial',q.build(base)),('control',base)]:
                jobs.append(pool.submit(walk.capture,root/'return'/case/side,img,keys,shots,state=state))
        for j in jobs:
            j.result()


if __name__=='__main__':
    capture()
    shortcuts()
