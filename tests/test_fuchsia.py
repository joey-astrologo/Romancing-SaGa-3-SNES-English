import json
import re
import unittest
from tools import fuchsia as u, fuchsia_stage as stage, fuchsia_report as report


class Fuchsia(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.town.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x423,0x4a0,0x54c,0x5a1,0x5a2,0x5a3,0x5a4,0x5c8,0x5c9})
        self.assertEqual(old[u.monika.OLD:u.monika.OLD_END],new[u.monika.OLD:u.monika.OLD_END])
        self.assertNotIn(47145,stage.entries()[2]['records'])
        layers=u.layers()
        self.assertEqual([len(p['marks'])for p in layers],[133,39,158])
        self.assertEqual([len(e['records']) for e in stage.entries()],[9,2,8])
        for part in layers:
            base=u.build(min(part['events']))
            self.assertEqual(u.f.c.q.yew.join(base,base,part['edits']),new)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),36)
        for p in [u.ROOT,u.FINAL/'streets',u.FINAL/'door']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
