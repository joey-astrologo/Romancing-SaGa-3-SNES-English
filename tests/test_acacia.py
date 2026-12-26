import json
import re
import unittest
from tools import acacia as u,acacia_stage as stage,acacia_report as report


class Acacia(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(json.loads(json.dumps(stage.verify())),report.evidence())

    def test_scope(self):
        old=u.parent.read()
        new=u.read()
        slot=u.t.f.slot
        self.assertEqual({k for k in range(3072)if old[slot(k):slot(k)+5]!=new[slot(k):slot(k)+5]},
                         set(u.town.LINES)|set(u.family.LINES)|set(u.t.LINES))
        self.assertEqual([len(p['marks'])for p in u.layers()],[447,171,124])
        self.assertEqual([len(e['records'])for e in stage.entries()],[14,4,15])
        self.assertEqual(new[0x3b8b58:0x3b8cab],old[0x3b8b58:0x3b8cab])
        self.assertEqual(new[slot(0x5aa):slot(0x5aa)+5],bytes(5))
        self.assertEqual(new[0x67a345:0x67a37c],old[0x67a345:0x67a37c])
        self.assertEqual(new[0x67a34d:0x67a350],bytes.fromhex('c01000'))
        self.assertEqual(u.town.f.batch.width(u.town.PAGES[46694][0][1]),149)

    def test_price(self):
        buyer=stage.prices.buyer
        for count in range(1,16):
            layers=buyer.panels('count'+str(count))
            self.assertEqual([layers[t][1]for t in (29740,30340,30940,31540)],
                             [count*price for price in (200,300,350,375)])
            self.assertEqual(layers[31540][0][0][2][-1],f"How 'bout {375*count}?")
        self.assertEqual(buyer.panels('empty')[29740][1],0)
        self.assertEqual(buyer.panels('quit')[32140][0][0][2],('Bah! Forget it then!',))

    def test_report(self):
        self.assertEqual(report.render(),(u.ROOT/'index.html').read_text())
        self.assertEqual(report.render().count('<img '),54)
        for p in [u.ROOT,u.FINAL/'town',u.FINAL/'family']:
            page=(p/'index.html').read_text()
            for url in re.findall(r'(?:href|src)="([^"]+)"',page):
                if url.startswith('#'):
                    self.assertIn(f'id="{url[1:]}"',page)
                else:
                    self.assertTrue((p/url).is_file(),url)
