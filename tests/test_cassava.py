import unittest
import re
import json
from tools import cassava as u,cassava_stage as stage,cassava_report as report


class Cassava(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_palace(self):
        for f in ('field.tsv','boss.tsv','screens.z','t24617.png','w24616.bin'):
            a,b=[(layer.FINAL/'routes/narcissus/third'/f).read_bytes()for layer in (u.parent,u)]
            self.assertEqual(a,b)

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.town.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         set(u.town.LINES)|set(u.ship.BOUNDS))
        self.assertEqual([len(p['marks'])for p in u.layers()],[587,199])
        self.assertEqual([len(p['records'])for p in stage.entries()],[18,5])

    def test_thomas(self):
        a,b=[(layer.FINAL/'repair/long/field.tsv').read_bytes()for layer in (u.parent,u)]
        self.assertEqual(u.r.sha(a),u.r.sha(b))

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),22)
        for p in [u.ROOT,u.FINAL/'town',u.ship.FINAL]:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    name,_,anchor=url.partition('#')
                    self.assertTrue((p/name).is_file(),url)
                    if anchor:
                        self.assertIn(f'id="{anchor}"',(p/name).read_text())
