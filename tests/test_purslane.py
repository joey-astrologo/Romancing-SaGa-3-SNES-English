import unittest
import re
import json
from tools import purslane as u,purslane_stage as stage,purslane_report as report


class Purslane(unittest.TestCase):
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
                         set(u.town.LINES))
        self.assertEqual(len(u.layers()[0]['marks']),325)
        self.assertEqual(len(stage.entries()[0]['records']),15)
        self.assertEqual(u.build(0x711),u.combat.apply(old))
        self.assertEqual(u.combat.apply(u.build('battle')),new)

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),16)
        for p in [u.ROOT,u.FINAL/'faros',u.FINAL/'battle']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
