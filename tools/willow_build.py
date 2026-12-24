"""Compose the Willow camp scene and battle panels on the verified Maple image."""
from . import action_willow, camp_willow, enemy_willow, maple_build, regression as r
from . import relocation, reward_willow, roster
from .remaster import check

MODULES = (enemy_willow,action_willow,reward_willow)


def build(parent=None):
    parent=parent or maple_build.build()
    check(r.sha(parent[1])==maple_build.MAPLE,"Expected the verified Maple parent")
    camp=camp_willow.build(parent)
    edits=[chunk for module in MODULES for chunk in module.edits(camp[1])]
    guards={pos:digest for module in MODULES for pos,digest in module.REPLACEMENTS.items()}
    return roster.combine(camp,edits,lineage="willow_battle_parent",replacements=guards)


def rebase(parent,trial,control):
    """Port only the known Maple comparison spans to the new cartridge."""
    base=parent[1]
    changes=[]
    for span in parent[2]["spans"]:
        pos=int(span["offset"],16)
        end=pos+span["size"]
        if pos==relocation.HEADER or base[pos:end]==control[pos:end]:
            continue
        check(base[pos:end]==trial[1][pos:end],"Willow overlaps an earlier comparison")
        changes.append((pos,control[pos:end]))
    limit=int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    check(changes and relocation.apply(base,changes,limit)[0]==control,"Incomplete comparison spans")
    return relocation.apply(trial[1],changes,limit)[0]
