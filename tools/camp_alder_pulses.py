"""Probe both input windows in 854 from one Snes9x checkpoint per cartridge."""
import ctypes as c
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import core_boot as core, field_dialogue as field, regression as r
from .remaster import check


# Cursor and first frame after which that cursor can be read from WRAM.
WINDOWS = {"spruce": ((0xEF887D,27087),(0xEF88A1,27129)),
           "alder":  ((0xEF88AF,27094),(0xEF8905,27132))}
WINDOWS["rowan"]=WINDOWS["hazel"]=WINDOWS["alder"]
OFFSETS = (-1,0,1,2,3,4,5,6,8)
START,SPAN = 27071,94


def worker(version,libpath):
    lib = c.CDLL(str(libpath))
    lib.retro_get_memory_data.restype = c.c_void_p
    lib.retro_serialize_size.restype = c.c_size_t
    for fn in (lib.retro_serialize,lib.retro_unserialize):
        fn.argtypes = [c.c_void_p,c.c_size_t]
        fn.restype = c.c_bool
    cases = [(i,n) for i in range(2) for n in OFFSETS]
    traces = [{} for _ in cases]
    saved = None

    def drive(frame,route):
        nonlocal saved
        if frame<START:
            return field.press(frame,"julian")
        index,step = divmod(frame-START,SPAN)
        if frame>START:
            ptr = lib.retro_get_memory_data(2)
            traces[index if step else index-1][START+(step-1)%SPAN] = int.from_bytes(c.string_at(ptr+0x78,3),"little")
        if index==len(cases):
            return None
        if frame==START:
            saved = c.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(saved,len(saved)),"Failed to save Snes9x checkpoint")
        if step==0:
            check(lib.retro_unserialize(saved,len(saved)),"Failed to restore Snes9x checkpoint")
        tick = START+step
        if tick<27084:
            return field.press(tick,"julian")
        window,delay = cases[index]
        keys = (WINDOWS[version][window][1]+delay,)+( (27100,27155) if window else (27110,) )
        return core.A if tick in keys else None

    with patch.object(core,"button",drive),patch.dict(core.NATURAL,{"julian":{START+SPAN*len(cases):"end"}}):
        core.run(libpath,Path.cwd()/"test.sfc",r.fills()["FF"],"julian")
    results = []
    for (i,n),trace in zip(cases,traces):
        wait,expected = WINDOWS[version][i]
        start = next(t for t,pc in trace.items() if pc==wait)
        resume = next(t for t,pc in trace.items() if t>start and pc!=wait)
        check(trace[resume]==wait+1,"Unexpected command after pause")
        results.append(dict(window=i+1,offset=n,start=start,press=expected+n,resume=resume))
    Path("pulses.json").write_text(json.dumps(results,indent=2)+"\n")


def verify(version,results):
    expected = []
    for i,(_,start) in enumerate(WINDOWS[version]):
        fallback = 27155 if i else 27110
        for n in OFFSETS:
            resume = (fallback if n<3 else start+n)+1
            expected.append(dict(window=i+1,offset=n,start=start,press=start+n,resume=resume))
    check(expected==results,"Changed pulse eligibility on "+version)


def probe(root,version,image,*,recheck=False):
    path = root/("pulse-"+version+".json")
    if not recheck:
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            folder = Path(tmp)
            (folder/"test.sfc").write_bytes(image)
            subprocess.run([sys.executable,"-B","-m","tools.camp_alder_pulses",version,r.CORES/"snes9x_libretro.dylib"],cwd=folder,timeout=200,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=str(r.ROOT)),check=True)
            result = dict(sha256=r.sha(image),results=json.loads((folder/"pulses.json").read_text()))
            path.write_text(json.dumps(result,indent=2)+"\n")
    result = json.loads(path.read_text())
    check(result["sha256"]==r.sha(image),"Wrong pulse image")
    verify(version,result["results"])
    return len(result["results"])


if __name__=="__main__":
    worker(sys.argv[1],Path(sys.argv[2]))
