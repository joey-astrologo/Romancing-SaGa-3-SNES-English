"""Muse in the dream room and her invitation after the quest."""
import json
import unittest
from tools import foxglove_muse_check as q

u,t=q.u,q.t


class Muse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.d.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_layer(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(self.info['events'],{0x569:(0x75e7f8,0x75ed52),0x573:(0x75a600,0x75a7c2)})
        self.assertEqual(len(set(self.info['marks'])),343)
        self.assertEqual([(p,len(d))for p,d in self.info['edits']if len(d)>5],
                         [(0x75e7f8,1371),(0x71ba0f,172),(0x75a600,451),(0x71b1d0,57)])
        for event,(lo,hi)in self.info['events'].items():
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart,t.f.slot(event)),(lo&65535,0x75,hi&65535))
            self.assertEqual(self.cart[hi],0)
            self.assertEqual(self.cart[lo:hi].count(t.h('40000f0b39')),1)
        for a,b in ((0x750000,0x75a600),(0x75a7c3,0x75e7f8),(0x75ed53,0x760000),
                    (t.p.LOW,t.p.LOW+4096),(t.p.HIGH,0x71b1d0),(0x71b209,0x71ba0f),
                    (0x71babb,t.p.HIGH+4096),(0x3b7e82,0x3b8214)):
            self.assertEqual(self.base[a:b],self.cart[a:b])

    def test_speakers(self):
        self.assertEqual(list(t.PAGES),[67682,67686,67688,67693,67705,67715,67760,68077,68101,68110,68112])
        self.assertEqual([len(self.info['paths'][67715,i])for i in range(8)],[20,19,13,14,20,15,12,22])
        self.assertEqual(t.PAGES[67715][6],("We drank the Dream Eater's serum.",))
        self.assertEqual(t.PAGES[68077][0][0],'@,')
        self.assertEqual([len(v)for v in self.info['waits'].values()],[9,4])
        wrong=bytearray(self.base)
        wrong[0x3cd88d]^=1
        with self.assertRaisesRegex(ValueError,'Unexpected pronoun lookup'):
            t.source(wrong)
        with self.assertRaisesRegex(ValueError,'Expected Delphinium'):
            t.event(self.cart)

    def test_entry(self):
        self.assertEqual(self.base[0x381412:0x381417],t.h('000800231b'))
        self.assertEqual(self.base[0x753c84:0x753c86],t.h('1003'))
        self.assertEqual(int.from_bytes(u.setup('dream1',u.WARP)[0x28][1],'little')+15,0xf81412)
        self.assertEqual(u.setup('join',u.WARP),{})
        self.assertEqual(u.inputs('dream1'),u.inputs('dream7'))
        self.assertEqual(u.inputs('WWWWWWWW'),u.inputs('I'))
        self.assertEqual(u.inputs('full')[0].count(bytes([8])*3)-u.inputs('join')[0].count(bytes([8])*3),-2)

    def test_evidence(self):
        report=dict(sha=u.SHA,proof=q.verify(),reader=q.probes())
        self.assertEqual(report['proof'],dict(pairs=15,ticks=40686,panels=129,marks=343))
        self.assertEqual(report['reader'],dict(selectors=3072,probes=74184,hits=3858))
        self.assertEqual(report,json.loads((q.ROOT/'results.json').read_text()))
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())
