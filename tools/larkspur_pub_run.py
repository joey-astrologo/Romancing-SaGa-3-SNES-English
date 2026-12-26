"""Loanne pub patrons, barkeep choices and real party changes on Snes9x."""
import ctypes
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from . import larkspur_pub as s,taftan_square_run as u,cumin_walk_sisters as sis,savory_run as v
from .remaster import check

b,r,ROOT=s.b,s.r,s.ROOT
PUB=u.ROOT/'pub/s224503.bin'
SARA=sis.walk.ROOT/'sarah/table/s196867.bin'
BOTH=ROOT/'khalid/s234527.bin'
HASH={PUB:'a8ce2ec6d01b5c3cee4689a5449cf0a083869a067145ac4362209a4da2a801a4',
      SARA:'2a1cc3f65553e2ce1316109a32175be99fb556474834b94f0aeb11071b4ff264',
      BOTH:'ba6375c25a8f25abc40e822620ed31ec576dd8dfd23354442a95c112a2f5f2f0'}
PATRON=u.TAPE+sis.moves('w162 l17 u99 w145')
TEAM=v.schedule(0)
SARAH=sis.approach('sarah')[:196867]


def worker(digest,path,settings,assisted):
    def prepare(tick,ptr):
        if tick==224503 and assisted=='Julian':
            check(ctypes.string_at(ptr+0xf482,1)==b'\x1c','Wrong lead flag')
            ctypes.memmove(ptr+0xf482,b'\xc1',1)
        if tick==234527 and assisted=='discover':
            check(ctypes.string_at(ptr+0xf475,1)==b'\x30','Wrong town flag')
            ctypes.memmove(ptr+0xf475,b'\x10',1)
    sis.walk.worker(digest,path,settings,before_sample=prepare)


def plans(translated):
    for key,cmd in [('palace','u116 r34 w2'),('lance','u81 r49'),('advice','u46 l104 u25 w4 d25')]:
        start=PATRON+sis.moves(cmd)
        yield key,PUB,start+sis.moves('a3 w177 a3 w137'),[len(start)+151]
    start=PATRON+sis.moves('u81 r49')
    tape=start+sis.moves('w180 '*6+'w130')
    for i in range(1,7):
        if i!=3 or translated:
            t=len(start)+180*i
            tape=tape[:t]+sis.moves('a3')+tape[t+3:]
    yield 'Julian',PUB,tape,[len(start)+180*i+151 for i in range(6)if i!=2 or translated]
    start=SARAH+sis.moves('u120 l14 d10')
    yield 'Sarah',SARA,start+sis.moves('a3 w177 a3 w177 a3 w117'),[len(start)+151,len(start)+331]
    once=TEAM+sis.moves('u24 l18 a3 w124')
    for key,tail,shots in [
        ('discover','a3 w144 a3 w127',[234676,234820]),
        ('news','a3 w144 a3 w127',[234676,234820]),
        ('dismiss','d3 w60 a3 w165 a3 w120 a3 w165',[234743,234910]),
        ('keep','d3 w60 a3 w165 d3 w30 a3 w165',[234743,234910]),
        ('banter','u3 w60 a3 w165 a3 w135',[234743,234910]),
        ('cancel','b3 w145 a3 w135',[234676,234823]),
    ]:
        yield key,BOTH,once+sis.moves(tail),shots


def capture(folder,cart,plan):
    name,checkpoint,tape,shots=plan
    start=int(checkpoint.stem[1:])
    check(r.sha(checkpoint.read_bytes())==HASH[checkpoint],'Wrong pub state')
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=start,state=str(checkpoint.resolve()),shots=[*shots,len(tape)],checkpoints=[],
              ram=[start,*shots,*([234722,234723]if name=='discover'else [])],sha=r.sha(tape))
    sis.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),name,
                              module='tools.larkspur_pub_run')


def record(folder,cart,*,translated=True,workers=2):
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(capture,folder/name,cart,(name,*other))for name,*other in plans(translated)]
        for future in jobs:
            future.result()


def approach(root,cart):
    start=v.ROOT/'trial/refuse/s226816.bin'
    check(r.sha(start.read_bytes())=='9139302e1ed7fba0f195212187097fc31e45a5640b77cf12be2f020c9bc229b6'
          and TEAM[:226816]==start.parent.with_suffix('.keys').read_bytes()[:226816],'Wrong recruitment')
    for state,tape,checkpoint in ((start,TEAM,BOTH),(u.TOWN,PATRON,PUB)):
        sis.walk.capture(root/checkpoint.parent.name,cart,tape+bytes([255])*10,state=state,checkpoints=[len(tape)])
        check(r.sha((root/checkpoint.parent.name/checkpoint.name).read_bytes())==HASH[checkpoint],'Changed pub state')


def phase(plan,delta):
    name,state,tape,shots=plan
    return name,state,tape[:len(tape)+delta]+b'\xff'*max(delta,0),[i+delta for i in shots]


def replay(root=s.FINAL):
    base=b.read()
    cart=s.build(base)
    check(r.sha(cart)==s.SHA,'Wrong pub build')
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2)as pool:
        for _ in pool.map(lambda it:approach(root/'approach'/it[0],it[1]),(('control',base),('trial',cart))):
            pass
    record(root/'trial',cart)
    record(root/'control',base,translated=False)
    references(root,base)


def references(root,base,*,extra_only=False):
    for q in plans(False):
        if not extra_only and q[0]in ('advice','Sarah','Julian'):
            capture(root/'phase-3'/q[0],base,phase(q,-3))
        if q[0]=='Julian':
            capture(root/'overlap'/q[0],base,(*q[:-1],[225144]))


if __name__=='__main__':
    worker(*sys.argv[1:])
