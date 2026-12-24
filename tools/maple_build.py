"""Compose Maple on the verified Cedar image and prepare reversible comparisons."""
from . import battle_maple, camp_maple, creation_maple, cedar_build, party_maple
from . import regression as r, relocation, roster
from .remaster import check

CEDAR = "42d6ff46c06e8547ed7eca6fe160a62b5d26240d655e9cc1d2711ba044a53a1c"
MODULES = (creation_maple,party_maple,battle_maple)


def build(parent=None):
    parent = parent or cedar_build.build()
    check(r.sha(parent[1])==CEDAR,"Expected Cedar")
    camp = camp_maple.build(parent)
    chunks = [chunk for module in MODULES for chunk in module.edits(camp[1])]
    guards = {a:h for module in MODULES for a,h in module.REPLACEMENTS.items()}
    return roster.combine(camp,chunks,lineage="maple_menu_parent",replacements=guards)


def control(parent,trial,module):
    check(module in MODULES,"Unknown Maple comparison")
    chunks = [(a,parent[1][a:a+len(data)]) for a,data in module.edits(parent[1])]
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    image = relocation.apply(trial[1],chunks,end)[0]
    check(module.apply(image)==trial[1],"Maple control drift")
    return image

MAPLE = "86cefa13efda90d73b52b30c7e6d7c2a11bcb002aa126578588546c4d9ef9b55"
