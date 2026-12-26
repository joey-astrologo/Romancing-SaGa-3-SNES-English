"""Government regression recordings for compositions on Rosehip."""
from concurrent.futures import ThreadPoolExecutor
from . import hibiscus_policy_check as proof,redbud,rosehip
from .remaster import check

run,r=proof.run,proof.r
ROOT=run.ROOT/'rosehip'


def cases():
    return [*run.cases(),*run.extra(),*run.more()]


def record(root=ROOT):
    base=rosehip.read()
    cart=redbud.council()
    check(r.sha(cart)==SHA,'Different council cartridge')
    root.mkdir(parents=True,exist_ok=False)
    run.batch(root,base,cart,cases())


def capture(root,cart):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(run.capture,root/name,cart,case)for name,case in cases()]
        for task in jobs:
            task.result()


SHA='0f4889c5a689c9db5f7cad9baf6f2203c1b400783357756ee113837a4f5c15ce'


def verify(root=ROOT):
    data=proof.verify()
    expected={v['name']:v for v in data['visits']+data['taps']}
    check(len(expected)==len(cases()),'Wrong number of council cases')
    for name,case in cases():
        checked=proof.pair(root,name,case,digests=(rosehip.SHA,SHA))
        check(checked==expected[name],'Different joined outcome '+name)
    return dict(sha256=SHA,parent=rosehip.SHA,records=data['records'],assisted=len(data['visits']),
                frames=data['frames'],screens=data['screens'],taps=len(data['taps']))


def joined(root,cart,sha,*,reference=ROOT):
    check(r.sha(cart)==sha,'Wrong joined image')
    for pc,data in proof.h.event(proof.h.parent())['edits']:
        check(cart[pc:pc+len(data)]==data,'Changed policy layer')
    answer=verify(reference)
    for name,case in cases():
        tape,shots=run.plan(case)
        path=root/name
        proof.panel.trace(path,sha,tape,shots)
        for f in ['core.json','field.tsv',*[f't{i}.png'for i in [*shots,len(tape)]]]:
            check((path/f).read_bytes()==(reference/'trial'/name/f).read_bytes(),'Changed joined council '+name+' '+f)
    return dict(answer,parent=SHA,sha256=sha)


if __name__=='__main__':
    import json
    result=verify()
    (ROOT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
