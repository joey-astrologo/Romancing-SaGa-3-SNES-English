"""Compose the nested camp replies, corrected victory amounts and compact Tech."""
from . import brook_storage, camp_rowan, digits_rowan, hazel_build, profile_guard
from . import regression as r, reward_rowan, roster, storage, wallet_english
from .remaster import check


def build(parent=None):
    parent=parent or hazel_build.build()
    check(r.sha(parent[1])==brook_storage.HAZEL,"Expected Hazel")
    trial=camp_rowan.build(parent)
    for module,component in ((reward_rowan,"reward"),(wallet_english,"wallet"),(digits_rowan,"tech")):
        trial=roster.combine(trial,module.edits(trial[1]),lineage=f"rowan_{component}_parent",
                             replacements=module.REPLACEMENTS)
    for start,end in storage.BATTLE_TABLES:
        check(trial[1][start:end]==parent[1][start:end],"Changed battle table")
    profile_guard.sources(trial[1])
    from . import rowan_rescue, sprite_streams
    result=rowan_rescue.build(trial)
    sprite_streams.audit(result[0],result[1])
    from . import rowan_tables, rowan_crowns, rowan_audit
    result=rowan_tables.build(result)
    trial=roster.combine(result,rowan_crowns.edits(result[1]),lineage="rowan_crowns_parent",
                          replacements=rowan_crowns.REPLACEMENTS)
    rowan_audit.audit(trial[1])
    return trial
