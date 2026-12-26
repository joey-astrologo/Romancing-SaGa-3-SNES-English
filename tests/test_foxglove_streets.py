"""Central Pidona controller visits and the shared Order reply."""
import json
import unittest
from tools import foxglove_streets_check as q

a,u=q.a,q.u


class Streets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=a.alyssum.read()
        cls.info=a.event(cls.base)
        cls.cart=a.build(cls.base)

    def test_edits(self):
        self.assertEqual(a.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0x535:(0x75e088,0x75e12d),0x536:(0x75e12e,0x75e172),
            0x537:(0x75e173,0x75e1c3),0x539:(0x75e1c4,0x75e23b),0x53f:(0x75e23c,0x75e296)})
        self.assertEqual(len(set(self.info['marks'])),106)
        self.assertEqual([(p,len(d))for p,d in self.info['edits'][-2:]],[(0x75e088,527),(0x71b921,66)])
        for address,stop in ((0x750000,0x75e088),(0x75e297,0x760000),(a.p.LOW,a.p.LOW+4096),
                             (a.p.HIGH,0x71b921),(0x71b963,a.p.HIGH+4096),(0x3b6950,0x3b6b0b)):
            self.assertEqual(self.base[address:stop],self.cart[address:stop])
        for event,(lo,hi)in self.info['events'].items():
            self.assertEqual(a.f.event_direct.SLOT.unpack_from(self.cart,a.f.slot(event)),(lo&65535,0x75,hi&65535))
            self.assertEqual(self.cart[hi],0)
            if event in a.ROUTES:
                self.assertEqual(self.cart[lo:lo+5],bytes.fromhex('33ce33053f'))

    def test_words(self):
        self.assertEqual(set(a.LINES.values()),{65722,65731,65740,65756,65822})
        self.assertEqual([len(self.info['waits'][n])for n in a.LINES],[2,1,1,2,1])
        self.assertEqual(a.LAYOUT[65731],(("Why can't Ludwig just be king already?",),))
        self.assertEqual(a.LAYOUT[65722][1],('and the new town','up the road ahead.'))
        wrong=bytearray(self.base)
        wrong[0x3b695b]^=1
        with self.assertRaisesRegex(ValueError,'Changed street line 65722'):
            a.source(wrong)
        with self.assertRaisesRegex(ValueError,'Expected Alyssum'):
            a.event(self.cart)

    def test_inputs(self):
        for n,late in u.ALL:
            old,new=[u.inputs(n,late,en)for en in (False,True)]
            extra=not late and n in (0x535,0x539)
            self.assertEqual(old[0],new[0])
            self.assertEqual(len(old[1]),len(new[1]))
            tick=u.ENTRY[n]+150
            self.assertEqual([j for j,(x,y)in enumerate(zip(old[1],new[1]))if x!=y],
                             list(range(tick,tick+3))if extra else[])
        with self.assertRaisesRegex(ValueError,'No visitor'):
            u.inputs(0x539,True,True)

    def test_captures(self):
        report=dict(sha=u.SHA,proof=q.verify(),reader=q.probes())
        self.assertEqual(report['proof'],dict(pairs=7,ticks=34168,panels=9,marks=106))
        self.assertEqual(report['reader'],dict(selectors=3072,probes=74184,hits=2582))
        self.assertEqual(report,json.loads((u.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(),(u.ROOT/'index.html').read_text())
