"""Compare a joined image with the standalone advisor trial, including earlier Help."""
import json
from concurrent.futures import ThreadPoolExecutor
from . import hibiscus_advisors_check as proof,rosehip
from .remaster import check

run,t,old=proof.run,proof.run.t,proof.old


def inputs():
    for name,route,key in old.matrix():
        yield name,route,*old.plan(route,key,True)
    yield from old.bypasses()


def record(root=rosehip.FINAL,cart=None):
    if cart is None:
        cart=rosehip.read()
    run.record(root/'advisors',cart,run.CASES,True)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(t.capture,root/'help'/name,cart,tape,shots,route.mode,probes=(136565,136625))
              for name,route,tape,shots in inputs()]
        for job in jobs:
            job.result()


def verify(root=rosehip.FINAL,cart=None,sha=rosehip.SHA):
    if cart is None:
        cart=rosehip.read()
    result=proof.joined(root/'advisors',cart,sha)
    frames=screens=count=0
    for name,_,tape,shots in inputs():
        actual=root/'help'/name
        proof.panel.trace(actual,sha,tape,shots)
        for file in ['field.tsv','core.json',*[f't{i}.png'for i in [*shots,len(tape)]]]:
            check((actual/file).read_bytes()==(proof.ROOT/'help'/name/file).read_bytes(),
                  'Changed Help evidence '+name+' '+file)
        frames+=len(tape)-proof.SEAT
        screens+=len(shots)+1
        count+=1
    result['help']=dict(routes=count,frames=frames,screens=screens)
    return result


if __name__=='__main__':
    data=verify()
    (rosehip.FINAL/'advisors/results.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
