"""Snes9x diagnostics for the two item routes with visible enemy actions."""
import ctypes
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch
import zlib
from . import battle_response as actions, item_forest as forest
from .remaster import check

r=actions.r
ROOT=r.WORK/"chestnut-spells/items"
CARTRIDGES={
    "control":"8eed6e650b35b5ecc7ee6e75594b805c9f72ae18d08bc21534602378000c4be8",
    "trial":"04c3d7f7f3393ab9dea7775ed283824f362c675ba1e8bf2251036ab941a6d557",
    "skip_c":actions.TIMED,
}
FIRST_CHANGE={0:14324,6:13515}


def run(item):
    """Reuse the original item schedule, adding read-only RAM observations."""
    sample=forest.core.opening_state
    original=forest.inputs
    ram=None
    def observe(ptr):
        nonlocal ram
        ram=ptr
        return sample(ptr)
    def inputs(t,end):
        if 10000<=t<=end+50:
            data=ctypes.string_at(ram,131072)
            def word(pos,n=2):
                return data[pos:pos+n][::-1].hex()
            def region(lo,hi):
                return r.sha(data[lo:hi])[:10]
            print(t,word(0x9aa,3),word(0x99e),word(0x97e),word(0x980),word(0x914),
                  word(0x91b,1),word(0x1f63),region(0x8000,0x9000),region(0x2000,0x3000),
                  region(0xf000,0xf500),file=log)
        return original(t,end)
    with open("probe.tsv","w")as log,patch.object(forest.core,"opening_state",observe), \
            patch.object(forest,"inputs",inputs):
        forest.worker(item,follow=True)


def capture(folder):
    from . import throne_resolve as dialogue
    base=dialogue.build(dialogue.SOURCE.read_bytes())
    for label,image in zip(CARTRIDGES,(base,actions.guarded(base),actions.timed(base))):
        check(r.sha(image)==CARTRIDGES[label],"Changed item candidate")
        for item in FIRST_CHANGE:
            d=(folder/label/str(item)).resolve()
            d.mkdir(parents=True)
            (d/"test.sfc").write_bytes(image)
            with (d/"run.log").open("w") as log:
                subprocess.run([sys.executable,"-B","-m","tools.battle_response_items",str(item)],cwd=d,
                    env=dict(os.environ,HOME=str(d),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),
                             RS3_CORES=str(r.CORES)),stdout=log,stderr=subprocess.STDOUT,
                    timeout=180,check=True)
    return verify(folder)


def verify(folder=ROOT):
    result={}
    for item,tick in FIRST_CHANGE.items():
        end=forest.EVENTS[item][2]
        data=[]
        traces=[]
        for key,digest in CARTRIDGES.items():
            path=folder/key/str(item)
            check(r.sha((path/"test.sfc").read_bytes())==digest,"Wrong item diagnostic")
            state=zlib.decompress((path/"party.z").read_bytes())
            check(len(state)==(end+2571-forest.FIRST)*forest.STRIDE,"Missing state samples")
            data.append(state)
            rows=[q.split()for q in (path/"probe.tsv").read_text().splitlines()]
            check([int(row[0])for row in rows]==list(range(10000,end+51))and
                  all(len(row)==11 for row in rows),"Incomplete RAM observations")
            traces.append(rows)
        control,rejected,fixed=data
        check(control==fixed,"Changed party, inventory, RNG or return")
        start=(tick-forest.FIRST)*forest.STRIDE
        stop=start+forest.STRIDE
        check(control[:start]==rejected[:start] and control[start:stop]!=rejected[start:stop],
              "Missing original item regression")
        observed=[]
        tiles=[]
        for x,y in zip(traces[0],traces[2]):
            frame=int(x[0])
            check(x[0:1]+x[2:3]+x[4:7]+x[9:]==y[0:1]+y[2:3]+y[4:7]+y[9:],
                  "Changed actor, width, random cursor, party or encounter")
            if x[8]!=y[8]:
                tiles.append(frame)
            if (x[1],x[3],x[7])!=(y[1],y[3],y[7]):
                check((x[3],y[3],y[7])==("0105","0107","6bd6"),"Unexpected temporary draw state")
                observed.append((frame,x[1],y[1]))
        expected=[(11235,"fd3795","fd3796")]
        if item==0:
            expected.append((13257,"fd3868","fd3869"))
        check(observed==expected and tiles==[frame+j for frame,_,_ in expected for j in range(37)],
              "Unexpected action setup or tile duration")
        result[item]=dict(frames=len(fixed)//forest.STRIDE,first_difference=tick,
                          probes=observed,through=end+2570)
    return result


