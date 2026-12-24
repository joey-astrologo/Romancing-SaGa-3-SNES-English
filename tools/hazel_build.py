"""Compose the Thomas branch and the equipment LP adjustment on Alder."""
from . import alder_build, brook_storage, camp_hazel, digits_hazel, profile_guard, regression as r, roster, storage
from .remaster import check


def build(parent=None):
    parent=parent or alder_build.build()
    check(r.sha(parent[1])==brook_storage.ALDER,"Expected Alder")
    camp=camp_hazel.build(parent)
    trial=roster.combine(camp,digits_hazel.edits(camp[1]),lineage="hazel_lp_parent",
                         replacements=digits_hazel.REPLACEMENTS)
    for start,end in storage.BATTLE_TABLES:
        check(trial[1][start:end]==parent[1][start:end],"Changed battle table")
    profile_guard.sources(trial[1])
    return trial
