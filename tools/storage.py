"""Offline storage estimates and a bank-local FF inventory for the private pilot."""
from contextlib import closing
import json
import re
import sqlite3

from . import cartridge, combined, feasibility, font, latin, opening_fit, relocation, sfc
from .build import WORK
from .remaster import check


def runs(rom, excluded=(), minimum=128):
    """Half-open physical spans. Repeated bytes alone do not prove availability."""
    data = bytearray(rom)
    check(minimum > 0, "Invalid minimum run")
    for start, end in excluded:
        check(0 <= start <= end <= len(data), "Invalid reserved span")
        data[start:end] = bytes(end-start)
    spans = []
    for base in range(0,len(data),65536):
        for m in re.finditer(b"\xff+",data[base:base+65536]):
            if m.end()-m.start() >= minimum:
                spans.append((base+m.start(),base+m.end()))
    return sorted(spans,key=lambda span:(span[0]-span[1],span[0]))


# Although entirely FF in Rev 1, this run is read during the 4C0 room
# replay. Altering it puts stray pixels behind the dialogue window.
ROOM_4C0 = (0x3CF279,0x3CF400)
# Startup reads the first range and a slice of the second span
# during scene setup. Keep both prior mask allocations clear in Vale.
STARTUP = ((0x0666C0,0x0668EF),(0x3DF060,0x3DF7FE))


# FE:39AD is the FF end marker read by C2:A89B. Changing this byte
# lengthens Julian's Garuda route. Protect both this run and the one
# adjoining the neighboring battle table when allocating from Birch on.
BATTLE_TABLES = ((0x3E39AD,0x3E3A4B),(0x3E3E99,0x3E3F0B))


def reserved(db, rom, trial):
    if trial.get("rowan_tables_parent"):
        from . import rowan_tables, rowan_audit
        yield from rowan_tables.RESERVED[:3]
        yield from rowan_audit.GUARDS
    if trial.get("rowan_rescue"):
        # ED now contains battle/name code as well as the start of 852.
        # A literal FF in these sprite streams is visible tile data.
        from . import rowan_rescue, sprite_streams
        yield sprite_streams.TABLE,sprite_streams.END
        yield rowan_rescue.START,rowan_rescue.END
    if "birch_battle_parent" in trial:
        yield from BATTLE_TABLES
    yield ROOM_4C0
    if "ridge_parent" in trial:
        yield from STARTUP
    if "vale_menu_parent" in trial:
        # Keep graphics out of the live script pools and the unused directory
        # slots. A run of FF can continue across either kind of boundary.
        from . import multibank
        yield multibank.TABLE,multibank.CODE
        for start,size in trial["script_gaps"]:
            a = int(start,16)
            yield a,a+size
    for base,bank in zip(sfc.BANKS,relocation.banks(rom).values()):
        yield base,bank["end"]  # cumulative pointer table and original scripts
    for table in ("slots","descriptions"):
        yield from db.execute(f"SELECT offset,offset+length(raw) FROM {table}")
    yield 0xFFC0,0x10000
    for edit in trial["spans"]:
        start = int(edit["offset"],16)
        yield start, start+edit["size"]
    yield cartridge.TRIAL_MASKS,cartridge.TRIAL_MASKS+cartridge.FONT_SLOTS*64
    yield cartridge.FINAL_WIDTHS,cartridge.FINAL_WIDTHS+cartridge.FONT_SLOTS+1


def samples(db):
    sql = """SELECT e.event_id,e.offset,e.size,m.line,m.flags,m.en_cells,p.start,p.end,e.neighbors
             FROM event_review e JOIN messages m USING(line) JOIN pointers p USING(event_id)
             WHERE m.status='unique_candidate' ORDER BY e.event_id,e.offset"""
    for event,offset,size,line,flags,cells,start,end,neighbors in db.execute(sql):
        issue = feasibility.priority(set(flags.split(","))-{""})
        if issue not in ("unflagged","reflow","sfc_auto_wrap"):
            continue
        fields = json.loads(cells)
        cost = feasibility.budget(fields)
        if cost is None:
            continue
        chars = {ch for ch in sfc.symbols(fields) if not sfc.control(ch)}
        yield event,offset,size,line,cost,chars,end-start,issue=="unflagged" and bool(neighbors)


