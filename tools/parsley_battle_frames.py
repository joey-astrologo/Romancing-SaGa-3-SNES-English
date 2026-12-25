"""Observe Monika's new and prior titles in one uninterrupted power-on run."""
from unittest.mock import patch
from . import oregano_battle_frames as old

START={'monika':(17797,19861,22777)}


def capture(root,image):
    old.p.j.f.mastery.q.n.th.loanne_gate.h._capture(root/'monika',image,old.r.sha(image),'monika',
                                                   module='tools.parsley_battle_frames')


if __name__=='__main__':
    import sys
    with patch.object(old,'START',START):
        old.worker(*sys.argv[1:])
