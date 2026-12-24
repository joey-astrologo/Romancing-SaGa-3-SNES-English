"""Compose the Brook preview and produce isolated, reversible controls."""
from . import battle_brook, brook_storage, camp_brook, creation_brook
from . import regression as r, relocation, roster, vale_build
from .remaster import check

MODULES = (creation_brook,battle_brook)


def build(parent=None):
    parent = parent or vale_build.build()
    check(r.sha(parent[1])==brook_storage.VALE,"Expected Vale preview")
    camp = camp_brook.build(parent)
    edits = [chunk for module in MODULES for chunk in module.edits(camp[1])]
    guards = {p:h for module in MODULES for p,h in module.REPLACEMENTS.items()}
    return roster.combine(camp,edits,lineage="brook_menu_parent",replacements=guards)


def control(parent,trial,module):
    check(module in MODULES,"Unknown Brook component")
    chunks = [(pos,parent[1][pos:pos+len(blob)]) for pos,blob in module.edits(parent[1])]
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    image = relocation.apply(trial[1],chunks,end)[0]
    check(module.apply(image)==trial[1],"Changed Brook control")
    return image
