"""Compare the complete Chestnut candidate to its sibling without B67 and B64."""
from concurrent.futures import ThreadPoolExecutor
import json

from . import chestnut as c, throne_promise as p
from .remaster import check

r=c.r
ROOT=c.ROOT/"joined/palace/restored"
SHA=c.RESTORED
PARENT="2fb451fa1299e762523d92f8b1ae64ea1f83a01d774c37d015698428f3e11a36"


def images():
    from . import sycamore_events as events
    trial=events.apply(c.promise(c.inputs()[1]))
    base=events.apply(c.inputs()[1])
    check(r.sha(base)==PARENT and r.sha(trial)==SHA and c.b.c.add_scene(base,p.SOURCE.read_bytes(),p)[0]==trial,"Different Chestnut layers")
    return base,trial


def comparison(image,candidate):
    if image is None:
        check(candidate==SHA,"Provide matching image")
        return images()
    check(r.sha(image)==candidate,"Unpinned image")
    original=p.SOURCE.read_bytes()
    baseline=bytearray(image)
    for lo,hi in p.AREAS:
        baseline[lo:hi]=original[lo:hi]
    base=p.a.army.prev.inventory_heading.checksum(baseline)
    check(c.b.c.add_scene(base,original,p)[0]==image,"Unexpected promise areas")
    return base,image


def record(root=ROOT,*,image=None,candidate=SHA):
    base,image=comparison(image,candidate)
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(p.f.capture,root/label,data,candidate=r.sha(data)) for label,data in
              (("control",base),("trial",image))]
        for job in jobs:
            job.result()
        jobs=[pool.submit(p.probes,root,image)]
        for label,data in (("control",base),("trial",image)):
            jobs.append(pool.submit(p.kat,root/("Katarina-"+label),data,candidate=r.sha(data)))
            for route in p.f.BRANCHES:
                jobs.append(pool.submit(p.branch,root/(route+"-"+label),data,root/label/"address.bin",
                                        route,candidate=r.sha(data)))
        for route in ("B60","B60-nested"):
            for name in p.EDITS:
                jobs.append(pool.submit(p.branch,root/(route+"-"+name),image,root/"trial/address.bin",route,
                                        candidate=candidate,name=name))
        for job in jobs:
            job.result()


def verify(root=ROOT,*,candidate=SHA):
    base,image=comparison((root/"test.sfc").read_bytes()if candidate!=SHA else None,candidate)
    check((root/"test.sfc").read_bytes()==image,"Unexpected palace recording")
    paired=dict(parent=r.sha(base),candidate=candidate)
    return dict(parent=r.sha(base),sha256=candidate,lines=list(p.LINES),controller=p.verify_pair(root,base,**paired),
                katarina=p.verify_katarina(root,base,**paired),branches=p.verify_branches(root,base,**paired),
                edits=p.verify_edits(root,base,candidate=candidate),routing=p.verify_probes(root,base,image))


def write(root=ROOT,*,candidate=SHA):
    report=verify(root,candidate=candidate)
    (root/"index.html").write_text(p.gallery(root,report))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


GUARDED="dd163f14b39aa0ef7a5f94f5eafe887dac4467b85f3e55e501c60ce3e23f62c5"
GUARD=ROOT.parent/"low4"


def campaign(root=GUARD,*,candidate=GUARDED):
    """Expose an action-layer regression even if the sibling dialogue pair agrees."""
    old,new=ROOT/"trial",root/"trial"
    left,labels=p.f.read(old,SHA)
    right,shots=p.f.read(new,candidate)
    check((old/"trace.tsv").read_bytes()==(new/"trace.tsv").read_bytes(),
          "Campaign shifted before Loanne")
    for u,v in zip(left,right):
        check(u[:12]==v[:12] and u[13]==v[13],"Changed field or party at "+u[0])
    check(labels==shots,"Changed screenshot schedule")
    check(all(u[12]==v[12]for u,v in zip(left,right)),"Changed full WRAM")
    for key in ("battle.tsv","core.json","boss.tsv","boss.z"):
        check((old/key).read_bytes()==(new/key).read_bytes(),"Different "+key)
    check(all((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes() for key in labels.values()),
          "Changed Khalid picture")
    for key in ("field.tsv","core.json",*(v+".png"for v in p.KATARINA.values())):
        check((ROOT/"Katarina-trial"/key).read_bytes()==(root/"Katarina-trial"/key).read_bytes(),
              "Different Katarina movie "+key)
    return dict(field=len(right),boss=len((new/"boss.tsv").read_text().splitlines()),
                pictures=len(labels),katarina=max(p.KATARINA))
