import json
import re
import unittest
from tools import violet as u, violet_stage as stage, violet_report as report


class Violet(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.rescue.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x4a5,0x4a6,0x4a7,0x5cf,0x5d2})
        self.assertEqual(old[u.gate.START:u.gate.END],new[u.gate.START:u.gate.END])
        layers=u.layers()
        self.assertEqual([len(p['marks'])for p in layers],[134,220])
        self.assertEqual([len(e['records']) for e in stage.entries()],[4,8])
        for part in layers:
            base=u.build(min(part['events']))
            self.assertEqual(u.f.c.q.yew.join(base,base,part['edits']),new)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),48)
        for p in [u.ROOT,u.FINAL/'gate']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
