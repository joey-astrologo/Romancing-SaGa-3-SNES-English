"""Promote the shared strip reader and compose Vale on the tested Ridge cartridge."""
from . import latest, regression as r, relocation, ridge_build, roster
from . import skill_strips, vale_skills
from .remaster import check


def compress(parent,camp):
    """Rebuild the occupied spans, releasing only audited tails of old masks."""
    rom,base,report,*rest = camp
    check(parent[0]==rom and parent[2]["sha256"]==skill_strips.RIDGE and r.sha(base)==report["sha256"],
          "Wrong Ridge or camp parent")
    ridge = parent[1]
    compact,stats,used = vale_skills.compact(ridge)
    check(stats["sha256"]==vale_skills.COMPRESSED,"Unexpected compact menu")
    sizes = {int(t["offset"],16):t["size"] for t in report["spans"] if int(t["offset"],16)!=relocation.HEADER}
    areas = {p:len(blob) for _,regions in skill_strips.records(ridge) for p,blob in regions}
    check(used.keys()==areas.keys(),"Missing graphics allocations")
    # Reader shares a span with the original dispatch, so replace the whole
    # guarded routine. Table entries change only their three address bytes.
    routine = 0x2bf300
    patches = [(routine,skill_strips.END-routine)]+[(p,n*8) for p,n in vale_skills.TABLES]
    chunks = []
    for p,n in [*patches,*areas.items()]:
        check(sizes[p]==n and ridge[p:p+n]==base[p:p+n],"Changed original menu region")
        chunks.append((p,compact[p:p+n]))
        if p in areas:
            end = p+used[p]
            check(rom[end:p+n]==compact[end:p+n]==b"\xff"*(p+n-end),"Reclaimed non-padding")
            del sizes[p]
            if used[p]:
                sizes[p] = used[p]
    pilot = int(report["events"]["401"]["end"],16)-relocation.BUS
    image = relocation.apply(base,chunks,pilot)[0]
    plan = [(p,image[p:p+n]) for p,n in sizes.items()]
    audit = relocation.audit_spans(rom,image,plan,pilot)
    result = dict(report,compression=stats,compressed_parent=report["sha256"])
    for key in ("sha256","checksum","changed_bytes","spans"):
        result[key] = audit[key]
    patch = latest.ips(image,result["spans"])
    check(latest.apply(rom,patch)==image,"Compression IPS mismatch")
    result["ips"] = r.sha(patch)
    return rom,image,result,*rest


def build(parent=None):
    from . import camp_vale, creation_vale, tech_final
    parent = parent or ridge_build.build()
    compact = compress(parent,camp_vale.build(parent))
    image = compact[1]
    chunks = vale_skills.edits(image)+creation_vale.edits(image)
    guards = {**tech_final.REPLACEMENTS,**creation_vale.REPLACEMENTS}
    result = roster.combine(compact,chunks,lineage="vale_menu_parent",replacements=guards)
    stats = vale_skills.pack(image,tech_final.entries(image))[1]
    stats["free"] = compact[2]["compression"]["free"]-stats["bytes"]
    result[2]["added_skills"] = stats
    return result


def control(parent,trial,module):
    """Roll back one component and check the exact inverse."""
    from . import creation_vale
    if module==vale_skills:
        original = vale_skills.compact(parent[1])[0]
    else:
        check(module==creation_vale,"Unknown Vale control")
        original = parent[1]
    changes = [(pos,original[pos:pos+len(data)]) for pos,data in module.edits(original)]
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    image = relocation.apply(trial[1],changes,end)[0]
    check(module.apply(image)==trial[1],"Vale control drift")
    return image


def watch_ranges(summit,parent):
    """Watch all old and new Skills data, including the released space."""
    from . import menu_watch
    ranges = menu_watch.ranges(summit[1])
    for _,areas in skill_strips.records(parent[1]):
        ranges.extend((p,p+len(blob)) for p,blob in areas)
    ranges.extend((p,p+n*8) for p,n in vale_skills.TABLES)
    ranges.append((0x2bf300,skill_strips.END))
    compact = vale_skills.compact(parent[1])[0]
    ranges.extend((p,p+len(blob)) for p,blob in vale_skills.edits(compact))
    result = []
    for a,b in sorted(ranges):
        if result and result[-1][1]>=a and result[-1][0]>>16==a>>16:
            start,end = result.pop()
            a,b = start,max(end,b)
        result.append((a,b))
    return result
