"""Snes9x controller route through Thomas's house with an optional replay checkpoint."""
import ctypes
import sys
from pathlib import Path
from unittest.mock import patch
from . import sorrel_guest as guest
from .remaster import check
q,r=guest.clue,guest.r
ROOT=r.WORK/'pidona-home'
ENTRY=28184
SHOTS=tuple(guest.SHOTS)


def worker(digest,route,checkpoint='',edit=''):
    lib=q.a.library()
    keys=q.keys
    start=ENTRY if checkpoint else 0
    def step(tick,old):
        tick+=start
        if tick==ENTRY+1:
            if start:
                raw=Path(checkpoint).read_bytes()
                check(lib.retro_unserialize(raw,len(raw)),'Wrong door step')
            else:
                raw=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(raw,len(raw)),'Missing door step')
                Path('approach.bin').write_bytes(raw.raw)
        addr=lib.retro_get_memory_data(2)
        if tick==ENTRY+1 and edit:
            for part in edit.split(','):
                a,b=part.split('=')
                ctypes.memmove(addr+int(a,16),bytes.fromhex(b),len(b)//2)
        if route=='away' and tick==28599:
            check(ctypes.string_at(addr+0xf483,1)==bytes(1),'Wrong Thomas flag')
            ctypes.memmove(addr+0xf483,bytes([12]),1)
        if ENTRY<tick:
            raw=ctypes.string_at(addr,0x20000)
            if tick in (ENTRY+1,28380,28480,28590,28710,28890,29157):
                Path(f'w{tick}.bin').write_bytes(raw)
            trace.write(f'{tick} {raw[0x76:0x80].hex()} {raw[0xd51b:0xd533].hex()} {raw[0xd56d:0xd575].hex()} {raw[0xf300:0xf308].hex()}\n')
        return keys(tick,old,'cold')
    with open('source.tsv','w')as trace,patch.object(q.p,'keys',step),patch.object(q.p,'KATARINA',
               {t-start:f't{t}' for t in SHOTS if t>start}):
        q.p.cold(digest)


def capture(folder,cart,route='ordinary',checkpoint='',edit=''):
    q.g.h._capture(folder,cart,r.sha(cart),route,str(checkpoint),edit,module='tools.pidona_home_run')


if __name__=='__main__':
    if sys.argv[1:]==['--start']:
        capture(ROOT/'native',guest.v.read())
    else:
        worker(*sys.argv[1:])
