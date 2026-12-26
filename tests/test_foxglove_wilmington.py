"""Fullbright's street agents, menu gates and two trade contracts."""
import json
import unittest
from tools import foxglove_wilmington_check as q

t,u=q.t,q.u


class Wilmington(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_map_and_guards(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(set(self.info['events']),{0x725,0x726,0x727,0x728,*range(0x72c,0x730)})
        marks=set(self.info['marks'])
        self.assertEqual(len(marks),587)
        for n,(first,end)in self.info['events'].items():
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart,t.f.slot(n)),(first&65535,0x73,end&65535))
            for pc in range(first,end+1):
                index,byte=divmod((pc-t.bank.FIRST)//8,2048)
                self.assertEqual(bool(self.cart[t.bank.TABLES[index]+byte]&(1<<(pc%8))),pc in marks)
        with self.assertRaisesRegex(ValueError,'Expected Gentian'):
            t.build(self.cart)
        for at in (*t.ACTORS.values(),4005552,0x3bf0d5,0x3bf374):
            bad=bytearray(self.base)
            bad[at]^=1
            with self.assertRaises(ValueError):
                t.source(bad)

    def test_menu_control_flow(self):
        for n in (0x729,0x72a,0x72b,0x730,0xacd,0xae2):
            p=t.f.slot(n)
            self.assertEqual(self.cart[p:p+5],self.base[p:p+5])
        waits=self.info['waits']
        self.assertEqual(self.cart[waits[78578,0]:self.info['paths'][78590,0][0]],self.base[0x3bf0d5+36:0x3bf0d5+62])
        self.assertEqual(self.cart[waits[78592,0]:self.info['paths'][78605,0][0]],self.base[0x3bf0d5+76:0x3bf0d5+93])
        for line,code in ((78632,'272a2a2f072a4f1d'),(78707,'272a2a2f072936dc0e'),(78786,'34d9822e2e2c0acd')):
            p=waits[line,0]
            self.assertEqual(self.cart[p:p+len(code)//2],bytes.fromhex(code))
        p=waits[78640,0]
        self.assertEqual(self.cart[p-15:p+3],t.h('4e0150')*5+t.h('36dc0d'))

    def test_refusal_and_headlines(self):
        self.assertEqual(self.info['pages'][78567],(("It's good to see you. Wilmington","is a great town, don't you think?"),))
        self.assertEqual([len(self.info['pages'][k])for k in (78763,78605,78661)],[2,4,7])
        at=self.info['events'][0x726][0]
        self.assertEqual(self.cart[at:at+2],t.h('4f1d'))
        with self.assertRaises(ValueError):
            t.f.wrap(' '.join(self.info['pages'][78653][0]),False)

    def test_frame_comparisons(self):
        result=q.verify()
        self.assertEqual(result,dict(pairs=18,ticks=58218,panels=57,marks=587,scripts=8,records=18))
        self.assertEqual((q.ROOT/'index.html').read_text(),q.gallery())

    def test_probes(self):
        result=q.probes()
        self.assertEqual(result,dict(selectors=3072,probes=147912,hits=2582,prior=7069))
        self.assertEqual(json.loads((q.ROOT/'results.json').read_text())['hits'],result['hits'])
