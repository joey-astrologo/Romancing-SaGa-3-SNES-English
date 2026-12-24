"""Exercise both EF name lookups after moving the calling code to bank 45."""
from concurrent.futures import ThreadPoolExecutor

from . import aspen_expansion as exp, camp_alder, camp_linden, regression as r
from .remaster import check


PARENT="feeed773ae7de6553f39729eea4918d5e27b98368147c8cf29d4fe2503157541"
GUARD="331b7204c6079bc77758492e7c5a7c103cb2acb30af663f52b944967526d60f9"


def layout_for(trial):
    image=trial[1]
    check(r.sha(image)==PARENT==trial[2]["sha256"] and trial[2].get("alder")==61327,"Wrong Alder source")
    guard=r.sha(image[exp.camp_guard.CODE:exp.camp_guard.MASKS])
    check(guard==GUARD,"Unexpected Alder live name handler")
    return exp.Layout(parent=PARENT,version="alder",growth=72,markers=1551,overflow=True,guard=guard)


def redirect(cart,code,trial,*,version="alder"):
    """Update the return from the E3 handler as well as the initial jump."""
    info=trial[3]["854"]["alder"]
    actor=info["actor"]
    end=int(trial[2]["events"]["854"]["end"],16)
    check(0xef883b<actor<end<=0xef8e00,"Wrong live-name return")
    assemble=camp_alder.assemble
    if version=="hazel":
        from . import camp_hazel
        assemble=camp_hazel.assemble
    elif version=="rowan":
        from . import camp_rowan
        assemble=camp_rowan.assemble
    old,pieces=assemble(actor,end)
    new,moved=assemble(actor,end,expanded=True)
    check(code==old and len(new)==200 and len(pieces)==len(moved)==3,"Wrong main name routine")
    for (p,before),(q,after) in zip(pieces,moved):
        check(p==q and len(before)==len(after) and cart[p:p+len(before)]==before,
              "Changed live name branch")
        if p==camp_alder.PIECES[0][0]:
            check(before!=after,"Missing expanded return")
        else:
            check(before==after,"Unexpected Julian renderer change")
        cart[p:p+len(before)]=after
    return new


def relocate(trial):
    return exp.relocate(trial,layout=layout_for(trial))


def branches(root,trial):
    cart,_,_=relocate(trial)
    expanded=(trial[0],cart,*trial[2:])
    for folder in ("controls853","julian854"):
        (root/folder).mkdir()
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(camp_linden.replay,root/"controls853",key+"-trial",trial,True)
              for key in exp.camp_guard.CASES]
        jobs.extend(pool.submit(camp_alder.replay,root/"julian854",key+"-trial",expanded,True)
                    for key in camp_alder.CASES)
        for job in jobs:
            job.result()


def capture(root,trial):
    exp.capture(root,trial,layout_for(trial))
    branches(root,trial)


def verify(root,trial,reference):
    layout=layout_for(trial)
    result=exp.verify(root,trial,reference,layout)
    check(result["cursors"]==244226 and result["selector"]["hits"]==53,
          "Unverified extended markers or directory")
    extra={m for m in trial[5] if 0xef8800<m<=0xef8e00}
    result["ef_overflow"]=len(extra)
    check(len(extra)>11 and len(extra)==len(trial[5])-layout.markers-64,"Changed EF coverage")
    _,spans,_=relocate(trial)
    result["julian854"]={}
    for key in camp_alder.CASES:
        a,b=(folder/(key+"-trial") for folder in (reference/"camp",root/"julian854"))
        check((a/"image.sha256").read_text().strip()==layout.parent and
              (b/"image.sha256").read_text().strip()==result["sha256"],"Wrong 854 trial")
        report,seen=exp.compare_scene(a,b,spans,trial[5],route="julian854")
        check(extra<=seen,"Missing EF reply markers")
        result["julian854"][key]=report
    return result
