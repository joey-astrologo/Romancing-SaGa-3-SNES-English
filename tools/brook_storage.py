"""Check graphics allocations against the Vale boot and room recording."""
from contextlib import closing
import sqlite3
from . import menu_watch, regression as r, storage
from .remaster import check

HAZEL = "7f8519160b46c53e261a2330c3ee82c51740fded3985702172083ea6f76ad705"
ALDER = "feeed773ae7de6553f39729eea4918d5e27b98368147c8cf29d4fe2503157541"
SPRUCE = "0d7527efeccebd91783ba7a6d66ff3fe5e637c02d389c16cdec697c8defcf006"
LINDEN = "2bccd31bf2c94a25dc048131f683fd8632695f73736b682c95d805cdba70466c"
ASPEN = "d040f1a5d406103f5252bf9ae3f67f778bac2f84eebdc0af74d7202b2b66cdff"
BIRCH = "256dba80616d44a6b465fab1bed3f142adfc8940486c33a375714dbcb8834a63"
WILLOW = "5a3bc92592ded848221e6151ae3125f7452c6374d8ea45190079ada50d73986e"
VALE = "381ac2dc34062c5226988eacc4999bf2d47b5b94b13fb538f81afb4e372bbd5f"


def candidates(parent,expected=VALE):
    from . import maple_build
    rom,image,report = parent[:3]
    check(report["sha256"]==r.sha(image)==expected,"Wrong parent for storage check")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        reserved=list(storage.reserved(db,rom,report))
        limit=32 if expected in (BIRCH,ASPEN,LINDEN,SPRUCE,ALDER,HAZEL) else 96 if expected in (maple_build.CEDAR,maple_build.MAPLE,WILLOW) else 192
        available=storage.runs(rom,reserved,minimum=limit)
        if expected==WILLOW:
            small={(0x2D97C0,0x2D9800),(0x18DECB,0x18DF00)}
            check(small.issubset(storage.runs(rom,reserved,minimum=53)),"Changed Birch storage")
            available=[*available,*small]
    # Use whole spans only. Two long FF runs on Vale straddle a script pool.
    # Do not count their smaller, adjacent fragments in the graphics budget.
    gaps = [(int(start,16),int(start,16)+size) for start,size in report["script_gaps"]]
    return sorted((a,b) for a,b in available if not any(a==y or b==x for x,y in gaps))


def ranges(parent,expected=VALE):
    battle = storage.BATTLE_TABLES if expected in (BIRCH,ASPEN,LINDEN,SPRUCE,ALDER,HAZEL) else ()
    return sorted([*candidates(parent,expected),*storage.STARTUP,storage.ROOM_4C0,*battle])


