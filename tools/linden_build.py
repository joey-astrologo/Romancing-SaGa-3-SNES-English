"""Add the supplies exchange, forest action panels and solo skill increases."""
from . import action_linden, aspen_build, brook_storage, camp_linden, gain_linden
from . import regression as r, roster, storage
from .remaster import check


def build(parent=None):
    parent=parent or aspen_build.build()
    check(r.sha(parent[1])==brook_storage.ASPEN,"Expected Aspen")
    camp=camp_linden.build(parent)
    edits=action_linden.edits(camp[1])+gain_linden.edits(camp[1])
    trial=roster.combine(camp,edits,lineage="linden_battle_parent")
    for a,b in storage.BATTLE_TABLES:
        check(trial[1][a:b]==parent[1][a:b],"Changed battle table terminator")
    return trial
