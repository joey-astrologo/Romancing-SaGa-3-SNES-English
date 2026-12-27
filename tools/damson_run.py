"""Exercise the native dismissal branches against one saved tavern backdrop."""
import ctypes
from pathlib import Path
from unittest.mock import patch
from . import damson_pub as u,rosemary_pub_check as c
from .remaster import check

r=u.r
ENTRY=c.ROOT/'trial/natural/entry.bin'
MODES={'robin':23213,'minstrel':23215,'repeat':23211}
STEP={'robin':240,'minstrel':210,'repeat':149}
LIMITS={'robin':(23,156),'minstrel':(23,123),'repeat':(20,58)}


def folder(cart,mode):
    return u.ROOT/r.sha(cart)[:8]/'full'/mode


def worker(digest,mode,state):
    cart=Path('test.sfc').read_bytes()
    check(r.sha(cart)==digest,'Different pub cartridge')
    routes=u.original(cart)
    lib=c.a.library()
    first=MODES[mode]
    step=STEP[mode]
    snapshot=None
    keys=c.keys
    switches=[]
    def steer(m,t,old):
        nonlocal snapshot
        n=t-1-first
        if n>=0 and n%step==0:
            i=u.PUBS[n//step]
            if n==0:
                snapshot=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(snapshot,len(snapshot)),'Pub state')
            else:
                check(lib.retro_unserialize(snapshot,len(snapshot)),'Restore pub state')
            ptr=lib.retro_get_memory_data(2)
            def read(a,k):
                return int.from_bytes(ctypes.string_at(ptr+a,k),'little')
            check(read(0xd51b,2)==0xb31 and read(0x78,3)==routes[0x4d0][1]+0xc00000 and read(0x77,1)==0,
                  f'Pub switch {i:03X} {read(0x78,3):06X}')
            _,a,z=routes[i]
            ctypes.memmove(ptr+0x78,(a+0xc00000).to_bytes(3,'little')+(z&65535).to_bytes(2,'little'),5)
            switches.append(i)
        return keys(m,t,old)
    lo,hi=LIMITS[mode]
    samples={30,step}
    if digest!=u.base.SHA:
        samples.update([lo-1,lo,lo+1,hi,hi+1,hi+2])
    photos={first+k*step+delta:f'{i:03X}-{delta}' for k,i in enumerate(u.PUBS)
            for delta in sorted(samples)}
    run=c.a.CORE.run
    def repeat(*args,**kwargs):
        return run(*args,extra_frames={t-c.ENTRY:name+'.png' for t,name in photos.items()},**kwargs)
    with patch.object(c,'ACCEPT',(*c.ACCEPT,'repeat')),patch.object(c,'ROUTES',(*c.ROUTES,'repeat')),\
         patch.object(c,'keys',steer),patch.object(c,'shots',return_value={max(photos):'last'}),patch.object(c.a.CORE,'run',repeat):
        c.worker(digest,mode,state)
    check(tuple(switches)==u.PUBS,'Missing switches')


def capture(cart,mode):
    dest=folder(cart,mode)
    if not (dest/'sha256.txt').exists():
        c.c.pub.h._capture(dest,cart,r.sha(cart),mode,str(ENTRY.resolve()),module='tools.damson_run')


if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        worker(*sys.argv[1:])
    else:
        b=u.base.read()
        for cart in (u.build(b),b):
            print(r.sha(cart),flush=True)
            for mode in MODES:
                print(mode,flush=True)
                capture(cart,mode)
