"""Replay matched menu exits after each item. Measure the next encounter from the final B."""
from concurrent.futures import ThreadPoolExecutor
import ctypes as c
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zlib

from . import ash_items as items
from .remaster import check

r=items.r
f=items.forest
game=f.forest
core=game.core
ROOT=r.WORK/"ash-roam"/"exits"
CARTS={"before":(items.ash_spells.ROOT,items.ash_spells.TRIAL),"after":(items.ROOT,items.SHA)}
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1] in ("larch","yew"):
    from . import larch_delays
    CARTS.update(larch_delays.CARTS)
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1] in ("laurel","hawthorn"):
    from . import hawthorn
    CARTS.update(hawthorn.ROUTES)
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1] in ("catalpa","beech"):
    from . import beech
    CARTS.update(beech.CARTS)
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1] in ("chestnut","dogwood","timed","gate"):
    from . import dogwood
    CARTS.update(dogwood.CARTS,timed=(dogwood.NEW,dogwood.TIMED),gate=(dogwood.FINAL,dogwood.GATE))
if __name__=="__main__" and sys.argv[1:2]==["hemlock"]:
    from . import hemlock
    CARTS["hemlock"]=(hemlock.FINAL,hemlock.BALANCED)
if __name__=="__main__" and sys.argv[1:2]==["redwood"]:
    from . import redwood
    CARTS["redwood"]=(redwood.ROOT,redwood.SHA)
if __name__=="__main__" and sys.argv[1:2]==["sequoia"]:
    from . import sequoia
    CARTS["sequoia"]=(sequoia.FINAL,sequoia.COMBINED)
if __name__=="__main__" and sys.argv[1:2]==["cinnamon"]:
    from . import cinnamon
    CARTS["cinnamon"]=(cinnamon.FIXED,cinnamon.REPAIR)
if __name__=="__main__" and sys.argv[1:2] in (["saffron-A"],["saffron-C"]):
    from . import saffron_trial
    layout=sys.argv[1][-1]
    CARTS[sys.argv[1]]=(saffron_trial.TIMED/layout,saffron_trial.DIGESTS[layout])
if __name__=="__main__" and sys.argv[1:2]==["cumin"]:
    from . import cumin
    CARTS["cumin"]=(cumin.FINAL,cumin.SHA)
if __name__=="__main__" and sys.argv[1:2]==["sorrel"]:
    from . import sorrel
    CARTS["sorrel"]=(sorrel.FINAL,sorrel.SHA)
if __name__=="__main__" and sys.argv[1:2]==["chervil"]:
    from . import chervil
    CARTS["chervil"]=(chervil.FINAL,chervil.SHA)
if __name__=="__main__" and sys.argv[1:2]==["coriander"]:
    from . import coriander
    CARTS["coriander"]=(coriander.FINAL,coriander.SHA)
if __name__=="__main__" and sys.argv[1:2]==["tarragon"]:
    from . import tarragon
    CARTS["tarragon"]=(tarragon.FINAL,tarragon.SHA)
if __name__=="__main__" and sys.argv[1:2]==["rosemary"]:
    from . import rosemary
    CARTS["rosemary"]=(rosemary.FINAL,rosemary.SHA)

if __name__=="__main__" and sys.argv[1:2]==["parsley"]:
    from . import parsley
    CARTS["parsley"]=(parsley.FINAL,parsley.SHA)
if __name__=="__main__" and sys.argv[1:2]==["oregano"]:
    from . import oregano
    CARTS["oregano"]=(oregano.FINAL,oregano.SHA)
if __name__=="__main__" and sys.argv[1:2]==["marjoram"]:
    from . import marjoram
    CARTS["marjoram"]=(marjoram.FINAL,marjoram.SHA)
if __name__=="__main__" and sys.argv[1:2]==["fennel"]:
    from . import fennel
    CARTS["fennel"]=(fennel.FINAL,fennel.SHA)
if __name__=="__main__" and sys.argv[1:2]==["dill"]:
    from . import dill
    CARTS["dill"]=(dill.FINAL,dill.SHA)
if __name__=="__main__" and sys.argv[1:2]==["sage"]:
    from . import sage
    CARTS["sage"]=(sage.FIRST,sage.REJECTED)
if __name__=="__main__" and sys.argv[1:2]==["sage-timed"]:
    from . import sage
    CARTS["sage-timed"]=(sage.TIMED,sage.PREVIOUS)
if __name__=="__main__" and sys.argv[1:2]==["sage-aligned"]:
    from . import sage
    CARTS["sage-aligned"]=(sage.FINAL,sage.SHA)
if __name__=="__main__" and sys.argv[1:2]==["thyme-aligned"]:
    from . import thyme
    CARTS["thyme-aligned"]=(thyme.ALIGNED,thyme.TUNED)
