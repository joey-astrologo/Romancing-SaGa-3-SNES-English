"""Observe both menu presses independently for Balm and Depetrifier."""
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from . import larch,ash_roam as walk
from .remaster import check

ROOT=larch.ROOT/"split"
CARTS={"larch":(larch.ROOT/"full",larch.FULL),"yew":(larch.yew.ROOT/"trial",larch.yew.SHA)}
ITEMS=(0,4)


def capture(root):
    with patch.dict(walk.CARTS,CARTS),ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(walk.capture,root,(key,i),count=120,split=True)for i in ITEMS for key in CARTS]
        for job in jobs:
            job.result()


def verify(root):
    info={}
    with patch.dict(walk.CARTS,CARTS):
        for i in ITEMS:
            a,b=[walk.samples(root,i,key,count=120,split=True)for key in ("yew","larch")]
            pairs=[walk.pair(x,y) for x,y in zip(a,b)]
            prior=walk.samples(walk.ROOT,i,"after")
            current=walk.samples(larch.ROOT/"full/delays",i,"larch")
            check([walk.pair(prior[k],current[k])for k in (0,11)]==pairs[:2],"Changed repeated presses")
            info[i]=dict(counts=walk.counts(pairs),pairs=pairs)
    return info


if __name__=="__main__":
    import json,sys
    if sys.argv[1:]==["--capture"]:
        capture(ROOT)
    info=verify(ROOT)
    (ROOT/"results.json").write_text(json.dumps(info,indent=2)+"\n")
    print([row["counts"] for row in info.values()])
