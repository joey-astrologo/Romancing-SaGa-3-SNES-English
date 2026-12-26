"""Read the white dialogue pixels on every refresh of the three short auto lines."""
import ctypes
import inspect
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import larkspur_ship_run as u
from .remaster import check

s,r=u.s,u.r
INTERVALS=((164080,164172),(165500,165800))
SHOTS=(164135,165587,165725)


def worker(digest,path,opts):
    # Delegate the libretro video callback unchanged. Read its buffer before
    # it expires so sustained identical frames count towards reading time.
    make=ctypes.CFUNCTYPE
    table={}
    def wrap(*args):
        callback=make(*args)
        def register(fn):
            if getattr(fn,'__name__',None)!='video':
                return callback(fn)
            def observe(ptr,w,h,pitch):
                fn(ptr,w,h,pitch)
                env=inspect.getclosurevars(fn).nonlocals
                t=u.START+env['frame']
                if not any(a<=t<b for a,b in INTERVALS):
                    return
                if not ptr or (env['fmt'],w,h)!=(2,256,224):
                    return
                data=ctypes.string_at(ptr,h*pitch)
                pixels=memoryview(data).cast('H')
                table[t]=bytes(v==65535 for i in range(0,len(pixels),pitch//2)for v in pixels[i:i+w])
            return callback(observe)
        return register
    with patch.object(ctypes,'CFUNCTYPE',wrap):
        u.walk.worker(digest,path,opts)
    check(len(table)==sum(b-a for a,b in INTERVALS),'Incomplete RGB565 frames')
    with Path('refresh.tsv').open('x')as out:
        for t,data in table.items():
            print(t,data.count(1),r.sha(data),file=out)


def record(root=s.FINAL):
    tape,_=u.plan('hold')
    state=str(u.ROOM.resolve())
    path=root/'trial/hold.keys'
    for side,cart in [('control',s.parent.read()),('trial',s.build(s.parent.read()))]:
        opts=dict(lo=u.START,state=state,shots=[*SHOTS,len(tape)],ram=[],checkpoints=[],sha=r.sha(tape))
        u.walk.road.g.h._capture(root/'duration'/side,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),
                               module='tools.larkspur_ship_timing')


if __name__=='__main__':
    worker(*sys.argv[1:])


def verify(root=s.FINAL):
    from PIL import Image
    table={'control':[(164110,164147),(165531,165666),(165675,165746)],
           'trial':[(164110,164147),(165543,165678),(165687,165758)]}
    tape=u.plan('hold')[0]
    counts=[]
    for side,digest in [('control',s.parent.SHA),('trial',s.SHA)]:
        folder=root/'duration'/side
        src=root/side/'hold'
        check((folder/'sha256.txt').read_text()==digest and (folder/'field.tsv').read_bytes()==
              (src/'field.tsv').read_bytes(),'Changed input or trace in screen timing')
        check((src.with_suffix('.keys')).read_bytes()==tape,'Changed timing tape')
        data={int(t):(int(n),sha)for t,n,sha in (line.split()for line in (folder/'refresh.tsv').read_text().splitlines())}
        check(list(data)==[t for a,z in INTERVALS for t in range(a,z)],'Missing video sample')
        actual=[]
        for t,(a,z)in zip(SHOTS,table[side]):
            name=f't{t}.png'
            check((folder/name).read_bytes()==(src/name).read_bytes(),'Changed timing screenshot')
            with Image.open(src/name)as im:
                white=bytes(v==(255,255,255)for v in im.convert('RGB').getdata())
            check([n for n,item in data.items()if item==(white.count(1),r.sha(white))]==list(range(a,z)),
                  'Automatic dialogue no longer holds for the same interval')
            actual.append(z-a)
        counts.append(actual)
    check(counts[0]==counts[1],'Shorter reading time')
    return counts[0]