if __name__=="__main__":
    if sys.argv[1]=="wind":
        shots=forest.frames(5,True,None)
        shots[11194]="wind"
        with patch.object(forest,"frames",return_value=shots):
            run(5)
    else:
        run(int(sys.argv[1]))


def record_wind(folder):
    """Record the real third enemy from the same Faerie Stone loadout."""
    for side in ("control","trial"):
        path=(folder/side/"wind").resolve()
        path.mkdir()
        image=(path.parent/"test.sfc").read_bytes()
        (path/"test.sfc").write_bytes(image)
        with (path/"run.log").open("w")as output:
            subprocess.run([sys.executable,"-B","-m","tools.battle_response_items","wind"],
                cwd=path,env=dict(os.environ,HOME=str(path),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path]),
                                  RS3_CORES=str(r.CORES)),stdout=output,stderr=subprocess.STDOUT,
                timeout=180,check=True)


def wind(folder,*,parent,candidate):
    """Probe the action when a third enemy uses it, leaving the actor label untouched."""
    from PIL import Image,ImageChops
    left,right=[folder/side/"wind"for side in ("control","trial")]
    for d,digest in ((left,parent),(right,candidate)):
        image=(d/"test.sfc").read_bytes()
        check(r.sha(image)==digest and (d.parent/"test.sfc").read_bytes()==image,"Wrong Wind Dart image")
    old,new=[zlib.decompress((d/"party.z").read_bytes())for d in (left,right)]
    check(old==new and len(new)==5770*forest.STRIDE,"Changed Faerie Stone result or return")
    a,b=[[s.split() for s in (d/"probe.tsv").read_text().splitlines()]for d in (left,right)]
    check(len(a)==len(b)==2550,"Missing Faerie Stone observations")
    check(a[1174][1:5]==b[1174][1:5]==["fd3864","15b5","0105","0007"],"Wrong actor or activity")
    check(a[1176][1:5]==["fd3868","15b5","0105","0007"] and
          b[1176][1:5]==["fd3869","15b5","0107","0007"] and (a[1176][7],b[1176][7])==("64fd","6be3"),
          "Unexpected temporary glyph setup")
    for i,(x,y)in enumerate(zip(a,b)):
        check(int(x[0])==10000+i and len(x)==len(y)==11,"Timing sample missing")
        expected={8} if 1176<=i<=1212 else set()
        if i==1176:
            expected|={1,3,7}
        check({j for j in range(11)if x[j]!=y[j]}==expected,"Changed frame or draw interval")
    before,after=[Image.open(d/"wind.png").convert("RGB")for d in (left,right)]
    check(before.size==after.size==(256,224) and ImageChops.difference(before,after).getbbox()==(31,7,125,22),
          "Changed action placement or actor panel")
    margins,ink=actions.layout("Wind Dart",104)
    outline={(x+dx,y+dy)for x,y in ink for dx,dy in ((0,-1),(0,1),(-1,0),(1,0))}-ink
    for color,mask in ((222,ink),(24,outline)):
        positions={(x-32,y-7)for y in range(7,23)for x in range(30,136)
                   if after.getpixel((x,y))==(color,)*3}
        check(positions==mask,"Unexpected Wind Dart pixels")
    return dict(actor="15B5",frame=11194,frames=len(new)//forest.STRIDE,name="Wind Dart",
                margins=list(margins),ink=len(ink),outline=len(outline))
