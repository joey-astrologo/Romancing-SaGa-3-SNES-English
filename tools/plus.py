"""Compose the 52-event preview with verified battle lettering and inventory names."""
from contextlib import closing
import sqlite3

from . import inventory_english as inv, latest, multibank, popup_english as popup
from . import regression as r, relocation, storage
from .remaster import check

# Physical allocations watched (with all HiROM aliases) by compatibility.lua.
ITEM_STORAGE = ((0x4CF60,0x50000),(0x5FA00,0x5FA8F),(0x5FB00,0x60000),(0x2EE000,0x2F0000))


def plan(rom, dialogue, audit, items, *, expanded=False):
    check(r.sha(dialogue)==audit["sha256"],"Dialogue preview changed")
    edits = []
    for span in audit["spans"]:
        start = int(span["offset"],16)
        if start!=relocation.HEADER:
            edits.append((start,dialogue[start:start+span["size"]]))
    if expanded:
        from . import popup_status
        battle = popup_status.build(rom)
        for pos,size,_ in popup_status.RECORDS:
            edits.append((pos,battle[pos:pos+size]))
    else:
        battle = popup.build(rom)
    edits.append((popup.START,battle[popup.START:popup.END]))
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        free = storage.runs(rom,storage.reserved(db,rom,audit),minimum=16)
    for pos,data in items:
        if pos!=inv.CALL:
            check(any(a<=pos and pos+len(data)<=b for a,b in free),
                  f"Reserved inventory storage at {pos:06X}")
            check(any(a<=pos and pos+len(data)<=b for a,b in ITEM_STORAGE),
                  f"Unobserved inventory storage at {pos:06X}")
        edits.append((pos,data))
    return edits


def build(*,expanded=False):
    rom,dialogue,audit,*rest = multibank.build()
    labels = inv.reviewed_names(rom) if expanded else inv.candidates(rom)
    items = inv.edits(rom,labels,reviewed=expanded)
    edits = plan(rom,dialogue,audit,items,expanded=expanded)
    end = int(audit["events"]["401"]["end"],16)-multibank.BUS
    image,delta = relocation.apply(rom,edits,end)
    report = dict(audit,dialogue=audit["sha256"],inventory=inv.storage(labels),expanded=expanded)
    for key in ("sha256","checksum","spans","changed_bytes"):
        report[key] = delta[key]
    patch = latest.ips(image,report["spans"])
    check(latest.apply(rom,patch)==image,"Combined IPS failed round trip")
    report["ips"] = r.sha(patch)
    return rom,image,report,*rest
