"""Identify the three lines spoken by the doorman at Thomas's home in Pidona."""
import ctypes
import sys
from unittest.mock import patch
from . import sorrel as v, pidona_clue as clue
from .remaster import check

r=v.r
ROOT=r.WORK/'sorrel-guest'
SHOTS={28184:'entry',28380:'approach',28480:'who',28590:'friend',28710:'room',28900:'left',29157:'end'}


def worker(digest,mode='ordinary'):
    check(mode in ('ordinary','away'),'Unexpected doorman test')
    keys=clue.keys
    lib=clue.a.library()
    def route(tick,old,kind):
        if mode=='away' and tick==28599:
            ram=lib.retro_get_memory_data(2)
            check(ctypes.string_at(ram+0xf483,1)==bytes(1),'Unexpected Thomas flag')
            ctypes.memmove(ram+0xf483,bytes([12]),1)
        return keys(tick,old,kind)
    with patch.object(clue,'shots',return_value=sorted(SHOTS)),patch.object(clue,'keys',route):
        clue.worker(digest,'cold')


def capture(folder,cart,mode='ordinary'):
    clue.g.h._capture(folder,cart,r.sha(cart),mode,module='tools.sorrel_guest')


if __name__=='__main__':
    if sys.argv[1:]==['--record']:
        capture(ROOT/'before',v.read())
    elif sys.argv[1:]==['--away']:
        capture(ROOT/'away',v.read(),'away')
    else:
        worker(*sys.argv[1:])
