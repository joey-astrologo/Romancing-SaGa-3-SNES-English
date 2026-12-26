import json
import re
import unittest
from tools import crocus as c, crocus_stage as stage, crocus_report as report


class Crocus(unittest.TestCase):
    def test_proof(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_gallery(self):
        for root,page in [(c.ROOT,report.render()),(c.w.ROOT,stage.watch.gallery())]:
            self.assertEqual((root/'index.html').read_text(),page)
            for link in re.findall(r'(?:src|href)="([^"]+)"',page):
                self.assertTrue((root/link.split('#')[0]).is_file(),link)

    def test_release(self):
        dest=stage.patch.latest.DEST
        rom=(dest/'RS3-English-Crocus-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Crocus-ExHiROM.ips').read_bytes()
        self.assertEqual(rom,c.read())
        self.assertEqual(c.r.sha(patch),c.IPS)
        self.assertEqual(stage.patch.apply(c.r.rom_bytes(),patch),rom)

    def test_edge_change_is_only_new_text(self):
        old,new=[(root/'edges/routes.bin').read_bytes() for root in (c.j.FINAL,c.FINAL)]
        self.assertEqual([i for i,pair in enumerate(zip(old,new)) if pair[0]!=pair[1]],[3704,3705])
        self.assertEqual(new[3704:3708],b'1100')
        fields=c.fields()
        self.assertIn(0x4db901,fields[-1]['marks'])
        with self.assertRaisesRegex(ValueError,'cross-bank'):
            c.verify_edges(c.FINAL,fields[:-1])
