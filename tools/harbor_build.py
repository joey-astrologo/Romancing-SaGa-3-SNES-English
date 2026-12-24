"""Combine the character profile, technique help and Podorui exchange on Relay."""
from . import camp_podorui, creation_profile, regression as r, relay_build, relocation, roster, tech_list
from .remaster import check

PARENT = "9db767a31d1fd9cfb865872a432fd7a5b6aaea4507a33341729260edc0aed2d8"
MODULES = (creation_profile,tech_list)


def build(parent=None):
    parent = parent or relay_build.build()
    check(parent[2]["sha256"]==PARENT==r.sha(parent[1]),"Expected Relay preview")
    camp = camp_podorui.build(parent)
    chunks = [chunk for module in MODULES for chunk in module.edits(camp[1])]
    return roster.combine(camp,chunks,lineage="harbor_parent",
                          replacements={**creation_profile.REPLACEMENTS,**tech_list.REPLACEMENTS})


def control(parent,trial,module):
    check(module in MODULES,"Unknown Harbor component")
    chunks = module.edits(parent[1])
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    before = [(pos,parent[1][pos:pos+len(data)]) for pos,data in chunks]
    image = relocation.apply(trial[1],before,end)[0]
    check(relocation.apply(image,chunks,end)[0]==trial[1],"Harbor control drift")
    return image
