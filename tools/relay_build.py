"""Combine the party redraw, confirmation, spell book and greeting on Atlas."""
from . import atlas_build, camp_advance, creation_labels, direct_panel, regression as r
from . import relocation, roster, spell_list
from .remaster import check

PARENT = "1a56d0ae87709776a48939e26496b4d5eb0e05f2c713092a002f7f3efb848256"
MODULES = (direct_panel,creation_labels,spell_list)


def build(parent=None):
    parent = parent or atlas_build.build()
    check(parent[2]["sha256"]==PARENT==r.sha(parent[1]),"Expected Atlas preview")
    camp = camp_advance.build(parent)
    chunks = [chunk for module in MODULES for chunk in module.edits(camp[1])]
    return roster.combine(camp,chunks,lineage="relay_parent")


def control(parent,trial,module):
    check(module in MODULES,"Unknown Relay component")
    chunks = module.edits(parent[1])
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    before = [(pos,parent[1][pos:pos+len(data)]) for pos,data in chunks]
    image = relocation.apply(trial[1],before,end)[0]
    check(relocation.apply(image,chunks,end)[0]==trial[1],"Relay control drift")
    return image


def capacity(trial):
    """Cross-check each script gap against both marker maps and all live data."""
    from . import camp_next, multibank as mb, selector
    _,image,report,_,rows,markers = trial
    directory = selector.encode(rows)
    check(image[mb.TABLE:mb.TABLE+len(directory)]==directory,"Changed directory")
    end = mb.TABLE+len(directory)
    check(image[end:mb.CODE]==b"\xff"*(mb.CODE-end),"Occupied directory slack")
    gaps = camp_next.free_ranges(image,rows)
    check([(f"{i:06X}",j-i) for i,j in gaps]==report["script_gaps"],"Wrong script gaps")
    normal,extra = camp_next.bitmaps(markers)
    check(image[mb.BITMAP:mb.TABLE]==normal and image[camp_next.BITMAP:camp_next.BITMAP+512]==extra,
          "Changed marker map")
    for a,b in gaps:
        check(not any(a<=ptr-mb.BUS-1<b for ptr in markers),"Marker in free script space")
    camp = next(lo for key,lo,_ in rows if key==0x852)
    return dict(bytes=sum(b-a for a,b in gaps),largest=max(b-a for a,b in gaps),
                spans=len(gaps),directory_slots=(mb.CODE-end)//selector.ROW.size,
                before_camp=next(b-a for a,b in gaps if b==camp))
