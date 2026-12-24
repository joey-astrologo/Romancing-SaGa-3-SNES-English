"""Compose Cedar on the verified Grove image and prepare reversible comparisons."""
from . import battle_cedar, camp_cedar, creation_cedar, grove_build, target_cedar
from . import regression as r, relocation, roster
from .remaster import check

GROVE = "942a4ab557bc0160935f057bf61a65001eb24cf49d0ed737d73396ee7039cb20"
MODULES = (creation_cedar,battle_cedar,target_cedar)


def build(parent=None):
    parent = parent or grove_build.build()
    check(r.sha(parent[1])==GROVE,"Expected Grove")
    camp = camp_cedar.build(parent)
    chunks = [chunk for module in MODULES for chunk in module.edits(camp[1])]
    guards = {a:h for module in MODULES for a,h in module.REPLACEMENTS.items()}
    return roster.combine(camp,chunks,lineage="cedar_menu_parent",replacements=guards)


def control(parent,trial,module):
    check(module in MODULES,"Unknown Cedar comparison")
    chunks = [(a,parent[1][a:a+len(data)]) for a,data in module.edits(parent[1])]
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    image = relocation.apply(trial[1],chunks,end)[0]
    check(module.apply(image)==trial[1],"Cedar control drift")
    return image
