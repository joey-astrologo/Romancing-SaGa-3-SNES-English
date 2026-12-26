"""The unassisted ferry and town, choice responses and diverted trader."""
import json
import unittest
from tools import foxglove_ryblov_check as q

t,u=q.t,q.u


class Ryblov(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_scope(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(set(self.info['events']),{0x6fb,0x6fc,*range(0x6ff,0x708)})
        self.assertEqual(set(t.PAGES),{46529,46532,46534,46536,46553,46597,46611,46629,46640,46651,
                                      46658,46676,46687,46694})
        self.assertEqual([(a,len(d))for a,d in self.info['edits']if len(d)!=5],
            [(0x750d60,848),(0x74adfc,106),(0x75b358,1039),(0x71b37b,130),(0x75d128,326),(0x71b735,41)])
        self.assertEqual(len(set(self.info['marks'])),447)
        for addr in self.info['marks']:
            base=t.p.HIGH if addr>=0x758000 else t.p.LOW
            self.assertTrue(self.cart[base+(addr%32768)//8]&(1<<(addr%8)))
        for a,b in ((0x754b50,0x755258),(0x75c970,0x75cfb8),(0x75ef58,0x75f8f8),
                    (0x75be80,0x75c0e8),(0x75f910,0x75fb70),(0x752a48,0x752e20)):
            self.assertEqual(self.cart[a:b],self.base[a:b])
        with self.assertRaisesRegex(ValueError,'Expected Violet'):
            t.event(self.cart)

    def test_source_and_handoffs(self):
        for a in (0x389e8b,0x38a03f,0x389e7d,0x3be59b,0x3be665,0x3be703,0x3be86a):
            bad=bytearray(self.base)
            bad[a]^=1
            with self.assertRaises(ValueError):
                t.source(bad)
        for n,(a,b)in self.info['events'].items():
            if n in t.TAILS:
                tail=t.h(t.TAILS[n])
                self.assertEqual(self.cart[b-len(tail):b],tail)
            if n in t.HEADS and n!=0x707:
                head=t.h(t.HEADS[n])
                self.assertEqual(self.cart[a:a+len(head)],head)
        flag=self.info['events'][0x700][1]
        self.assertEqual(self.cart[flag-6:flag],t.h('4e0150351988'))
        self.assertEqual(t.r.sha(u.WALK),t.r.sha((q.ROOT/'trial/walk.keys').read_bytes()[:30459]))

    def test_wrap(self):
        self.assertEqual(t.f.batch.width('family apart at the seams.'),139)
        self.assertNotEqual(self.cart[self.info['events'][0x707][0]],0x4d)
        for n,lines in t.LINES.items():
            for line in lines:
                for page in t.PAGES[line]:
                    self.assertLessEqual(len(page),3 if n in t.NARROW else 4)
                    self.assertLessEqual(max(map(t.f.batch.width,page)),128 if n in t.NARROW else 208)
        self.assertEqual(t.PAGES[46651][0][-1],'deal of treasure—')

    def test_routes(self):
        report=q.verify()
        self.assertEqual(report,dict(pairs=15,ticks=40161,panels=21,marks=447,scripts=11,records=14))
        self.assertEqual(report,json.loads((q.ROOT/'results.json').read_text())['proof'])
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())
        self.assertEqual(u.inputs('banter',True)[1][30351],8)
        self.assertEqual(u.inputs('back',True)[1][30351],0)
        self.assertEqual(len(u.inputs('704',True)[2]),3)
        self.assertEqual(len(u.inputs('704',False)[2]),2)

    def test_cpu(self):
        results=q.probes()
        self.assertEqual(results,dict(selectors=3072,probes=74184,hits=5890))
        self.assertEqual(results,json.loads((q.ROOT/'results.json').read_text())['reader'])
