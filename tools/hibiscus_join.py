"""Repeat each assisted government test on Lobelia."""
from concurrent.futures import ThreadPoolExecutor
from . import hibiscus_run as run,hibiscus_check as proof,lobelia
from .remaster import check

ROOT=run.ROOT/'joined-z'
SHA='e6a300de25d469ad5d5497e9eba2f9009c67b10e7c046ce35cd80f3f901f7c08'


def replay(root=ROOT):
    image=lobelia.read()
    check(run.r.sha(image)==SHA,'Wrong Lobelia')
    root.mkdir(parents=True,exist_ok=False)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(run.capture,root/name,image,tape,shots,funds=amount,level=level)
              for name,tape,shots,amount,level in run.cases()]
        for job in jobs:
            job.result()


COLD=run.ROOT/'kalmia132'
COLD_SHA='a1135079c7693e794d262c5af58991b5e4a24ea372df08f641e565e7d680963a'


def isolated():
    """Add only the indicator changes on top of the Kalmia campaign."""
    from . import kalmia_check
    base=lobelia.iris_stage.approved()
    overlay=run.h.event(run.h.parent())['edits']
    cart=run.g.yew.join(base,base,overlay+kalmia_check.t.k.event(base)['edits'])
    check(run.r.sha(cart)==COLD_SHA,'Wrong timing layer')
    return cart


def cold(root=COLD):
    from . import kalmia_check
    kalmia_check.t.cold(root,isolated())


def timing(root=COLD):
    from . import kalmia_check
    frames=kalmia_check.joined(root,isolated())
    reference=kalmia_check.ROOT/'trial/field.tsv'
    check(frames==54350 and (root/'trial/field.tsv').read_bytes()==reference.read_bytes(),
          'Unexpected changes to earlier campaign, RAM or clocks')
    return frames


def verify(root=ROOT,*,paired=run.PAIRED,campaign=COLD):
    check(run.r.sha(lobelia.read())==SHA,'Wrong menu image')
    data=proof.verify(paired)
    for name,tape,shots,amount,level in run.cases():
        path=root/name
        proof.trace(path,SHA,tape,shots)
        for file in ('field.tsv','core.json',*[f't{i}.png'for i in (*shots,len(tape))]):
            check((path/file).read_bytes()==(paired/'trial'/name/file).read_bytes(),
                  'Different combined evidence '+name+' '+file)
    return dict(sha256=SHA,assisted=len(data['cases']),frames=data['frames'],screens=data['screens'],
                records=data['records'],events=data['events'],timing=timing(campaign))


if __name__=='__main__':
    import json
    report=verify()
    (ROOT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
