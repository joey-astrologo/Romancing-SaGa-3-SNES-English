"""Read-only low-rate pictures on the two extended Rosemary controller routes."""
from unittest.mock import patch
from . import rosemary as parent, thyme_actions as q
r=parent.r
ROOT=r.WORK/'rosemary-battle'
WINDOWS={'thomas':((10000,26340),(37000,66000),(77500,105000)),
         'khalid':((10000,26000),(52000,58000),(65000,73000))}
STEPS={name:tuple(k for lo,hi in spans for k in range(lo,hi,25))for name,spans in WINDOWS.items()}


def capture(route):
    q.n.th.loanne_gate.h._capture(ROOT/'survey'/route,parent.read(),parent.SHA,route,module='tools.rosemary_battle_probe')


if __name__=='__main__':
    import sys
    with patch.object(q,'FRAMES',STEPS):
        q.worker(*sys.argv[1:])
