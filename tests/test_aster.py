import json
import re
import unittest
from tools import aster as a, aster_stage as stage, aster_report as report


class Aster(unittest.TestCase):
    def test_proof(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_gallery(self):
        for root,page in [(a.ROOT,report.render()),(report.study,stage.sisters.gallery(report.study))]:
            self.assertEqual((root/'index.html').read_text(),page)
            for link in re.findall(r'(?:src|href)="([^"]+)"',page):
                if not link.startswith('#'):
                    self.assertTrue((root/link.split('#')[0]).is_file(),link)

    def test_patch(self):
        dest=stage.patch.latest.DEST
        rom=(dest/'RS3-English-Aster-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Aster-ExHiROM.ips').read_bytes()
        self.assertEqual(rom,a.read())
        self.assertEqual(a.r.sha(patch),a.IPS)
        self.assertEqual(stage.patch.apply(a.r.rom_bytes(),patch),rom)

    def test_exact_reader(self):
        cart=a.read()
        a.p.check_reader(cart)
        for pos in [0x5420c7,0x5420f6,0x6b0a87,0x6b0b12,0x4f85a3]:
            bad=bytearray(cart)
            bad[pos]^=1
            with self.assertRaises(ValueError):
                a.p.check_reader(bad)
        prior=a.h.read()
        diff={n for n in range(3072)if cart[0x410000+n*5:0x410005+n*5]!=prior[0x410000+n*5:0x410005+n*5]}
        self.assertEqual(diff,{0x47c,0x47e})
        self.assertEqual(cart[0x3b29ee:0x3b2b35],prior[0x3b29ee:0x3b2b35])
        self.assertEqual(cart[0x4d0000:0x4e0000],prior[0x4d0000:0x4e0000])
