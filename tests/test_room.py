"""Japanese event 401 must preserve both target formats and all four return paths."""
from contextlib import closing
import sqlite3
import unittest

from tools import regression as reg, room
from tools.event import Instruction


class RoomCodec(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = reg.rom_bytes()
        cls.data = cls.rom[room.START:room.END]
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            cls.mapping = {bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")}
            cls.image, cls.layout = room.reassemble(db, cls.rom)
        cls.program = room.decode(cls.data, cls.mapping)

    def test_complete_program_from_rom_and_database(self):
        rebuilt, layout = room.assemble(self.program, self.mapping)
        self.assertEqual(self.image, self.rom)
        self.assertIsNot(self.image, self.rom)
        self.assertEqual(reg.sha(rebuilt), room.DIGEST)
        self.assertEqual(rebuilt, self.data)
        self.assertEqual(layout, self.layout)
        self.assertEqual(len(layout), 24)
        self.assertEqual([p+i for p,n,_ in layout for i in range(n)], list(range(room.START,room.END)))
        self.assertEqual([(p,n) for p,n,ins in layout if ins.op=="speech"],
                         [(0x3B08CF,15), (0x3B08E0,10), (0x3B08EB,8)])
        self.assertEqual(self.rom[room.POINTERS:room.POINTERS+4], bytes.fromhex("B4 00 FA 00"))
        for pos in (room.POINTERS, room.POINTERS+2):
            bad = bytearray(self.rom)
            bad[pos] ^= 1
            with self.assertRaisesRegex(ValueError, "pointer bounds"):
                room.SPEC.boundaries(bad)

    def test_inline_slots_and_big_endian_event_ids(self):
        for ins, expected in ((Instruction("target_event", (0x842,)), "08 42"),
                              (Instruction("target_event", (0x40D,)), "04 0D"),
                              (Instruction("skip", (2,)), "4E 02"),
                              (Instruction("inline_end"), "2E 2E"),
                              (Instruction("change_tail"), "4F 24")):
            self.assertEqual(room.encode_one(ins, {}), bytes.fromhex(expected))
        for n in (-1, 0xC00, 0x2E2E):
            with self.assertRaises(ValueError):
                room.encode_one(Instruction("target_event", (n,)), {})

    def test_gates_menu_controls_and_destinations_reject_damage(self):
        for pc, value in ((0x8B8,0x12), (0x8B9,0x42), (0x8BA,0x41), (0x8BD,0xBB),
                          (0x8BF,1), (0x8C1,0x2F), (0x8C4,0x33), (0x8C6,3), (0x8CD,0x23),
                          (0x8DC,0x24), (0x8DD,0x50), (0x8DE,0x26), (0x8EA,0x25),
                          (0x8F3,0x26), (0x8F5,0x2A), (0x8F7,0x0E), (0x8F9,0x2F)):
            data = bytearray(self.data)
            data[pc-0x8B4] = value
            with self.subTest(pc=pc), self.assertRaises(ValueError):
                room.decode(bytes(data), self.mapping)
        for n in range(len(self.data)):
            with self.subTest(length=n), self.assertRaises(ValueError):
                room.decode(self.data[:n], self.mapping)

    def test_writer_uses_decoded_operands_and_limits_size(self):
        program = self.program.copy()
        program[9] = Instruction("speaker", (1,))
        data, _ = room.assemble(program, self.mapping)
        self.assertEqual([room.START+i for i,(a,b) in enumerate(zip(self.data,data)) if a!=b], [0x3B08CA])
        self.assertEqual(data[0x8CA-0x8B4], 1)
        program[13] = Instruction("speech", ("*newline",)+program[13].args)
        with self.assertRaisesRegex(ValueError, "text controls"):
            room.assemble(program, self.mapping)
        program[13] = Instruction("speech", (self.mapping[b"P"],)+self.program[13].args)
        with self.assertRaisesRegex(ValueError, "size changed"):
            room.assemble(program, self.mapping)

    def test_runner_rejects_database_corruption(self):
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as source, \
             closing(sqlite3.connect(":memory:")) as db:
            source.backup(db)
            for change, reason in (("arguments='[1]' WHERE offset=0x3B08C9", "program changed"),
                                   ("size=1 WHERE offset=0x3B08F8", "boundary changed"),
                                   ("line=62406 WHERE offset=0x3B08EB", "references changed"),
                                   ("arguments='[1038]' WHERE offset=0x3B08F6", "destinations")):
                with self.subTest(change=change):
                    self.assertEqual(db.execute("UPDATE event_instructions SET "+change).rowcount, 1)
                    with self.assertRaisesRegex(ValueError, reason):
                        room.reassemble(db, self.rom)
                    db.rollback()

    def test_paths_and_menu_state(self):
        first = list(room.visit(self.rom, self.layout, 1, 0xA, None))
        self.assertEqual(first[-2:], [("transfer","FB08B9 842"), ("event","842")])
        for story, actor, choice, exit_step in (
                (2,0xA,None,("inline","FB08C0")), (3,0xC,None,("inline","FB08C7")),
                (2,0xC,0,("transfer","FB08F6 40D")), (2,0xC,1,("inline","FB08F8"))):
            steps = list(room.visit(self.rom, self.layout, story, actor, choice))
            self.assertIn(exit_step, steps)
            self.assertEqual([v for k,v in steps if k=="menu"],
                             [] if choice is None else ["08DF 0 0","08EA 0 1","08F3 0 2"])
            self.assertEqual([v for k,v in steps if k=="screen"],
                             [] if choice is None else ["prompt","options"])

    def test_live_check_rejects_wrong_counts_targets_and_screen_timing(self):
        steps = list(room.visit(self.rom, self.layout, 1, 0xA, None))
        steps.extend(room.visit(self.rom, self.layout, 2, 0xC, 1))
        steps.extend([("screen","outcome"), ("outcome","2 00")])
        rows = [(f,k,v) for f,(k,v) in enumerate(steps)]
        room.verify("prepare", rows, self.rom, self.layout)
        for kind, value in (("menu","08F3 0 2"), ("gate","08BB 2 C"), ("transfer","FB08B9 842"),
                            ("inline","FB08F8"), ("choice","08F5 1 2"), ("screen","prompt")):
            bad = rows.copy()
            index = steps.index((kind,value))
            bad[index] = (index,kind,value[:-1]+"0")
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError,"step"):
                room.verify("prepare", bad, self.rom, self.layout)
        index = steps.index(("screen","options"))
        rows[index], rows[index+1] = rows[index+1], rows[index]
        with self.assertRaisesRegex(ValueError, "step"):
            room.verify("prepare", rows, self.rom, self.layout)
