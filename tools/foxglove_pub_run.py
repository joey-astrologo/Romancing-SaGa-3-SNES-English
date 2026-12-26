"""Controller routes for the Pidona tavern and a late-state clerk at the dock."""
import json
from functools import lru_cache
from . import foxglove_pub as t, foxglove_town_run as prev
from .remaster import check

c,r,ROOT=prev.c,t.r,t.ROOT/'checked'
SHA='ba24865f34204480eea90220e9bf3dd4516c3359b46aff014dc650ef8facd621'
PORT,BAR=25200,27577
PATH='.7 U237 .36 D520 R83 U85 .147 U89 R18 U55'
ALL=('banter','news','back','part','stay','hint','tickets')
TAPS={
 'banter':(28446,[27745,27793,27960,28142,28280],[(27758,5),(27779,5),(27800,8),(27971,8),(28152,8),(28296,8)]),
 'news':(28098,[27745,27900],[(27758,8),(27917,8)]),
 'back':(28404,[27745,27905,28085,28265],[(27758,0),(27920,8),(28100,8),(28280,8)]),
 'part':(28420,[27772,27900,28100,28300],[(27758,5),(27779,8),(27962,8),(28145,8)]),
 'stay':(28468,[27772,27948,28276],[(27758,5),(27779,8),(27912,5),(27962,8),(28326,0)]),
 'hint':(25588,[25410],[(25275,8),(25460,8)]),
 'tickets':(25990,[25430,25785],[(25275,8),(25460,8),(25800,0)])}


@lru_cache(maxsize=1)
def prefix():
    tape=bytearray(prev.inputs('west',True)[1][:26300])
    for entry in PATH.split():
        tape.extend(bytes([255 if entry.startswith('.')else'B...UDLRA'.index(entry[0])])*int(entry[1:]))
    check(len(tape)==BAR,'Different tavern')
    return bytes(tape)


def inputs(key):
    check(key in ALL,'Unknown Pidona visit')
    end,times,buttons=TAPS[key]
    port=key in ('hint','tickets')
    start=PORT if port else BAR if key!='banter'else 0
    tape=bytearray(prefix()[:PORT if port else BAR])
    tape.extend(b'\xff'*(end-len(tape)))
    if port:
        tape[25210:25265]=bytes([5])*55
    else:
        tape[BAR:BAR+3]=bytes([8])*3
    for tick,button in buttons:
        tape[tick:tick+3]=bytes([button])*3
    return start,bytes(tape),[PORT,BAR,*times]if not start else times


def record(root,cart,en,key):
    side='trial'if en else'base'
    folder=root/key/side
    lo,tape,shots=inputs(key)
    seed=root/'banter'/side/f's{lo}.bin'if lo else None
    if key!='hint':
        return c.capture(folder,cart,tape,shots,state=seed,checkpoints=[]if lo else[PORT,BAR],ram=shots)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=lo,state=str(seed.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=[lo,*shots],
              sha=r.sha(tape))
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.foxglove_pub_run')


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    def before(tick,ptr):
        if tick==PORT:
            check(ctypes.string_at(ptr+0xf4d1,1)==bytes(1),'Changed CE')
            ctypes.memmove(ptr+0xf4d1,b'\x30',1)
    c.worker(*sys.argv[1:],before_sample=before)
