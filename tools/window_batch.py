"""Compile standalone dialogue into local event copies using decoded window sizes."""
from collections import Counter, defaultdict
from contextlib import closing
import json
import sqlite3

from . import batch, regression as r, sfc, windows
from .remaster import check


def compile_line(tokens,window,draws,*,extend=False):
    """Use the SFC block wrap. Spending a spare dispatch must not draw a tile."""
    width,height = window.width,window.height
    result = batch.layout(tokens,width,height)
    if "issue" in result:
        return result
    pages = result["pages"]
    if len(pages)!=1:
        return dict(issue="multiple pages")
    data = bytearray()
    ticks = 0
    for i,line in enumerate(pages[0]):
        if line is None:
            return dict(issue="blank row")
        row = bytes.fromhex(line["encoded"])
        _,count = batch.decode(row)
        data.extend(row)
        ticks += count
        if i+1<len(pages[0]) and count<width:
            data.append(0x24)
            ticks += 1
        if i+1==height and count==width:
            return dict(issue="would scroll")
    if ticks>draws:
        if not extend:
            return dict(issue="extra dispatches",extra=ticks-draws)
        return dict(rows=pages[0],padding=0,extra=ticks-draws,payload=data.hex())
    data.extend(bytes.fromhex("4E 01 50")*(draws-ticks))
    return dict(rows=pages[0],padding=draws-ticks,payload=data.hex())


def passage(rom,ops,states,record,ja,en,*,exact_timing=False):
    start = int(record["offset"],16)
    limit = start+record["size"]
    end = ops[max(ops)].end
    if start not in ops or (limit!=end and limit not in ops):
        return dict(issue="split instruction")
    group = [op for pc,op in ops.items() if start<=pc<limit]
    if not group or not all(op.speech for op in group) or rom[start:limit]!=ja:
        return dict(issue="source mismatch")
    options = states[start]
    if not options or any(w is None for _,w in options):
        return dict(issue="no active window")
    dims = {(slot,w.width,w.height) for slot,w in options}
    if len(dims)!=1:
        return dict(issue="ambiguous window")
    slot,width,height = dims.pop()
    result = dict(slot=slot,width=width,height=height)
    if len(options)==1:
        win = next(iter(options))[1]
        if not win.variable:
            result["cursor"] = [win.col,win.row]
            result["scrolls"] = win.scrolls
            result["implicit"] = win.auto
    if record["issues"]:
        return dict(result,issue="source review",reasons=record["issues"])
    if result.get("cursor")!=[0,0] or result["scrolls"]:
        return dict(result,issue="continuation or variable cursor")
    # Compile whole, isolated windows only. Never change an existing menu,
    # internal branch destination, nested name or continuation.
    if any(op.code==0x26 for op in ops.values()):
        return dict(result,issue="choice event")
    if any(start<dest<limit for op in ops.values() if op.code in (*windows.GATES,0x42,0x4E)
           for dest in op.successors()):
        return dict(result,issue="branch enters speech")
    if any(i.code in windows.SUBSTITUTIONS for i in group):
        return dict(result,issue="substitution")
    pause = group[-1].code==0x2C
    if (any(i.code==0x2C for i in group[:-1]) or
        en.count("*pause")!=int(pause) or (pause and en[-1]!="*pause")):
        return dict(result,issue="pause layout")
    # A replacement must have its own close after the original wait or pause.
    tail = limit
    while tail in ops and ops[tail].code in (0x2B,0x2C):
        tail = ops[tail].end
    if tail not in ops or ops[tail].code!=0x2A:
        return dict(result,issue="shared window or exit")
    at = group[-1].pc if pause else limit
    if any((w and w.scrolls) for _,w in states[at]):
        return dict(result,issue="Japanese scroll")
    if en and en[-1]=="*newline":
        return dict(result,issue="trailing newline")
    compiled = compile_line(en,win,len(group)-int(pause),extend=not exact_timing)
    if "extra" in compiled and "payload" in compiled:
        extra = compiled["extra"]
        if rom[at:tail]==b"\x2b\x20" and at in TIMED and extra==TIMED[at]:
            # A wait unit is two frames. A one-frame skip rounds an odd
            # number of extra draws up without advancing the window cursor.
            compiled["padding"] = extra%2
            compiled["payload"] += "4e0150"*compiled["padding"]
            compiled["wait"] = 32-(extra+1)//2
        elif rom[at:tail]!=b"\x2c":
            return dict(result,issue="unreviewed timing",extra=extra,stop=f"{at:06X}")
    return dict(result,**compiled,stop=f"{at:06X}")


