"""Check graphics allocations against the Vale boot and room recording."""
from contextlib import closing
import sqlite3
from . import menu_watch, regression as r, storage
from .remaster import check

VALE = "381ac2dc34062c5226988eacc4999bf2d47b5b94b13fb538f81afb4e372bbd5f"


def candidates(parent,expected=VALE):
    from . import maple_build
    rom,image,report = parent[:3]
    check(report["sha256"]==r.sha(image)==expected,"Wrong parent for storage check")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        available = storage.runs(rom,storage.reserved(db,rom,report),minimum=96 if expected in (maple_build.CEDAR,maple_build.MAPLE) else 192)
    # Use whole spans only. Two long FF runs on Vale straddle a script pool.
    # Do not count their smaller, adjacent fragments in the graphics budget.
    gaps = [(int(start,16),int(start,16)+size) for start,size in report["script_gaps"]]
    return sorted((a,b) for a,b in available if not any(a==y or b==x for x,y in gaps))


def ranges(parent,expected=VALE):
    return sorted([*candidates(parent,expected),*storage.STARTUP,storage.ROOM_4C0])


def verify(root,parent,trial,expected=VALE):
    rom,base = parent[:2]
    image,report = trial[1:3]
    safe = candidates(parent,expected)
    for a,b in safe:
        check(rom[a:b]==base[a:b]==b"\xff"*(b-a),"Changed candidate region")
    for a,b in (*storage.STARTUP,storage.ROOM_4C0):
        check(image[a:b]==base[a:b]==rom[a:b],"Changed reserved data")
    used = 0
    old = {int(t["offset"],16) for t in parent[2]["spans"]}
    for t in report["spans"]:
        a = int(t["offset"],16)
        b = a+t["size"]
        if a in old or rom[a:b]!=b"\xff"*(b-a):
            continue
        check(any(lo<=a and b<=hi for lo,hi in safe),f"Unwatched allocation {a:06X}")
        used += b-a
    masked = ()
    if report.get("cedar_parent")==expected:
        from . import cedar_storage
        masked = cedar_storage.verify(root,parent,trial)
    maple = report.get("maple_parent")==expected
    willow = report.get("willow_parent")==expected
    if maple or willow:
        masked = [(330,0xfff760),(691,0xfddfa0)]
        if maple:
            masked.insert(1,(605,0xf99e48))
        else:
            check(image[0x399e48]==base[0x399e48]==0xff,"Changed reserved Maple byte")
        for _,address in masked:
            pos = address-0xc00000
            check(image[pos]==base[pos]==0xff,"Changed observed startup byte")
    result = menu_watch.verify(root,base,base,regions=ranges(parent,expected),masked_reads=masked)
    total = sum(b-a for a,b in safe)
    if maple or willow:
        total -= len(masked)
        result["reserved_reads"] = result.pop("discarded_high_bytes")
    result.update(regions=len(safe),available=total,allocated=used,remaining=total-used)
    return result
