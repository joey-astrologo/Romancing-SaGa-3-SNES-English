import unittest
from tools import sloe as u,loquat_trial as trial


class Ship(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=u.DAMSON.read()
        cls.data=u.verify(cls.cart)

    def test_ship(self):
        d=self.data
        self.assertEqual(d['ending'],dict(abyss=23,epilogue=76,citron_markers=162))
        self.assertEqual(d['english']['requests'],132)
        self.assertEqual(d['english']['staff']-d['japanese']['staff'],-30)
        self.assertEqual(sum(item['pixels'] for item in d['panels']),4871)
        self.assertEqual([v['name'] for v in d['panels']][-3:],['Young boy','Sarah','Julian'])
        rows=u.trace(self.cart,u.folder(self.cart))
        calls=[i for i,(_,k,v) in enumerate(rows) if k=='request' and v=='AE8']
        self.assertEqual(len(calls),1)
        rows.pop(calls[0])
        with self.assertRaisesRegex(ValueError,'Wrong ship route'):
            u.route(rows)

    def test_movement_and_zones(self):
        d=self.data
        self.assertEqual((d['operations'],d['queued'],d['interaction']),(3782,163,9))
        self.assertEqual((d['movement_calls'],d['zones'],d['targets']),(28,16,41))
        self.assertEqual(d['references']['AE6'],['274 at F8:FE84'])
        self.assertEqual(d['references']['AF0'],['279 at F8:FEB1'])
        self.assertEqual(d['literal'],['572'])
        self.assertEqual(u.triggers.verify(trial.build(self.cart))['literal'],[])

    def test_detect_changes(self):
        bad=bytearray(self.cart)
        bad[0x38fe86]^=2
        with self.assertRaisesRegex(ValueError,'Ship orders'):
            u.triggers.movements(bad)
        zones=[]
        list(u.u.actors(self.cart,triggers=zones))
        bad=bytearray(self.cart)
        bad[zones[0][1]]^=1
        with self.assertRaisesRegex(ValueError,'map zones'):
            u.triggers.verify(bad)
