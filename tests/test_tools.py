import sqlite3
import struct
import unittest
from contextlib import closing

from tools import build, remaster, sfc, tavern


class ArchiveTests(unittest.TestCase):
    def test_sparse_ids_and_cumulative_utf8(self):
        data = "あXY".encode()
        idx = struct.pack("<8I", 3, 1, 3, 3, 4, 2, 2, 5)
        self.assertEqual(remaster.groups(idx, data), [{1: "あ", 3: "X"}, {2: "Y"}])
        with self.assertRaises(ValueError):
            remaster.groups(idx, data[:-1])
        with self.assertRaises(ValueError):
            remaster.groups(idx, data+b"!")

    def test_archive_bounds(self):
        idx = struct.pack("<4sIII4s4I8x", b"THDR", 8, 1, 16, b"TFIL", 16, 123, 1, 12)
        self.assertEqual(remaster.directory(idx, 32), {123: (16, 12)})
        with self.assertRaises(ValueError):
            remaster.directory(idx, 27)

    def test_message_boundaries(self):
        rows = remaster.event_rows("a|||\n|speak A||\n||あ|A\n||い|*pause\n||*pause|B\n"
                                   "|option|う|C\n||*newline|*newline\n|option|え|D\n|endSelect||")
        blocks = list(remaster.messages(rows))
        self.assertEqual([(r[0], r[1]) for r in blocks], [(3, 5), (6, 7), (8, 8)])
        self.assertEqual(blocks[0][2:5], ("a", "speak A", "text"))
        self.assertEqual(blocks[0][6], ["A", "*pause", "B"])
        self.assertIn("reflow", build.flags(*blocks[0][5:]))
        self.assertIn("directives_differ", build.flags(["*NPCname $01"], ["*NPCname $02"]))


class RomTests(unittest.TestCase):
    def test_tokens_and_escapes(self):
        raw = bytes.fromhex("2150 51 2254 50")
        codes = list(sfc.tokenize(raw))
        self.assertEqual(len(codes), 4)
        mapping = {b"Q": "あ", b"P": "　"}
        self.assertEqual(sfc.encode(sfc.decode(codes, mapping), mapping), raw)
        with self.assertRaises(ValueError):
            list(sfc.tokenize(b"\x21"))

    def test_overlaps_empty_ranges_and_boundary(self):
        space = [(10, b"aaaaaa", [14, 14, 16])]
        self.assertEqual(list(sfc.occurrences(b"aaa", space)), [10, 11])
        self.assertEqual(list(sfc.occurrences(b"aa", space)), [10, 11, 12, 14])

    def test_ambiguity_and_unsupported_directives(self):
        blocks = list(remaster.messages(remaster.event_rows(
            "||aaa|A\n|close||\n||aaa|B\n|close||\n||*unknown|C")))
        result = list(sfc.align(blocks, [(1, b"QQQ", [4])], {b"Q": "a"}))
        self.assertEqual([r[1] for r in result], ["ambiguous", "ambiguous", "unsupported_control"])
        self.assertEqual(result[0][3], [1])

    def test_overflow_detection(self):
        rec = sfc.Slot("test", 0, 0, b"Q", [b"Q", b"Q"], "", "", "", "")
        with self.assertRaisesRegex(ValueError, "overflow"):
            sfc.rebuild(b"Q", [rec], {b"Q": "あ"}, [])


@unittest.skipUnless((build.ROMS / "remaster/resources.assets").is_file() and
                     any(f.suffix.lower() in (".smc", ".sfc") for f in build.ROMS.iterdir()), "private game inputs unavailable")
