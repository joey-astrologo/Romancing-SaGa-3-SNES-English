"""The other two callers, plus separate Julian name-entry checks."""
import ctypes
from functools import lru_cache
import json
from . import chicory as c,throne_resolve as tr
from .remaster import check

t=c.run
ROOT=t.FINAL/'assisted'
GATE=tr.t.ENTRY
NAMES=('stock','typed','I','W','Li','Luna','JulianA','WWWWWWWW')


def encoded(actor,name):
    if name=='stock':
        pos=0x3d1480+actor*8
        return c.r.rom_bytes()[pos:pos+8]
    return c.s.orders.proof.k.u.w.v.camp_widths.encoded(c.NAMES[actor]if name=='typed'else name)


def worker(digest,path,opts,role,name):
    swapped=None
    def prepare(tick,ptr):
        nonlocal swapped
        pc=int.from_bytes(ctypes.string_at(ptr+0x78,3),'little')
        if role=='julian':
            if tick==130077:
                check(ctypes.string_at(ptr+0xf000,1)==b'\0'and
                      ctypes.string_at(ptr+0xf300,8)==encoded(0,'stock'),'Not Julian')
                ctypes.memmove(ptr+0xf300,encoded(0,name),8)
            return
        if pc==0x555847:
            check(swapped is None,'Repeated gate')
            swapped=ctypes.string_at(ptr+0xf484,2)
            selected=bytes([12,swapped[1]])if role.startswith('B60')else bytes([0,(swapped[1]&15)|192])
            ctypes.memmove(ptr+0xf484,selected,2)
            if role=='B60-nested':
                check(ctypes.string_at(ptr+0x77,1)==b'\0','Unexpected depth')
                ctypes.memmove(ptr+0x77,b'\1',1)
                ctypes.memmove(ptr+0xd51d,c.h('280efb280e'),5)
        if swapped and pc in (0xfcd324,0xfcd48b,0x53cc48,0x53fb30):
            check(pc in ((0xfcd324,0x53cc48)if role.startswith('B60')else (0xfcd48b,0x53fb30)),'Wrong branch')
            ctypes.memmove(ptr+0xf484,swapped,2)
            swapped=b''
        if tick==82840 and name=='carry':
            check(pc in (0xfcd41d,0x53cd50)and ctypes.string_at(ptr+0xf31c,4)==bytes(4),'Missing treasury')
            ctypes.memmove(ptr+0xf31c,c.h('ffff0000'),4)
        if tick==80496 and role=='B61':
            ctypes.memmove(ptr+0xf000,b'\6',1)
            ctypes.memmove(ptr+0xf300,encoded(6,name),8)
    t.walk.worker(digest,path,opts,before_sample=prepare)
    check(role=='julian'or swapped==b'','Missed palace gate')


@lru_cache(None)
def branch_tape(role,trial):
    keys=tr.f.actions()[0][:75000-tr.f.a.FIRST]
    taps=(*tr.TAPS,*tr.MORE,*((77600,)if role.startswith('B60')else()),81550,81850,82150,82450,82750,83050,83350,
          *((81700,)if trial else ()))
    keys.extend([None]*(83600-tr.f.a.FIRST+1-len(keys)))
    for tap in (*taps,*( (75500,)if role.startswith('B60')else() )):
        keys[tap-tr.f.a.FIRST:tap-tr.f.a.FIRST+5]=[8]*5
    return bytes([255])*(tr.f.a.FIRST-1)+bytes(255 if n is None else n for n in keys)


def case(role,trial):
    if role=='julian':
        return 130077,c.r.WORK/'pepper-walk/stairs/s130077.bin',t.tape('no',trial),t.points('no',trial)
    return GATE,tr.JOINED/'trial/address.bin',branch_tape(role,trial),[80600,80900,81200,81500,*([81670]if trial else[]),81800,82100,82400,82700]


def capture(root,cart,role,name,trial):
    lo,state,tape,shots=case(role,trial)
    folder=root/role/('trial'if trial else 'control')/name
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        stream.write(tape)
    opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=shots+([82840,82841]if role.startswith('B60')else[]),sha=c.r.sha(tape))
    t.walk.road.g.h._capture(folder,cart,c.r.sha(cart),str(path.resolve()),json.dumps(opts),role,name,
                            module='tools.chicory_assist')


def cases():
    return [('julian',n)for n in NAMES]+[('B60','stock'),('B60','carry'),('B60-nested','stock')]+[('B61',n)for n in ('stock','typed','I','Luna','WWWWWWWW')]


def record(root=ROOT,*,selection=None):
    base=t.parent()
    trial=c.build(base)
    with t.ThreadPoolExecutor(4)as pool:
        tasks=[pool.submit(capture,root,cart,role,name,flag)for role,name in (selection or cases())
               for flag,cart in ((False,base),(True,trial))]
        for task in tasks:
            task.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
