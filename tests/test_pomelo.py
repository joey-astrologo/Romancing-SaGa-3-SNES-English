import unittest
import re
import json
from tools import pomelo as u,pomelo_stage as stage,pomelo_report as report


class Pomelo(unittest.TestCase):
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
        self.assertEqual(len(u.layers()[0]['marks']),393)
        self.assertEqual(len(stage.entries()[0]['records']),18)
        self.assertEqual(len(u.town.LINES),15)

    def test_battle_only(self):
        self.assertEqual(u.combat.apply(u.parent.read()),u.build('town'))
        self.assertEqual(u.combat.apply(u.build('battle')),u.read())
        info=report.evidence()['battle']
        self.assertEqual([v['requests']for v in info['probes'].values()],[33,33])

    def test_thomas(self):
        a,b=[(layer.FINAL/'repair/long/field.tsv').read_bytes()for layer in (u.parent,u)]
        self.assertEqual(u.r.sha(a),u.r.sha(b))

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),20)
        for p in [u.ROOT,u.FINAL/'town',u.FINAL/'battle']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    name,_,anchor=url.partition('#')
                    self.assertTrue((p/name).is_file(),url)
                    if anchor:
                        self.assertIn(f'id="{anchor}"',(p/name).read_text())
