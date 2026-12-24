"""Verify the combination of script relocation, Steam pauses and item transfers."""
from concurrent.futures import ThreadPoolExecutor
import json

from . import extended_check, grant_check, linked_check, multibank_check as mc
from . import regression as r, rowan_expansion as rx
from .remaster import check

ROOT=r.WORK/"juniper-items"
CASES=("extra40D","protected","passages859","fifth","sixth","packed","capped","kit","deep852")


def capture(root,parent,image,*,cases=CASES):
    root=root.resolve()
    root.mkdir(parents=True)
    opts=dict(mc.routes(parent[2]))
    opts["protected"]=dict(fixture="protected",return_event=0x40D,extended_last=12100)
    for key in ("packed","capped","kit"):
        n,last=grant_check.CASES[key]
        opts[key]=dict(fixture=key,return_event=n,grant_last=last+1200 if key=="kit" else last)
    opts["deep852"]=dict(fixture="english",return_event=0x852,grant_last=19000)
    def record(key):
        linked_check.replay(root,key,image,**opts[key])
        (root/key/"sha256.txt").write_text(r.sha(image)+"\n")
        print(key,flush=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(record,cases))


def verify(root,parent,image,*,cases=CASES):
    from .after_call_routes import check_return
    result=dict(sha256=r.sha(image),scenes={})
    locations={f"{n:03X}":(rx.exp.address(a+0xc00000),rx.exp.address(b+0xc00000))
               for n,a,b in parent[4]}
    for key in cases:
        folder=root/key
        check((folder/"sha256.txt").read_text().strip()==result["sha256"],"Mixed item captures")
        trace=r.read_trace(folder)
        last={"extra40D":12100,"protected":12100,"passages859":11874,"fifth":8100,
              "sixth":8100,"packed":7910,"capped":7910,"kit":11300,"deep852":19000}[key]
        check(trace[-1]==(last,"done","7"),"Incomplete item capture")
        scenes=result["scenes"]
        scenes[key]=dict(end=last)
        if key in ("kit","capped","packed","deep852"):
            grant_check.inventory(key,trace)
            start=14376 if key=="deep852" else 7886
            expected=[(start,"initial"),(start+15,"earned"),(start+15,"before"),(start+16,"after")]
            check([(t,k) for t,k,_ in trace if k in ("initial","earned","before","after")]==expected,
                  "Changed supply delivery")
            scenes[key]["inventory"]=expected
            if key=="deep852":
                rows=list(linked_check.records(folder))
                i=next(i for i,v in enumerate(rows) if v[1:4]==("step",0x853,0x423000))
                check(rows[i-1][:6]==(14349,"step",0x852,0x420D89,0x0D9A,0) and
                      rows[i][4:8]==(0x34D0,1,0x420D8B,0x0D9A),"Incorrect nested supply call")
                check_return(rows,16728,0x853,0x420D8B,0x0D9A)
                check((16988,"event","B35 FC C718 C722") in trace,"Missing departure")
            elif key=="packed":
                check((7901,"event","323 FA 535D 5363") in trace,"Missing full inventory reply")
            elif key=="capped":
                check(not any(k=="event" and v.startswith("323 ") for _,k,v in trace) and
                      any(v[:4]==(7902,"step",0x853,0x423042) for v in linked_check.records(folder)),
                      "A capped stack must resume 853")
            continue
        reference=r.WORK/"pilot-miss/trial"/key
        check((reference/"sha256.txt").read_text().strip()==rx.ALIGNED,"Wrong reference")
        for name in ("trace","calls","windows","slots","stock"):
            f=name+".tsv"
            check((folder/f).read_bytes()==(reference/f).read_bytes(),f"Changed {key} {name}")
        def pages(p):
            return {file.name:file.read_bytes() for file in p.glob("page*.bin")}
        blocks=pages(folder)
        check(blocks and blocks==pages(reference),"Item dialogue tiles changed")
        scenes[key]["pages"]=len(blocks)
        if key in mc.TRANSFERS:
            mc.transfer(key,folder,locations)
        else:
            t,before=extended_check.sample(trace,"seize")
            u,after=extended_check.sample(trace,"stored")
            extended_check.check_storage(before,after,key=="protected")
            check((t,u)==(11678,11679),"Unexpected arrest timing")
    return result
