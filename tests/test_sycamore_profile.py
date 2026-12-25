"""Local profile proof, including a known negative steering result."""
import unittest
from tools import sycamore_profile as t


class Guard(unittest.TestCase):
    def test_rejects_wrong_version(self):
        with self.assertRaisesRegex(ValueError,'portrait'):
            t.edits(b'')

    def test_steering_inputs(self):
        self.assertEqual(set(t.INDICES),set(range(9)) | {9,18,27,36})
        self.assertEqual(len(t.INDICES),13)


@unittest.skipUnless(t.age.funds.CART.exists(),'Requires Sycamore guard')
class Profile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.cart()
        cls.image=t.apply(cls.base)

    def test_spans(self):
        self.assertEqual([(x,len(b)) for x,b in t.edits(self.base)],[
            (0x52a12,5),(0x23fa37,4),(0x5c322b,19),(0x5c3840,512),
            (0x5c3a40,16),(0x5cf460,1260),(0x5cfa00,369)])
        self.assertEqual(self.image[0x23f460:0x23f94c],self.base[0x23f460:0x23f94c])
        self.assertEqual(self.image[0x595e0:0x596e2],self.base[0x595e0:0x596e2])
        self.assertEqual(t.r.sha(self.image),t.SHA)

    def test_points_guard(self):
        actor=bytearray(128)
        actor[24:26]=bytes((10,10))
        actor[28:30]=bytes((4,4))
        with self.assertRaisesRegex(ValueError,'starting values'):
            t.rebuild(self.base,bytes(65536),actor)
        self.assertEqual(self.image[0x5c3840:0x5c3940],t.wp.lp.tiles(self.base,(10,10)))
        for pos,val in [(0x5c3940,0),(0x5c39c0,5)]:
            want=t.wp.tiles(self.base,(val,val))
            self.assertEqual(want[:64]+want[-64:],bytes(128))
            self.assertEqual(self.image[pos:pos+128],want[64:192])

    @unittest.skipUnless((t.ROOT/'trial/abc/core.json').exists(),'Requires paired confirmation runs')
    def test_recordings(self):
        report=t.verify(t.ROOT,self.base,self.image)
        self.assertEqual([v[2] for v in report['values']],[[232,244]]*12)
        self.assertEqual((report['shots'],report['snapshots']),(64,46))

    @unittest.skipUnless((t.ROOT/'steering/profile-7.json').exists(),'Requires steering evidence')
    def test_detects_off_default_seed_drift(self):
        with self.assertRaisesRegex(ValueError,'Changed seed for Julian 0/8'):
            t.verify_steering(t.ROOT)
        data=t.verify_steering(t.ROOT,require_match=False)
        self.assertEqual([(s,w) for s,w,x,y in data if x==y],[(0,0),(1,0),(0,7)])
        self.assertEqual([x for _,_,x,_ in data],[176,180,179,183,176,180,182,175,176,178,182,176,181])
