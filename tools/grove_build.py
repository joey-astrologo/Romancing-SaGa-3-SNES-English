"""Combine Grove with an independent comparison cartridge for each component."""
from . import battle_grove, brook_build, camp_grove, creation_grove, target_grove
from . import regression as r, relocation, roster
from .remaster import check

BROOK = "5ed604ec14a02613131edd0c43db96e622522acb6d91c7b19f13bade1409e2c9"
MODULES = (creation_grove,battle_grove,target_grove)


def build(parent=None):
    parent = parent or brook_build.build()
    check(r.sha(parent[1])==BROOK,"Expected Brook")
    camp = camp_grove.build(parent)
    chunks = [edit for module in MODULES for edit in module.edits(camp[1])]
    guards = {p:h for module in MODULES for p,h in module.REPLACEMENTS.items()}
    return roster.combine(camp,chunks,lineage="grove_menu_parent",replacements=guards)


def control(parent,trial,module):
    check(module in MODULES,"Unknown Grove comparison")
    chunks = [(a,parent[1][a:a+len(data)]) for a,data in module.edits(parent[1])]
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    image = relocation.apply(trial[1],chunks,end)[0]
    check(module.apply(image)==trial[1],"Grove control drift")
    return image
