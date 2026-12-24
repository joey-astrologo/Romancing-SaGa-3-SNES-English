"""Compose Julian's camp question, forest actors and party stat increases."""
from . import brook_storage, camp_spruce, digits_spruce, enemy_spruce, gain_spruce, linden_build
from . import regression as r, roster, storage
from .remaster import check


def before_ages(parent=None):
    parent=parent or linden_build.build()
    check(r.sha(parent[1])==brook_storage.LINDEN,"Expected Linden")
    camp=camp_spruce.build(parent)
    chunks=enemy_spruce.edits(camp[1])+gain_spruce.edits(camp[1])
    trial=roster.combine(camp,chunks,lineage="spruce_battle_parent",
                         replacements={**enemy_spruce.REPLACEMENTS,**gain_spruce.REPLACEMENTS})
    for a,b in storage.BATTLE_TABLES:
        check(trial[1][a:b]==parent[1][a:b],"Changed battle table")
    return trial

def build(parent=None):
    prior=before_ages(parent)
    return roster.combine(prior,digits_spruce.edits(prior[1]),lineage="spruce_age_parent",
                          replacements=digits_spruce.REPLACEMENTS)
