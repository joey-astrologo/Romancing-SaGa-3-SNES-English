"""Shared news 8B8–8BC, field checks, and the Gwayne report."""
import json
import re
import unittest
from tools import foxglove_rumor_check as q

t,u=q.t,q.u


class Rumor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_layer(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0x8b8:(0x75e490,0x75e532),0x8b9:(0x75e533,0x75e579),
            0x8ba:(0x75e57a,0x75e5c8),0x8bb:(0x75e5c9,0x75e638),0x8bc:(0x75e639,0x75e72d)})
        self.assertEqual(len(set(self.info['marks'])),111)
        self.assertEqual([(p,len(d))for p,d in self.info['edits'][-2:]],[(0x75e490,670),(0x71b9a2,84)])
        for address,stop in ((0x750000,0x75e490),(0x75e72e,0x760000),(t.p.LOW,t.p.LOW+4096),
                             (t.p.HIGH,0x71b9a2),(0x71b9f6,t.p.HIGH+4096),(0x3c46c3,0x3c477c)):
            self.assertEqual(self.base[address:stop],self.cart[address:stop])
        for event,(lo,hi)in self.info['events'].items():
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart,t.f.slot(event)),(lo&65535,0x75,hi&65535))
            self.assertEqual(self.cart[hi],0)
            self.assertEqual(self.cart[self.info['waits'][event][-1]:hi],t.h(t.TAIL[event]))

    def test_story(self):
        self.assertEqual(list(t.LAYOUT),[70716,70727,70733,70744,70757])
        self.assertEqual(list(map(len,t.LAYOUT.values())),[2,1,1,1,3])
        self.assertEqual(t.LAYOUT[70744][0][1],"Buné's minions have")
        self.assertEqual(t.h(t.TAIL[0x8bc]),t.h('36910f3396094e0436960c4336960143'))
        wrong=bytearray(self.base)
        wrong[0x3c477b]^=1
        with self.assertRaisesRegex(ValueError,'Changed pub router'):
            t.source(wrong)
        with self.assertRaisesRegex(ValueError,'Expected Pidona tavern'):
            t.event(self.cart)

    def test_reading(self):
        for key in u.ALL:
            lo,left,shots=u.inputs(key,False)
            first,right,pages=u.inputs(key,True)
            self.assertEqual((lo,len(left),shots),(first,len(right),pages))
            self.assertEqual(left[:lo],u.u.prefix()[:lo])
            extra={k:(27958,28158,28960,29160)for k in q.REPEAT}
            extra.update(pirate=(27958,),banter=(28000,))
            self.assertEqual([(n,x,y)for n,(x,y)in enumerate(zip(left,right))if x!=y],
                             [(n+j,255,8)for n in extra.get(key,())for j in range(3)])

    def test_consumers(self):
        found=set()
        cart=t.r.rom_bytes()
        for n,_,x,y in t.f.sfc.event_ranges(cart):
            for m in re.finditer(rb'[\x33-\x36][\x91\x96]',cart[x:y]):
                found.add((n,m[0].hex()))
        self.assertEqual(found,{(0x6fa,'3391'),(0x8bc,'3691'),
            *((k,'3396')for k in (0x6e3,0x6e4,0x6e5,0x6e7,0x6ef,0x6f1,0x8b7,0x8bc,0xb0d)),
            *((k,'3696')for k in (0x6e5,0x6e6,0x6eb,0x6ef,0x8bc))})

    def test_evidence(self):
        report=dict(sha=u.SHA,proof=q.verify(),reader=q.probes())
        self.assertEqual(report['proof'],dict(pairs=12,ticks=49184,panels=23,marks=111))
        self.assertEqual(report['reader'],dict(selectors=3072,probes=74184,hits=2674))
        self.assertEqual(report,json.loads((q.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())
