"""Compose the Roster preview from Names and audit every byte against Rev 1."""
from . import camp_loanne, latest, party_names, player_names, regression as r, relocation
from . import save_labels, technique_help
from .remaster import check


def combine(parent,chunks,*,lineage="roster_parent",replacements=None):
    rom,image,report,*rest = parent
    check(r.sha(image)==report["sha256"],"Wrong parent image")
    # Some entry points replace existing calls. Only whole, independently
    # guarded call sites may override a prior span. Reject partial overlap.
    spans = {int(t["offset"],16):t["size"] for t in report["spans"]
             if int(t["offset"],16)!=relocation.HEADER}
    end = int(report["events"]["401"]["end"],16)-relocation.BUS
    result,delta = relocation.apply(image,chunks,end)
    expected = dict(replacements or {})
    for pos,data in chunks:
        if pos in expected:
            check(spans.get(pos)==len(data) and r.sha(image[pos:pos+len(data)])==expected.pop(pos),
                  "Changed replacement span")
        elif pos in spans:
            check(len(data)==spans[pos] and len(data)<=4,"Unsafe replacement")
        spans[pos] = len(data)
    check(not expected,"Missing guarded replacement")
    final = [(k,result[k:k+size]) for k,size in spans.items()]
    full = relocation.audit_spans(rom,result,final,end)
    updated = dict(report)
    updated[lineage] = r.sha(image)
    for key in ("sha256","checksum","changed_bytes","spans"):
        updated[key] = full[key]
    patch = latest.ips(result,updated["spans"])
    check(latest.apply(rom,patch)==result and r.sha(result)==delta["sha256"],"IPS verification failed")
    updated["ips"] = r.sha(patch)
    return rom,result,updated,*rest


def build(parent=None):
    parent = parent or player_names.build()
    check(parent[2]["sha256"]==party_names.BASE,"Expected Names preview")
    camp = camp_loanne.build(parent)
    image = camp[1]
    chunks = party_names.edits(image)+technique_help.edits(image)+save_labels.edits(image)
    return combine(camp,chunks)


def controls(parent,trial):
    """Remove only party or technique hooks. Preserve the other new fields."""
    def revert(edits):
        return relocation.apply(trial[1],edits,int(trial[2]["events"]["401"]["end"],16)-relocation.BUS)[0]

    party = revert([(pos,parent[1][pos:pos+3]) for pos in party_names.HOOKS])
    skills = revert([(pos,parent[1][pos:pos+len(data)])
                     for pos,data in technique_help.edits(parent[1])])
    check(technique_help.apply(skills)==trial[1],"Technique control drift")
    return party,skills
