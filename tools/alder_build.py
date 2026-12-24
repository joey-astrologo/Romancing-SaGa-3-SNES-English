"""Compose the next camp, skill and status trials on the checked Spruce image."""
from . import brook_storage, camp_alder, digits_alder, gain_alder, regression as r
from . import roster, spruce_build, storage
from .remaster import check


def before_hp(parent):
    check(r.sha(parent[1])==brook_storage.SPRUCE,"Expected Spruce")
    camp=camp_alder.build(parent)
    return roster.combine(camp,gain_alder.edits(camp[1]),lineage="alder_battle_parent",
                          replacements=gain_alder.REPLACEMENTS)


def build(parent=None):
    parent=parent or spruce_build.build()
    base=before_hp(parent)
    trial=roster.combine(base,digits_alder.edits(base[1]),lineage="alder_hp_parent",
                         replacements=digits_alder.REPLACEMENTS)
    for a,b in storage.BATTLE_TABLES:
        check(trial[1][a:b]==parent[1][a:b],"Changed battle table")
    return trial
