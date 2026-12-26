"""Early Pidona door responses and the ordinary Thomas entrance."""
import json
import unittest
from tools import foxglove_door_check as q

u,t=q.u,q.t


class Door(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.m.d.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_regions(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0x54c:(0x75a800,0x75a8ea)})
        self.assertEqual(len(set(self.info['marks'])),39)
        self.assertEqual([(hex(p),len(data))for p,data in self.info['edits'][-2:]],
                         [('0x75a800',235),('0x71b210',30)])
        self.assertEqual(self.cart[0x3b7019:0x3b702b],self.base[0x3b7019:0x3b702b])
        self.assertEqual(self.cart[0x3cdac1:0x3cdc4c],self.base[0x3cdac1:0x3cdc4c])
        for p,data in t.m.event(self.base)['edits']:
            self.assertEqual(self.cart[p:p+len(data)],self.base[p:p+len(data)])

    def test_answers(self):
        self.assertEqual(t.LINES,{0x54c:(66177,36787)})
        self.assertEqual(set(self.info['paths']),{None,0,1,2,3,4})
        self.assertEqual(t.ANSWERS[1],"Wow. The door's stuck.")
        self.assertEqual({role for role,stage in u.KEYS.values()if stage==3},set(range(8)))
        self.assertEqual({stage for role,stage in u.KEYS.values()if role==1},set(range(5)))
        wrong=bytearray(self.base)
        wrong[0x3cdacb]^=1
        with self.assertRaisesRegex(ValueError,'Changed locked door'):
            t.source(wrong)
        with self.assertRaisesRegex(ValueError,'Expected Delphinium'):
            t.event(self.cart)

    def test_evidence(self):
        report=dict(sha=u.SHA,proof=q.verify(),reader=q.probes())
        self.assertEqual(report['proof'],dict(pairs=12,ticks=19616,panels=22,marks=39))
        self.assertEqual(report['reader'],dict(selectors=3072,probes=74184,hits=3554))
        self.assertEqual(report,json.loads((q.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())
