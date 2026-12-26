import json
import unittest
from tools import sundew_robin_check as c

v=c.v


class RobinAfterSundew(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=v.u.read()
        cls.trial=v.apply(cls.base)

    def test_guarded_reader(self):
        self.assertEqual(v.r.sha(self.trial),v.SHA)
        self.assertEqual(self.trial[0x5ef900:0x5ef9fa],self.base[0x5ef900:0x5ef9fa])
        self.assertEqual(self.trial[0x5ef905:0x5ef908],v.h('8911d4'))
        self.assertEqual(self.trial[0x2a0f8a]+0xea0f8b,0xea0fc5)
        self.assertEqual(self.trial[0x5ef8f4]+0x5ef8f5,0x5ef900)
        self.assertEqual(self.trial[0x5edea9]+0x5edeaa-256,0x5ede7b)
        self.assertEqual(self.trial[0x5ede88]+0x5ede89,0x5ede91)
        self.assertEqual(self.trial[0x5b5431:0x5b543b],v.h('c222 f000 a5aa 5c00f95e'))
        self.assertEqual(self.trial[0x5b543b:0x5b5720],self.base[0x5b543b:0x5b5720])
        for active in v.old.ROWS:
            self.assertEqual(active[0]&0xd411,0x10 if active[4]=='Piercing Lightning'else 0)
        self.assertEqual(0x2b94&0xd031,0x10)
        for p in (0x2f40,0x28ce):
            self.assertEqual(p&0xd031,0)

    def test_reject_mutations(self):
        for where,patch in [(0x2a0f89,None),(0x5b53e1,None),(0x5b5438,None),(0x5b5440,None),
                            (0x5b55a0,None),(0x5ef8f1,None),(0x1ef8f1,None),
                            (0x5000,'5cc10fea'),(0x5010,'bff8f85e'),(0x5020,'aff7f85e'),
                            (0x410000,'eff85e0200')]:
            bad=bytearray(self.base)
            if patch:
                bad[where:where+len(patch)//2]=v.h(patch)
            else:
                bad[where]^=1
            with self.subTest(where=where),self.assertRaises(ValueError):
                v.guard(bytes(bad))

    def test_captured_inputs(self):
        expected=('d86ebbddb93193d7ee0eb2d7c34e85be9e47d5d30a4b9f888640ad0d3853f82e',
                  'e0632cf88ee16b2114425851e63c9dc11a51de64d667c35502f280472ced5e0a')
        for side,digest in zip(('control','trial'),expected):
            self.assertEqual(c.c.fixture_digest(v.FINAL,side,v.PROBES),digest)

    def test_positions(self):
        self.assertEqual(c.positions(),27)

    def test_replay(self):
        data=c.verify()
        self.assertEqual(len(data['probes']),43)
        for name in (*v.PROBES,*v.old.probe.PRIOR):
            self.assertEqual(data['probes'][name],[0,0])
        self.assertEqual(sum(line for clocks,line in data['probes'].values()),6)
        self.assertEqual(sum(case['visible']for case in data['cases'].values()),416)
        self.assertEqual(data['cpu'],24)
        self.assertEqual(len(data['palace']),5)
        self.assertEqual(data,json.loads((v.FINAL/'results.json').read_text()))
        self.assertEqual(c.gallery(v.FINAL),(v.FINAL/'index.html').read_text())
