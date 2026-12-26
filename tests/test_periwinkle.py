import json
import re
import unittest
from tools import periwinkle as u, periwinkle_stage as stage, periwinkle_report as report


class Periwinkle(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.ports.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x5a0,0x610,0x62b,0x684,0x708,0x71f,0x724,0x8b8,0x8b9,0x8ba,0x8bb,0x8bc,
                          0x439,0x43a,0x43b,0x43c,0x44f})
        layers=u.layers()
        self.assertEqual([len(p['marks'])for p in layers],[90,111,231])
        self.assertEqual([len(e['records']) for e in stage.entries()],[21,5,8])
        for part in layers:
            base=u.build(min(part['events']))
            self.assertEqual(u.f.c.q.yew.join(base,base,part['edits']),new)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),42)
        for p in [u.ROOT,u.FINAL/'ports',u.FINAL/'news']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
