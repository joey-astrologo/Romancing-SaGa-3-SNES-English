import json
import re
import unittest
from tools import daisy as u, daisy_stage as stage, daisy_report as report


class Daisy(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.palace.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x4ad,0x4ae,0x56b,0x56c})
        self.assertEqual(old[0x3cca5b:0x3cca73],new[0x3cca5b:0x3cca73])
        layers=u.layers()
        self.assertEqual([len(p['marks'])for p in layers],[504,162])
        self.assertEqual([len(e['records']) for e in stage.entries()],[4,3])
        self.assertNotIn(67844,stage.entries()[0]['records'])
        self.assertEqual(u.build(0x56b),u.palace.build(old))
        for addr,data in u.rewards.g.layers()[1]['edits']:
            if addr!=slot(0x56c):
                self.assertEqual(new[addr:addr+len(data)],u.rewards.g.parent.read()[addr:addr+len(data)])

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),40)
        for p in [u.ROOT,u.FINAL/'chests']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
