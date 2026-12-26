import json
import re
import unittest
from tools import moss as u,moss_stage as stage,moss_report as report


class Moss(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.dark.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x4ab,0x4ac,0x4b0,0x4b1})
        self.assertEqual([len(p['marks'])for p in u.layers()],[804])
        self.assertEqual(len(stage.entries()[0]['records']),43)
        self.assertTrue(set(u.dark.PREVIOUS_LINES).isdisjoint(u.dark.LINES))
        for k,(start,end,sha)in u.dark.PREVIOUS.items():
            self.assertEqual(u.r.sha(new[start:end]),sha)
            self.assertEqual(new[slot(k)+2],0x73)
        self.assertEqual(new[0x750000:0x760000],old[0x750000:0x760000])

    def test_storage(self):
        p=u.pool.p
        cart=u.read()
        marks=u.layers()[0]['marks']
        p.validate(cart,marks)
        for loc in [p.BRANCH,p.CODE,*p.TABLES]:
            bad=bytearray(cart)
            bad[loc]^=1
            with self.assertRaises(ValueError):
                p.validate(bytes(bad),marks)
        with self.assertRaises(ValueError):
            p.validate(cart,marks[:-1])
        with self.assertRaises(ValueError):
            p.validate(cart,marks+marks[:1])

    def test_report(self):
        page=report.render()
        self.assertEqual(page,(u.ROOT/'index.html').read_text())
        self.assertEqual(page.count('<img '),50)
        for url in re.findall(r'(?:href|src)="([^"]+)"',page):
            if url.startswith('#'):
                self.assertIn(f'id="{url[1:]}"',page)
            else:
                self.assertTrue((u.ROOT/url).is_file(),url)
