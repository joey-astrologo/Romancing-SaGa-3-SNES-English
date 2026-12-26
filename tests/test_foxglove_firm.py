"""Fullbright’s business proposal after the return from the palace."""
import json
import unittest
from tools import foxglove_firm_check as q

a,u=q.a,q.u


class Merchant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=a.flax.read()
        cls.info=a.event(cls.base)
        cls.cart=a.build(cls.base)

    def test_layout(self):
        self.assertEqual(a.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0x542:(0x75d4e8,0x75d9d3),0x543:(0x753080,0x753a06),
                                             0x544:(0x75d000,0x75d04d),0x545:(0x75d100,0x75d127)})
        self.assertEqual(len(self.info['marks']),718)
        self.assertEqual(len(set(self.info['marks'])),718)
        for event,(lo,hi)in self.info['events'].items():
            self.assertEqual(a.f.event_direct.SLOT.unpack_from(self.cart,a.f.slot(event)),(lo&65535,0x75,hi&65535))
            self.assertEqual(self.cart[hi],0)
        self.assertEqual(self.cart[0x3b6b61:0x3b6f6d],self.base[0x3b6b61:0x3b6f6d])
        for info in a.flax.layers():
            for pc,data in info['edits']:
                if pc>=0x750000:
                    self.assertEqual(self.cart[pc:pc+len(data)],self.base[pc:pc+len(data)])

    def test_words(self):
        rows=self.info['rows']
        self.assertEqual(list(rows),[65873,65884,65893,65912,65917,65933,65935,65954,66021,66023,66039,66077,66083])
        self.assertEqual(rows[65873],[('So you must be @.',"I'm Fullbright XXIII.")])
        self.assertEqual([len(rows[n])for n in (65884,65893,65954,66039)],[2,3,13,4])
        self.assertEqual(sum(row.count('—')for page in rows[65954]for row in page),3)
        self.assertEqual(rows[66023],[("Sorry, I'll pass.",)])
        self.assertEqual(len(self.info['pieces'][65873,0,True]),8)
        self.assertEqual(len(self.info['pieces'][65873,0,False]),10)

    def test_wrong_image(self):
        broken=bytearray(self.base)
        broken[0x3b6ba1]^=1
        with self.assertRaisesRegex(ValueError,'Wrong Japanese 65873'):
            a.words(broken)
        with self.assertRaisesRegex(ValueError,'Expected Flax'):
            a.event(self.cart)
        broken=bytearray(self.cart)
        broken[0x74b260]^=1
        with self.assertRaisesRegex(ValueError,'Changed merchant layer'):
            q.verify(image=broken)

    def test_controller(self):
        for key in u.ALL:
            base,trial=[u.inputs(key,en)for en in (False,True)]
            self.assertEqual(base[0],trial[0])
            self.assertEqual(len(base[1]),len(trial[1]))
            self.assertEqual(trial[1][:u.FIRST],base[1][:u.FIRST])
            self.assertEqual(trial[1][:u.START],a.flax.cold_inputs()[0][:u.START])
            self.assertEqual(len(trial[2])-len(base[2]),2 if key in (*u.ASSISTED,'first')else 7)
            self.assertEqual(bool(u.setup(key)),key in u.ASSISTED)
        self.assertEqual(u.setup('guest')[0xf482][1][1],10)
        self.assertEqual(u.setup('guest')[0xf080][1][:2],b'\x03\x03')

    def test_pair(self):
        report=dict(sha=u.SHA,proof=q.verify(),reader=q.probes())
        self.assertEqual(report['proof'],dict(pairs=9,ticks=52960,panels=176,marks=718,fireplaces=4))
        self.assertEqual(report['reader'],dict(selectors=3072,probes=74184,hits=1916))
        self.assertEqual(report,json.loads((u.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(),(u.ROOT/'index.html').read_text())
