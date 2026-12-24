"""Offline interpreter and drawing work for the compiled dialogue candidates."""
from collections import Counter
from contextlib import closing
import json
import sqlite3

from . import batch, regression as r, relocation, selector, sfc, window_batch, windows
from .remaster import check


def validate_layout(events,starts,reserved=()):
    """Check placements in ROM file offsets. Return half-open CPU text intervals.

    Reserve tables, engine code and other occupied regions explicitly. This checks
    address arithmetic and overlap only. It does not infer that FF runs are free.
    """
    copies = {k:e for k,e in events.items() if "copy" in e}
    check(copies and set(starts)==set(copies),"Expected exactly one start for each copy")
    reserved = tuple(reserved)
    check(all(0<=a<b<=0x400000 for a,b in reserved),"Invalid reserved region")
    intervals = []
    regions = []
    for key,event in copies.items():
        base = starts[key]
        blob = bytes.fromhex(event["copy"])
        end = base+len(blob)
        check(0<=base<end<0x400000 and base>>16==end>>16,
              f"{key} crosses a bank or wraps its exclusive end")
        check(all(end<=left or right<=base for left,right in reserved),f"{key} overlaps a reserved region")
        regions.append((base,end))
        previous = 0
        for item in event["passages"]:
            if "payload" not in item:
                continue
            data = bytes.fromhex(item["payload"])
            first = item["relative"]
            stop = first+len(data)
            check(previous<=first<stop<len(blob) and data==blob[first:stop] and blob[stop] in (0x2B,0x2C),
                  f"Invalid text bounds for {key}")
            # The hook compares the post-fetch pointer, one past the marker.
            address = relocation.BUS+base
            check((address+stop+1)>>16==address>>16,"Wrapped post-fetch cursor")
            intervals.append((address+first+1,address+stop+1,key,item["line"]))
            previous = stop
    regions.sort()
    check(all(a[1]<=b[0] for a,b in zip(regions,regions[1:])),"Overlapping scripts")
    return sorted(intervals)


