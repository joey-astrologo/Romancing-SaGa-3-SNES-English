"""Confirm the expanded 853 and a newly displaced 5F4 against the 4 MiB game."""
from concurrent.futures import ThreadPoolExecutor

from . import aspen_expansion as exp, camp_alder, camp_hazel, camp_linden, regression as r
from .remaster import check

PARENT="7f8519160b46c53e261a2330c3ee82c51740fded3985702172083ea6f76ad705"
GUARD="102f9ea409195232215ce2c1729d39ef97c2b7031ebc7192ae03a74bb84de16b"
EXPANDED="bf481a08539a2298e5892d99b5d62584fca4e0054e3799351bd0039fce023f14"


def layout_for(trial):
    image=trial[1]
    check(r.sha(image)==PARENT==trial[2]["sha256"] and trial[2].get("hazel")==61239,
          "Expected Hazel 4 MiB cartridge")
    check(r.sha(image[exp.camp_guard.CODE:exp.camp_guard.MASKS])==GUARD,"Changed Hazel live name branch")
    return exp.Layout(parent=PARENT,version="hazel",growth=149,markers=1592,overflow=True,guard=GUARD)


def relocate(trial):
    cart,spans,moved=exp.relocate(trial,layout=layout_for(trial))
    check(r.sha(cart)==EXPANDED and len(spans)==46 and len(moved)==1592 and
          0x5F4 not in spans and 0x854 not in spans and spans[0x853]==(0xef7414,0xef7724),
          "Changed expanded cartridge")
    return cart,spans,moved


def branches(root,trial):
    cart,_,_=relocate(trial)
    expanded=(trial[0],cart,*trial[2:])
    for folder in ("controls853","julian854","thomas853"):
        (root/folder).mkdir()
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(camp_linden.replay,root/"controls853",key+"-trial",trial,True)
              for key in exp.camp_guard.CASES]
        for name,source in (("control",trial),("trial",expanded)):
            jobs.extend(pool.submit(camp_alder.replay,root/"julian854",key+"-"+name,source,True)
                        for key in camp_alder.CASES)
        jobs.extend(pool.submit(camp_hazel.replay,root/"thomas853",key+"-trial",expanded,True)
                    for key in camp_hazel.CASES)
        for job in jobs:
            job.result()


def capture(root,trial):
    exp.capture(root,trial,layout_for(trial))
    branches(root,trial)


def verify(root,trial,reference,parent):
    cart,spans,_=relocate(trial)
    result=exp.verify(root,trial,reference,layout_for(trial))
    check(result["cursors"]==244226 and result["selector"]["hits"]==53 and
          result["bytes"]==24441 and result["sha256"]==r.sha(cart),"Incomplete Hazel migration")
    extra={p for p in trial[5] if 0xef8800<p<=0xef8e00}
    julian={p for p in extra if p<=0xef892c}
    check(len(extra)==48 and len(julian)==39 and result["scenes"]["follow5F4"]["markers"]>=9,
          "Missing overflow markers")
    result["ef_overflow"]=len(extra)
    check(r.sha(parent[1])==trial[2]["hazel_parent"],"Wrong 853 comparison")
    _,_,thomas=camp_hazel.compile_event(parent[1])
    for key,cases,control,route in (("julian854",camp_alder.CASES,root/"julian854","julian854"),
                                    ("thomas853",camp_hazel.CASES,reference/"camp","deep852")):
        pairs={}
        for name in cases:
            a=control/(name+("-control" if key=="julian854" else "-trial"))
            b=root/key/(name+"-trial")
            check((a/"image.sha256").read_text().strip()==PARENT and
                  (b/"image.sha256").read_text().strip()==EXPANDED,"Wrong camp control")
            report,seen=exp.compare_scene(a,b,spans,trial[5],route=route)
            if key=="julian854":
                check(julian<=seen,"Missing Julian marker")
            else:
                check({exp.address(m) for m in thomas}<=seen,"Missing Thomas marker")
            pairs[name]=report
        result[key]=pairs
    return result