class LocalInputTests(unittest.TestCase):
    def check_feasibility(self, db, report):
        measures = report["feasibility"]
        script = measures["script"]
        counts = script["total"]
        self.assertEqual(counts["japanese_blocks"], 5522)
        self.assertEqual(counts["unique"], 1666)
        self.assertEqual(counts["unique_english_lead"], 1182)
        self.assertEqual((counts["unflagged"], counts["supported"]), (939, 547))
        self.assertEqual(counts["unique"], sum(counts[key] for key in (
            "reference_token", "no_english_text", "japanese_in_english", "overlap",
            "directives_differ", "reflow", "sfc_auto_wrap", "unflagged")))
        self.assertEqual((counts["modeled"], counts["over"]), (1098,1059))
        self.assertEqual(script["unique_events"], report["events_with_unique_candidates"])
        self.assertEqual(script["events_with_english_lead"], 619)
        self.assertEqual(script["supported_events"], 182)
        self.assertEqual(db.execute("SELECT line FROM messages WHERE flags='overlap' ORDER BY line").fetchall(),
                         [(8006,), (8008,), (54027,), (54050,)])
        self.assertEqual(measures["descriptions"]["business"]["single_english_lead"], 254)
        self.assertEqual(measures["skill_links"]["single_text_hit"], 0)
        self.assertEqual(measures["skill_links"]["help_slots"], 145)
        self.assertEqual(measures["streams"]["battle"]["japanese_in_english"], 112)
        names = measures["fixed"]["total"]
        self.assertEqual((names["consistent"], names["suspect"], names["modeled"], names["over"]),
                         (1624,5,1606,804))

    def test_real_sources(self):
        with closing(sqlite3.connect(":memory:")) as db:
            report = build.build(db)
            self.check_feasibility(db, report)
            self.assertEqual(report["counts"]["events"], 87246)
            self.assertEqual(report["counts"]["archive"], 9835)
            self.assertEqual(sum(report["tables"][k]["both"] for k in remaster.GROUP_NAMES), 3681)
            self.assertEqual(report["tables"]["narrative"]["both"], 579)
            self.assertEqual(report["counts"]["descriptions"], 721)
            self.assertEqual(report["skills_with_help"], 145)
            tavern.verify_db(db)
            self.assertEqual(report["counts"]["route_dialogue"], 6)
            self.assertEqual(db.execute("SELECT count(DISTINCT prefix_offset),count(DISTINCT tail_offset),"
                                        "count(DISTINCT en) FROM route_dialogue WHERE line=59720").fetchone(),
                             (2, 1, 2))
            self.assertEqual(db.execute("SELECT count(*) FROM candidates WHERE line=59720").fetchone(), (0,))
            self.assertEqual(db.execute("SELECT count(*),count(distinct help_slot) FROM skill_review").fetchone(),
                             (256, 145))
            self.assertEqual(db.execute("SELECT skill FROM skill_review WHERE help_slot IS NOT NULL "
                                        "AND name!=archive_ja ORDER BY skill").fetchall(), [(110,), (159,)])
            self.assertTrue(report["round_trip"]["byte_identical"])
            self.assertGreater(report["round_trip"]["reconstructed_bytes"], 60000)
            self.assertEqual(db.execute("SELECT start,end FROM pointers WHERE event_id=0x846").fetchone(),
                             (0x3C1399, 0x3C1564))
            self.assertEqual(db.execute("SELECT count(*) FROM event_matches WHERE event_id=0x846 "
                                        "AND line BETWEEN 59172 AND 59256").fetchone()[0], 7)
            self.assertEqual(db.execute("SELECT line,event_id,offset FROM event_matches "
                                        "WHERE line IN (59231,62406,62408) ORDER BY line").fetchall(),
                             [(59231, 0x846, 0x3C1509), (62406, 0x401, 0x3B08E0), (62408, 0x401, 0x3B08EB)])
            self.assertEqual(db.execute("SELECT slot FROM slots WHERE category='items' AND "
                                        "status='different' ORDER BY slot").fetchall(),
                             [(246,), (247,), (248,), (249,)])
            self.assertEqual(db.execute("SELECT status FROM slots WHERE category='items' "
                                        "AND slot=64").fetchone()[0], "sources_disagree")
            labels = db.execute("SELECT id,ja,en FROM strings WHERE category='system' "
                                "AND id BETWEEN 315 AND 319 ORDER BY id").fetchall()
            self.assertEqual(labels, [(315,"ミス","Miss"), (316,"かいひ","Evade"),
                                      (317,"スタン","Stun"), (318,"くらやみ","Blind"),
                                      (319,"こんらん","Confuse")])
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])


if __name__ == "__main__":
    unittest.main()
