"""Award and rejection coverage for 56B and 56C on the dream room map."""
import json
import unittest
from tools import foxglove_chest_check as q,foxglove_door as door

u,t=q.u,q.t


class Chest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.m.d.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_regions(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0x56c:(0x75aa00,0x75ac88)})
        self.assertEqual([(p,len(d))for p,d in self.info['edits']],
                         [(0x411b1c,5),(0x75aa00,649),(0x71b250,82)])
        self.assertEqual(self.cart[0x75aa00:0x75aa0e],self.base[0x3b7fd2:0x3b7fe0])
        self.assertEqual(self.cart[0x3b7fb2:0x3b7fe5],self.base[0x3b7fb2:0x3b7fe5])
        self.assertEqual(self.cart[0x3cd984:0x3cd99e],self.base[0x3cd984:0x3cd99e])
        for layer in (t.m,door,t.items):
            for p,data in layer.event(self.base)['edits']:
                self.assertEqual(self.cart[p:p+len(data)],self.base[p:p+len(data)])
        with self.assertRaisesRegex(ValueError,'Expected Delphinium'):
            t.event(self.cart)

    def test_caller(self):
        for addr in (0x38153c,0x3b7fba,0x3b7fc7,0x3b7fcf,0x3b7fd3,0x3b7fdb,0x3b7fe0,0x3cd984,0x3cd99c):
            wrong=bytearray(self.base)
            wrong[addr]^=1
            with self.assertRaisesRegex(ValueError,'Changed dream chest commands'):
                t.source(wrong)

    def test_messages(self):
        self.assertEqual(t.LINES,{0x56c:(67844,)})
        self.assertEqual(set(self.info['paths']),{(i,j)for i in range(8)for j in range(2)})
        self.assertEqual(t.words(0,0),("It's a Tapir's Teardrop!",))
        self.assertEqual(t.words(1,1),('A Dream Gem!',))
        self.assertEqual(t.words(3,0),('Oh, look.',"A Tapir's Teardrop!"))
        self.assertEqual(t.words(6,1),('Great! A Dream Gem!',))
        self.assertEqual(t.words(7,1),('Wow! A Dream Gem!',))
        for (role,n),path in self.info['paths'].items():
            rows=t.words(role,n)
            self.assertLessEqual(len(rows),2)
            self.assertTrue(all(t.f.batch.width(row)<=128 for row in rows))
            self.assertEqual(len(path),sum((t.f.batch.width(row)+15)//16 for row in rows))
        self.assertEqual(len(set(self.info['marks'])),107)

    def test_evidence(self):
        report=dict(sha=u.SHA,proof=q.verify(),reader=q.probes())
        self.assertEqual(report['proof'],dict(pairs=24,ticks=24672,panels=36,marks=107,refusals=5,
                                              fireplace=['thomas-0','mikhail-0','stack']))
        self.assertEqual(report['reader'],dict(selectors=3072,probes=74184,hits=3622))
        self.assertEqual(report,json.loads((q.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())
