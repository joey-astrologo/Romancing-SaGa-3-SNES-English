"""Assisted timing probes at the original battle speech caller."""
from . import orchid_clock as prior,verbena_speed as v
from .remaster import check

ROOT=v.ROOT/'speech'
ACTIVE=('feint','pierce','screw')
PRIOR=('snake','slash','moon','alarm','speed','earlier')
CASES=(*ACTIVE,*PRIOR,'missed',*(name+suffix for name in ACTIVE for suffix in ('actor','origin','width','map','bank')))


def capture(root,cart,cases=CASES):
    root.mkdir(parents=True)
    (root/'start.mss').write_bytes((prior.k.center.CONTROL/'start.mss').read_bytes())
    for name in cases:
        prior.k.spell_menu.capture(root/name,cart,script='verbena_robin.lua',last=11900)
