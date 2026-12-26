import json
import re
import unittest
from tools import carnation as u, carnation_stage as stage, carnation_report as report


class Carnation(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.f.a.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x484,0x535,0x536,0x537,0x539,0x53f})
        first,second=u.layers()
        self.assertEqual([len(p['marks'])for p in (first,second)],[327,106])
        self.assertEqual(set(first['lines'])-set(stage.entries()[0]['records']),{50081,50085})
        self.assertEqual(len(stage.entries()[0]['records']),19)
        self.assertEqual(len(stage.entries()[1]['records']),5)
        self.assertEqual(u.speech.apply(u.build()[0]),new)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),30)
        for p in [u.ROOT,u.FINAL/'streets',u.FINAL/'battle']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
