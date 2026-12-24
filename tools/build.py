"""Build the private analysis database. No executable or game code is loaded."""
import argparse
import hashlib
import json
import mmap
import os
import sqlite3
import tempfile
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path

from . import remaster as pc
from . import feasibility, opening, relocation, room, sfc, sinon, tavern

ROOT = Path(__file__).resolve().parents[1]
ROMS = ROOT / "roms"
WORK = ROOT / "work"
HASHES = {
    "japanese": sfc.SHA256,
    "english": "c5d2b9249a31454df2811bc0b18e24aa110869c63d53977a7385b0225ee2db47",
    "spanish": "ae5a982a1f208578c482928896286a8ee21e6d992904216f9701a216cffe02f2",
    "resources.assets": "a42a3cff3c968b36742cf751a47f38c38770ce56bf572631c991ccecab99a190",
    "data.idx": "109e57c9c55d109bbb0a38467a718e4579bff5a4626be7d22b989ed31e358c15",
    "data.bin": "7b3746422a5634d95bab3e8968266c822ab9f277841ec02dd617da78c14dfdd8",
}


def json_text(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


@contextmanager
def mapped(path):
    with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as buf:
        yield buf


def record(db, path, data, role):
    digest = hashlib.sha256(data).hexdigest()
    pc.check(digest == HASHES[role], f"Unsupported {role} at {path} (SHA-256 {digest})")
    db.execute("INSERT INTO inputs VALUES (?,?,?)", (str(path.relative_to(ROOT)), len(data), digest))


def load_roms(db):
    known = {HASHES[k]: k for k in ("japanese", "english", "spanish")}
    roms = {}
    for path in sorted(ROMS.iterdir()):
        if path.suffix.lower() not in (".sfc", ".smc") or path.stat().st_size != 4194304:
            continue
        data = path.read_bytes()
        role = known.get(hashlib.sha256(data).hexdigest())
        if role:
            record(db, path, data, role)
            roms[role] = data
    pc.check("japanese" in roms, "Missing supported headerless Japanese Rev 1 in roms/")
    rom = roms.pop("japanese")
    for role, data in roms.items():
        for base in range(0, len(rom), 65536):
            if rom[base:base+65536] == data[base:base+65536]:
                continue
            diff = [i for i in range(base, base+65536) if rom[i] != data[i]]
            db.execute("INSERT INTO differences VALUES (?,?,?,?,?)",
                       (role, base, len(diff), diff[0], diff[-1]))
    return rom


def extract(db):
    root = ROMS / "remaster"
    stream = root / "StreamingAssets"
    with mapped(root / "resources.assets") as buf:
        record(db, root / "resources.assets", buf, "resources.assets")
        engine, assets = pc.unity_text(buf)
    db.executemany("INSERT INTO assets VALUES (?,?,?,?)", ((k, *v) for k, v in assets.items()))
    idx = (stream / "data.idx").read_bytes()
    record(db, stream / "data.idx", idx, "data.idx")
    with mapped(stream / "data.bin") as buf:
        record(db, stream / "data.bin", buf, "data.bin")
        entries = pc.directory(idx, len(buf))
        tables = pc.stream_tables(entries, buf)
    purpose = {key: name + "_" + lang for name, pair in pc.STREAMS.items()
               for key, lang in zip(pair, ("ja", "en"))}
    db.executemany("INSERT INTO archive VALUES (?,?,?,?)",
                   ((f"{key:08X}", *v, purpose.get(key)) for key, v in entries.items()))
    db.executemany("INSERT INTO strings VALUES (?,?,?,?)",
                   ((k, i, *v) for k, group in tables.items() for i, v in sorted(group.items())))
    rows = list(pc.event_rows(assets["r3script"][2]))
    db.executemany("INSERT INTO events VALUES (?,?,?,?,?,?,?)", rows)
    return engine, assets, tables, list(pc.messages(rows))


def display(cells):
    return "".join({"*newline": "\n", "*pause": "⏸"}.get(c, "["+c+"]" if c.startswith("*") else c)
                   for c in sfc.symbols(cells))


def flags(ja, en):
    def variables(cells):
        return Counter(c for c in sfc.symbols(cells) if c.startswith("*") and c not in sfc.CONTROL)

    issues = feasibility.source_flags(en)
    if variables(ja) != variables(en):
        issues.append("directives_differ")
    if not any(not c.startswith("*") and c.strip() for c in sfc.symbols(en)):
        issues.append("no_english_text")
    if any(any(c.startswith("*") for c in cells) and any(
            c and not c.startswith(("*", ";")) for c in cells) for cells in zip(ja, en)):
        issues.append("reflow")
    return ",".join(issues)


def save_matches(db, matches):
    for row, status, repeats, hits, codes in matches:
        line, end, label, context, kind, ja, en = row
        issues = flags(ja, en)
        if sfc.match_symbols(row) != tuple(sfc.symbols(ja)):
            issues = ",".join(filter(None, (issues, "sfc_auto_wrap")))
        db.execute("INSERT INTO messages VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   (line, end, label, context, kind, display(ja), display(en), json_text(ja),
                    json_text(en), status, repeats, len(hits), issues))
        if hits:
            length = sum(map(len, codes))
            db.executemany("INSERT INTO candidates VALUES (?,?,?)",
                           ((line, offset, length) for offset in hits))


