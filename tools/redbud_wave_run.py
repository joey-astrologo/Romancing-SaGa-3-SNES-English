"""The controller-only and assisted Yarmouth tests for wider Warbat actions."""
from concurrent.futures import ThreadPoolExecutor
from . import redbud_wave as w, pansy_run as p
from .remaster import check

ROOT=w.ROOT/'aligned'
r=w.r
run=p.run
SAMPLES=(*p.SAMPLES,50639,50641,50645,50679,51645,51646,51670,52370,52900,53670)
TICKS=(50643,50645,50661,50821,51648,51650,51670,51800,52356,52396,52887,53655,54060,54166,54202,54208)


def record(root,control,trial):
    check(w.apply(control)==trial,'Different battle layer')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    data,shots=run.k.inputs('cold',True)
    def side(tag,cart):
        path=root/tag
        run.k.c.capture(path/'cold',cart,data,shots,ram=sorted(set(shots)|set(SAMPLES)),
                        checkpoints=[run.FIRST,*TICKS])
        state=path/'cold'/f's{run.FIRST}.bin'
        for case in p.CASES:
            run.capture(path/case,cart,p.schedule(case),state,ram=p.IDLE if case=='idle'else ())
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,cart)for tag,cart in [('control',control),('trial',trial)]]
        for job in jobs:
            job.result()
    w.probe.replay(root/'probes',control,trial)


if __name__=='__main__':
    image=w.base.read()
    trial=w.apply(image)
    check(r.sha(trial)==w.SHA,'Different attack cartridge')
    record(ROOT,image,trial)
