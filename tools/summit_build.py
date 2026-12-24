"""Combine the profile, Skills and escort request on the final Harbor build."""
from . import camp_request, creation_stats, regression as r, harbor_build, relocation, roster, tech_more
from .remaster import check

PARENT = "3790d338298169efe60f4b69c4b82a572440996f9a21f5048aef8703d1fa2c32"
MODULES = (creation_stats,tech_more)


def build(parent=None):
    parent = parent or harbor_build.build()
    check(parent[2]["sha256"]==PARENT==r.sha(parent[1]),"Expected Harbor preview")
    camp = camp_request.build(parent)
    chunks = [chunk for module in MODULES for chunk in module.edits(camp[1])]
    return roster.combine(camp,chunks,lineage="summit_parent",
                          replacements=tech_more.REPLACEMENTS)


def control(parent,trial,module):
    check(module in MODULES,"Unknown Summit component")
    chunks = module.edits(parent[1])
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    before = [(pos,parent[1][pos:pos+len(data)]) for pos,data in chunks]
    image = relocation.apply(trial[1],before,end)[0]
    check(relocation.apply(image,chunks,end)[0]==trial[1],"Summit control drift")
    return image


def switch_control(parent,trial,atlas=None):
    # The new profile shares the direct redraw subroutine. Remove its caller
    # too when comparing party switches against the original redraw.
    from . import atlas_build, direct_panel, relay_build
    control_image = control(parent,trial,creation_stats)
    without_profile = (trial[0],control_image,*trial[2:])
    return relay_build.control(atlas or atlas_build.build(),without_profile,direct_panel)