def verify(root,parent,trial,expected=VALE):
    rom,base = parent[:2]
    image,report = trial[1:3]
    safe = candidates(parent,expected)
    for a,b in safe:
        check(rom[a:b]==base[a:b]==b"\xff"*(b-a),"Changed candidate region")
    battle = storage.BATTLE_TABLES if expected in (BIRCH,ASPEN,LINDEN,SPRUCE,ALDER,HAZEL) else ()
    for a,b in (*storage.STARTUP,storage.ROOM_4C0,*battle):
        check(image[a:b]==base[a:b]==rom[a:b],"Changed reserved data")
    if expected==SPRUCE:
        # The full event replaces an existing span. Check its growth separately.
        start,old=0x2F8800,0x2F88B7
        n,lo,end=next(row for row in trial[4] if row[0]==0x854)
        check((n,lo,old) in parent[4] and lo==start and old<end<=0x2F8E00
              and ("2F88B7",1353) in parent[2]["script_gaps"]
              and base[old:end]==rom[old:end]==b"\xff"*(end-old)
              and image[start:end]==bytes.fromhex(trial[3]["854"]["copy"])
              and report["events"]["854"]==dict(start="EF8800",end=f"{end+0xC00000:06X}",size=end-start)
              and ("2F8800",end-start) in [(span["offset"],span["size"]) for span in report["spans"]],
              "Unverified 854 extension")
    if expected==ALDER:
        from . import camp_hazel as camp
        # Reconstruct both affected pools from the parent. Check the moved
        # event, the new name reader, the following scripts and their slack.
        candidate=camp.build(parent)
        for start,end in ((0x2f6000,0x2f8000),(0x2f8800,0x2f8e00)):
            check(image[start:end]==candidate[1][start:end],"Changed Hazel EF pool")
        check(trial[4:]==candidate[4:] and report["script_gaps"]==candidate[2]["script_gaps"],
              "Changed Hazel directory or free space")
    scripts = set()
    if expected==HAZEL:
        from . import camp_rowan
        # 855–857 use the script gap, not the separate FF runs for the
        # name reader and masks. Count those two as watched allocations.
        if report.get("rowan_tables_parent"):
            from . import rowan_build, rowan_tables, rowan_rescue
            candidate=rowan_build.build(parent)
            for a,b in rowan_tables.RESERVED[:3]:
                check(base[a:b]==b"\xff"*(b-a) and image[a:b]==candidate[1][a:b],
                      "Changed reserved ED space or other resident data")
            check(candidate[1]==image and candidate[2]["spans"]==report["spans"],
                  "Unverified recovery layout")
            scripts.update((p,p+n) for p,n in rowan_tables.ADDED)
            for d in candidate[2]["spans"]:
                p=int(d["offset"],16)
                if rowan_rescue.START<=p<rowan_rescue.END:
                    scripts.add((p,p+d["size"]))
            check(len(scripts)==15 and sum(b-a for a,b in scripts)==1395,"Wrong resident layout")
        else:
            candidate=camp_rowan.build(parent)
        if report.get("rowan_rescue") and not report.get("rowan_tables_parent"):
            from . import rowan_rescue
            candidate=rowan_rescue.build(candidate)
            start,end=rowan_rescue.START,rowan_rescue.END
            check(image[start:end]==candidate[1][start:end] and
                  base[start:end]==b"\xff"*(end-start),"Changed reserved ED space")
            scripts.update((int(d["offset"],16),int(d["offset"],16)+d["size"])
                           for d in candidate[2]["spans"] if start<=int(d["offset"],16)<end)
            check(len(scripts)==8 and sum(b-a for a,b in scripts)==873,"Wrong ED rescue layout")
        for start,end in ((0x2f6000,0x2f8000),(camp_rowan.CODE,camp_rowan.MASKS+96),
                          (camp_rowan.guard.CODE,camp_rowan.guard.MASKS)):
            check(image[start:end]==candidate[1][start:end],"Changed Rowan EF pool or name branch")
        scripts.update((a,b) for n,a,b in candidate[4] if n in camp_rowan.EVENTS)
        check(len(scripts)==(18 if report.get("rowan_tables_parent") else 11 if report.get("rowan_rescue") else 3) and trial[4:]==candidate[4:] and report["script_gaps"]==candidate[2]["script_gaps"]
              and report["events"]==candidate[2]["events"],"Changed Rowan directory or free space")
    used = 0
    old = {int(t["offset"],16) for t in parent[2]["spans"]}
    for t in report["spans"]:
        a = int(t["offset"],16)
        b = a+t["size"]
        if a in old or rom[a:b]!=b"\xff"*(b-a):
            continue
        if (a,b) in scripts:
            scripts.remove((a,b))
            continue
        if expected==ALDER and (a,b) in ((camp.CODE,camp.LIMIT),
                                          (camp.DEST,camp.DEST+camp.STOP-camp.LAST)):
            continue
        if expected==LINDEN and (a,b)==(0x2F8800,0x2F88B7):
            check(("2F8800",1536) in parent[2]["script_gaps"] and
                  report["events"]["854"]==dict(start="EF8800",end="EF88B7",size=183) and
                  (0x854,a,b) in trial[4] and image[a:b]==bytes.fromhex(trial[3]["854"]["copy"]),
                  "Unverified EF overflow script")
            continue
        if expected==WILLOW and (a,b)==(0x2D5FBF,0x2D6000):
            # The new prefix of 852 uses the end of the overflow script pool.
            check(("2D5C00",1024) in parent[2]["script_gaps"] and
                  report["events"]["852"]["start"]=="ED5FBF","Unverified camp prefix")
            continue
        check(any(lo<=a and b<=hi for lo,hi in safe),f"Unwatched allocation {a:06X}")
        used += b-a
    check(not scripts,"Missing Rowan script spans")
    masked = ()
    if report.get("cedar_parent")==expected:
        from . import cedar_storage
        masked = cedar_storage.verify(root,parent,trial)
    maple = report.get("maple_parent")==expected
    willow = report.get("willow_parent")==expected
    if maple or willow or expected in (WILLOW,BIRCH,ASPEN,LINDEN,SPRUCE,ALDER,HAZEL):
        masked = [(330,0xfff760),(691,0xfddfa0)]
        if expected in (BIRCH,ASPEN,LINDEN,SPRUCE,ALDER,HAZEL):
            masked.append((726,0xe3ffc0))
        if expected in (ASPEN,LINDEN,SPRUCE,ALDER,HAZEL):
            # Only one FF byte remains at FF:F760 after Aspen.
            masked.pop(0)
            check(image[0x3ff760]==base[0x3ff760]==0xff,"Changed startup byte")
        if expected in (SPRUCE,ALDER,HAZEL):
            # The age graphics start one byte after this startup read.
            # The singleton is outside every candidate run, so guard it directly.
            check(not any(a<=0x3ddfa0<b for a,b in safe) and
                  image[0x3ddfa0]==base[0x3ddfa0]==0xff,"Changed roster startup byte")
            masked.remove((691,0xfddfa0))
        if maple:
            masked.insert(1,(605,0xf99e48))
        else:
            check(image[0x399e48]==base[0x399e48]==0xff,"Changed reserved Maple byte")
        for _,address in masked:
            pos = address-0xc00000
            check(image[pos]==base[pos]==0xff,"Changed observed startup byte")
    result = menu_watch.verify(root,base,base,regions=ranges(parent,expected),masked_reads=masked)
    total = sum(b-a for a,b in safe)
    if maple or willow or expected in (WILLOW,BIRCH,ASPEN,LINDEN,SPRUCE,ALDER,HAZEL):
        total -= len(masked)
        result["reserved_reads"] = result.pop("discarded_high_bytes")
    if report.get("rowan_rescue"):
        from . import sprite_streams
        reserved=[(a,b) for a,b in safe if a<sprite_streams.END and b>sprite_streams.TABLE]
        check(all(rom[a:b]==image[a:b] for a,b in reserved),"Allocated live sprite data")
        result["sprite_bytes"]=sum(b-a for a,b in reserved)
        total-=result["sprite_bytes"]
    if report.get("rowan_tables_parent"):
        from . import rowan_audit
        guarded=sum(min(b,end)-max(a,start) for a,b in safe
                    for start,end in rowan_audit.GUARDS if a<end and b>start)
        result["native_bytes"]=guarded
        total-=guarded
    result.update(regions=len(safe),available=total,allocated=used,remaining=total-used)
    return result
