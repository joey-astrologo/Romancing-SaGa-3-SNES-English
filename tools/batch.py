"""Dry-run matched Steam text through the expanded Bold encoder. Never write a ROM."""
from collections import Counter
from contextlib import closing
from functools import lru_cache
import json
import sqlite3
import struct

from . import cartridge, latin, lettering, regression, sfc
from .remaster import check

# The integrated cartridge assigns IDs in order of first use in the opening.
# Later additions append to that stable prefix.
PILOT_FONT = {**dict.fromkeys(" !Lacehiklorst'-.ITdfgmnwypu,?SHbCNW"), **lettering.TAVERN_END}
FONT = {**PILOT_FONT, **lettering.DIALOGUE}
CODES = {c:i for i,c in enumerate(FONT)}
WIDTHS, MASKS = cartridge.alphabet(FONT)
PILOT = {0x401,0x846,0x849,0x84A}
WINDOWS = ((9,3),(14,4))


def decode(data):
    """Recover ink from the packed markers and little-endian cartridge masks."""
    ink = set()
    block = -1
    for code in data:
        if 0x50 <= code <= 0x5F:
            block += 1
            x = 0x50-code
            continue
        i = code-128
        check(block>=0 and 0<=i<len(WIDTHS),"Invalid batch glyph")
        for y in range(16):
            bits, = struct.unpack_from("<H",MASKS,i*64+y*4+2)
            while bits:
                col = 16-bits.bit_length()
                if 0<=x+col<16:
                    ink.add((16*block+x+col,y))
                bits ^= 0x8000>>col
        x += WIDTHS[i]
    return ink, block+1


@lru_cache(maxsize=4096)
def width(text):
    return 1+sum(WIDTHS[CODES[c]] for c in text)


def pack(row,slots):
    size = width(row)
    blocks = (size+15)//16
    data = b"".join(cartridge.encode_blocks(row,blocks,FONT,limit=slots))
    check(decode(data)==(latin.compose(row,FONT)[0],blocks),"Batch pixel mismatch")
    return dict(text=row,pixels=size,encoded=data.hex())


def layout(tokens,slots,height):
    # Treat each section between pauses as an isolated window for this estimate.
    # Keep explicit line breaks. A newline immediately after a pause starts row one.
    pages = [[]]
    for token in tokens:
        if token=="*pause":
            pages.append([])
        elif token=="*newline" and not pages[-1] and len(pages)>1:
            pages[-1].append("")
        elif token=="*newline":
            pages[-1].append("\n")
        else:
            pages[-1].append(token)
    if not pages[-1]:
        pages.pop()
    result = []
    for page in pages:
        lines = []
        for paragraph in "".join(page).split("\n"):
            row = ""
            for word in paragraph.split():
                if width(word)>slots*16:
                    return dict(issue="long word")
                trial = row+" "+word if row else word
                if width(trial)>slots*16:
                    lines.append(row)
                    row = word
                else:
                    row = trial
            lines.append(row)
        if not any(lines):
            return dict(issue="empty page")
        if len(lines)>height:
            return dict(issue="too many rows")
        result.append([pack(line,slots) if line else None for line in lines])
    return dict(pages=result) if result else dict(issue="empty text")


def assess(kind,ja,en):
    missing = sorted({t for t in en if not t.startswith("*") and t not in FONT})
    issues = []
    if kind!="text":
        issues.append("choice")
    if any(t.startswith("*") and t not in sfc.CONTROL for t in ja+en):
        issues.append("live name or directive")
    if ja.count("*pause")!=en.count("*pause"):
        issues.append("pause count")
    if missing:
        issues.append("missing glyphs")
    trials = {} if issues else {f"{w}x{h}":layout(en,w,h) for w,h in WINDOWS}
    return dict(issues=issues,missing=missing,trials=trials)


def scan(db,rom):
    bounds = {event:(start,end) for event,_,start,end in sfc.event_ranges(rom)}
    rows = db.execute("""SELECT e.event_id,e.offset,e.size,m.line,m.kind,m.ja_cells,m.en_cells
        FROM event_review e JOIN messages m USING(line)
        WHERE m.status='unique_candidate' AND m.flags='' AND e.neighbors>0
        ORDER BY e.event_id,e.offset""")
    records = []
    last = 0
    for event,offset,size,line,kind,ja,en in rows:
        start,stop = bounds[event]
        check(start<=offset<offset+size<=stop and offset>=last,"Overlapping or out-of-event match")
        last = offset+size
        tokens = sfc.symbols(json.loads(en))
        result = assess(kind,sfc.symbols(json.loads(ja)),tokens)
        records.append(dict(event=f"{event:03X}",offset=f"{offset:06X}",size=size,line=line,pilot=event in PILOT,
                            controls=[t for t in tokens if t.startswith("*")],**result))
    stats = dict(passages=len(records),events=len({r["event"] for r in records}),
                 issues=Counter(k for r in records for k in r["issues"]),
                 missing=Counter(c for r in records for c in r["missing"]),
                 measured=sum(bool(r["trials"]) for r in records),
                 fits={f"{w}x{h}":sum("pages" in r["trials"].get(f"{w}x{h}",{}) for r in records)
                       for w,h in WINDOWS})
    stats["outside_pilot"] = {
        key:sum(not r["pilot"] and "pages" in r["trials"].get(key,{}) for r in records)
        for key in stats["fits"]}
    return dict(stats=stats,records=records)


def main():
    work = regression.WORK
    with closing(sqlite3.connect((work/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = scan(db,regression.rom_bytes())
    (work/"batch.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(report["stats"],ensure_ascii=False))


if __name__=="__main__":
    main()
