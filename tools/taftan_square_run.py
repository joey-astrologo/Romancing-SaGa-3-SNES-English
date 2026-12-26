"""Ellen visits Loanne after the audience. Alternate story conditions are marked explicitly."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from . import taftan_square as s,cumin_walk_sisters as sis,borage_run
from .remaster import check

n,r,ROOT=s.n,s.r,s.ROOT
START=224080
BASE=sis.ROOT/'ellen/audience/s221272.bin'
TOWN=ROOT/'town/s224080.bin'
TAPE=sis.approach('ellen')[:224000]+bytes([255])*80
ROAD='d72 r45 d80 w12 '
WEST='l140 d106 w15 '
STAIRS=WEST+'r75 d80 l28 d95 w8 '
HOUSE=STAIRS+'l95 d217 w5 l65 u48 w150 u146 l110 w8 '
PATHS={0x460:'r54 u124 w5 l1',0x45b:'r70 d74',0x45d:ROAD+'d25 r143 d1',
       0x45c:WEST+'r33 d89 l55 w30 d1',
       0x45e:STAIRS+'d190 l124 w6 r75 d41 a3 w121 d1',0x464:HOUSE+'d47 l16',0x462:HOUSE+'d95 l42',
       'inside':ROAD+'d18 r165 w5 r17 u123 w105 l72 u78 w105 r32 u36 w150 r12 u49 l126 w6 d42'}
SCENE={0x459:0x460,0x45a:0x460,0x45f:0x460,0x461:0x460,0x463:0x45b}
FLAGS={0x45f:{0xf4aa:0},0x45a:{0xf4ae:0x20},0x459:{0xf4ae:0x20,0xf484:0x1c},
       0x461:{0xf484:0x1c,0xf4e3:0x80},0x463:{0xf4c8:0x40}}


def approach(root):
    check(r.sha(BASE.read_bytes())=='c4cb85ccf31023bca093b463ec5cd48cb9e95ac4365492d449ea56886112457f'
          and BASE.parent.with_suffix('.keys').read_bytes()[:221272]==TAPE[:221272],'Wrong audience')
    for label,image in [('control',n.read()),('trial',s.build(n.read()))]:
        sis.walk.capture(root/label,image,TAPE+b'\xff'*10,state=BASE,checkpoints=[START])
        check((root/label/f's{START}.bin').read_bytes()==TOWN.read_bytes(),'Different square checkpoint')


def worker(digest,path,settings,writes):
    def prepare(tick,ptr):
        if tick!=START:
            return
        check(ctypes.string_at(ptr+0xf000,1)==b'\x01'and ctypes.string_at(ptr+0xf300,4)==s.h('f1655e51'),
              'Different Ellen')
        for pos,data in json.loads(writes):
            ctypes.memmove(ptr+pos,s.h(data),len(data)//2)
    sis.walk.worker(digest,path,settings,before_sample=prepare)


def plan(k,num,translated,*,actor=0,name='stock',extra=None):
    tape=TAPE+sis.moves(PATHS['inside'if k=='inside'else SCENE.get(num,num)])
    addr=dict(FLAGS.get(num,{}))
    if extra:
        addr.update(extra)
    changes=[(address,f'{val:02x}')for address,val in sorted(addr.items())]
    if actor:
        changes.extend([(0xf000,f'{actor:02x}'),(0xf300,borage_run.b.prior.assist.encoded(actor,("Mikhail"if actor==5 else "Monika")if name=="typed"else name).hex())])
    count={0x45c:3,0x45e:2,0x462:2,0x461:2}.get(num,1)
    if num==0x461 and addr.get(0xf4e3)==0:
        count=1
    if num==0x45c and (addr.get(0xf484,16)==0x1c or addr.get(0xf485)==0xc0):
        count=2
    shots=[len(tape)+160+180*i for i in range(count)]
    tape+=sis.moves('a3 w177 '*(count+1)+'w80')
    if not translated and num in (0x45c,0x45e,0x462):
        tap=shots[0]+20
        tape=tape[:tap]+bytes([255])*3+tape[tap+3:]
    return k,num,tape,shots,changes


def capture(root,cart,plan,*,additional=()):
    k,num,tape,shots,changes=plan
    check(r.sha(TOWN.read_bytes())=='b6f3693edee7b8a10753685a81f3191640db5806f90bf3234da2d8d4e35af304','Wrong town')
    folder=root/k
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=START,state=str(TOWN.resolve()),shots=[*shots,len(tape)],checkpoints=[],
              ram=[START,*shots,*additional],sha=r.sha(tape))
    sis.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),json.dumps(changes),
                             module='tools.taftan_square_run')


def plans(translated):
    for num in s.LINES:
        yield plan(f'{num:X}',num,translated)
    yield plan('inside',0x45c,translated)
    yield plan('silence',0x461,translated,extra={0xf4e3:0})
    for actor,flag in ((5,{0xf484:0x1c}),(6,{0xf485:0xc0})):
        yield plan(f'court-{actor}',0x45c,translated,actor=actor,name='Luna',extra=flag)
        for name in ('stock','typed','I','Luna','WWWWWWWW'):
            yield plan(f'royal-{actor}-{name}',0x45c,translated,actor=actor,name=name)
    for num,actor in ((0x459,5),(0x45a,5),(0x45b,5),(0x45d,5),(0x45e,6),(0x461,5)):
        yield plan(f'wide-{num:X}',num,translated,actor=actor,name='WWWWWWWW')


def record(root,cart,*,base=None,select=None,workers=2):
    sides=[('trial',cart)]
    if base is not None:
        sides.append(('control',base))
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(capture,root/tag,image,q)
              for tag,image in sides for q in plans(tag=='trial')if select is None or q[0]in select]
        for job in jobs:
            job.result()


def phase_plan(key):
    _,num,tape,shots,changes=next(q for q in plans(False)if q[0]==key)
    return key,num,tape[:-1],[t-1 for t in shots],changes


def compare_plain(root):
    cart=s.build(n.read(),names=False)
    check(s.r.sha(cart)==s.PLAIN,'Changed plain build')
    record(root/'plain',cart,select=('45F','460','462','463','464'))


def flag_check(root):
    base=n.read()
    for side,cart in [('control',base),('trial',s.build(base))]:
        q=next(q for q in plans(side=='trial')if q[0]=='462')
        capture(root/'flag'/side,cart,q,additional=(225654,225655))


def replay(root=s.FINAL):
    base=n.read()
    cart=s.build(base)
    check(s.r.sha(cart)==s.SHA,'Changed town build')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    approach(root/'approach')
    from . import taftan_square_probe as probe
    probe.capture(root,cart)
    record(root,cart,base=base)
    for k in ('462','inside'):
        capture(root/'anim/-1',base,phase_plan(k))
    compare_plain(root)
    flag_check(root)


if __name__=='__main__':
    worker(*sys.argv[1:])
