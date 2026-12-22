"""Event 846 must assemble from commands, pass an independent trace and reject damage."""
from contextlib import closing
import sqlite3
import unittest

from tools import opening as op, regression as reg


class OpeningCodec(unittest.TestCase):
    def test_operand_widths_and_byte_orders(self):
        for operation, args, expected in (
                ("set_word", (1, 72), "41 01 48 00"),
                ("goto", (0x848,), "32 08 48"),
                ("tail", (12, 1), "4F 30 0C 01"),
                ("fill", (0, 0x84, 0x49, 0), "48 00 03 84 49 00"),
                ("speech", ("*NPCname $02", "*newline", "*pause"), "4A 02 24 2C")):
            self.assertEqual(op.encode_one(op.Instruction(operation,args), {}), bytes.fromhex(expected))
        for invalid in (op.Instruction("unknown"), op.Instruction("set_byte",(0,256)),
                        op.Instruction("fill",(0,)), op.Instruction("wait",(1,2)),
                        op.Instruction("speech",("<FF>",))):
            with self.assertRaises(ValueError):
                op.encode_one(invalid, {})

    def test_truncated_or_unknown_records(self):
        for text in ("4F", "4F FF", "48 00 00", "48 00 04 01", "32 08", "41 01 48",
                     "20", "4A", "50", "50 2A", "51 2C", "10"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "Truncated|Unknown|Missing|zero-length"):
                op.decode(bytes.fromhex(text), {b"P":"　"})


class OpeningReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = reg.rom_bytes()
        cls.data = cls.rom[op.START:op.END]
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            cls.mapping = {bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")}
            cls.image, cls.layout = op.reassemble(db, cls.rom)
        cls.program = op.decode(cls.data, cls.mapping)

    def test_boundaries_and_complete_round_trip(self):
        rebuilt, layout = op.assemble(self.program, self.mapping)
        self.assertEqual(self.image, self.rom)
        self.assertIsNot(self.image, self.rom)
        self.assertEqual(reg.sha(rebuilt), op.DIGEST)
        self.assertEqual(rebuilt, self.data)
        self.assertEqual(layout, self.layout)
        self.assertEqual(len(layout), 110)
        self.assertEqual([p for p,n,i in layout if i.op=="speech"], [v[1] for v in reg.DIALOGUE.values()])
        self.assertEqual(sum(n for p,n,i in layout if i.op=="speech"), 138)
        self.assertEqual([addr for p,n,_ in layout for addr in range(p,p+n)], list(range(op.START,op.END)))
        self.assertEqual(self.rom[op.POINTERS:op.POINTERS+4], bytes.fromhex("99 0B 64 0D"))
        for pos in (op.POINTERS,op.POINTERS+2):
            damaged = bytearray(self.rom)
            damaged[pos] ^= 1
            with self.assertRaisesRegex(ValueError, "pointer bounds"):
                op.boundaries(damaged)

    def test_writer_obeys_instruction_data_and_rejects_overflow(self):
        program = self.program.copy()
        index = next(i for i, ins in enumerate(program) if ins.op == "wait")
        address = self.layout[index][0] + 1 - op.START
        program[index] = op.Instruction("wait", (11,))
        image, _ = op.assemble(program, self.mapping)
        self.assertEqual([i for i,(a,b) in enumerate(zip(self.data,image)) if a!=b], [address])
        self.assertEqual(image[address], 11)
        program.insert(index, op.Instruction("close"))
        with self.assertRaisesRegex(ValueError, "size changed"):
            op.assemble(program, self.mapping)

    def test_runner_rejects_tampered_instruction_table(self):
        with closing(sqlite3.connect((reg.WORK/"rs3.sqlite").as_uri()+"?mode=ro", uri=True)) as source, \
             closing(sqlite3.connect(":memory:")) as db:
            source.backup(db)
            for change, reason in (
                    ("DELETE FROM event_instructions WHERE offset=0x3C155F", "size changed"),
                    ("UPDATE event_instructions SET arguments='[65]' WHERE offset=0x3C141A", "program changed"),
                    ("UPDATE event_instructions SET size=size+1 WHERE offset=0x3C141A", "boundary changed")):
                with self.subTest(change=change):
                    self.assertEqual(db.execute(change).rowcount, 1)
                    with self.assertRaisesRegex(ValueError, reason):
                        op.reassemble(db, self.rom)
                    db.rollback()

    def test_bad_branch_name_pause_or_transfer_is_rejected(self):
        for offset, value in ((0x139D,4), (0x13A4,0x33), (0x1512,0x2A), (0x150A,3), (0x1563,0x47)):
            data = bytearray(self.data)
            data[offset-0x1399] = value
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                op.decode(bytes(data), self.mapping)

    def test_all_instructions_are_reachable_across_party_routes(self):
        steps = set()
        for route, actor in ((0,0),(1,3),(4,2),(5,1)):
            path = list(op.expected_steps(self.image, self.layout, route, False, False))
            joined = [int(s.split()[2],16) for s in path if " 17 " in s and len(s.split()[2])==2]
            self.assertEqual(joined, [n for n in (0,1,2,3,4,6) if n!=actor])
            steps.update(int(s[:6],16)-0xC00000 for s in path)
        self.assertTrue(all(p in steps for p,_,_ in self.layout))

    def test_reject_bad_action_registers_nested_name_or_handoff(self):
        path = list(op.expected_steps(self.image, self.layout, 4, True, False))
        def trace(steps):
            return ([(0,"event","846 FC 1399 1564")] + [(1,"step",s) for s in steps]
                    + [(2,"event","848 FC 1836 1867")])
        op.verify_steps(trace(path), self.image, self.layout, 4, True, False)
        for step in ("FC1408 17 830101", "7ED574 AD", "FC1562 848"):
            bad = path.copy()
            bad[bad.index(step)] = step[:-1] + "0"
            with self.assertRaisesRegex(ValueError,"846 step"):
                op.verify_steps(trace(bad), self.image, self.layout, 4, True, False)
        with self.assertRaises(ValueError):
            op.verify_steps(trace(path[:-1]), self.image, self.layout, 4, True, False)
