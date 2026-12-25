"""Compare the Dogwood timing fix with the previous palace recordings."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json

from . import throne_resolve as q
from .remaster import check

ROOT=q.r.WORK/"dogwood/timed/palace"
SOURCE=ROOT.parent/"test.sfc"
SHA="71da7c3866f34a780a213aad2d7af9b98bf5a801260eb83147f97b2c1bfff428"
REFERENCE="2ca19718eb731c6ae8cb49040e8b667a53e14442eb5552cb1b492bc87c02e3a9"
BRANCHES=(*q.f.BRANCHES,"B60-later","B61-later")


def record(root=ROOT,image=None,*,candidate=SHA):
    if image is None:
        image=SOURCE.read_bytes()
    check(q.r.sha(image)==candidate,"Wrong timed candidate")
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(q.f.capture,root/"trial",image,candidate=candidate),
              pool.submit(q.capture,root/"Katarina-trial",image,"Katarina",candidate=candidate)]
        for route in BRANCHES:
            jobs.append(pool.submit(q.capture,root/(route+"-trial"),image,route,
                                    q.JOINED/"trial/address.bin",candidate=candidate))
        for job in jobs:
            job.result()


def verify(root=ROOT,image=None,*,candidate=SHA):
    if image is None:
        image=SOURCE.read_bytes()
    check(q.r.sha(image)==candidate and q.r.sha((q.JOINED/"test.sfc").read_bytes())==q.DOGWOOD,
          "Wrong timed comparison")
    digest=hashlib.sha256()
    result={}
    for key in ("trial","Katarina-trial",*(v+"-trial"for v in BRANCHES)):
        old,new=q.JOINED/key,root/key
        check((old/"sha256.txt").read_text().strip()==q.DOGWOOD and
              (new/"sha256.txt").read_text().strip()==candidate,"Wrong replay "+key)
        def files(folder):
            return sorted(f.name for f in folder.iterdir() if f.suffix in (".png",".bin",".tsv",".json",".z"))
        check(files(old)==files(new),"Missing evidence "+key)
        for name in files(old):
            data=(old/name).read_bytes()
            digest.update((key+"/"+name+":"+q.r.sha(data)+"\n").encode())
            check(data==(new/name).read_bytes(),"Changed "+key+"/"+name)
        result[key]=dict(field=len((new/"field.tsv").read_text().splitlines()),pictures=len(list(new.glob("*.png"))))
    check(digest.hexdigest()==REFERENCE,"Unknown reference traces")
    return dict(parent=q.DOGWOOD,candidate=candidate,recordings=result,
                pictures=sum(v["pictures"]for v in result.values()),boss=len((root/"trial/boss.tsv").read_text().splitlines()))


if __name__=="__main__":
    record()
    result=verify()
    (ROOT/"results.json").write_text(json.dumps(result,indent=2)+"\n")