# Only these three reviewed waits may trade display time for drawing time.
# Keys are the Japanese wait PCs, values are additional print steps.
TIMED = {0x3B36A9:2,0x3C1709:5,0x3CB51E:12}


def assemble(rom,ops,items):
    """Relink forward skips, changing only the text and reviewed wait operands."""
    start,stop = min(ops),ops[max(ops)].end
    changes = {int(i["offset"],16):(int(i["stop"],16),bytes.fromhex(i["payload"])) for i in items}
    check(rom[start:stop]==b"".join(op.encode() for op in ops.values()),"Stale event")
    check(len(changes)==len(items),"Duplicate replacement")
    waits = {}
    for item in items:
        pc = int(item["stop"],16)
        if "extra" in item:
            check("wait" in item or rom[pc:pc+2]==b"\x2c\x2a","Missing timed wait adjustment")
        if "wait" not in item:
            continue
        extra = TIMED.get(pc)
        check(extra and pc in ops and ops[pc].code==0x2B and item.get("extra")==extra and item.get("padding")==extra%2
              and item["wait"]==32-(extra+1)//2 and rom[pc:pc+3]==b"\x2b\x20\x2a"
              and not any(pc in op.successors() for op in ops.values()
                          if op.code in (*windows.GATES,0x42,0x2F,0x4E)),"Unsafe timed wait")
        waits[pc] = item["wait"]
    last = start
    for pos,(limit,blob) in sorted(changes.items()):
        check(last<=pos<limit and pos in ops and (limit in ops or limit==stop) and blob,
              "Invalid or overlapping replacement")
        check(all(op.glyph or op.code==0x24 for pc,op in ops.items() if pos<=pc<limit),
              "Replacement would remove a control")
        last = limit

    def relocated(pc):
        return pc-start+sum(len(data)-(end-first) for first,(end,data) in changes.items() if end<=pc)
    data = bytearray()
    pc = start
    while pc<stop:
        check(len(data)==relocated(pc),"Bad event offsets")
        if pc in changes:
            limit,blob = changes[pc]
            check(pc<limit<=stop and blob,"Invalid replacement")
            data.extend(blob)
            pc = limit
            continue
        op = ops[pc]
        if op.code in (*windows.GATES,0x42,0x2F):
            # These entry offsets are implicit and cannot be relinked.
            for dest in op.successors():
                check(not any(a<dest<b for a,(b,_) in changes.items())
                      and relocated(dest)-relocated(op.end)==dest-op.end,"Changed fixed skip target")
                if dest in changes:
                    check(changes[dest][1][0]>=0x0C,"Inline text became an event ID")
        if pc in waits:
            data.extend((0x2B,waits[pc]))
        elif op.code==0x4E:
            dest, = op.successors()
            check(not any(a<dest<b for a,(b,_) in changes.items()),"Skip enters English text")
            distance = relocated(dest)-relocated(op.end)
            check(0<distance<=255,"Skip overflow")
            data.extend((op.code,distance))
        else:
            data.extend(op.encode())
        pc = op.end
    check(len(data)==relocated(stop)<=65535,"Invalid event size")
    for item in items:
        pos,limit = relocated(int(item["offset"],16)),relocated(int(item["stop"],16))
        check(data[pos:limit]==bytes.fromhex(item["payload"]),"Overlapping edits")
        item["relative"] = pos
    return bytes(data)


