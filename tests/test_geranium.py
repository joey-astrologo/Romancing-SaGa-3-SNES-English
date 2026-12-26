import json
import re
import unittest
from tools import geranium as u, geranium_stage as stage, geranium_report as report


class Geranium(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.cave.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x4a2,0x4a3,0x4a4,0x4a9,0x8bd,0x56c})
        self.assertEqual(old[0x3b7fb2:0x3b7fe5],new[0x3b7fb2:0x3b7fe5])
        layers=u.layers()
        self.assertEqual([len(p['marks'])for p in layers],[258,107])
        self.assertEqual([len(e['records']) for e in stage.entries()],[14,1])
        for part in layers:
            base=u.build(min(part['events']))
            self.assertEqual(u.f.c.q.yew.join(base,base,part['edits']),new)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),48)
        for p in [u.ROOT,u.FINAL/'chest']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
