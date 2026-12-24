"""Window interpretation, conservative compilation, and the isolated castle trial."""
from pathlib import Path
import tempfile
import unittest

from tools import batch, regression as r, sfc, window_batch as compiler, window_check, windows as w


class Windows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = r.rom_bytes()
        cls.bounds = {e:(a,b) for e,_,a,b in sfc.event_ranges(cls.rom)}
        cls.report,cls.image,cls.info = window_check.build()

    def test_decode_all_pilots_and_castle(self):
        for e in batch.PILOT|{0x840,0x716,0x71B,0x71C}:
            start,stop = self.bounds[e]
            ops = w.decode(self.rom,start,stop)
            self.assertEqual(b"".join(op.encode() for op in ops.values()),self.rom[start:stop])
            self.assertEqual(ops[max(ops)].end,stop)
        castle = w.decode(self.rom,*self.bounds[0x840])
        self.assertNotIn(0x3C0D45,castle)  # 48 in the operand of 41 is not a fill.
        self.assertNotIn(0x3C0D25,castle)  # second byte of a Japanese glyph
        room = w.decode(self.rom,*self.bounds[0x401])
        self.assertEqual(room[0x3B08F5].successors(),(0x3B08F6,0x3B08F8))
        self.assertEqual(room[0x3B08F6].args,(0x40D,))

    def test_reject_malformed_scripts(self):
        for raw in ("20","4F","48 01 04 01","4E 01 20 4D","33 01 02 04","26 50",
                    "4E 00","25 26 51 27 2F","3C FF 01 00","4F FF","33 01 00 2E 00"):
            data = bytes.fromhex(raw)
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                w.decode(data,0,len(data))

    def test_two_windows_and_automatic_advance(self):
        state = w.State()
        for op in (w.Op(0,0x3C,(0,14,0x22)),w.Op(4,0x51),w.Op(5,0x4D),w.Op(6,0x29)):
            state = state.step(self.rom,op)
        self.assertEqual(state.current,w.Window(9,3))
        self.assertEqual(state.windows[0],w.Window(14,4,1,0,14))
        state = state.step(self.rom,w.Op(7,0x28))
        self.assertEqual(state.current,w.Window(14,4,row=1))
        state = state.step(self.rom,w.Op(8,0x2A))
        self.assertEqual(state.current,w.Window(9,3))
        win = state.current
        for _ in range(8):
            win = win.draw()
        self.assertEqual((win.col,win.phase),(7,0))
        self.assertEqual(win.draw().draw(),w.Window(9,3,row=1))
        self.assertEqual(win.newline().newline().newline(),w.Window(9,3,row=2,scrolls=1))

    def test_inherited_size_and_branch_ambiguity(self):
        for raw in ("29 51 2A","4D 33 01 01 4E 02 4F 1D 29 51 2A"):
            data = bytes.fromhex(raw)
            ops = w.decode(data,0,len(data))
            states = w.flow(self.rom,ops)
            self.assertGreater(len({win.width for _,win in states[len(data)-2]}),1)
        state = w.State(preset=1).step(self.rom,w.Op(0,0x51))
        self.assertEqual((state.active,state.current),(1,w.Window(9,3,auto=True)))
        self.assertEqual(state.step(self.rom,w.Op(0,0x51)).current.col,1)

    def test_timing_and_scroll_guards(self):
        win = w.Window(9,3)
        self.assertEqual(compiler.compile_line(list("Ellen"),win,1)["issue"],"extra dispatches")
        self.assertEqual(compiler.compile_line(list("Ellen"),w.Window(2,1),4)["issue"],"would scroll")
        self.assertEqual(compiler.compile_line(["W","*pause","W"],win,10)["issue"],"multiple pages")
        result = compiler.compile_line(list("Ellen"),win,4)
        self.assertEqual(result["padding"],2)
        self.assertTrue(result["payload"].endswith("4e01504e0150"))

    def test_skip_relink_and_integrity(self):
        rom = bytes.fromhex("4E 02 50 51 2C 2A")
        ops = w.decode(rom,0,len(rom))
        edit = dict(offset="000002",stop="000004",payload="50818283")
        self.assertEqual(compiler.assemble(rom,ops,[edit]),bytes.fromhex("4E 04 50 81 82 83 2C 2A"))
        for changes in ([edit,edit],[dict(edit,payload="50"*256)],[dict(edit,stop="000005")],
                        [dict(edit,offset="000000")]):
            with self.assertRaises(ValueError):
                compiler.assemble(rom,ops,changes)
        with self.assertRaisesRegex(ValueError,"Stale"):
            compiler.assemble(bytes(6),ops,[edit])

    def test_batch_matches_and_holds(self):
        stats = self.report["stats"]
        self.assertEqual((stats["events"],stats["passages"],stats["decoded"]),(182,547,182))
        self.assertEqual(stats["sizes"],{"9x3":341,"14x4":76,"7x1":20,"6x6":3,"15x12":3})
        self.assertEqual((stats["copies"],stats["outside_pilot"]),(40,69))
        events = self.report["events"]
        self.assertEqual(stats["calling_events"],78)
        self.assertEqual(stats["after_call"],20)
        self.assertEqual(stats["outcomes"].get("event review",0),0)
        self.assertEqual(events["48F"]["passages"][0]["issue"],"ambiguous window")
        self.assertNotIn("copy",events["48F"])
        self.assertGreater(events["49F"]["open_entries"],0)
        for key,line in (("4E3",46173),("631",79348)):
            item, = [p for p in events[key]["passages"] if p["line"]==line]
            self.assertTrue(item["after_call"])
            self.assertIn("payload",item)
        for e in batch.PILOT:
            if f"{e:03X}" not in events:
                self.assertEqual(e,0x849)  # Timed ride is outside the candidate sample.
                continue
            self.assertNotIn("copy",events[f"{e:03X}"])
        self.assertEqual(events["84A"]["passages"][-1]["issue"],"pause layout")
        self.assertEqual(events["722"]["passages"][4]["issue"],"extra dispatches")
        self.assertEqual(events["840"]["passages"][0]["issue"],"shared window or exit")
        self.assertEqual(events["4BA"]["passages"][0]["issue"],"ambiguous window")

    def test_every_sampled_event_is_modeled(self):
        events = self.report["events"]
        self.assertFalse([n for n,event in events.items() if "issue" in event])
        for key,size in (("8A7",(9,3)),("B1B",(15,12))):
            self.assertNotIn("copy",events[key])
            passages = events[key]["passages"]
            self.assertEqual(len(passages),3)
            self.assertTrue(all((p["width"],p["height"])==size and "issue" in p for p in passages))

    def test_arrest_and_shared_windows(self):
        events = self.report["events"]
        passages = [p for n in ("40D","412","8CF") for p in events[n]["passages"]]
        self.assertEqual(len(passages),9)
        self.assertEqual({(p["width"],p["height"]) for p in passages},{(9,3)})
        self.assertEqual([p["line"] for p in passages if "payload" in p],[62742])
        self.assertNotIn("copy",events["8CF"])
        self.assertEqual([p["issue"] for p in events["8CF"]["passages"][:2]],["shared window or exit"]*2)
        self.assertEqual(events["B59"]["passages"][0]["issue"],"ambiguous window")
        self.assertEqual(events["B59"]["open_entries"],5)

    def test_tornado_batch(self):
        events = self.report["events"]
        batch = [p for key in ("852","853","858") for p in events[key]["passages"]]
        self.assertEqual(len(batch),10)
        self.assertEqual([p["line"] for p in batch if "payload" in p],[61063,61089])
        self.assertEqual(sum(p["width"]==9 for p in batch),9)
        self.assertEqual(events["859"]["passages"][0]["issue"],"no active window")
        self.assertNotIn("copy",events["859"])

    def test_choice_passages_stay_out_of_automatic_copies(self):
        events = self.report["events"]
        passages = []
        for key in ("033","447","478","528","95F","AAE"):
            event = events[key]
            self.assertNotIn("issue",event)
            self.assertNotIn("copy",event)
            passages.extend(event["passages"])
        self.assertEqual(len(passages),14)
        self.assertEqual(sum("width" in p for p in passages),12)
        self.assertTrue(all("issue" in p and "payload" not in p for p in passages))

    def test_formerly_unsupported_destinations(self):
        ids = """01E 020 032 041 045 047 057 0D2 430 46B 47C 48E 494 505 510 542 554 569
                 57D 58C 5D6 5DB 5E0 630 633 635 636 637 63D 64D 65F 679 6A3 725 75C 859
                 85B 8F9 90B 910 95E AB6 B59 B5A""".split()
        self.assertEqual(len(set(ids)),44)
        for key in ids:
            event = self.report["events"][key]
            self.assertNotIn("issue",event,key)
            self.assertNotIn("assembly_issue",event,key)
        self.assertEqual(sum(len(self.report["events"][key]["passages"]) for key in ids),141)
        self.assertNotIn("copy",self.report["events"]["045"])

    def test_castle_copy(self):
        event = self.report["events"]["840"]
        item = event["passages"][1]
        self.assertEqual((item["line"],item["padding"]),(58427,1))
        self.assertEqual([row["pixels"] for row in item["rows"]],[136,91,98])
        self.assertEqual(bytes.fromhex(item["payload"]).count(b"\x24"),1)
        self.assertEqual(self.image[0x3CE060:0x3CE263],bytes.fromhex(event["copy"]))
        self.assertEqual(self.image[0x3CE109:0x3CE10D],bytes.fromhex("2B 20 2C 2A"))
        self.assertEqual(self.info["sha256"],"96aa997a07e47e31528dafbc944da89d298795d0948e9377a12a893fb5f5131c")

    def test_readback_rejects_bad_cursor_phase_and_target(self):
        rom = bytes.fromhex("4D 28 51 2C")
        ops = {1:w.decode(rom,0,4)}
        rows = """1 001 step C00000 4D 00 00 00 0000 0000 00
2 001 step C00001 28 01 00 00 0000 0000 00
4 001 step C00002 51 01 00 01 0309 0000 00
4 001 glyph C00003 2C 01 00 01 0309 0000 00
4 001 return C00003 2C 01 00 01 0309 0001 0E
5 001 step C00003 2C 01 00 01 0309 0001 0E"""
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp)/"windows.tsv"
            log.write_text(rows)
            self.assertEqual(window_check.verify_log(log,rom+self.rom[4:],ops)["draws"],1)
            for a,b in (("0309","040E"),("0001 0E","0001 00"),("glyph C00003","glyph C00002"),
                        ("step C00003","step C00001"),("0001 0E","0002 0E")):
                log.write_text(rows.replace(a,b))
                with self.assertRaises(ValueError):
                    window_check.verify_log(log,rom+self.rom[4:],ops)
