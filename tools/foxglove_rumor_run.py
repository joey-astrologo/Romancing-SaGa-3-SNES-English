"""Three tavern visits under native and seeded story conditions."""
import ctypes
import json
from . import foxglove_rumor as t, lupine_run as y
from .remaster import check

r,u,c,ROOT=t.r,t.pub,t.pub.c,t.ROOT/'final'
SHA='d5cd38ea7904c37d5de55020a0fea26fece891233e3654f14daae2acc1834f0b'
SEEDS=(21950,u.PORT,u.BAR)
FLAGS={'new':{},'pirate':{0x9d:3},'coral':{0xb5:2},'attack':{0x88:2},
       'dragon':{0x88:13,4:8},'late':{0x88:13,4:8,0x96:10},
       'done':{0x88:13,4:8,0x96:14},'quiet':{0x88:13},
       'banter':{0x9d:3},'seahawk':{},'yarmouth':{0x88:2},'myules':{0xA7:0}}
ALL=tuple(FLAGS)
EVENTS={'new':0x8b9,'pirate':0x8b8,'coral':0x8ba,'attack':0x8bb,
        'dragon':0x8bc,'late':0x8bc,'done':0x8b9,'quiet':0x8b9,
        'banter':0x8b8,'yarmouth':0x8bb,'myules':0x8b9}
BUTTONS=((21960,72,4),(22040,80,7),(22130,87,4),(22230,160,6),(22400,35,4),
         (22540,170,4),(22720,15,7),(22738,4,4),(22750,3,8),(22890,3,8),(23140,3,8))


def inputs(key,en):
    check(key in ALL,'Unknown tavern')
    if key=='myules':
        lo=SEEDS[0]
        tape=bytearray(u.prefix()[:lo]+b'\xff'*(23320-lo))
        for tick,n,button in BUTTONS:
            tape[tick:tick+n]=bytes([button])*n
        return lo,bytes(tape),[22875,23090]
    if key in ('yarmouth','seahawk'):
        _,tape,shots=y.inputs('banter',True)
        return u.PORT,tape,shots
    if key=='new':
        return 0,u.inputs('news')[1],[27745,27900]
    lo=u.BAR
    tap=27800 if key=='banter'else 27758
    tape=bytearray(u.prefix()+b'\xff'*(tap+800-lo))
    tape[lo:lo+3]=bytes([8])*3
    if key=='banter':
        for tick in (27758,27779):
            tape[tick:tick+3]=bytes([5])*3
    tape[tap:tap+3]=bytes([8])*3
    count=len(t.LAYOUT[t.LINES[EVENTS[key]]])
    turns=[tap+200*(i+1)for i in range(count)]
    for tick in (turns if en else turns[-1:]):
        tape[tick:tick+3]=bytes([8])*3
    shots=[x-20 for x in turns]
    if key in ('dragon','late'):
        # Talk to the same NPC again without changing the seeded flags.
        tape.extend(b'\xff'*920)
        for tick in [28580,28760,*([28960,29160]if en else []),29360]:
            tape[tick:tick+3]=bytes([8])*3
        shots.extend([28558,28940,29140,29340])
    return lo,bytes(tape),shots


def setup(key,data):
    for flag,n in FLAGS[key].items():
        addr=0xf46a+flag//2
        shift=0 if flag%2 else 4
        check((data[addr]>>shift)&15==(4 if key=='myules'else 0),'Unexpected flag '+hex(flag))
        data[addr]=(data[addr]&~(15<<shift))|(n<<shift)


def record(root,cart,en,key):
    side='trial'if en else'base'
    folder=root/key/side
    lo,tape,shots=inputs(key,en)
    if not lo:
        return c.capture(folder,cart,tape,shots,checkpoints=SEEDS,ram=shots)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    seed=root/'new'/side/f's{lo}.bin'
    opts=dict(lo=lo,state=str(seed.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=[lo,*shots],
              sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.foxglove_rumor_run')


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))


if __name__=='__main__':
    import sys
    from pathlib import Path
    opts=json.loads(sys.argv[3])
    samples=bytearray()
    def before(tick,ptr):
        if tick==opts['lo']:
            data=bytearray(ctypes.string_at(ptr,0x20000))
            setup(opts['key'],data)
            for flag in FLAGS[opts['key']]:
                addr=0xf46a+flag//2
                ctypes.memmove(ptr+addr,bytes([data[addr]]),1)
        if opts['key']in ('dragon','late'):
            samples.extend(ctypes.string_at(ptr+0xf000,0x500))
    c.worker(*sys.argv[1:],before_sample=before)
    if samples:
        Path('flags.bin').write_bytes(samples)
