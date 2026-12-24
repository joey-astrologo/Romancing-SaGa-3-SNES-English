"""Apply the Aspen camp and battle edits to the verified Birch image."""
from . import aspen_hp, birch_build, brook_storage, camp_aspen, regression as r, reward_aspen, roster, storage
from .remaster import check


def build(parent=None):
    parent=parent or birch_build.build()
    check(r.sha(parent[1])==brook_storage.BIRCH,"Expected Birch")
    camp=camp_aspen.build(parent)
    edits=reward_aspen.edits(camp[1])+aspen_hp.edits(camp[1])
    trial=roster.combine(camp,edits,lineage="aspen_battle_parent",replacements=reward_aspen.REPLACEMENTS)
    for a,b in storage.BATTLE_TABLES:
        check(trial[1][a:b]==parent[1][a:b],"Changed battle table terminator")
    return trial
