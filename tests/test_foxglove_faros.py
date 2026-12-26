"""Check the original visit, pub routing and all five wartime speakers."""
import json
import unittest
from unittest.mock import patch

from tools import foxglove_faros_check as q

t,u=q.t,q.u


class Faros(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.parent.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_regions(self):
        self.assertEqual(t.r.sha(self.cart),u.SHA)
        self.assertEqual(set(self.info['events']),{0x711,0x712,*range(0x715,0x71d),0x721})
        self.assertEqual([(a,len(d))for a,d in self.info['edits']if len(d)!=5],
            [(0x758b10,394),(0x71ae72,50),(0x75a8f0,678),(0x71b22e,85),
             (0x75d9d8,574),(0x71b84b,72)])
        marks=set(self.info['marks'])
        self.assertEqual(len(marks),325)
        for first,stop,_ in t.REGIONS:
            for pc in range(first,stop):
                self.assertEqual(bool(self.cart[t.p.HIGH+(pc-0x758000)//8] & (1<<(pc%8))),pc in marks)
        for lo,hi in ((0x75ef58,0x75f8f8),(0x7582c0,0x758640)):
            self.assertEqual(self.cart[lo:hi],self.base[lo:hi])
        with self.assertRaisesRegex(ValueError,'Expected Acacia'):
            t.event(self.cart)

    def test_text(self):
        self.assertEqual(set(t.PAGES),{63110,63113,63115,63117,63125,63136,63190,63203,63216,
                                       63229,63243,63250,63261,63271,63399})
        for addr in (*t.ACTORS.values(),0x3bec69,0x3bed19):
            bad=bytearray(self.base)
            bad[addr]^=1
            with self.assertRaises(ValueError):
                t.source(bad)
        with patch.dict(t.PAGES,{63229:t.PAGES[63229][:2]}):
            with self.assertRaisesRegex(ValueError,'Unexpected wording 63229'):
                t.source(self.base)
        for event,lines in t.LINES.items():
            for line in lines:
                for page in t.PAGES[line]:
                    self.assertLessEqual(len(page),3 if event in t.NARROW else 4)
                    self.assertLessEqual(max(map(t.f.batch.width,page)),128 if event in t.NARROW else 208)

    def test_commands(self):
        for n,(a,b)in self.info['events'].items():
            if n in t.HEADS:
                head=t.h(t.HEADS[n])
                self.assertEqual(self.cart[a:a+len(head)],head)
            self.assertEqual(t.f.event_direct.SLOT.unpack_from(self.cart,t.f.slot(n)),(a&65535,0x75,b&65535))
        for n in (0x713,0x714,0x71d,0x71e,0x71f,0x720):
            at=t.f.slot(n)
            self.assertEqual(self.cart[at:at+5],self.base[at:at+5])
        end=self.info['events'][0x71a][1]
        self.assertEqual(self.cart[end-3:end],t.h('350e82'))
        menu=self.info['waits'][63110][0]
        self.assertEqual(self.cart[menu-6:menu+3],t.h('4e01504e0150282526'))
        tail=self.info['waits'][63117][0]
        self.assertEqual(self.cart[tail:tail+9],t.h('272a2a2f0712071329'))
        self.assertEqual(u.inputs('back',True)[0][30867],0)
        self.assertEqual(u.inputs('banter',True)[0][30867],8)
        self.assertEqual(len(u.STATES),10)

    def test_controller(self):
        proof=q.verify()
        self.assertEqual(proof,dict(pairs=23,ticks=65537,panels=41,marks=325,scripts=11,records=15))
        self.assertEqual(proof,json.loads((q.ROOT/'results.json').read_text())['proof'])
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())

    def test_cpu(self):
        reader=q.probes()
        self.assertEqual(reader,dict(selectors=3072,probes=74184,hits=7069))
        self.assertEqual(reader,json.loads((q.ROOT/'results.json').read_text())['reader'])
