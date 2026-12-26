import json
import re
import unittest
from tools import alyssum as u, alyssum_stage as stage, alyssum_report as report


class Alyssum(unittest.TestCase):
    def test_evidence(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_combination(self):
        before=u.parent.read()
        cart=u.read()
        slot=u.f.a.f.slot
        self.assertEqual({k for k in range(3072)if cart[slot(k):slot(k)+5]!=before[slot(k):slot(k)+5]},
                         {k for group in stage.entries()for k in group['events']})
        layers=u.layers()
        self.assertEqual([len(g['marks'])for g in layers],[185,718,295])
        for info in layers:
            control=u.build(min(info['events']))
            for a,d in info['edits']:
                self.assertEqual(control[a:a+len(d)],before[a:a+len(d)])
                self.assertEqual(cart[a:a+len(d)],d)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),34)
        for p in [u.ROOT,u.FINAL/'seahawk',u.FINAL/'firm']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
