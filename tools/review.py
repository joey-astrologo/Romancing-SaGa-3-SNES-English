"""Read-only command line search of the local analysis database."""
import argparse
import json
import sqlite3
from contextlib import closing

from .build import WORK


def repeated(db):
    """Group equal displayed Japanese dialogue, retaining all English alternatives."""
    groups = {}
    rows = db.execute("""SELECT ja,line,label,en FROM messages WHERE kind='text'
            AND status!='no_japanese_text' AND instr(flags,'no_english_text')=0
            AND trim(ja)!='' AND trim(en)!='' ORDER BY line""")
    for ja, line, label, en in rows:
        groups.setdefault(ja, []).append((line, label, en))
    return {ja: entries for ja, entries in groups.items() if len(entries) > 1}


def show_repeated(db, text, limit):
    groups = repeated(db)
    variants = {ja: entries for ja, entries in groups.items() if len({r[2] for r in entries}) > 1}
    print(f"{len(groups)} repeated Japanese dialogue groups · {len(variants)} with differing English text or formatting")
    needle = text.casefold()
    for ja, entries in variants.items():
        if needle not in ja.casefold() and not any(needle in en.casefold() for _, _, en in entries):
            continue
        print(ja)
        for line, label, en in entries:
            print(f"  {line} · {label} · {en}")
        print()
        limit -= 1
        if limit == 0:
            break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", default="", help="literal substring in either language")
    parser.add_argument("--line", type=int, help="first line of a message, one-based")
    parser.add_argument("--event", type=lambda s: int(s, 16), help="SFC event in hexadecimal")
    parser.add_argument("--flag", help="one review flag, e.g. reference_token, overlap or reflow")
    parser.add_argument("--status", help="message status, e.g. ambiguous")
    parser.add_argument("--category", help="look up a streaming text category instead, e.g. companies")
    lookup = parser.add_mutually_exclusive_group()
    lookup.add_argument("--instructions", action="store_true", help="list the complete decoded program for --event 846, 401 or 84A")
    lookup.add_argument("--repeated", action="store_true", help="compare differing English versions of repeated Japanese dialogue")
    lookup.add_argument("--company", type=int, help="inspect a decimal SFC company slot and its remaster pair")
    lookup.add_argument("--skill", type=int, help="inspect a decimal SFC skill ID and its help lookup")
    parser.add_argument("--limit", type=int, default=12)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("limit must be positive")
    path = WORK / "rs3.sqlite"
    if not path.exists():
        parser.error("build the database with python3 -m tools.build first")
    params = vars(args)
    query = """SELECT line, label, context, status, flags, ja, en,
                  (SELECT group_concat(printf('%03X@%06X',event_id,offset),' ')
                   FROM event_matches em WHERE em.line=m.line) AS locations
               FROM messages m
               WHERE (:line IS NULL OR line=:line) AND (:status IS NULL OR status=:status)
               AND (:flag IS NULL OR instr(','||flags||',', ','||:flag||',')>0)
               AND (:event IS NULL OR EXISTS
                    (SELECT 1 FROM event_matches em WHERE em.line=m.line AND event_id=:event)
                    OR EXISTS (SELECT 1 FROM event_instructions i WHERE i.line=m.line AND i.event_id=:event)
                    OR EXISTS (SELECT 1 FROM route_dialogue r WHERE r.line=m.line AND r.event_id=:event))
               AND (instr(lower(ja),lower(:text)) OR instr(lower(en),lower(:text)))
               ORDER BY line LIMIT :limit"""
    if args.instructions:
        if args.event is None or args.category or args.text or args.line is not None or args.status or args.flag:
            parser.error("--instructions requires --event and no other search filters")
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
            rows = db.execute("""SELECT offset,size,opcode,arguments,line FROM event_instructions
                                 WHERE event_id=? ORDER BY offset""", (args.event,)).fetchall()
            if not rows:
                parser.error("no complete instruction listing for this event")
            print("Offset  Size  Instruction       Operands (hex) or text")
            for offset, size, op, args, line in rows:
                values = json.loads(args)
                if line is None:
                    detail = " ".join(f"{value:02X}" for value in values)
                else:
                    detail = f"{line} · " + "".join(f"[{v}]" if v.startswith("*") else v for v in values)
                print(f"{offset:06X}  {size:4d}  {op:<16}  {detail}")
        return
    if args.repeated:
        if args.category or any(v is not None for v in (args.line, args.event, args.status, args.flag)):
            parser.error("--repeated accepts a substring and --limit")
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
            show_repeated(db, args.text, args.limit)
        return
    if args.company is not None:
        if args.category or args.text or any(v is not None for v in (args.line, args.event, args.status, args.flag)):
            parser.error("--company cannot be combined with other search filters")
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
            row = db.execute("""SELECT n.offset,n.decoded,n.status,s.id,s.ja,s.en FROM slots n
                             LEFT JOIN strings s ON s.category=n.category AND s.id=n.slot+1
                             WHERE n.category='companies' AND n.slot=?""", (args.company,)).fetchone()
            if row is None:
                parser.error("expected an SFC company slot from 0 to 202")
            offset, name, status, key, ja, en = row
            print(f"SFC {args.company} · {offset:06X} · {name} · {status}")
            print(f"Remaster candidate {key} · {ja} · {en}" if key else "No remaster candidate")
        return
    if args.skill is not None:
        if args.category or args.text or any(v is not None for v in (args.line, args.event, args.status, args.flag)):
            parser.error("--skill cannot be combined with other search filters")
        if not 0 <= args.skill < 256:
            parser.error("expected an SFC skill ID from 0 to 255")
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            r = db.execute("SELECT * FROM skill_review WHERE skill=?", (args.skill,)).fetchone()
            print(f"SFC {args.skill} · {r['name']} · name {r['name_offset']:06X} · lookup {r['lookup_offset']:06X}")
            if r['help_slot'] is None:
                print("FF · no entry in the skill help lookup")
            else:
                print(f"Help {r['help_slot']} · {r['help_offset']:06X} · {r['description']}")
            print(f"Remaster candidate {r['remaster_id']} · {r['archive_ja']} · {r['archive_en']}")
            print(r['ja'] or '—', r['en'] or '—', sep="\n")
        return
    if args.category:
        if any(v is not None for v in (args.line, args.event, args.status, args.flag)):
            parser.error("--category cannot be combined with message filters")
        query = """SELECT id,category,'','','',ja,en,NULL FROM strings
                   WHERE category=:category AND
                   (instr(lower(ja),lower(:text)) OR instr(lower(en),lower(:text)))
                   ORDER BY id LIMIT :limit"""
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as db:
        for key, label, ctx, status, flags, ja, en, locations in db.execute(query, params):
            if not args.category:
                routes = db.execute("""SELECT hero,event_id,prefix_offset,tail_offset,ja,en,next_event
                            FROM route_dialogue WHERE line=? ORDER BY hero""", (key,)).fetchall()
                if routes:
                    print(f"{key} · {label} · route variants · {flags}")
                    for hero, event, start, tail, japanese, english, after in routes:
                        print(f"{hero.title()} · {event:03X} · {start:06X} + {tail:06X} → {after:03X}")
                        print(japanese, english, "", sep="\n")
                    continue
            print(" · ".join(str(x) for x in (key, label, ctx, status, flags, locations) if x or x == 0))
            print(ja or "—", en or "—", "", sep="\n")


if __name__ == "__main__":
    main()
