"""The visitors at Muse’s house and seven neighbors in Pidona."""
import unittest
from tools import foxglove_follow_check as c, foxglove_town_check as z


class Visitors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent=c.v.nigella.read()
        cls.item=c.v.event(cls.parent)
        cls.house=c.v.build(cls.parent)
        cls.town=z.t.event(cls.house)
        cls.cart=z.t.build(cls.house)

    def test_visitors(self):
        self.assertEqual(c.r.sha(self.house),c.u.SHA)
        self.assertEqual(self.item['events'],{0x553:(0x4ff5a8,0x4ffb6a)})
        self.assertEqual(set(self.item['pages']),{0,2,3,4,5,6,7})
        self.assertEqual([len(self.item['pauses'][i])for i in c.v.ROLES],[1,2,3,2,2,2,2])
        self.assertEqual(self.house[0x4ffb6a-47:0x4ffb6a],self.parent[0x3b75c7:0x3b75f6])
        self.assertEqual(self.house[0x3b750a:0x3b75f6],self.parent[0x3b750a:0x3b75f6])
        self.assertEqual(c.v.title(2),'Lord @,')
        self.assertEqual(c.v.title(7),'Lady @,')
        self.assertEqual(c.v.title(6),'@,')

    def test_routing(self):
        self.assertEqual(c.r.sha(self.cart),z.u.SHA)
        info=z.layer(self.parent)
        self.assertEqual(set(info['events']),{0x553,0x53a,0x53b,0x53c,0x53d,0x53e,0x540,0x541})
        self.assertEqual(len(set(info['marks'])),528)
        self.assertEqual(set(z.t.LINES.values()),set(z.t.PAGES))
        self.assertEqual(self.cart[0x3b69df:0x3b6b61],self.parent[0x3b69df:0x3b6b61])
        for n,(a,b)in info['events'].items():
            f=c.v.f
            self.assertEqual(f.event_direct.SLOT.unpack_from(self.cart,f.slot(n)),(a&65535,0x4f,b&65535))
            self.assertEqual(self.cart[b],0)
        self.assertEqual(set(z.MAPS),set(self.town['events']))

    def test_controllers(self):
        for key in c.u.ALL:
            before,after=[c.u.inputs(key,en)[0]for en in (False,True)]
            changes=[]if key=='thomas'else[t+i for t in c.u.EXTRA[int(key[0])]for i in range(3)]
            self.assertEqual(changes,[i for i in range(len(before))if before[i]!=after[i]])
        for key in z.u.ALL:
            before,after=[z.u.inputs(key,en)[1]for en in (False,True)]
            self.assertEqual([i for i in range(len(before))if before[i]!=after[i]],
                             list(range(29710,29713))if key=='arch'else[])
            self.assertEqual(before[:26300],z.u.inputs('west',True)[1][:26300])

    def test_guards(self):
        for image,addresses,fn in [(self.parent,[0x3cded8,0x4ff5a8,0x745e85],c.v.event),
                                   (self.house,[0x3b69df,0x4fec30,0x38114b],z.t.event)]:
            for i in addresses:
                bad=bytearray(image)
                bad[i]^=1
                with self.subTest(address=i),self.assertRaises(ValueError):
                    fn(bad)
        with self.assertRaisesRegex(ValueError,'Changed event layer'):
            c.verify(image=self.parent)
        with self.assertRaisesRegex(ValueError,'Changed town layer'):
            z.verify(image=self.house)

    def test_visitor_recordings(self):
        self.assertEqual(c.verify(),dict(pairs=14,ticks=85242,panels=76,marks=256))
        self.assertEqual(c.probes(),dict(selectors=3072,marks=256,branches=276,bank=74184))
        self.assertEqual(c.gallery(),(c.ROOT/'index.html').read_text())

    def test_town_recordings(self):
        self.assertEqual(z.verify(),dict(pairs=6,ticks=37674,panels=10,marks=272))
        self.assertEqual(z.probes(),dict(selectors=3072,marks=528,branches=276,bank=74184))
        self.assertEqual(z.gallery(),(z.ROOT/'index.html').read_text())
