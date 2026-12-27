import unittest
from tools import lobularia as m


class CastleReports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=m.castle.trial()

    def test_script(self):
        c=m.castle
        self.assertEqual(self.cart,m.read())
        self.assertEqual(self.cart[0x3dc000:0x3dd929],m.r.rom_bytes()[0x3dc000:0x3dd929])
        roster=c.a.src.roster(self.cart)
        for i,text in [(19,c.STORM+' Commander '+c.FAILED),
                       (76,'Lord , '+' '.join(c.LINES)),
                       (191,"I've been waiting... ... ... All forces advance!")]:
            self.assertEqual(i in c.a.src.LOCAL,i==191)
            self.assertEqual(' '.join(c.a.src.TAG.sub(' ',roster[i]['target']).split()),text)

    def test_live_values(self):
        c=m.castle
        ids={ident//256 for ident in c.samples('lords')}
        self.assertEqual(ids,set(range(48,96)))
        self.assertTrue(set(c.t.m.opponents(self.cart))<=ids)
        self.assertEqual(c.roles(self.cart),['Commander','Reaper','Gale Wind','Explosion',
                                            'Storm','Resourceful','Courageous','Ironwall'])
        self.assertEqual({(ident//256)%8 for ident in c.samples('roles')},set(range(8)))
        self.assertEqual({ident//256 for ident in c.samples('names')},set(range(1,15)))

    def test_capture_and_regressions(self):
        proof=m.verify(self.cart)
        self.assertEqual(sum(proof['samples'].values()),8398)
        self.assertEqual(proof['pictures'],99)
        self.assertEqual(sum(proof['earlier'].values()),35920)
