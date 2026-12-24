"""Build the private Ridge cartridge with independent menu controls."""
from . import camp_north, creation_lower, regression as r, relocation, roster
from . import summit_build, tech_heading, tech_next
from .remaster import check

PARENT = "9555ba06888fe9bb929bd86f8cbfe4d70b90cb032d05844beaa29154658f3e5f"
MODULES = (tech_heading,tech_next,creation_lower)


def build(parent=None):
    parent = parent or summit_build.build()
    check(parent[2]["sha256"]==PARENT==r.sha(parent[1]),"Expected Summit preview")
    camp = camp_north.build(parent)
    chunks = [chunk for module in MODULES for chunk in module.edits(camp[1])]
    guards = {pos:digest for module in MODULES for pos,digest in module.REPLACEMENTS.items()}
    return roster.combine(camp,chunks,lineage="ridge_parent",replacements=guards)


def control(parent,trial,module):
    """Restore just one component and require an exact round trip."""
    check(module in MODULES,"Unknown Ridge component")
    chunks = module.edits(parent[1])
    before = [(pos,parent[1][pos:pos+len(data)]) for pos,data in chunks]
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    image = relocation.apply(trial[1],before,end)[0]
    check(module.apply(image)==trial[1],"Ridge control drift")
    return image


def switch_control(harbor,parent,trial,atlas=None):
    # The lower labels replace code in Summit's profile. Unwind in reverse
    # order before restoring the stock redraw used by the switch comparison.
    base = control(parent,trial,creation_lower)
    return summit_build.switch_control(harbor,(trial[0],base,*trial[2:]),atlas)
