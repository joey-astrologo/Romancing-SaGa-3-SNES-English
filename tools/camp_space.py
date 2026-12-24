"""Watch candidate overflow space on Roster under the 852 and 636 fixtures."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import tempfile

from . import camp_next as challenge, regression as r, roster
from .remaster import check


def watch(root,case,parent):
    folder = root/case
    folder.mkdir()
    (folder/"window").mkdir()
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    robin = case=="robin"
    last = 14940 if robin else 16500
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        target = Path(temp)/"test.sfc"
        target.write_bytes(parent[1])
        env = {k:v for k,v in os.environ.items() if not k.startswith("RS_")}
        env.update(HOME=temp,RS_OUT=str(folder),RS_POWER=str(r.POWER),RS_ROUTE="7",
                   RS_LAST=str(last),RS_DIALOGUE="linked",RS_WINDOWS=str(r.TEST/"camp_space.lua"),
                   RS_WATCH_WINDOWS=str(r.TEST/"windows.lua"),RS_LINKED=str(r.TEST/"linked.lua"),
                   RS_RETURN="636" if robin else "852",RS_LINKED_CASE="follow" if robin else "english")
        if not robin:
            env["RS_GRANTS"] = str(r.TEST/"grants.lua")
        with (folder/"run.log").open("w") as out:
            subprocess.run([r.MESEN,"--testrunner","--timeout=240",target,r.TEST/"opening.lua"],
                           cwd=temp,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=270,check=True)
        check(target.read_bytes()==parent[1],"Changed cartridge")
    trace = r.read_trace(folder)
    check(trace[-1]==(last,"done","7") and
          any(k=="event" and v.split()[0]==("637" if robin else "853") for _,k,v in trace),
          "Incomplete space probe")
    check((folder/"candidate.tsv").read_bytes()==b"","Roster accessed a reserved address")
    (folder/"image.sha256").write_text(r.sha(parent[1])+"\n")
    return (case,last)


def main():
    parent = roster.build()
    challenge.compile_pair(*parent[:3])
    root = Path(tempfile.mkdtemp(prefix="camp-space-",dir=r.WORK))
    print(root,flush=True)
    with ThreadPoolExecutor(2) as pool:
        print([task.result() for task in [pool.submit(watch,root,key,parent) for key in ("camp","robin")]])


if __name__=="__main__":
    main()