def entry_states(program,numbers):
    """Add known call and jump inputs to the four closed-window assumptions."""
    # The caller has already selected the window and run 25 for menu fragments.
    roots = set(numbers)|{windows.MENU_PARENTS[n] for n in numbers if n in windows.MENU_PARENTS}
    entries = {n:set() if n in windows.MENU_PARENTS else {windows.State(mode) for mode in range(4)}
               for n in roots}
    pending = set(entries)
    while pending:
        n = pending.pop()
        try:
            program.analyze(n,initial=entries[n])
        except ValueError:
            continue  # The reporting pass holds this entire event.
        for links in (program.entries,program.exits):
            for target,states in links.items():
                if target in entries and not states<=entries[target]:
                    entries[target].update(states)
                    pending.add(target)
    return entries


def scan(db,rom,*,exact_timing=False):
    """Compile window-safe candidates. Exact timing reproduces the older replay images."""
    bounds = {k:(s,e) for k,_,s,e in sfc.event_ranges(rom)}
    inv = sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    grouped = defaultdict(list)
    for record in batch.scan(db,rom)["records"]:
        grouped[int(record["event"],16)].append(record)
    events = {}
    program = windows.Program(rom,bounds)
    entries = entry_states(program,grouped)
    for number,records in grouped.items():
        key = f"{number:03X}"
        event = events[key] = dict(pilot=number in batch.PILOT,passages=[])
        try:
            if number in windows.MENU_PARENTS:
                event["menu_parent"] = f"{windows.MENU_PARENTS[number]:03X}"
            check(entries[number],"No verified menu entry")
            ops = program.event(number)
            states = program.analyze(number,initial=entries[number])
            event["open_entries"] = sum(any(s.windows) for s in entries[number])
            event["links"] = [dict(source=f"{source:03X}",pc=f"{pc:06X}",kind=kind,target=f"{target:03X}")
                              for source,pc,kind,target in sorted(program.edges)]
            event["callees"] = sorted(f"{e:03X}" for e in program.entries if e!=number)
        except ValueError as exc:
            event["issue"] = str(exc)
        for rec in records:
            item = {k:rec[k] for k in ("line","offset","size")}
            event["passages"].append(item)
            if "issue" in event:
                item["issue"] = "event review"
                continue
            ja,en = db.execute("SELECT ja_cells,en_cells FROM messages WHERE line=?",(rec["line"],)).fetchone()
            codes = [sfc.control(t) or inv.get(t) for t in sfc.symbols(json.loads(ja))]
            jp = b"".join(codes) if all(codes) else None
            decision = passage(rom,ops,states,rec,jp,sfc.symbols(json.loads(en)),exact_timing=exact_timing)
            if int(rec["offset"],16) in program.after_call and "payload" in decision:
                decision["after_call"] = True
            item.update(decision)
        if event["pilot"] or "issue" in event:
            continue
        edits = [item for item in event["passages"] if "payload" in item]
        if edits:
            try:
                event["copy"] = assemble(rom,ops,edits).hex()
            except ValueError as exc:
                event["assembly_issue"] = str(exc)
    items = [i for e in events.values() for i in e["passages"]]
    stats = dict(events=len(events),decoded=sum("issue" not in e for e in events.values()),
                 calling_events=sum(bool(e.get("callees")) for e in events.values()),
                 passages=len(items),sizes=Counter(f"{i['width']}x{i['height']}" for i in items if "width" in i),
                 outcomes=Counter(i.get("issue","encoded") for i in items),
                 after_call=sum(i.get("after_call",False) for e in events.values() if "copy" in e for i in e["passages"]),
                 longer=sum("extra" in i and "payload" in i for i in items),
                 retimed=sum("wait" in i for i in items),
                 copies=sum("copy" in e for e in events.values()),
                 outside_pilot=sum("payload" in i for e in events.values() if "copy" in e for i in e["passages"]))
    return dict(stats=stats,events=events)


def main():
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = scan(db,r.rom_bytes())
    (r.WORK/"window-batch.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(report["stats"]))


if __name__=="__main__":
    main()