def fixed_status(rec, parts):
    if rec.conflict:
        return "sources_disagree"
    if not (rec.ja or rec.alt_ja):
        return "no_reference"
    if any(c.startswith("<") for c in parts):
        return "unknown_glyph"
    if "".join(parts) != (rec.alt_ja or rec.ja):
        return "different"
    if not (rec.en or rec.alt_en):
        return "no_english"
    return "consistent"


def save_descriptions(db, rom, mapping, tables):
    groups = {
        "help": "item_help formation_help skill_help formation_skill_help",
        "business": ("trade_routes companies goods goods_help trade_actions trade_action_help "
                     "trade_events industries industry_help town_help system"),
    }
    lookup = defaultdict(list)
    for section, categories in groups.items():
        for category in categories.split():
            for key, (ja, _) in tables[category].items():
                if ja:
                    lookup[section, "".join(ja.split())].append((category, key))
    for section, slot, offset, raw, parts in sfc.descriptions(rom, mapping):
        text = "".join(parts)
        normalized = "".join(text.split())
        matches = lookup[section, normalized] if len(normalized) >= 3 else []
        status = "no_hit"
        if len(matches) > 1:
            status = "ambiguous"
        elif matches:
            status = "candidate"
        elif any(c.startswith("<") for c in parts):
            status = "unknown_glyph"
        elif len(normalized) < 3:
            status = "short"
        db.execute("INSERT INTO descriptions VALUES (?,?,?,?,?,?)",
                   (section, slot, offset, raw, text, status))
        db.executemany("INSERT INTO description_matches VALUES (?,?,?,?)",
                       ((section, slot, category, key) for category, key in matches))


def analyze(db, rom, assets, tables, blocks):
    recs = list(sfc.slots(rom, assets, tables))
    votes = sfc.fixed_votes(recs)
    fixed_codes = set(sfc.best(votes))
    mapping = sfc.seed(rom, blocks, votes)
    seeded = set(mapping)
    rendered = set()
    for offset, (code, char) in sfc.RENDERED.items():
        pc.check(rom.startswith(code, offset) and mapping.get(code, char) == char,
                 f"Rendered glyph conflict at {offset:06X}")
        mapping[code] = char
        rendered.add(code)
    space = sfc.search_space(rom)
    sfc.learn(space, blocks, mapping, votes)
    matches = list(sfc.align(blocks, space, mapping))
    for code, char in sorted(mapping.items()):
        evidence = "tables" if code in fixed_codes else "seed" if code in seeded else "inferred"
        if code in rendered:
            evidence = "rendered"
        db.execute("INSERT INTO glyphs VALUES (?,?,?,?)",
                   (code.hex().upper(), char, evidence, json_text(votes[code])))
    for rec in recs:
        parts = sfc.decode(rec.tokens, mapping)
        db.execute("INSERT INTO slots VALUES (?,?,?,?,?,?,?,?,?,?)",
                   (rec.category, rec.slot, rec.offset, rec.raw, "".join(parts), rec.ja, rec.en,
                    rec.alt_ja, rec.alt_en, fixed_status(rec, parts)))
    db.executemany("INSERT INTO pointers VALUES (?,?,?,?)", sfc.event_ranges(rom))
    save_descriptions(db, rom, mapping, tables)
    db.executemany("INSERT INTO skill_help_map(skill,lookup_offset,help_slot) VALUES (?,?,?)",
                   sfc.skill_help(rom))
    save_matches(db, matches)
    feasibility.flag_overlaps(db)
    pc.check(db.execute("SELECT count(*) FROM event_matches").fetchone()[0] ==
             db.execute("SELECT count(*) FROM candidates").fetchone()[0], "Unbounded candidate")
    spans = [*tavern.save(db, mapping, display), opening.save(db, rom, mapping), room.save(db, rom, mapping),
             sinon.save(db, rom, mapping)]
    return sfc.rebuild(rom, recs, mapping, matches, spans)