def budget(rows):
    """Keep command bytes and unsampled passages when costing whole event copies."""
    lengths = {}
    chars = set(latin.OPENING)
    spans = []
    source = modeled = 0
    for event,offset,size,line,cost,letters,length,_ in rows:
        spans.append((offset,size,line))
        lengths[event] = lengths.get(event,length)+cost-size
        source += size
        modeled += cost
        chars.update(letters)
    check(not feasibility.overlapping(spans), "Ambiguous storage sample")
    # A possible entry has a 16-bit ID, 24-bit start and 16-bit exclusive end.
    return dict(passages=len(spans),events=len(lengths),original_text=source,modeled_text=modeled,
                event_copies=sum(lengths.values()),largest_event=max(lengths.values(),default=0),
                directory_bytes=7*len(lengths),glyphs=len(chars),mask_bytes=len(chars)*64,
                width_bytes=len(chars)+1,missing_letters="".join(sorted(chars-set(latin.OPENING))))


def describe(spans):
    return [dict(start=f"{a:06X}",end=f"{b:06X}",size=b-a) for a,b in spans]


def placement(rows, spans, minimum):
    """Simulate whole-event placement. Never edit a ROM based on FF bytes alone."""
    # The two actual scripts are already reserved, with their current encoding.
    sizes = {}
    for event,_,size,_,cost,_,length,_ in rows:
        if event not in (0x401,0x846):
            sizes[event] = sizes.get(event,length)+cost-size
    sizes["directory"] = 7*(len(sizes)+2)
    # A 16-bit exclusive end must not wrap through zero at the bank boundary.
    pools = [[a,b-int(b%65536==0)] for a,b in spans if b-a >= minimum]
    missing = {}
    used = set()
    for event,n in sorted(sizes.items(),key=lambda pair:-pair[1]):
        choices = [(b-a,i) for i,(a,b) in enumerate(pools) if b-a >= n]
        if not choices:
            missing[str(event)] = n
            continue
        _,index = min(choices)
        used.add(index)
        pools[index][0] += n
    return dict(minimum=minimum, requested=sum(sizes.values()), spans_used=len(used),
                unplaced_bytes=sum(missing.values()), unplaced=len(missing),
                directory_fits="directory" not in missing)


def audit(db,rom,trial):
    records = list(samples(db))
    all_rows = budget(records)
    prior = feasibility.script(db)["total"]
    check((all_rows["passages"],all_rows["original_text"],all_rows["modeled_text"]) ==
          (prior["modeled"],prior["sfc_bytes"],prior["model_bytes"]), "Feasibility sample drift")
    remaining = runs(rom,reserved(db,rom,trial))
    return dict(source=sfc.SHA256, trial=trial["sha256"], original_ff=describe(runs(rom)),
                unverified_ff=describe(remaining), supported=budget(r for r in records if r[-1]),
                simulations=[placement(records,remaining,n) for n in (4096,2048,1024)],
                modeled=all_rows, opening_headroom=trial["banks"]["3C"]["end"]+
                trial["banks"]["3C"]["ff_bytes"]-(int(trial["events"]["846"]["end"],16)-relocation.BUS))


def main():
    from . import regression
    rom, layout, room = regression.verify_db(regression.rom_bytes())
    with closing(sqlite3.connect((WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        study = opening_fit.measure(db,rom,layout)
        _,_,_,trial = combined.build(rom,layout,study,room,font.english(db),storage=True)
        report = audit(db,rom,trial)
    path = WORK/"storage-plan.json"
    path.write_text(json.dumps(report,indent=2)+"\n")
    for group in ("supported","modeled"):
        print(group, report[group])
    print(path)


if __name__ == "__main__":
    main()
