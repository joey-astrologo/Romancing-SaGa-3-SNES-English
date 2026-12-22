"""Bank FC placement, selector scope and replay evidence for event 846."""
import unittest

from tools import opening, opening_relocation as trial, regression as reg, relocation, sfc


class OpeningImage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = reg.rom_bytes()
        cls.image, cls.report = trial.build(cls.rom)

    def test_exact_trial(self):
        self.assertEqual(reg.sha(self.image), "384e0e32328521e194d203fa24581b1b5fecdd169cf1c3a84d87b5e737224d00")
        self.assertEqual(self.report["changed_bytes"], 501)
        self.assertEqual(self.report["checksum"], "1DA4")
        self.assertEqual(self.image[0x1B86:0x1B8A], bytes.fromhex("22 30 E0 FC"))
        self.assertEqual(self.image[0x3CE036:0x3CE039], bytes.fromhex("C9 46 08"))
        self.assertEqual(self.image[0x3CE060:0x3CE22B], self.rom[opening.START:opening.END])
        restored = bytearray(self.image)
        for pos, size in ((0x1B86,4), (0xFFDC,4), (0x3CE030,34), (0x3CE060,459)):
            restored[pos:pos+size] = self.rom[pos:pos+size]
        self.assertEqual(restored, self.rom)

    def test_shared_boundaries_and_original_data(self):
        ranges = list(sfc.event_ranges(self.rom))
        self.assertEqual(len(ranges), 3072)
        self.assertEqual(list(sfc.event_ranges(self.image)), ranges)
        self.assertEqual([(a,b) for _,_,a,b in ranges[0x845:0x849]], [
            (0x3C12E6,0x3C1399), (0x3C1399,0x3C1564),
            (0x3C1564,0x3C1836), (0x3C1836,0x3C1867)])
        for _,_,a,b in ranges:
            self.assertEqual(self.image[a:b], self.rom[a:b])

    def test_reject_overlap_overflow_and_stacking(self):
        with self.assertRaisesRegex(ValueError, "pristine"):
            trial.build(relocation.build(self.rom)[0])
        for code, start in ((0x3CE028,trial.START), (trial.CODE,0x3CE051),
                            (trial.CODE,0x3CEBB6), (0x3D0000,0x3D0040)):
            with self.subTest(code=code, start=start), self.assertRaises(ValueError):
                relocation.event_edits(self.rom, opening, code, start)

    def test_reject_wrong_hook_operands_gaps_and_original_data(self):
        edits = relocation.event_edits(self.rom, opening, trial.CODE, trial.START)
        for pos in (0x1B86,0xFFDC,0x3C008A,0x3C008C,0x3C1398,0x3C1399,0x3C1564,
                    0x3CE037,0x3CE052,0x3CE060,0x3CE22A,0x3CE22B):
            bad = bytearray(self.image)
            bad[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                relocation.audit_spans(self.rom, bad, edits, trial.END, event=opening.EVENT, start=trial.START)


class OpeningTrace(unittest.TestCase):
    rows = [(1,"selector","846"), (1,"event","846 FC E060 E22B"),
            (2,"step","FCE060 33"), (2,"fetch","E060"), (5,"fetch","FCE1D0"),
            (6,"step","7ED56D 8C"), (6,"fetch","D56D"), (7,"fetch","FCE1D2"),
            (8,"step","FCE229 848"), (8,"selector","848"), (8,"event","848 FC 1836 1867")]
    base = [(1,"event","846 FC 1399 1564"), (2,"step","FC1399 33"), (2,"fetch","1399"),
            (5,"fetch","FC1509"), (6,"step","7ED56D 8C"), (6,"fetch","D56D"),
            (7,"fetch","FC150B"), (8,"step","FC1562 848"), (8,"event","848 FC 1836 1867")]

    def test_only_script_addresses_change(self):
        self.assertEqual(trial.original_trace(self.rows), self.base)
        for index, value in ((0,"845"), (1,"846 FC E060 E22C"), (2,"FC1399 33"), (3,"1399"),
                             (4,"FCE22B"), (5,"7ED575 8C"), (6,"D56E"), (7,"FCE1D1"),
                             (8,"FCE229 847"), (10,"848 FC E060 E22B")):
            bad = self.rows.copy()
            bad[index] = (*bad[index][:2],value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                relocation.compare_rows(self.base, trial.original_trace(bad))

    def test_frame_order_and_selector_required(self):
        early = self.rows.copy()
        early[5] = (5,*early[5][1:])
        for bad in (early,self.rows[1:],self.rows[:-1],self.rows[:1]+self.rows,
                    self.rows+[self.rows[2]]):
            with self.assertRaises(ValueError):
                relocation.compare_rows(self.base, trial.original_trace(bad))

    def test_both_neighbors_reach_their_last_jump(self):
        for route, number, start, end in ((2,"845","FC12E6","FC1396"), (3,"847","FC1564","FC1833")):
            rows = [(1,"event",number), (1,"adjacent",start), (2,"adjacent",end)]
            self.assertEqual(trial.check_neighbor(rows,route),2)
            for bad in (rows[1:], rows[:-1], rows[:2]+[(2,"adjacent","FC1399")]+rows[2:]):
                with self.assertRaises(ValueError):
                    trial.check_neighbor(bad,route)

    def test_pairs_cover_each_protagonist_and_name_path(self):
        self.assertEqual(set(trial.CASES), {"julian","mikhail","fixed","renamed",
                         "tavern-julian","tavern-thomas","tavern-sarah","tavern-ellen","tavern-khalid"})
        self.assertEqual({route for name,route in trial.CASES.items() if name.startswith("tavern-")},
                         set(opening.PARTY) | {3})
