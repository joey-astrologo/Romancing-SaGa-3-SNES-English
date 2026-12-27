"""Capture commander messages with the player and enemy names left live."""
from . import myrtle as base
from .remaster import check

s,t,r=base.strategy,base.t,base.r
c,w,src=s.c,s.w,s.src
raw,word=s.raw,s.word
ROOT=r.WORK/'army-captains'
BANNERS=(15,19,51,52,53,114,115,116,122)
CALLS=(*BANNERS,76,79,188,191)


def samples(key):
    if key=='scan':
        return {i:[(440 if i in (76,188) else 350 if i in (114,115,116,122,191)else 300 if i in (19,79)else 139)] for i in CALLS}
    if key=='gate':
        return {256*h+51:[49] for h in (0,1,3,9,10)}
    if key=='display':
        return {i:[end]for i,end in [(51,49),(79,265),(115,176),(116,176),(122,189),(188,374)]}
    if key=='three':
        return {2*256+i:v for i,v in samples('display').items()}
    if key=='names':
        return {256*h+i:[end] for i,end in [(51,49),(79,265),(115,176),(116,176),(122,189),(188,374)]
                for h in (1,3,9,10,11,12,13,14)}
    if key=='beats':
        return {79:[18,27,36,46,115],188:[18,27,36,46]+list(range(55,210,9))+[218]}
    if key=='first':
        return {79:[55,115,265],188:[53,218,374],115:[176],116:[176],122:[189]}
    raise ValueError(key)


def setup(ident,ptr):
    h,i=divmod(ident,256)
    if h in (11,12,13,14):
        name={11:'Jo',12:'Iiiii',13:'Khalid',14:'WHIJKLA'}[h]
        t.v.ctypes.memmove(ptr+0xf300,t.v.name_entry.encode(name.ljust(8)),8)
    elif h:
        s.learn.setup(h*65536,ptr)
    return i


def trace(i,tick,ram):
    print(i,tick,ram[0x3d6:0x3d9][::-1].hex(),ram[0x1c95b:0x1c95d][::-1].hex(),
          ram[0x17c59],ram[0x16f04],ram[0xf300:0xf308].hex(),ram[0x3db],ram[0x3dc],ram[0x3de])


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_captains')


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=samples(key),inspect=trace if key=='scan' else None,setup=setup)
