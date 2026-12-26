"""Record matched Yarmouth controls, names and the extended intro."""
from concurrent.futures import ThreadPoolExecutor
from . import pansy as p, pansy_draw as draw, oleander_run as run
from .remaster import check

ROOT=p.ROOT/'aligned'
SHA='e57d574c402e9b6e3674fd04f9246e036bcb2efa677defc906b369c3198917e7'
CASES=(*p.oc.SHOTS,'idle')
SAMPLES=(50346,50359,50463,50661,54126,54132,54166,54167,*range(54202,54218))
IDLE=(54350,54500,55100,56000,58000,60000,62000)


def schedule(case):
    return run.schedule('rush')+b'\xff'*9000 if case=='idle' else run.schedule(case)


def record(root,base,trial):
    check(trial==p.apply(base),'Wrong comparison')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    data,shots=run.k.inputs('cold',True)
    def side(tag,cart):
        path=root/tag
        run.k.c.capture(path/'cold',cart,data,shots,ram=sorted(set(shots)|set(SAMPLES)),
                        checkpoints=[run.FIRST])
        state=path/'cold'/f's{run.FIRST}.bin'
        for case in CASES:
            run.capture(path/case,cart,schedule(case),state,ram=IDLE if case=='idle' else ())
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,cart)for tag,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()
    draw.record(root/'probes',base,trial)


if __name__=='__main__':
    base=p.parent()
    image=p.apply(base)
    check(p.r.sha(image)==SHA,'Different Pansy image')
    record(ROOT,base,image)
