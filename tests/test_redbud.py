import json
import re
import unittest
from tools import redbud as t, redbud_stage as stage, redbud_report as report


class Redbud(unittest.TestCase):
    def test_recaptured(self):
        actual=stage.verify()
        self.assertEqual(json.loads(json.dumps(actual)),report.evidence())
        self.assertEqual(report.render(),(t.ROOT/'index.html').read_text())

    def test_battle_links(self):
        root=t.FINAL/'battle'
        page=(root/'index.html').read_text()
        self.assertEqual(page,stage.gallery(json.loads((root/'results.json').read_text())))
        for path in re.findall(r'(?:href|src)="([^"]+)"',page):
            self.assertTrue((root/path).is_file(),path)

    def test_release(self):
        dest=stage.patch.latest.DEST
        image=(dest/'RS3-English-Redbud-ExHiROM.sfc').read_bytes()
        patch=(dest/'RS3-JP-v1.1-to-English-Redbud-ExHiROM.ips').read_bytes()
        self.assertEqual(image,t.read())
        self.assertEqual(t.r.sha(patch),stage.PATCH)
        self.assertEqual(stage.patch.apply(t.r.rom_bytes(),patch),image)

    def test_selector_delta(self):
        def table(d):
            return (d/'safety/routing/selector/lookups.tsv').read_text().splitlines()
        old,new=table(t.prev.FINAL),table(t.FINAL)
        self.assertEqual(len(old),len(new))
        ids={i for i,(a,b) in enumerate(zip(old,new))if a!=b}
        self.assertEqual(len(ids),28)
        self.assertEqual(ids,{i for row in stage.entries()for i in row['events']})
        self.assertTrue(all(new[i].split()[1]=='4D' for i in ids))
        self.assertEqual(len({i for row in stage.entries() for i in row['records']}),54)
        self.assertNotIn(54385,stage.army.m.RECORDS)
        self.assertIn(0x92e,ids)

    def test_markers(self):
        def active(d):
            bank=(d/'bank/routes.bin').read_bytes()[-65536:]
            return {i+0x4d0000 for i,v in enumerate(bank)if v==49}
        after,before=active(t.FINAL),active(t.prev.FINAL)
        self.assertEqual((len(before),len(after)),(706,1331))
        self.assertLess(before,after)
        self.assertEqual(after-before,{pc for item in t.fields()[-2:] for pc in item['marks']})
        for bank in ('markers','markers43','markers44','markers53'):
            path='safety/routing/'+bank+'/routes.bin'
            self.assertEqual((t.FINAL/path).read_bytes(),(t.prev.FINAL/path).read_bytes())
