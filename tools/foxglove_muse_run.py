"""Two visits from the recorded house entrance, with explicit assisted conditions."""
import json
from . import foxglove_muse as t,foxglove_follow_run as u
from .remaster import check

c,r,ROOT=u.c,t.r,t.ROOT/'final'
SHA='4926f0f6b6a432e3743dd60cee7aff327680936b9eadf74a4c63f69ff0ba9ea3'
START,WARP,TALK=139572,139652,139900
CASES=('join','decline','full','I','WWWWWWWW','thomas','sarah')
DREAM={f'dream{i}':i for i in range(8)}
ALL=(*DREAM,*CASES)
SLEEP=(140090,140235,140440,140760,140880,141130,141560,142100,142300,142600,142780,142950)
HOME=(140070,140250,140440,140620,140800)
SEED=u.EVIDENCE


def inputs(key):
    check(key in ALL,'Unknown visit')
    dream=key in DREAM
    prefix=SEED.with_suffix('.keys').read_bytes()[:START]
    if dream:
        tape=bytearray(prefix+b'\xff'*(143417-START))
        tape[START+3:START+153]=bytes([4])*150
        tape[139950:139980]=bytes([4])*30
        turns=(139983,140461,*range(140699,143080,238))
        shots=[139949,*SLEEP]
    else:
        tape=bytearray(prefix+b'\xff'*(140990-START))
        for tick,length,button in ((139575,150,4),(139800,42,4),(139842,39,6),(139881,30,4)):
            tape[tick:tick+length]=bytes([button])*length
        turns=list(range(139911,140827,183))
        if key=='full':
            turns=turns[:4]
        if key=='decline':
            tape[140731:140734]=bytes([5])*3
        shots=[139906,*HOME[:3 if key=='full'else 5]]
    for n in turns:
        tape[n:n+3]=bytes([8])*3
    return bytes(tape),shots


def setup(key,tick):
    dream=key in DREAM
    if tick==START:
        return {0xf489:(b'\1',bytes([15 if dream else 0])),
                0xf4c4:(t.h('0044'),t.h('0149'if dream else'014e'))}
    if tick==WARP and dream:
        # The ordinary door issues 10 03. Point its fourth local entry to
        # F8:1412, an original entrance to the dream world at (35,27).
        return {0x28:(t.h('850df8'),t.h('0314f8'))}
    if tick==TALK:
        if dream:
            return {0xf4be:(b'\1',bytes([DREAM[key]]))}
        if key=='full':
            return {0xf319:(b'\1',b'\6'),**{0xf000+128*i:(bytes(2),bytes([id,id]))
                    for i,id in enumerate((1,2,4,5,6),1)}}
        if key=='sarah':
            return u.setup('4stock')
        if key in('I','WWWWWWWW','thomas'):
            encode=u.staff.c.b.prior.assist.encoded
            return {0xf300:(encode(3,'Luna'),encode(3,'stock'if key=='thomas'else key))}
    return {}


def record(root,cart,en,key):
    side='trial'if en else'base'
    folder=root/key/side
    tape,shots=inputs(key)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    ram=sorted(set([START,WARP,TALK,*shots,*(i-1 for i in (WARP,TALK))]))
    opts=dict(lo=START,state=str(SEED/f's{START}.bin'),shots=shots+[len(tape)],checkpoints=[],ram=ram,
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.foxglove_muse_run')


def paired(root,base,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        for key in keys:
            record(root,trial if en else base,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys,ctypes
    key=json.loads(sys.argv[3])['key']
    def before(tick,ptr):
        for addr,(old,new)in setup(key,tick).items():
            check(len(old)==len(new)and ctypes.string_at(ptr+addr,len(old))==old,
                  'Wrong initial value '+hex(addr))
            ctypes.memmove(ptr+addr,new,len(new))
    c.worker(*sys.argv[1:],before_sample=before)
