"""Diagnostic army replay with the first whole-event relocation. Never stage this trial."""
import json
from . import parsley as parent, parsley_dialogue as gate, oregano_menu as menu
from .remaster import check

r=parent.r
ROOT=r.WORK/'rosemary'
CONTROL='e21b057681ff87839088f47e6a4900b78a40eec047ea9455ea45dfa68c848770'
ARMY='1eacc735876f89bb83a375400065aa0431cde5e4bb54f98a6f8401c1621dfdae'
JOINED='b508d6a7bb5598b6cd30f83e389b32756d07dca12c4770cdb8961c792c1e7fb7'


def images():
    base=parent.read()
    control=gate.apply(base)
    army=menu.apply(base)
    combined=menu.apply(control)
    check(combined==gate.apply(army)and (r.sha(control),r.sha(army),r.sha(combined))==(CONTROL,ARMY,JOINED),
          'Different gate or army images')
    return base,control,army,combined


def verify():
    base,control,army,combined=images()
    first=menu.verify(ROOT/'army',base,army)
    second=menu.verify(ROOT/'joined',control,combined)
    check(dict(first,control=CONTROL,trial=JOINED)==second,'Changed army comparison')
    reference=parent.FINAL/'routes/trial'
    # Check each full capture against both independent replays, including
    # all changed work RAM samples with and without the gate changes.
    for side in ('control','trial'):
        left=ROOT/'army'/side
        right=ROOT/'joined'/side
        files={v.name for v in left.iterdir()if v.suffix in ('.png','.tsv','.json','.z')}
        check({'battle.tsv','trace.tsv','core.json'}<=files and
              files=={v.name for v in right.iterdir()if v.suffix in ('.png','.tsv','.json','.z')},
              'Missing army proofs')
        for name in files:
            check((left/name).read_bytes()==(right/name).read_bytes(),'Gate changed army '+name)
            if side=='control'and (name.endswith('.png')or name in ('core.json','trace.tsv','battle.tsv')):
                check((left/name).read_bytes()==(reference/name).read_bytes(),'Unmatched campaign control')
    return second


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--record',action='store_true')
    if parser.parse_args().record:
        _,control,_,trial=images()
        menu.replay(ROOT/'joined',control,trial)
    data=verify()
    print(json.dumps(data,indent=2))