if __name__=="__main__" and sys.argv[1:2]==["thyme"]:
    from . import thyme
    CARTS["thyme"]=(thyme.FINAL,thyme.SHA)
if __name__=="__main__" and sys.argv[1:2]==["basil"]:
    from . import basil
    CARTS["basil"]=(basil.FINAL,basil.SHA)
if __name__=="__main__" and sys.argv[1:2]==["anise"]:
    from . import anise
    CARTS["anise"]=(anise.ROOT,anise.SHA)
if __name__=="__main__" and sys.argv[1:2]==["clove-restored"]:
    from . import clove
    CARTS["clove-restored"]=(clove.MATCHED,clove.FIRST_FIX)

if __name__=="__main__" and sys.argv[1:2]==["clove-snow"]:
    from . import clove
    CARTS["clove-snow"]=(clove.FINAL,clove.RESTORED)

if __name__=="__main__" and sys.argv[1:2]==["clove"]:
    from . import clove
    CARTS["clove"]=(clove.ROOT,clove.SHA)

if __name__=="__main__" and sys.argv[1:2]==["nutmeg"]:
    from . import nutmeg
    CARTS["nutmeg"]=(nutmeg.ROOT,nutmeg.SHA)
COUNT=16
FIRST=1080
STOP=2570
SPAN=STOP-FIRST+1
FIELDS=((0xf000,0x500),(0x914,2),(0xd51b,2),(0xd9aa,4),(0xd000,2),(0xd018,1),(0x2347,4))
SIZE=sum(n for _,n in FIELDS)


def schedule(count,split):
    if split:
        check(count==120,"Expected a 12 by 10 exit schedule")
        return [(7*x,7*x+11*y)for x in range(12) for y in range(10)]
    return [(0,i)for i in range(count)]


def worker(side,i,count,split):
    folder,sha=CARTS[side]
    check(r.sha(Path("test.sfc").read_bytes())==sha,"Unexpected cartridge")
    end=game.EVENTS[i][2]
    offsets=schedule(count,split)
    lead=90 if split else 0
    start=end+FIRST-lead
    length=SPAN+lead+max(b for _,b in offsets)
    shots={3300:"intro",start-1:"menu",start+length*count-1:"last"}
    lib=c.CDLL(str(r.CORES/"snes9x_libretro.dylib"))
    lib.retro_serialize_size.restype=c.c_size_t
    for fn in (lib.retro_serialize,lib.retro_unserialize):
        fn.argtypes=(c.c_void_p,c.c_size_t)
        fn.restype=c.c_bool
    mem=state=None
    rows=bytearray()
    checkpoints=[]
    original=core.opening_state
    def locate(pointer):
        nonlocal mem
        mem=pointer
        return original(pointer)
    def button(t,route):
        nonlocal state
        if t<start:
            if t==9600:
                check(c.string_at(mem+0xf047,4)==bytes.fromhex("0809ff00")
                      and c.string_at(mem+0xf32a,2)==b"\xff\x00","Wrong equipment")
                for addr,raw in game.setup(i):
                    c.memmove(mem+addr,raw,len(raw))
            return game.inputs(t,end)
        delay,within=divmod(t-start,length)
        if within==0:
            if not delay:
                state=c.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(state,len(state)),"Cannot checkpoint")
            else:
                check(lib.retro_unserialize(state,len(state)),"Cannot restore")
            checkpoints.append(r.sha(c.string_at(mem,131072)))
            check(checkpoints[-1]==checkpoints[0],"Changed menu checkpoint")
        first,last=offsets[delay]
        if split and first<=within<first+4:
            return 0
        elapsed=within-lead-last
        if 0<=elapsed<SPAN:
            for addr,n in FIELDS:
                rows.extend(c.string_at(mem+addr,n))
        return 0 if 0<=elapsed<4 else None
    with patch.dict(core.NATURAL,{"ash-roam":shots}),patch.object(core,"button",button),patch.object(core,"opening_state",locate):
        core.run(r.CORES/"snes9x_libretro.dylib",Path.cwd()/"test.sfc",r.fills()["FF"],"ash-roam")
    check(len(rows)==SIZE*SPAN*count,"Missing exit data")
    Path("samples.z").write_bytes(zlib.compress(rows,1))
    Path("schedule.json").write_text(json.dumps(dict(side=side,sha256=sha,item=i,checkpoints=checkpoints,
                                                    samples=r.sha(rows),offsets=offsets,presses=[end+FIRST+b for _,b in offsets])))