def validate_markers(events,starts,pools,data):
    """Compare every bit with the marker PCs decoded independently from the text."""
    # Bank order, offsets and length are part of asm/markers.asm.
    check(tuple(pools)==(0x216000,0x2D6000,0x2F6000) and len(data)==3072,
          "Wrong marker bank order or bitmap size")
    spans = validate_layout(events,starts)
    expected = set()
    for key,pos in starts.items():
        blob = bytes.fromhex(events[key]["copy"])
        check(any(base<=pos and pos+len(blob)<=base+8192 for base in pools),
              f"Script {key} outside the dispatcher's address range")
    for first,stop,key,_ in spans:
        pos = first-relocation.BUS-starts[key]-1
        data_bytes = bytes.fromhex(events[key]["copy"])[pos:pos+stop-first]
        for offset,_,_ in draws(data_bytes)[0]:
            expected.add(first+offset-1)
    counts = {}
    for index,base in enumerate(pools):
        count = 0
        for n in range(8192):
            address = relocation.BUS+base+n
            marked = bool(data[index*1024+n//8] & (1<<(n%8)))
            check(marked==(address in expected),f"Marker mismatch at {address:06X}")
            count += int(marked)
        counts[f"{address>>16:02X}"] = count
    return counts


def draws(data):
    """Read the actual payload. Count repeated split letters and the renderer's shifts."""
    out = []
    pos = breaks = padding = 0
    while pos<len(data):
        marker = data[pos]
        if marker==0x4E:
            check(data[pos:pos+3]==b"\x4e\x01\x50","Invalid timing skip")
            padding += 1
            pos += 3
            continue
        check(not padding,"Nonterminal timing padding")
        if marker==0x24:
            breaks += 1
            pos += 1
            continue
        check(0x50<=marker<=0x5F,"Invalid block marker")
        offset = pos
        pos += 1
        x = 0x50-marker
        shifts = 0
        while pos<len(data) and data[pos]>=128:
            glyph = data[pos]-128
            check(glyph<len(batch.WIDTHS) and x<16,"Invalid mask or position")
            shifts += abs(x)*16  # Both mask planes shift once per iteration per scanline.
            x += batch.WIDTHS[glyph]
            pos += 1
        check(pos>offset+1,"Empty block")
        out.append((offset,pos-offset-1,shifts))
    check(out,"No English blocks")
    return out,breaks,padding


def tail(data,pos):
    """Return (timer operand, controller pause) and require an immediate close."""
    timer = 0
    if data[pos:pos+1]==b"\x2b":
        check(pos+1<len(data) and data[pos+1]>0,"Missing or unsupported timer")
        timer = data[pos+1]
        pos += 2
    pause = data[pos:pos+1]==b"\x2c"
    pos += int(pause)
    check((timer or pause) and data[pos:pos+1]==b"\x2a","Changed dialogue exit")
    return timer,pause


def measure(rom,ops,blob,item):
    line = item["line"]
    start,stop = (int(item[k],16) for k in ("offset","stop"))
    pos = item["relative"]
    data = bytes.fromhex(item["payload"])
    check(start in ops and stop in ops and start<stop and blob[pos:pos+len(data)]==data,
          f"Stale text on line {line}")
    source = [op for pc,op in ops.items() if start<=pc<stop]
    check(all(op.glyph or op.code==0x24 for op in source),"Unexpected source command")
    blocks,breaks,padding = draws(data)
    original = len(source)
    steps = len(blocks)+breaks+padding
    extra = steps-original
    check(padding==item["padding"] and max(0,steps-padding-original)==item.get("extra",0),
          f"Changed drawing count on line {line}")
    jp,button = tail(rom,stop)
    en,actual = tail(blob,pos+len(data))
    check(button==actual and en==item.get("wait",jp),f"Changed wait on line {line}")
    delta = extra+2*(en-jp)
    if jp!=en:
        check(not button and stop in window_batch.TIMED and window_batch.TIMED[stop]==item.get("extra")
              and jp==32 and 0<en<jp and padding==item["extra"]%2,"Unreviewed timer change")
    else:
        check(extra==item.get("extra",0),"Unexpected padding")
    check(delta==0 or (not jp and button and delta>0),f"Changed timed close on line {line}")
    return dict(line=line,original=original,steps=steps,blocks=len(blocks),breaks=breaks,padding=padding,
                masks=sum(n for _,n,_ in blocks),shifts=sum(s for _,_,s in blocks),
                peak_masks=max(n for _,n,_ in blocks),peak_shifts=max(s for _,_,s in blocks),
                jp_wait=jp,en_wait=en,button=button,delta=delta,implicit=item["implicit"],
                after_call=item.get("after_call",False))


def audit(rom,events):
    """Measure one visit per passage. No prediction of elapsed frames or CPU cycles."""
    bounds = {f"{n:03X}":(a,b) for n,_,a,b in sfc.event_ranges(rom)}
    copies = {k:e for k,e in events.items() if "copy" in e}
    lines = []
    sizes = {}
    links = []
    for key,event in copies.items():
        ops = windows.decode(rom,*bounds[key])
        blob = bytes.fromhex(event["copy"])
        sizes[key] = len(blob)
        for op in ops.values():
            targets = [(n,"jump") for _,n in op.grant_jumps]
            if op.code in (windows.CALL,windows.DEST,0x32):
                targets.append((op.args[0],"call" if op.code==windows.CALL else "jump"))
            for n,kind in targets:
                target = f"{n:03X}"
                if target in copies:
                    links.append(dict(source=key,pc=f"{op.pc:06X}",kind=kind,target=target))
        for item in event["passages"]:
            if "payload" in item:
                lines.append(dict(event=key,**measure(rom,ops,blob,item)))
    fields = ("original","steps","blocks","breaks","padding","masks","shifts","implicit","after_call")
    totals = {name:sum(p[name] for p in lines) for name in fields}
    totals.update(events=len(copies),passages=len(lines),script_bytes=sum(sizes.values()),
                  selector_bytes=selector.ROW.size*len(copies),span_bytes=4*len(lines))
    counts = Counter("timed + input" if p["jp_wait"] and p["button"] else
                     "timed" if p["jp_wait"] else "input" for p in lines)
    check(len({line["line"] for line in lines})==len(lines),"Duplicate Steam line")
    return dict(totals=totals,exits=dict(counts),links=links,sizes=sizes,passages=lines)


def main():
    rom = r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        events = window_batch.scan(db,rom)["events"]
    report = audit(rom,events)
    (r.WORK/"dialogue-timing.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report["totals"],report["exits"])


if __name__=="__main__":
    main()
