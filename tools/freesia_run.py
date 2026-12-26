"""Katarina from power-on through Yarmouth, with a paired voice and choice matrix."""
import ctypes
import json
import sys
from . import cumin_walk as c, freesia as q, pidona_port
from .remaster import check

r,ROOT=q.r,q.ROOT/'final'
SHA='92000604fd46444f70cfb66aefd87a34a49e38913dfab63c40a11aa43582d0cd'
CHECKPOINTS=(27730,33530)
SHOTS=(28010,28210,28420,28620,28990,29500,29870,30270,30580,30880,31180,31480,31730,31950,32190,
       33850,34120,34380,34620,35380,35680,35950,36600,37040,37380,37670,37820,37970,38120,
       38270,38570,38870,39170,39470,39630)
EXTRA=(37840,38140)
TAPS=(28020,28220,28480,29020,29520,29900,30300,30600,30900,31200,31500,31760,32000,32240,
      33900,34150,34400,34650,35400,35700,36000,36700,37100,37400,37700,38000,38300,38600,38900,39200,39500)
VOICES={f'voice{i}':i for i in range(8)if i!=6}
BRANCHES={**VOICES,'warehouse':None,'home':None,'male':0}


def route(english):
    """Zero-based Snes9x inputs. Port helpers count from one."""
    tape=bytearray((q.azalea.FINAL/'town.keys').read_bytes()[:25200])
    for tick in range(25201,27561):
        key=pidona_port.keys(tick,None,'3')
        tape.append(key if key is not None else 255)
    tape.extend(b'\xff'*(39700-len(tape)))
    for key,lo,hi in ((4,27560,27670),(7,27710,27725),(4,27730,27765),(5,32400,32620),
                      (7,32620,32925),(4,32930,33085),(7,33090,33532),(4,33540,33630)):
        tape[lo:hi]=bytes([key])*(hi-lo)
    for n in TAPS+(EXTRA if english else ()):
        tape[n:n+3]=bytes([8])*3
    check(r.sha(tape)==('e9f2440cde98a87c4b90de3aa95f18a0e43173cba7fc8a2e63452b35501cbbcb' if english else
                        '450f9fadf03d73546afbe777774d0eafa8fdca05b3098c0cfe42c9b7e52e8428'),'Changed ferry tape')
    return bytes(tape)


def inputs(case,english):
    tape=bytearray(route(english))
    if case=='cold':
        return 0,bytes(tape),[n for n in SHOTS if english or n not in (37820,38120)]
    if case=='warehouse':
        tape[28430:28433]=bytes([5])*3
        return CHECKPOINTS[0],bytes(tape[:32300]),[28470,29500]
    if case=='home':
        tape[35960:35963]=bytes([5])*3
        return CHECKPOINTS[1],bytes(tape),[35990,39170]
    if case=='male':
        return CHECKPOINTS[1],bytes(tape),[35950,39470]
    check(case in VOICES,'Unknown comparison')
    return CHECKPOINTS[0],bytes(tape[:32300]),[28420,31730,31950]


def record(root,base,trial,*,compact=False):
    check(q.build(base,compact=compact)==trial,'Wrong pair')
    for label,cart in (('base',base),('trial',trial)):
        _,tape,shots=inputs('cold',label=='trial')
        c.capture(root/label,cart,tape,shots,checkpoints=CHECKPOINTS,ram=shots)
    branches(root,base,trial)
    phase(root,trial)
    routing(root/'base',base)
    routing(root,trial)


def phase(root,trial):
    # Two extra Steam advances put the room animation two frames behind.
    c.capture(root/'phase',trial,route(True)+bytes([255])*2,[39632],
              state=root/'trial/s33530.bin',ram=[39632])


def joined(folder,trial):
    _,tape,shots=inputs('cold',True)
    c.capture(folder/'trial',trial,tape,shots,ram=shots,checkpoints=CHECKPOINTS)


def branches(root,base,trial):
    for case,role in BRANCHES.items():
        for label,cart in (('base',base),('trial',trial)):
            lo,tape,shots=inputs(case,label=='trial')
            state=root/label/f's{lo}.bin'
            folder=root/case/label
            if role is None:
                c.capture(folder,cart,tape,shots,state=state,ram=shots)
                continue
            path=folder.with_suffix('.keys')
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb')as fp:
                fp.write(tape)
            opts=dict(lo=lo,state=str(state.resolve()),shots=shots+[len(tape)],checkpoints=[],ram=shots,
                      sha=r.sha(tape),role=role)
            c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                                module='tools.freesia_run')


def routing(root,cart):
    from . import directory_trial, juniper_checks
    directory_trial.sweep(root,cart,[],direct=True)
    juniper_checks.mc.marker_probe(root/'markers',cart,None,expanded=True)
    (root/'markers/sha256.txt').write_text(r.sha(cart))


if __name__=='__main__':
    settings=json.loads(sys.argv[3])
    def before(n,ptr):
        if n==settings['lo']:
            check(ctypes.string_at(ptr+0xf4be,1)==b'\x06','Wrong initial voice')
            ctypes.memmove(ptr+0xf4be,bytes([settings['role']]),1)
    c.worker(*sys.argv[1:],before_sample=before)
