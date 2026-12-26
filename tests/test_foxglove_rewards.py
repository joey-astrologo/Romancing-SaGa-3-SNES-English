"""Local full-bag and Silver Glove scripts, independent of shared handlers."""
import json
import unittest
from tools import foxglove_rewards_check as q

u,t=q.u,q.t


class Rewards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.g.read()
        cls.info=t.event(cls.base)
        cls.cart=t.build(cls.base)

    def test_regions(self):
        self.assertEqual(t.r.sha(self.cart),t.SHA)
        self.assertEqual(self.info['events'],{0x56b:(0x75c970,0x75cfa9),0x56c:(0x754b50,0x75502c)})
        self.assertEqual([(a,len(d))for a,d in self.info['edits']],
                         [(0x411b17,5),(0x411b1c,5),(0x71b63e,200),(0x74b5ba,156),
                          (0x754b50,1245),(0x75c970,1594)])
        self.assertEqual(len(set(self.info['marks'])),504)
        for p in self.info['marks']:
            table=t.bag.p.HIGH if p>=0x758000 else t.bag.p.LOW
            off=table+(p%32768)//8
            self.assertTrue(self.cart[off]&(1<<(p%8)))
        for a,b in ((0x3a4885,0x3a48a6),(0x3c08ef,0x3c0907),(0x3cca5b,0x3cca7b),
                    (0x3cd984,0x3cd99e),(0x75aa00,0x75ac89),(0x71b250,0x71b2a2)):
            self.assertEqual(self.cart[a:b],self.base[a:b])
        self.assertEqual(t.r.sha(t.bag.build(self.base)),u.SHA)
        self.assertEqual(t.r.sha(t.glove.build(self.base)),'87d2587f87713fe72815f4abb7128e74643139c79951bcffb0fd76861d379cf3')

    def test_guards(self):
        for addr in (0x38153c,0x3b7fc6,0x3b7fcd,0x3a488e,0x3c08f4,0x3cca65,0x3cca7a):
            wrong=bytearray(self.base)
            wrong[addr]^=1
            with self.assertRaises(ValueError):
                t.glove.source(wrong)
        with self.assertRaisesRegex(ValueError,'Expected Geranium'):
            t.event(self.cart)

    def test_voice_branches(self):
        self.assertEqual(t.LINES,{0x56b:(15550,16739,16811,16854),0x56c:(67844,16739)})
        self.assertEqual(q.text(1,0,'full'),("A Tapir's Teardrop!","I'm already",'over encumbered.'))
        self.assertEqual(q.text(6,2,'award'),('A Silver Glove...','Could prove useful.'))
        self.assertEqual(q.text(7,2,'cap'),('Silver Glove.',"I don't need any more."))
        self.assertEqual(q.text(2,2,'full'),('A Silver Glove!',"But there's no way I can",'saddle any more weight.'))
        for key,(role,stage,full)in t.KEYS.items():
            lines=q.text(role,stage,q.outcome(key,full))
            self.assertLessEqual(len(lines),3)
            self.assertLessEqual(max(map(t.bag.f.batch.width,lines)),144)
            self.assertLessEqual(t.bag.f.batch.width(lines[-1]),128)
        data=self.info['bag']['edits'][1][1]
        for i in (3,5,7):
            offset=self.info['bag']['paths'][i,0][0]-t.bag.FIRST
            self.assertEqual(data[offset-9:offset-4],bytes.fromhex('338e114e04'))

    def test_pair(self):
        for root,joined in ((u.ROOT,False),(t.ROOT,True)):
            proof=q.verify(root,joined=joined)
            expected=(60,61680,120,504,24,10,26)if joined else(38,39064,72,218,17,2,19)
            self.assertEqual(tuple(proof[k]for k in ('pairs','ticks','panels','marks','full','capped','accepted')),expected)
            self.assertEqual(proof,json.loads((root/'results.json').read_text())['proof'])
            self.assertEqual(q.gallery(root,joined=joined),(root/'index.html').read_text())

    def test_readers(self):
        actual=q.probes()
        self.assertEqual(actual,dict(selectors=3072,probes=74184,hits=5593))
        self.assertEqual(actual,json.loads((t.ROOT/'results.json').read_text())['reader'])
