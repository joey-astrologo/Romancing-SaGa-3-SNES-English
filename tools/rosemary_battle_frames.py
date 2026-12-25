"""Detailed Thomas action and reward timing without altering inputs."""
from unittest.mock import patch
from . import rosemary_battle_probe as probe

q,r=probe.q,probe.r
ROWS=(40177,41741,57807,57867,61047,61107,65267,89260,92150,104681)
OTHER=(56262,61137,77590,100936)
LEGACY=(25527,46637,53170,60941,60988,82988,96211)
WINDOWS=tuple(sorted(ROWS+OTHER+LEGACY))
STEPS=tuple(sorted({t for stamp in WINDOWS for t in range(stamp-13,stamp+(455 if stamp==100936 else 70 if stamp in LEGACY else 125))}))
SNAPS=tuple(sorted({stamp+n for stamp in WINDOWS for n in (-6,17,37)}))


def capture(root,image):
    q.n.th.loanne_gate.h._capture(root,image,r.sha(image),module='tools.rosemary_battle_frames')


if __name__=='__main__':
    import sys
    with patch.object(q,'FRAMES',{'thomas':STEPS}),patch.object(q,'TURNS',{'thomas':tuple(t+6 for t in SNAPS)}):
        q.worker(sys.argv[1],'thomas')