def summarize(db, engine, coverage):
    def count(table):
        return db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]

    paired = db.execute("""SELECT category, count(ja), count(en), sum(ja IS NOT NULL AND en IS NOT NULL)
                           FROM strings GROUP BY category""")
    report = {
        "unity": engine,
        "inputs": {name: {"bytes": n, "sha256": h} for name, n, h in db.execute("SELECT * FROM inputs")},
        "counts": {name: count(name) for name in ("archive", "assets", "events", "messages",
                   "strings", "glyphs", "slots", "pointers", "candidates", "descriptions", "route_dialogue", "event_instructions")},
        "tables": {k: {"ja": ja, "en": en, "both": both} for k, ja, en, both in paired},
        "round_trip": {"byte_identical": True, "reconstructed_bytes": coverage,
                       "input_bytes": 4194304, "other_bytes": "copied unchanged"},
        "reference_diffs": {k: {"banks": n, "bytes": size} for k, n, size in db.execute(
            "SELECT reference,count(*),sum(changed_bytes) FROM differences GROUP BY reference")},
    }
    for table, group in (("messages", "kind"), ("slots", "category"), ("descriptions", "section")):
        result = {}
        for k, status, n in db.execute(f"SELECT {group},status,count(*) FROM {table} GROUP BY 1,2"):
            result.setdefault(k, {})[status] = n
        report[table] = result
    report["events_with_unique_candidates"] = db.execute(
        "SELECT count(DISTINCT event_id) FROM event_matches JOIN messages USING(line) "
        "WHERE status='unique_candidate'").fetchone()[0]
    report["feasibility"] = feasibility.summaries(db)
    report["skills_with_help"] = db.execute("SELECT count(help_slot) FROM skill_help_map").fetchone()[0]
    return report


def build(db):
    db.executescript(Path(__file__).with_name("schema.sql").read_text())
    db.execute("PRAGMA foreign_keys=ON")
    rom = load_roms(db)
    engine, assets, tables, blocks = extract(db)
    coverage = analyze(db, rom, assets, tables, blocks)
    db.commit()
    pc.check(db.execute("PRAGMA integrity_check").fetchone() == ("ok",), "Database integrity failed")
    report = summarize(db, engine, coverage)
    report["event_banks"] = relocation.banks(rom)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--latest", action="store_true", help="also export the private combined SFC and IPS to build/latest-build")
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path = Path(tmp) / "rs3.sqlite"
        db = sqlite3.connect(path)
        try:
            report = build(db)
        finally:
            db.close()
        summary = path.with_name("report.json")
        summary.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2)+"\n",
                           encoding="utf-8")
        for f in (path, summary):
            os.replace(f, WORK / f.name)
    print("Built work/rs3.sqlite and work/report.json")
    print(json_text(report["counts"]))
    print(json_text(report["messages"]))
    print(json_text(report["round_trip"]))
    if args.latest:
        from .latest import build_latest
        build_latest()


if __name__ == "__main__":
    main()
