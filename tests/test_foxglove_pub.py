"""Pidona 500/501 and the three tavern choices."""
import json
import unittest
from tools import foxglove_pub_check as q

a,u=q.a,q.u


class Pub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=a.alyssum.read()
        cls.info=a.event(cls.base)
        cls.cart=a.build(cls.base)

    def test_edits(self):
        self.assertEqual(a.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0x500:(0x75e2a0,0x75e2fa),0x501:(0x75e2fb,0x75e48f)})
        self.assertEqual(len(set(self.info['marks'])),87)
        self.assertEqual([(p,len(d))for p,d in self.info['edits'][-2:]],[(0x75e2a0,496),(0x71b964,62)])
        for address,stop in ((0x750000,0x75e2a0),(0x75e490,0x760000),(a.p.LOW,a.p.LOW+4096),
                             (a.p.HIGH,0x71b964),(0x71b9a2,a.p.HIGH+4096),(0x3b555a,0x3b567f)):
            self.assertEqual(self.base[address:stop],self.cart[address:stop])
        for event,(lo,hi)in self.info['events'].items():
            self.assertEqual(a.f.event_direct.SLOT.unpack_from(self.cart,a.f.slot(event)),(lo&65535,0x75,hi&65535))
            self.assertEqual(self.cart[hi],0)
        self.assertEqual(self.cart[0x75e2f7:0x75e2fa],a.h('36ce04'))

    def test_source(self):
        self.assertEqual(a.source(self.base),'Ryblov')
        self.assertEqual(list(a.LAYOUT),[63753,63770,63773,63775,63777,63788])
        self.assertEqual(a.LAYOUT[63770],(('Welcome to the','My Pidona.'),))
        self.assertEqual(len(self.info['waits'][63788]),3)
        wrong=bytearray(self.base)
        wrong[0x3b5586]^=1
        with self.assertRaisesRegex(ValueError,'Unmatched Japanese 63773'):
            a.source(wrong)
        with self.assertRaisesRegex(ValueError,'Expected Alyssum'):
            a.event(self.cart)

    def test_inputs(self):
        for key in u.ALL:
            lo,tape,shots=u.inputs(key)
            self.assertEqual(tape[:lo],u.prefix()[:lo])
            self.assertLess(max(shots),len(tape))
        self.assertEqual(u.inputs('back')[1][27758:27761],bytes(3))
        self.assertEqual(u.inputs('hint')[1][:25460],u.inputs('tickets')[1][:25460])

    def test_evidence(self):
        report=dict(sha=u.SHA,proof=q.verify(),reader=q.probes())
        self.assertEqual(report['proof'],dict(pairs=7,ticks=32706,panels=13,marks=87))
        self.assertEqual(report['reader'],dict(selectors=3072,probes=74184,hits=2563))
        self.assertEqual(report,json.loads((u.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(),(u.ROOT/'index.html').read_text())
