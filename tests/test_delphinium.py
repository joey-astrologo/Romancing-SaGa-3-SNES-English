import json
import re
import unittest
from tools import delphinium as u, delphinium_stage as stage, delphinium_report as report


class Delphinium(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.f.a.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x46a,0x473,0x47f,0x480,0x485,0x486,0x500,0x501,0x624,0x625,0x626,0x627})
        layers=u.layers()
        self.assertEqual([len(p['marks'])for p in layers],[121,333,87,65])
        self.assertEqual(set(layers[1]['lines'])-set(stage.entries()[1]['records']),{49430,49798,49830})
        self.assertEqual([len(e['records']) for e in stage.entries()],[9,16,6,4])
        for part in layers:
            base=u.build(min(part['events']))
            self.assertEqual(u.f.c.q.yew.join(base,base,part['edits']),new)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),48)
        for p in [u.ROOT,u.FINAL/'pub',u.FINAL/'yarmouth']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
