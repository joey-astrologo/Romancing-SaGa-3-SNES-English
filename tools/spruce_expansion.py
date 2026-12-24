"""Keep late EF scripts in their own bank when moving the EF primary pool to 43."""
from . import aspen_expansion as exp, camp_next, event_bank, name_entry, regression as r
from .remaster import check

LAYOUT=exp.Layout(parent="0d7527efeccebd91783ba7a6d66ff3fe5e637c02d389c16cdec697c8defcf006",
                  version="spruce",growth=72,markers=1551,overflow=True,
                  guard="0793f7e642046f9e63ecd75153e12c639d6c8a5548d313aabad35945a4e79032")


def check_dispatch(image):
    addr=event_bank.CODE
    code=name_entry.assemble("event_bank",defines=("EFOverflow",))
    old=camp_next.assemble()
    start=camp_next.CODE
    check(old[8:10]==bytes.fromhex("a5 78") and old[74:]==bytes.fromhex("e2 20 fa 5c 10 5b fa")
          and image[start:start+len(old)]==old[:8]+bytes.fromhex("80 40")+old[10:],
          "Bank 43 still reaches EF overflow")
    check(len(code)==102 and image[addr:addr+102]==code and code[-6:]==bytes.fromhex("bf 40 5b e1 80 b9"),
          "Missing EF-only marker entry")


def split_dispatch(cart,trial):
    addr=event_bank.CODE
    old=name_entry.assemble("event_bank")
    code=name_entry.assemble("event_bank",defines=("EFOverflow",))
    start=camp_next.CODE
    reader=camp_next.assemble()
    check(cart[start:start+len(reader)]==reader and cart[addr:addr+len(old)]==old and
          cart[addr+len(old):addr+len(code)]==trial[1][0x15800+len(old):0x15800+len(code)],
          "Changed overflow dispatcher")
    info=trial[2]["events"]["854"]
    end=int(info["end"],16)-0xc00000
    check((end==0x2f88b7 or (trial[2].get("alder")==61327 and 0x2f88b7<end<=0x2f8e00))
          and (0x854,0x2f8800,end) in trial[4] and info["size"]==end-0x2f8800
          and cart[0x2f8800:end]==bytes.fromhex(trial[3]["854"]["copy"]),
          "Missing EF overflow script")
    # A third-page miss in 43 must skip the EF-only extension.
    # Real EF markers now use the separate bank 41 bit test.
    cart[start+8:start+10]=bytes.fromhex("80 40")
    cart[addr:addr+len(code)]=code
    check_dispatch(cart)


def relocate(trial):
    return exp.relocate(trial,layout=LAYOUT)


def branch_controls(root,trial):
    from concurrent.futures import ThreadPoolExecutor
    from . import camp_linden, camp_spruce
    cart,_,_=relocate(trial)
    expanded=(trial[0],cart,*trial[2:])
    (root/"controls853").mkdir()
    (root/"julian854").mkdir()
    with ThreadPoolExecutor(2) as pool:
        tasks=[]
        for key in exp.camp_guard.CASES:
            tasks.append(pool.submit(camp_linden.replay,root/"controls853",key+"-trial",trial,True))
            tasks.append(pool.submit(camp_spruce.replay,root/"julian854",key+"-trial",expanded,True))
        for job in tasks:
            job.result()


def capture(root,trial):
    exp.capture(root,trial,LAYOUT)
    branch_controls(root,trial)


def verify(root,trial,reference):
    result=exp.verify(root,trial,reference,LAYOUT)
    check(result["cursors"]==244226 and result["selector"]["hits"]==53,
          "Unverified extended markers or directory")
    result["ef_overflow"]=len([m for m in trial[5] if 0xef8800<m<=0xef8e00])
    check(result["ef_overflow"]==11,"Changed EF question coverage")
    _,spans,moving=relocate(trial)
    result["julian854"]={}
    for key in exp.camp_guard.CASES:
        a,b=(folder/(key+"-trial") for folder in (reference/"camp",root/"julian854"))
        check((a/"image.sha256").read_text().strip()==LAYOUT.parent and
              (b/"image.sha256").read_text().strip()==result["sha256"],"Wrong 854 trial")
        report,seen=exp.compare_scene(a,b,spans,trial[5],route="julian854")
        check({p for p in trial[5] if 0xef8800<p<=0xef8e00}<=seen,"Missing EF question markers")
        result["julian854"][key]=report
    return result
