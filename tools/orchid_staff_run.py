"""Walk to the palace staff, with explicit role and NPC fixtures for unvisited branches."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from . import orchid_staff as s, hibiscus_shadow_run as bed
from .remaster import check

r,ROOT,c=s.r,s.ROOT,bed.c
move=c.b.s.orders.w.sisters.moves
STATES={135573:('hall','e2ba2d857dfbcd5f1ad33be58f78f71c1e9b3feb9e4291752017d879f41acd80'),
        137382:('m57','bed8298d1c39d0b7bce870d525027901880f1f1e0d9b6066b629be9cf8e89468'),
        136160:('exit52','49bd84542bf5af20ee1fbbe76bde8876cad78eb42774e2cd102f88da02444b61')}
COUNTER='r105 u120 l34 u40 r35 w10 a3 '
MENU='u60 w16 a3 '
REST='r48 d24 r70 w10 a3 '
SETTINGS={'salute-auto':(0xf484,12),'hello-auto':(0xf485,12),'salute':(0xf484,12),'hello':(0xf485,12),'morning':(0xf484,12),'ally':(0xf484,12)}
NAMES=('typed','I','Luna','WWWWWWWW')


def prep(tick):
    if tick==135573:
        return bed.TAPE[:c.START]+move('d30 w120 d50 w120')
    if tick==137382:
        return bed.TAPE+move('d260 r80 u55 w170')
    if tick==136160:
        return bed.TAPE[:c.START]+move('d30 w120 d50 w120 l100 d150 r62 w30 l55 d90 w100')
    check(tick==c.START,'Unknown checkpoint')
    return bed.TAPE[:c.START]


def state(tick):
    if tick in STATES:
        name,digest=STATES[tick]
        path=ROOT/f'{name}/s{tick}.bin'
        check((ROOT/f'{name}.keys').read_bytes()==prep(tick)+b'\xff'*10,'Different walk')
    else:
        path=c.prior.ROOT/f'trial/yes/44B/s{tick}.bin'
        digest=c.prior.STATES['yes']
    check(r.sha(path.read_bytes())==digest,'Changed palace checkpoint')
    return path


def approach(root):
    """Regenerate the three intermediate checkpoints from the prior palace approach."""
    base=s.a.read()
    for tick,(name,digest)in STATES.items():
        c.walk.capture(root/name,base,prep(tick)+b'\xff'*10,state=state(c.START),checkpoints=[tick])
        check(r.sha((root/name/f's{tick}.bin').read_bytes())==digest,'Different entrance '+name)


def worker(digest,path,settings,key):
    start=json.loads(settings)['lo']
    def prepare(tick,ptr):
        if tick!=start:
            return
        check(ctypes.string_at(ptr+0xf484,2)==bytes(2) and ctypes.string_at(ptr+0xf000,1)==b'\0',
              'Different Julian flags')
        if key in NAMES:
            ctypes.memmove(ptr+0xf300,c.b.prior.assist.encoded(0,key),8)
        if key in SETTINGS:
            address,value=SETTINGS[key]
            ctypes.memmove(ptr+address,bytes([value]),1)
        if key in ('motto','ally'):
            check(ctypes.string_at(ptr+0xda12,2)==s.h('0446'),'Wrong palace speaker')
            ctypes.memmove(ptr+0xda13,b'I',1)
    c.walk.worker(digest,path,settings,before_sample=prepare)


def plans(translated):
    for key in ('salute','hello'):
        tape,_=c.prior.t.route('yes',0x44b)
        yield key,c.START,tape,[135615]
    for key in ('salute-auto','hello-auto'):
        yield key,135573,prep(135573)+move('l210 u25 w148 a3 w300'),[135918]
    for key in ('rest','morning'):
        yield key,136160,prep(136160)+move(REST+'w120 a3 w150'),[136395]
    before=prep(137382)
    for key in ('motto','ally'):
        yield key,137382,before+move(COUNTER+'w150 a3 w140'),[137830]
    for key in ('lady',*NAMES):
        steps='w147 a3 w147 a3 w147 'if translated else'w447 '
        shots=[137830,137999,138162]if translated else[137830]
        yield key,137382,before+move(COUNTER+steps+'a3 w155'),shots
    for key,buttons in [('first','w96 a3'),('second','d3 w93 a3'),('third','d3 w47 d3 w43 a3'),('cancel','w96 b3')]:
        cmd=MENU+'w127 a3 w137 a3 w137 '+buttons+' w137 a3 w157'
        shots=[137560,137684,137940,138060]if translated else [137560,137940,138060]
        if key=='cancel':
            cmd+=' a3 w160'
            shots.append(138220)
        yield key,137382,before+move(cmd),shots


def capture(root,cart,key,start,tape,shots):
    path=root.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=start,state=str(state(start).resolve()),shots=shots+[len(tape)],checkpoints=[],
              ram=[start,*shots],sha=r.sha(tape))
    c.walk.road.g.h._capture(root,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),key,
                            module='tools.orchid_staff_run')


def record(root,cart,*,base=None,select=None):
    sides=[('trial',cart)]
    if base is not None:
        sides.append(('control',base))
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/tag/plan[0],image,*plan)
              for tag,image in sides for plan in plans(tag=='trial')if select is None or plan[0]in select]
        for job in jobs:
            job.result()


def phase(root,cart):
    key,start,tape,shots=next(row for row in plans(False)if row[0]=='lady')
    capture(root/'phase/-2',cart,key,start,tape[:-2],shots)


if __name__=='__main__':
    worker(*sys.argv[1:])
