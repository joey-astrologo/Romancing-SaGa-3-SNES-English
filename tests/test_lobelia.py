"""Integrated selector, timing and cartridge checks for the second pilot."""
import unittest
from tools import azalea_routes as a, lobelia as l, lobelia_review as review, kalmia_check as k


class Lobelia(unittest.TestCase):
    def test_both_high_banks(self):
        old = a.evidence(a.REFERENCE,a.cumin.SHA)
        batches = [*a.additions(),*l.fields()[:3]]
        want,count = a.expected(old,batches)
        self.assertEqual(count,75)
        self.assertEqual(want,a.evidence(k.ROOT/'route/trial',k.t.SHA))
        self.assertEqual(want['markers53/routes.bin'][:65536].count(b'1'),8047)
        # The original 391 low-bank routes remain present alongside the 705 new ones.
        origin = 65536+32769
        begin = origin + 0xb900
        self.assertEqual(want['markers53/routes.bin'][origin:begin],old['markers53/routes.bin'][origin:begin])
        self.assertEqual(want['markers53/routes.bin'][begin:origin+65536].count(b'1'),705)

    def test_high_boundaries(self):
        old = a.evidence(a.REFERENCE,a.cumin.SHA)
        for lo,hi in [(0x55b8ff,0x55b902),(0x55fc3c,0x55fc3e)]:
            with self.assertRaisesRegex(ValueError,'bank 55'):
                a.expected(old,[dict(events={0x636:(lo,hi)},marks=[lo])])
        valid = dict(events={0x636:(0x55b900,0x55b902)},marks=[0x55b900])
        got,_ = a.expected(old,[valid])
        self.assertEqual(got['markers53/routes.bin'][98305+0xb901],ord('1'))
        with self.assertRaisesRegex(ValueError,'Glyph collision'):
            a.expected(old,[dict(valid,marks=valid['marks']*2)])

    def test_inn_and_palace_are_both_preserved(self):
        self.assertEqual(review.early_miss(),[17368,19651,22299])
        self.assertEqual(review.restored(),54350)

    def test_first_combination_would_fail(self):
        self.assertEqual(review.verify(),[20281,50255,50321,53273])
        self.assertEqual((review.ROOT/'index.html').read_text(),review.gallery())
        trial = (l.REJECTED/'test.sfc').read_bytes()
        with self.assertRaisesRegex(ValueError,'Joined replay mismatch'):
            k.joined(l.REJECTED/'yarmouth',trial)

    def test_playable_pair(self):
        from tools import expanded_patch as patch, lobelia_report as report
        image = l.read()
        self.assertEqual(l.build(),image)
        data = report.evidence()
        self.assertEqual(data['safety'],l.safety())
        self.assertEqual(data['safety']['saves']['reloads'],27)
        rom = patch.latest.DEST/'RS3-English-Lobelia-ExHiROM.sfc'
        ips = patch.latest.DEST/'RS3-JP-v1.1-to-English-Lobelia-ExHiROM.ips'
        self.assertEqual(rom.read_bytes(),image)
        self.assertEqual(l.r.sha(ips.read_bytes()),data['patch'])
        self.assertEqual(patch.apply(l.r.rom_bytes(),ips.read_bytes()),image)
        self.assertEqual(report.render(),(l.ROOT/'index.html').read_text())
