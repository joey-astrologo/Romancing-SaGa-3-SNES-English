"""Exercise the three additional camp branches on both cartridge sizes."""
from concurrent.futures import ThreadPoolExecutor
from . import aspen_expansion as exp, camp_rowan as camp, camp_hazel, camp_alder, camp_linden
from . import regression as r
from .remaster import check

PARENT="8f3339f39e014a994b900ffd7bb7f6bd70d3c9b8557c8d34c32f18ec145b8732"
EXPANDED="885321eb1b4f7df2bc3600e2ca4cff2d277b350aa95b8fc7e87c437b0d69988a"
GUARD="71e3795efc54d5fc8072460ece4b8143aa85302df7419b0a9f6cb6239856cdd8"


ALIGNED="e352afb9f601893d6c754b67aad73c31d08127a99c79f92950f60dad55c48e12"


def layout_for(trial,*,align_miss=False):
    digest=r.sha(trial[1])
    check(trial[2].get("rowan")==61373 and digest==trial[2]["sha256"]==PARENT and
          r.sha(trial[1][camp.guard.CODE:camp.guard.MASKS])==GUARD,"Wrong Rowan cartridge")
    return exp.Layout(parent=digest,version="rowan",growth=149,markers=1592,overflow=True,guard=GUARD,align_miss=align_miss)


def relocate(trial,*,align_miss=False):
    cart,spans,moving=exp.relocate(trial,layout=layout_for(trial,align_miss=align_miss))
    check(r.sha(cart)==(ALIGNED if align_miss else EXPANDED) and len(spans)==46 and len(moving)==1592 and spans[0x853]==(0xEF7414,0xEF7724)
          and not set(spans).intersection((0x5F4,0x854,*camp.EVENTS)),"Wrong Rowan migration")
    for a,b in ((camp.CODE,0x2f8800),(0x2f8800,camp.MASKS+96)):
        check(cart[a:b]==trial[1][a:b],"Changed Rowan name code or overflow")
    return cart,spans,moving


def punctuation(root,trial,direct,digest):
    """Require both conditional glyphs in a true nested call on this ROM."""
    compiled=camp.compile_events(trial[0])
    extra=set()
    for name in ("ellen","sarah"):
        key=camp.CASES[name][0]
        path=root/(name+"-trial")
        info=compiled[key]
        cursor=info["lookup"]+5
        check(cursor in info["bits"] and cursor not in direct and info["bits"]-{cursor}<=direct,
              "Changed direct coverage of "+key)
        check((path/"image.sha256").read_text().strip()==digest,"Wrong nested cartridge")
        trace=r.read_trace(path)
        check(trace[-1]==(16500,"done","7") and
              [v.split()[0] for _,k,v in trace if k=="event" and v.split()[0] in ("852","853",key)]==["852","853",key],
              "Missing nested "+key)
        camp.verify_name(trace,name,info,True)
        actual=[row[3] for row in (line.split() for line in (path/"windows.tsv").read_text().splitlines())
                if row[1:3]==[key,"glyph"]]
        check(actual.count(f"{cursor:06X}")==1,"Missing nested punctuation for "+key)
        extra.add(cursor)
    return extra


def branches(root,trial,jobs=3,*,align_miss=False):
    cart,_,_=relocate(trial,align_miss=align_miss)
    expanded=(trial[0],cart,*trial[2:])
    for folder in ("controls853","julian854","thomas853","branches"):
        (root/folder).mkdir()
    with ThreadPoolExecutor(jobs) as pool:
        tasks=[pool.submit(camp_linden.replay,root/"controls853",key+"-trial",trial,True)
               for key in exp.camp_guard.CASES]
        tasks.extend(pool.submit(camp.replay,root/"branches",name+"-trial",expanded,True)
                     for name in camp.CASES)
        for folder,module in (("julian854",camp_alder),("thomas853",camp_hazel)):
            for key in module.CASES:
                for label,image in (("control",trial),("trial",expanded)):
                    tasks.append(pool.submit(module.replay,root/folder,key+"-"+label,image,True))
        for task in tasks:
            task.result()


def capture(root,trial,*,align_miss=False):
    exp.capture(root,trial,layout_for(trial,align_miss=align_miss))
    branches(root,trial,align_miss=align_miss)


def verify(root,trial,reference,*,align_miss=False):
    cart,spans,_=relocate(trial,align_miss=align_miss)
    result=exp.verify(root,trial,reference,layout_for(trial,align_miss=align_miss))
    check(result["cursors"]==244226 and result["selector"]["hits"]==56 and
          result["bytes"]==24441 and len(result["scenes"])==51 and
          result["sha256"]==r.sha(cart),"Incomplete Rowan migration")
    result["ef_overflow"]=len([p for p in trial[5] if 0xef8800<p<=0xef8e00])
    check(result["ef_overflow"]==117,"Changed Rowan extension")
    compiled=camp.compile_events(trial[0])
    original=bytearray(trial[1])
    original[camp_hazel.START:camp_hazel.END]=bytes.fromhex(trial[3]["853"]["hazel"]["original"])
    _,_,thomas=camp_hazel.compile_event(original)
    for folder,module,pages in (("julian854",camp_alder,32),("thomas853",camp_hazel,35),("branches",camp,0)):
        nested=folder=="branches"
        result[folder]={}
        for key in module.CASES:
            a=reference/"camp"/(key+"-trial") if nested else root/folder/(key+"-control")
            b=root/folder/(key+"-trial")
            check((a/"image.sha256").read_text().strip()==r.sha(trial[1]) and
                  (b/"image.sha256").read_text().strip()==result["sha256"],"Wrong branch pair")
            if nested:
                event,user=camp.CASES[key]
                info=compiled[event]
                expected=info["bits"].copy()
                if event=="856":
                    if user!=camp.SARAH:
                        expected.remove(info["lookup"]+5)
                    check((a/"short.bin").read_bytes()==(b/"short.bin").read_bytes(),"Changed short reply")
                count={"855":31,"856":32,"857":30}[event]
            elif folder=="julian854":
                expected={p for p in trial[5] if 0xef8800<p<=0xef892c}
                count=pages
            else:
                expected={exp.address(m) for m in thomas}
                count=pages
            data,seen=exp.compare_scene(a,b,spans,trial[5],limit=(16500,count))
            check(expected and expected<=seen,"Missing branch draws "+key)
            result[folder][key]=data
    return result
