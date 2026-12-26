import unittest
from tools import marigold_robin_check as c

v=c.v


class MarigoldRobin(unittest.TestCase):
    def test_strict_pair(self):
        base=v.m.read()
        trial=v.apply(base)
        self.assertEqual(v.r.sha(trial),v.SHA)
        self.assertEqual(v.r.sha(v.apply(base,three=True)),v.THREE)
        self.assertEqual(base[0x5ef900:0x5ef920],trial[0x5ef900:0x5ef920])
        self.assertEqual(base[0x6db680:0x6db8c0],trial[0x6db680:0x6db8c0])
        self.assertEqual(trial[0x5ede90],base[0x5ede90])
        self.assertEqual(trial[0x5ede7b:0x5ede80],v.h('c97e28 f07f'))
        self.assertEqual(base[0x19e546:0x19e580],trial[0x19e546:0x19e580])
        self.assertEqual(trial[0x5ede91:0x5ede95],v.h('5c7ae5d9'))

    def test_guard(self):
        base=v.m.read()
        for pc in (0x5ede71,0x1ede84,0x5ede91,0x19e546,0x19e57a,0x2a0fc1):
            bad=bytearray(base)
            bad[pc]^=1
            with self.subTest(pc=pc),self.assertRaises(ValueError):
                v.guard(bytes(bad))

    def test_khalid(self):
        data=c.verify()
        self.assertEqual(len(data['probes']),34)
        self.assertEqual(len(data['palace']),5)
        self.assertEqual(data['negative']['second'],dict(first_field=66745,field=863,boss=5))
        self.assertEqual(data['feint']['visible']+data['screw'],288)
        self.assertEqual(data['probes']['pierce'],[0,0])
