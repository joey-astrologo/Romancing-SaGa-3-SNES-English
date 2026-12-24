"""Build the Birch preview from verified Willow inputs."""
from . import action_birch, brook_storage, camp_birch, regression as r
from . import reward_birch, roster, willow_build
from .remaster import check


def build(parent=None):
    parent=parent or willow_build.build()
    check(r.sha(parent[1])==brook_storage.WILLOW,"Expected Willow")
    camp=camp_birch.build(parent)
    edits=action_birch.edits(camp[1])+reward_birch.edits(camp[1])
    return roster.combine(camp,edits,lineage="birch_battle_parent",replacements=reward_birch.REPLACEMENTS)
