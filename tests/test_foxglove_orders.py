"""Shared workshop job selection and capacity redirects."""
import json
import unittest
from tools import foxglove_orders_check as q

a,u=q.a,q.u


class WorkshopOrders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=a.flax.read()
        cls.info=a.event(cls.base)
        cls.cart=a.build(cls.base)

    def test_layer(self):
        self.assertEqual(a.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0xa71:(0x75a3f8,0x75a482),0xa72:(0x75a483,0x75a51c),
                                             0xa73:(0x75a51d,0x75a543),0xa74:(0x75a544,0x75a5f8)})
        self.assertEqual(set(self.info['rows']),{27393,27395,27405,27416,27432,27443})
        self.assertEqual([(p,len(d))for p,d in self.info['edits'][-2:]],[(0x75a3f8,513),(0x71b18f,65)])
        for event,(lo,hi)in self.info['events'].items():
            self.assertEqual(a.f.event_direct.SLOT.unpack_from(self.cart,a.f.slot(event)),(lo&65535,0x75,hi&65535))
            self.assertEqual(self.cart[hi],0)
        for start,stop in ((0x750000,a.FIRST),(0x75a5f9,0x760000),(a.p.LOW,a.p.LOW+4096),
                           (a.p.HIGH,0x71b18f),(0x71b1d0,a.p.HIGH+4096),(0x3c9b4d,0x3c9c38)):
            self.assertEqual(self.base[start:stop],self.cart[start:stop])

    def test_callers(self):
        self.assertEqual(a.callers(self.cart),{0x2e:0xf3,0x521:0xf7,0x710:0xf5,0x723:0xf4,0x730:0xf6})
        broken=bytearray(self.cart)
        broken[0x759f20]^=1
        with self.assertRaisesRegex(ValueError,'Changed artisan caller'):
            a.callers(broken)
        broken=bytearray(self.base)
        broken[0x3c9b68]^=1
        with self.assertRaisesRegex(ValueError,'Wrong Japanese 27393'):
            a.source(broken)
        with self.assertRaisesRegex(ValueError,'Wrong artisan parent'):
            a.event(self.cart)

    def test_controls(self):
        for key in u.ALL:
            t,tape,shots=u.inputs(key)
            self.assertEqual(t,28364)
            extra=90 if key.endswith('-slow')else 0
            self.assertEqual(tape[29492:29495],bytes([5 if key.startswith('armor')else 255])*3)
            self.assertEqual(shots[-2:],[29497+extra,29642+2*extra])
            self.assertEqual(tape[29500+extra:29503+extra],bytes([8])*3)
            self.assertEqual(tape[29660+2*extra:29663+2*extra],bytes([8])*3)
            self.assertEqual(set(u.setup(key)),{0xf4ca,0xf4cb}if key.startswith('armor-full')else{0xf4ca})

    def test_early_menu(self):
        # The first fully reflowed trial opened the menu four ticks earlier.
        earlier=a.event(self.base,timed=False)
        old=a.p.q.yew.join(self.base,self.base,earlier['edits'])
        self.assertEqual(a.r.sha(old),'d881b6f52574671b91ea46ed677fd0bac00da53c598f3aabcb502f2bbed8e47e')
        path=a.ROOT/'aligned/weapon/trial'
        lo,tape,shots=u.inputs('weapon')
        rows=q.c.wc.kc.read(path,a.r.sha(old),tape,shots,lo)
        q.ready(rows,29485,29502,0x31,old,'early')
        with self.assertRaisesRegex(ValueError,'Wrong wait'):
            q.ready(rows,29489,29502,0x31,old,'early')

    def test_recordings(self):
        data=dict(sha=u.SHA,proof=q.verify(),reader=q.probes())
        self.assertEqual(data['proof'],dict(pairs=9,ticks=41248,panels=16,marks=80))
        self.assertEqual(data['reader'],dict(selectors=3072,probes=74184,hits=1278))
        self.assertEqual(data,json.loads((u.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(),(u.ROOT/'index.html').read_text())
