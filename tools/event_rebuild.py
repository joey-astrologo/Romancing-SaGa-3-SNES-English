"""Reinsert the three Japanese event banks from structured instructions and held records."""
from collections import Counter
from copy import deepcopy
import json
import struct

from . import event_extended, event_menu_context as menus, event_overlaps, event_rows, event_tail, event_widths, regression as r, sfc, windows
from .remaster import check

SLOTS=1024
TABLE=2*SLOTS


def supplemental(rom):
    return {**event_widths.forms(rom),**event_extended.forms(rom)}


def extract(rom,*,extended=False):
    check(r.sha(rom)==sfc.SHA256,"Expected Japanese Rev 1")
    bounds={n:(a,b) for n,_,a,b in sfc.event_ranges(rom)}
    forms=supplemental(rom) if extended else {}
    gates=event_extended.GATES if extended else ()
    reader=windows.Program(rom,bounds,extra_forms=forms,extra_gates=gates)
    helpers=(event_rows,event_tail,menus)
    limits={**event_rows.VARIABLE_ROWS,**event_tail.VARIABLE_ROWS}
    records=[]
    for number,(start,end) in bounds.items():
        entry=dict(id=f"{number:03X}",start=start,length=end-start)
        if start==end:
            entry["empty"]=True
        else:
            try:
                if extended and number in event_overlaps.EVENT_IDS:
                    ops,entry["alternate_edges"]=event_overlaps.decode(
                        rom,number,bounds,extra_forms=forms,extra_gates=gates)
                elif extended and number in event_overlaps.LOOPS:
                    ops,entry["loop"]=event_overlaps.loop(
                        rom,number,bounds,extra_forms=forms,extra_gates=gates)
                elif extended and any(number in helper.EVENT_IDS for helper in helpers):
                    helper=next(h for h in helpers if number in h.EVENT_IDS)
                    ops=helper.decode(rom,number,bounds,extra_forms=forms,extra_gates=gates)
                else:
                    ops=reader.event(number)
                    if extended:
                        ops=menus.classify_gated(ops)
            except ValueError as exc:
                if extended:
                    raise
                entry.update(held=rom[start:end].hex(),reason=str(exc))
            else:
                if extended and number in limits:
                    entry["row_limits"]=list(limits[number])
                if extended and number in event_tail.METADATA:
                    entry["context"]=deepcopy(event_tail.METADATA[number])
                entry["ops"]=[[op.code,list(op.args),op.options] for op in ops.values()]
        records.append(entry)
    return records


def encode(record,formats=None):
    forms={name for name in ("ops","held","empty") if name in record}
    check(len(forms)==1,"Missing or ambiguous event encoding")
    if "held" in forms:
        check(record.get("reason") and record["length"]>0,"Missing review reason")
        return bytes.fromhex(record["held"])
    if "empty" in forms:
        check(record["empty"] is True and record["length"]==0,"Changed empty event")
        return b""
    check(record["ops"] and record["length"]>0,"Missing event instructions")
    result=bytearray()
    for code,arguments,count in record["ops"]:
        if code==0x30:
            check(count==len(arguments)>0,"Wrong queued action count")
        elif code==0x2f:
            check(count>0,"Missing menu choices")
        else:
            check(count==0,"Unexpected choice metadata")
        op=windows.Op(record["start"]+len(result),code,tuple(arguments),count,
                      extra_format=(formats or {}).get(code))
        result.extend(op.encode())
    return bytes(result)


def reinsert(rom,records,*,extended=False):
    check(r.sha(rom)==sfc.SHA256 and len(records)==len(sfc.BANKS)*SLOTS,"Wrong cartridge or event count")
    formats=supplemental(rom) if extended else {}
    image=bytearray(rom)
    total=Counter()
    held={}
    total["held_bytes"]=0
    banks=[]
    for i,bank in enumerate(sfc.BANKS):
        pointers=bytearray()
        data=bytearray()
        for slot in range(SLOTS):
            number=i*SLOTS+slot
            entry=records[number]
            key=f"{number:03X}"
            check(entry["id"]==key and entry["start"]==bank+TABLE+len(data),"Moved event "+key)
            block=encode(entry,formats)
            check(len(block)==entry["length"],"Changed event length "+key)
            data.extend(block)
            check(len(data)<65536-TABLE,"Event bank overflow")
            pointers.extend(struct.pack("<H",len(data)))
            if "held" in entry:
                held[key]=entry["reason"]
                total["held_bytes"]+=len(block)
            elif "ops" in entry:
                total["decoded"]+=1
                total["instructions"]+=len(entry["ops"])
                total["decoded_bytes"]+=len(block)
            else:
                total["empty"]+=1
        check(len(pointers)==TABLE and len(data)==struct.unpack_from("<H",rom,bank+TABLE-2)[0],
              "Incomplete bank")
        image[bank:bank+TABLE+len(data)]=pointers+data
        banks.append(dict(bank=f"{bank+0xc00000:06X}",pointers=SLOTS,bytes=len(data)))
    check(image==rom,"Rebuilt Japanese cartridge differs from Rev 1")
    # The distinction between calls and jumps, and the length of a choice
    # table, are contextual. A different instruction can encode to the same bytes.
    check(extract(image,extended=extended)==records,"Rebuilt event metadata changed")
    loops={item["id"]:item["loop"] for item in records if "loop" in item}
    limits={item["id"]:item["row_limits"] for item in records if "row_limits" in item}
    edges={item["id"]:item["alternate_edges"] for item in records if "alternate_edges" in item}
    return bytes(image),dict(sha256=r.sha(image),banks=banks,held=held,unresolved_loops=loops,
                             row_limits=limits,alternate_edges=edges,**total)


def run(root):
    original=r.rom_bytes()
    records=extract(original,extended=True)
    root.mkdir(exist_ok=True)
    source=root/"records.json"
    source.write_text(json.dumps(records,separators=(",",":"))+"\n")
    _,report=reinsert(original,json.loads(source.read_text()),extended=True)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    report=run(r.WORK/"japanese-rebuild")
    print({**report,"held":len(report["held"])})
