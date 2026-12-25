"""Fixed-duration profile update, independent of the initial redraw."""
import struct
import unittest
from tools import sycamore_profile_fixed as t


class Guard(unittest.TestCase):
    def test_parent(self):
        with self.assertRaisesRegex(ValueError,'portrait'):
            t.edits(b'')

    def test_paired_tilemap(self):
        table=t.pair_table()
        self.assertEqual(len(table),808)
        for i in range(100):
            hi,lo=divmod(i,10)
            a,b,c,d=struct.unpack_from('<4H',table,8*i)
            self.assertEqual(a,0x2298+4*hi if hi else 0x2000)
            self.assertEqual(b,a+2 if hi else a)
            self.assertEqual((c,d),(0x22c0+4*lo,0x22c2+4*lo))
        self.assertEqual(table[-8:],bytes.fromhex('0020')*4)


@unittest.skipUnless(t.age.funds.CART.exists(),'Requires Sycamore guard')
class Fixed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=t.first.cart()
        cls.image=t.apply(cls.base)

    def test_unchanged_formatters(self):
        self.assertEqual([(x,len(b)) for x,b in t.edits(self.base)],[
            (0x52a12,5),(0x59754,4),(0x5c322c,2),(0x5c3840,512),(0x5c3b00,808),
            (0x5c3e40,7),(0x5cd000,9292),(0x5cf500,120),(0x5cfa00,781),(0x5cfe00,99)])
        self.assertEqual(self.base[0x23f460:0x23fb00],self.image[0x23f460:0x23fb00])
        self.assertEqual(self.base[0x595e0:0x59754],self.image[0x595e0:0x59754])
        self.assertEqual(t.r.sha(self.image),t.SHA)

    def test_joint_guards(self):
        with self.assertRaisesRegex(ValueError,'joined profile pair'):
            t.first._images(self.base,self.image,True,t.r.sha(self.base),'bad')
        with self.assertRaisesRegex(ValueError,'joined profile edit'):
            t.first._images(self.base,self.base,True,t.r.sha(self.base),t.r.sha(self.base))

    def test_point_tables(self):
        hp,tech=t.starting_ranges(self.base)
        self.assertEqual((len(hp),len(tech)),(32,18))
        for start,values,render in ((0x5cf200,hp,lambda n:t.first.wp.hp.tiles(self.base,n)),
                                    (0x5cf400,tech,lambda n:t.first.wp.tiles(self.base,(n,n))),
                                    (0x5cf440,(0,5),lambda n:t.first.wp.tiles(self.base,(n,n))[64:192])):
            for v in values:
                ptr=0x5c0000+struct.unpack_from('<H',self.image,start+2*v)[0]
                want=render(v)
                self.assertEqual(self.image[ptr:ptr+len(want)],want)

    @unittest.skipUnless((t.ROOT/'phase-trial-1.json').exists(),'Requires aligned profile recordings')
    def test_recordings(self):
        report=t.verify(t.ROOT,self.base,self.image)
        self.assertEqual([v[2] for v in report['values']],[[232,253]]*12)
        self.assertEqual((report['shots'],report['snapshots']),(64,46))
        self.assertEqual(len(report['routes']),34)
        self.assertEqual({row[0] for row in report['routes']},set(t.first.ROUTES[:8]))
        self.assertEqual([v for hero,_,_,v in report['routes'] if hero=='Julian'],
                         [176,180,179,183,176,180,182,175,176,178,182,176,181])
