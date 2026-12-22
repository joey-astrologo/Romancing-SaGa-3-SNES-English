"""Measure source availability, distinct search hits and storage pressure independently."""
from collections import Counter, defaultdict
import json
import re

from . import remaster, sfc

# Exclude punctuation such as the menu bullet ・. These are review signals,
# not proof of language, player visibility or the meaning of an @ marker.
JAPANESE = re.compile("[ぁ-ゖァ-ヺ㐀-鿿]")
MARKER = re.compile(r"@[0-9]+@*")


def source_flags(english):
    text = "".join(s for s in sfc.symbols(english) if not s.startswith("*")).strip()
    if MARKER.fullmatch(text):
        return ["reference_token"]
    if JAPANESE.search(text):
        return ["japanese_in_english"]
    return []


def overlapping(spans):
    """Return both owners of intersecting half-open spans, including nested hits."""
    end = -1
    owner = None
    conflicts = set()
    for start, size, line in sorted(spans):
        if start < end:
            conflicts.update((owner, line))
        if start + size > end:
            end, owner = start + size, line
    return conflicts


def flag_overlaps(db):
    # Ambiguous and seed hits already require separate review. This screen
    # detects collisions even within the supposedly unique set.
    rows = db.execute("""SELECT offset,size,line FROM candidates JOIN messages USING(line)
                         WHERE status='unique_candidate'""")
    db.executemany("""UPDATE messages SET flags=CASE WHEN flags='' THEN 'overlap'
                    ELSE flags||',overlap' END WHERE line=?""", [(n,) for n in overlapping(rows)])


def budget(cells):
    """Hypothetical one-byte printable ASCII plus known SFC controls only."""
    size = 0
    for token in sfc.symbols(cells):
        command = sfc.control(token)
        if command:
            size += len(command)
        elif len(token) == 1 and " " <= token <= "~" and token not in "{}":
            size += 1
        else:
            return None
    return size


def measure(counts, available, size):
    if size is None:
        return
    counts["modeled"] += 1
    counts["sfc_bytes"] += available
    counts["model_bytes"] += size
    if size > available:
        counts["over"] += 1
        counts["excess"] += size - available


def priority(flags):
    for flag in ("reference_token", "no_english_text", "japanese_in_english",
                 "overlap", "directives_differ", "reflow", "sfc_auto_wrap"):
        if flag in flags:
            return flag
    return "other_flag" if flags else "unflagged"


def script(db):
    by_kind = defaultdict(Counter)
    events = defaultdict(Counter)
    rows = db.execute("""SELECT m.kind,m.status,m.flags,m.en_cells,e.event_id,e.size,e.neighbors
              FROM messages m LEFT JOIN event_review e ON m.line=e.line AND e.status='unique_candidate'
              WHERE m.status!='no_japanese_text'""")
    for kind, status, flags, cells, event, size, neighbors in rows:
        stats = by_kind[kind]
        stats["japanese_blocks"] += 1
        issue = priority(set(flags.split(",")) - {""})
        if issue not in ("no_english_text", "reference_token", "japanese_in_english"):
            stats["with_english_lead"] += 1
        if status != "unique_candidate":
            continue
        remaster.check(event is not None, "Missing event for unique match")
        stats["unique"] += 1
        stats[issue] += 1
        events[event]["unique"] += 1
        if issue in ("no_english_text", "reference_token", "japanese_in_english"):
            continue
        stats["unique_english_lead"] += 1
        events[event]["english_lead"] += 1
        if issue == "unflagged" and neighbors:
            stats["supported"] += 1
            events[event]["supported"] += 1
        if issue in ("unflagged", "reflow", "sfc_auto_wrap"):
            measure(stats, size, budget(json.loads(cells)))
    nonempty = db.execute("SELECT count(*) FROM pointers WHERE start<end").fetchone()[0]
    return {"by_kind": dict(by_kind), "total": sum(by_kind.values(), Counter()),
            "nonempty_events": nonempty, "unique_events": len(events),
            "events_with_english_lead": sum(bool(c["english_lead"]) for c in events.values()),
            "supported_events": sum(bool(c["supported"]) for c in events.values())}


def fixed(db):
    groups = defaultdict(Counter)
    for group, status, width, en in db.execute("""SELECT category,status,length(raw),
             coalesce(nullif(archive_en,''),unity_en) FROM slots ORDER BY category"""):
        counts = groups[group]
        counts["slots"] += 1
        counts["width"] = width
        if status != "consistent":
            continue
        counts["consistent"] += 1
        if not en or source_flags([en]):
            counts["suspect"] += 1
        else:
            measure(counts, width, budget([en]))
    total = sum(groups.values(), Counter())
    total.pop("width", None)
    return {"by_category": dict(groups), "total": total}


def summaries(db):
    streams = defaultdict(Counter)
    for category, ja, en in db.execute("SELECT category,ja,en FROM strings"):
        group = "indexed" if category in remaster.GROUP_NAMES else category
        counts = streams[group]
        counts["ids"] += 1
        if ja is not None and en is not None:
            counts["both_keys"] += 1
            if ja.strip() and en.strip():
                counts["both_nonblank"] += 1
                if JAPANESE.search(en):
                    counts["japanese_in_english"] += 1
    sections = defaultdict(Counter)
    for section, status, en in db.execute("""SELECT d.section,d.status,s.en FROM descriptions d
            LEFT JOIN description_matches m ON d.section=m.section AND d.slot=m.slot AND d.status='candidate'
            LEFT JOIN strings s ON m.category=s.category AND m.id=s.id"""):
        counts = sections[section]
        counts["slots"] += 1
        if status == "candidate" and en and en.strip() and not source_flags([en]):
            counts["single_english_lead"] += 1
    skills = db.execute("""SELECT count(*),count(DISTINCT help_slot),sum(name=archive_ja),
                          sum(length(trim(en))>0),sum(text_match='candidate')
                          FROM skill_review WHERE help_slot IS NOT NULL""").fetchone()
    return {"script": script(db), "fixed": fixed(db), "streams": dict(streams),
            "descriptions": dict(sections),
            "skill_links": dict(zip(("skills","help_slots","name_agrees","has_english","single_text_hit"),skills))}
