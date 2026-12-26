"""572 inventory, nested returns and both presentation speeds."""
import json
import unittest
from tools import foxglove_items_check as q

u,t=q.u,q.t


class Items(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.m.d.read()

    def test_clock(self):
        fast,slow=[t.event(self.base,hold=k)for k in (32,80)]
        self.assertEqual(len(set(fast['marks'])),62)
        self.assertEqual(fast['events'],{0x572:(0x75ef58,0x75f128)})
        self.assertEqual(fast['events'],slow['events'])
        self.assertEqual(fast['marks'],slow['marks'])
        self.assertEqual(fast['edits'][2],slow['edits'][2])
        a,b=[d['edits'][1][1]for d in (fast,slow)]
        self.assertEqual([(i+t.FIRST,x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y],[(0x75efdc,32,80)])
        self.assertEqual(a[-85:-1],self.base[0x3b812e:0x3b8182])
        for hold in (32,80):
            self.assertEqual(t.r.sha(t.build(self.base,hold=hold)),u.HASH[hold])

    def test_words(self):
        self.assertEqual(list(t.WORDS),[68005,68014,68023,68032,68036])
        self.assertEqual(t.WORDS[68036],('Silver Glove','does not fade away!'))
        self.assertEqual(t.IDS,(0xdf,0xef,0xbf))
        self.assertEqual(t.NAMES,('Dream Gem',"Tapir's Teardrop",'Silver Glove'))
        self.assertEqual({u.bag(i)for i in range(8)},
                         {t.h(x)for x in ('','df01','ef01','df01ef01','bf01','df01bf01','ef01bf01','df01ef01bf01')})
        wrong=bytearray(self.base)
        wrong[0x3b80cf]^=1
        with self.assertRaisesRegex(ValueError,'Unmatched Japanese'):
            t.source(wrong)

    def test_paired(self):
        report=json.loads((q.ROOT/'results.json').read_text())
        for hold in (32,80):
            measured=dict(sha=u.HASH[hold],proof=q.verify(hold=hold),reader=q.probes(hold=hold))
            self.assertEqual(measured['proof'],dict(pairs=8,ticks=21844,panels=24,marks=62))
            self.assertEqual(measured['reader'],dict(selectors=3072,probes=74184,hits=3577))
            self.assertEqual(report[str(hold)],measured)
        self.assertEqual(q.gallery(),(q.ROOT/'index.html').read_text())
