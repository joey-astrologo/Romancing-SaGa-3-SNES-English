import unittest
from tools import caladium as m


class CommanderReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=m.reports.trial()

    def test_steam_and_controls(self):
        r=m.reports
        self.assertEqual(self.cart,m.read())
        self.assertEqual(self.cart[0x3dc000:0x3dd929],m.r.rom_bytes()[0x3dc000:0x3dd929])
        roster=r.a.src.roster(self.cart)
        for i,parts in r.CUES.items():
            self.assertNotIn(i,r.a.src.LOCAL)
            text=' '.join(r.a.src.TAG.sub(' ',roster[i]['target']).split())
            tail=''.join(r.INIT) if i==22 else r.ENDINGS[i]
            self.assertEqual(text,''.join(parts)+' '+tail)

    def test_order_slots(self):
        r=m.reports
        orders=r.b.c.names(self.cart)[192]
        self.assertEqual(set(orders),set(range(49)))
        self.assertEqual(set(r.samples('strategies')),{(slot+1)*256+22 for slot in orders})
        for slot,title in orders.items():
            points=m.expected((slot+1)*256+22,0,'strategies',{},orders)
            xs=[x for x,y in points if 39<=y<55]
            self.assertLessEqual(abs(min(xs)+max(xs)-255),8,title)

    def test_captures(self):
        proof=m.verify(self.cart)
        self.assertEqual(sum(proof['samples'].values()),12022)
        self.assertEqual(proof['pictures'],115)
        self.assertEqual(sum(m.previous().values()),42000)
