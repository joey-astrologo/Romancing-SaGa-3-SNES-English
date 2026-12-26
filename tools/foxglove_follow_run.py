"""Revisit the first walk, then isolate each original visitor branch at the door."""
from . import foxglove_run as first, foxglove_follow as v, orchid_staff_run as staff
from .remaster import check
import json

c,r=first.c,first.r
ROOT=v.ROOT
START=139572
SWITCH=139940
EVIDENCE=v.nigella.FINAL/'muse/walk/trial'
SHA='5e96228c4e2eac3f76905b314c8c2cd63da550a5cced1e771885c6d7e9528f2a'
ALL=('thomas',*(str(i)+'stock'for i in v.ROLES),*(str(i)+name for i in (0,2,7)for name in ('I','WWWWWWWW')))
EXTRA={0:(),2:(140296,),3:(140260,140330),4:(140296,),5:(140296,),6:(140296,),7:(140296,)}


def setup(key):
    if key=='thomas':
        return {}
    role,name=int(key[0]),key[1:]
    slot=v.SLOT[role]
    flags=bytearray(v.h('20000000'))
    flags[slot//2]|=12 if slot%2 else 192
    # F482 contains a second story nibble. If Sarah is the lead, replace it too.
    if slot==0:
        flags[0]=192
    return {0xf000:(v.h('0303'),bytes([slot,slot])),
            0xf300:(staff.c.b.prior.assist.encoded(3,'Luna'),staff.c.b.prior.assist.encoded(slot,name)),
            0xf482:(v.h('200c0000'),bytes(flags)),0xf4be:(bytes([1]),bytes([role]))}


def inputs(key,en):
    check(key in ALL,'Unknown visitor')
    _,data,_=first.inputs('walk')
    if key=='thomas':
        return data,[140160,146320,149840]
    tape=bytearray(data[:145315])
    shots=[140160,140380,140600,140820,141040,141700,142360,145000]
    if en:
        for t in EXTRA[int(key[0])]:
            tape[t:t+3]=b'\x08'*3
            shots.append(t-12)
    return bytes(tape),sorted(shots)


def record(root,cart,en=True,key='thomas'):
    side='trial'if en else'base'
    folder=root/key/side
    state=EVIDENCE/f's{START}.bin'
    tape,shots=inputs(key,en)
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=START,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[START,SWITCH,141220,*shots],sha=r.sha(tape),key=key)
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                        module='tools.foxglove_follow_run')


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
        if tick==SWITCH:
            for addr,(old,new)in setup(opts['key']).items():
                check(ctypes.string_at(ptr+addr,len(old))==old and len(old)==len(new),'Wrong introduction')
                ctypes.memmove(ptr+addr,new,len(new))
    c.worker(*sys.argv[1:],before_sample=before)
