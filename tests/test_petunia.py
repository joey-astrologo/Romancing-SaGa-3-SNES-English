import json
import re
import unittest
from tools import petunia as p, petunia_stage as stage, petunia_report as report


class Petunia(unittest.TestCase):
    def test_proof(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_gallery(self):
        for root,page in [(p.ROOT,report.render()),(p.FINAL/'battle',p.g.gallery(p.FINAL/'battle')),
                          (p.FINAL/'sinon',stage.sinon.gallery(p.FINAL/'sinon'))]:
            self.assertEqual((root/'index.html').read_text(),page)
            for link in re.findall(r'(?:src|href)="([^"]+)"',page):
                if not link.startswith('#'):
                    self.assertTrue((root/link.split('#')[0]).is_file(),link)

    def test_patch(self):
        dest=stage.patch.latest.DEST
        rom=(dest/'RS3-English-Petunia-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Petunia-ExHiROM.ips').read_bytes()
        self.assertEqual(rom,p.read())
        self.assertEqual(p.r.sha(patch),p.IPS)
        self.assertEqual(stage.patch.apply(p.r.rom_bytes(),patch),rom)

    def test_scope(self):
        base,cart=p.a.read(),p.read()
        self.assertEqual({i for i in range(3072)if cart[0x410000+i*5:0x410005+i*5]!=
                          base[0x410000+i*5:0x410005+i*5]},{0x47b})
        self.assertEqual(cart[0x3b29ee:0x3b2b35],base[0x3b29ee:0x3b2b35])
        self.assertEqual(cart[0x4f83c8:0x4f86c0],base[0x4f83c8:0x4f86c0])
        self.assertEqual(cart[0x4f86ef:0x4f86f1],bytes.fromhex('3b0a'))
        self.assertEqual(cart[0x4f86f1:0x4f86fd],base[0x3b29fc:0x3b2a08])
        self.assertEqual(cart[0x4d0000:0x4e0000],base[0x4d0000:0x4e0000])
