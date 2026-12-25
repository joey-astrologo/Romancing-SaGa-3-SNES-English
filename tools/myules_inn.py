"""Reach event 882 from the street. Check the shared line with zero aurums."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch
from . import myules_pub as pub, pidona_funds as fare
from .remaster import check

r=pub.r
ROOT=r.WORK/'myules-inn/return'
ENTRY=19725
SHOTS=(19728,19840,19912,20030,20160,20330,20720)
STEPS=((19310,19381,pub.a.CORE.LEFT),(19381,19464,pub.a.CORE.UP),
       (19545,19730,pub.a.CORE.UP),(19730,19735,pub.a.CORE.A),
       (19860,19863,pub.a.CORE.A),(20050,20053,pub.a.CORE.A),(20220,20223,pub.a.CORE.A))


def worker(digest,mode,checkpoint=None):
    lib=pub.a.library()
    old_buttons=pub.buttons
    poor=mode in ('0','male')
    check(mode in ('cold','male','0','1','leave','cancel'),'Invalid inn path')
    def keys(n,_,old):
        if n<=19296:
            return old_buttons(n,'cold',old)
        if n==19729 and (poor or mode=='1'):
            ptr=lib.retro_get_memory_data(2)+0xf31a
            check(ctypes.string_at(ptr,2)==bytes.fromhex('3408'),'Wrong starting balance')
            ctypes.memmove(ptr,int(not poor).to_bytes(2,'little'),2)
        if mode=='male' and n in (19890,19950):
            actor=lib.retro_get_memory_data(2)+0xf4be
            check(ctypes.string_at(actor,1)==bytes([6 if n==19890 else 0]),'Wrong speaker')
            ctypes.memmove(actor,bytes([0 if n==19890 else 6]),1)
        if n in (19730,19913,20031,20330,20720):
            Path(f'w{n}.bin').write_bytes(ctypes.string_at(lib.retro_get_memory_data(2),131072))
        if mode=='leave' and 19980<=n<19983:
            return pub.a.CORE.DOWN
        if mode=='cancel' and 20050<=n<20053:
            return 0
        if (poor or mode in ('leave','cancel')) and n>=20220:
            return None
        return next((key for start,end,key in STEPS if start<=n<end),None)
    with patch.object(pub,'ENTRY',ENTRY),patch.object(pub,'buttons',keys),\
         patch.object(pub,'shots',lambda mode:{t:'t'+str(t)for t in ((19840,20030,20330) if poor else (19840,20030,20330) if mode in ('leave','cancel') else SHOTS)}):
        pub.worker(digest,mode,checkpoint)


def record(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    def side(name,image):
        d=root/name
        for mode in ('cold','0','1'):
            args=[] if mode=='cold' else [str((d/'cold/entry.bin').resolve())]
            pub.h._capture(d/mode,image,r.sha(image),mode,*args,module='tools.myules_inn')
    base=fare.SOURCE.read_bytes()
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,'base',base),pool.submit(side,'trial',fare.build(base))]
        for job in jobs:
            job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])