def capture(root,job,*,count=COUNT,split=False):
    side,i=job
    folder,sha=CARTS[side]
    cart=folder/("both/test.sfc" if side=="before" else "test.sfc")
    check(r.sha(cart.read_bytes())==sha,"Wrong trial")
    dest=root.resolve()/str(i)/side
    dest.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        path=Path(tmp)
        (path/"test.sfc").write_bytes(cart.read_bytes())
        with (dest/"log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.ash_roam",side,str(i),str(count),str(int(split))],cwd=tmp,timeout=490,
                           stdout=log,stderr=subprocess.STDOUT,check=True,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),RS3_CORES=str(r.CORES)))
        for file in path.iterdir():
            if file.suffix in (".z",".json",".png"):
                file.rename(dest/file.name)
    print(i,side,flush=True)


if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1] in CARTS:
    worker(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),bool(int(sys.argv[4])))


def samples(root,i,side,*,count=COUNT,split=False):
    path=root/str(i)/side
    folder,digest=CARTS[side]
    meta=json.loads((path/"schedule.json").read_text())
    boot=json.loads((path/"core.json").read_text())
    check(boot["route"]=="ash-roam" and boot["core"]=="Snes9x" and boot["version"]=="1.63 af870e0",
          "Unexpected core or route")
    rows=zlib.decompress((path/"samples.z").read_bytes())
    end=game.EVENTS[i][2]
    offsets=schedule(count,split)
    if split:
        check(meta["offsets"]==list(map(list,offsets)),"Changed two-button schedule")
    check(meta["side"]==side and meta["sha256"]==digest and meta["item"]==i and
          meta["presses"]==[end+FIRST+b for _,b in offsets] and
          len(meta["checkpoints"])==count and len(set(meta["checkpoints"]))==1 and
          r.sha(rows)==meta["samples"] and len(rows)==count*SPAN*SIZE,"Wrong encounter samples")
    reference=f.record(folder/"forest"/str(i),digest,i)
    for j in range(SPAN):
        old=game.sample(reference,end+FIRST+j,0,f.S)
        expected=old[:0x500]+old[0xad0:0xad8]+old[f.MAP:f.MAP+2]+old[f.MAP+24:f.MAP+25]+old[0x847:0x84b]
        check(expected==rows[j*SIZE:(j+1)*SIZE],"Drift from cold replay")
    return [rows[n*SPAN*SIZE:(n+1)*SPAN*SIZE]for n in range(count)]


def timing(data):
    check(len(data)==SPAN*SIZE,"Incomplete menu replay")
    transition=load=None
    for j in range(4,SPAN):
        pos=j*SIZE
        if transition is None and data[pos+SIZE-5]!=1:
            transition=j
        if data[pos+SIZE-4:pos+SIZE]==bytes.fromhex("ff0809ff"):
            load=j
            break
    check(load==(transition+28 if transition is not None and transition+28<SPAN else None),
          "Battle load did not follow contact")
    check(data[0x502:0x504]==bytes.fromhex("440b") and data[100*SIZE+0x509]!=17,
          "Menu did not close")
    return transition


def pair(old,new):
    a,b=timing(old),timing(new)
    cutoff=min(a or SPAN,b or SPAN)
    for j in range(SPAN):
        k=j*SIZE
        x,y=old[k:k+SIZE],new[k:k+SIZE]
        check(x[:0x30a]==y[:0x30a] and x[0x30e:0x500]==y[0x30e:0x500],"Party or inventory drift")
        if j<cutoff:
            check(x[:0x508]==y[:0x508],"Clock, random cursor, event or position changed before contact")
    return [a,b]


def verify(root):
    cases={}
    for i in range(8):
        before,after=[samples(root,i,side)for side in CARTS]
        cases[i]=[pair(x,y)for x,y in zip(before,after)]
    return cases


def counts(pairs):
    a=[x if x is not None else SPAN for x,_ in pairs]
    b=[x if x is not None else SPAN for _,x in pairs]
    return dict(pairs=len(pairs),before=sum(x<SPAN for x in a),after=sum(x<SPAN for x in b),
                earlier=sum(x>y for x,y in zip(a,b)),later=sum(x<y for x,y in zip(a,b)),
                same=sum(x==y<SPAN for x,y in zip(a,b)),neither=sum(x==y==SPAN for x,y in zip(a,b)),
                capped_delta_frames=sum(b)-sum(a))


def write(root):
    rows=verify(root)
    by_item={i:counts(pairs)for i,pairs in rows.items()}
    total=counts([pair for pairs in rows.values()for pair in pairs])
    result=dict(control=CARTS["before"][1],trial=CARTS["after"][1],window=SPAN,
                total=total,by_item=by_item,delays=rows)
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


if __name__=="__main__" and sys.argv[1] not in CARTS:
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path)
    mode.add_argument("--recheck",type=Path)
    args=cli.parse_args()
    if args.capture:
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(lambda job:capture(args.capture,job),[(side,i) for i in range(8) for side in CARTS]))
    print(write(args.capture or args.recheck)["total"])
