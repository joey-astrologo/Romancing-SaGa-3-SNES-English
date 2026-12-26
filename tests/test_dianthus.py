import json
import re
import unittest
from tools import dianthus as u, dianthus_stage as stage, dianthus_report as report


class Dianthus(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        s=u.forest
        slot=s.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         {0x49f,0x4a1,0x569,0x573})
        self.assertEqual([len(p['marks'])for p in u.layers()],[104,343])
        self.assertEqual([len(e['records'])for e in stage.entries()],[5,11])
        self.assertEqual(new[s.OLD:s.LIMIT],old[s.OLD:s.LIMIT])
        self.assertEqual(new[s.MASK:s.MASK+len(s.OLD_BITS)],s.OLD_BITS)
        self.assertEqual(old[slot(0x49f):slot(0x49f)+5],bytes.fromhex('957c44bf7d'))
        for part in u.layers():
            base=u.build(min(part['events']))[1]
            self.assertEqual(u.f.c.q.yew.join(base,base,part['edits']),new)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),32)
        for p in [u.ROOT,u.FINAL/'muse',u.FINAL/'battle']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
