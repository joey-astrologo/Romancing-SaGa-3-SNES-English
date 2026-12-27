import unittest
from tools import ageratum as a,teak_suffix


class Firms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=a.firms.trial()

    def test_cartridge(self):
        self.assertEqual(a.r.sha(self.cart),a.SHA)
        self.assertEqual(self.cart[0x3d3e40:0x3d495a],a.r.rom_bytes()[0x3d3e40:0x3d495a])
        self.assertEqual(self.cart[0x3d7800:0x3d9800],a.base.read()[0x3d7800:0x3d9800])
        for name in teak_suffix.LABELS:
            self.assertLessEqual(a.firms.batch.width('WWWWWWWW '+name),160)

    def test_source_groups(self):
        names,towns,labels=a.tests.directory(self.cart)
        self.assertEqual((len(names),len(towns),len(labels)),(203,26,120))
        self.assertEqual(names[89][1],'Pidona Fisheries')
        self.assertEqual(towns[0][1],'Pidona')
        self.assertEqual(labels[376][1],'A local and trustworthy company.')
        self.assertEqual(sum(s.startswith('Steam company')for _,_,s in names.values()),159)
        self.assertEqual(sum(s=='Numbered slot'for _,_,s in names.values()),32)

    def test_assisted(self):
        self.assertEqual(a.tests.verify(self.cart),
                         dict(grid=203,towns=26,messages=120,unresolved=380,normal=9,wide=9))

    def test_damage(self):
        for i in (0x3d431e,0x6c1802,0x6c6240,0x6c2d01,0x3d7802):
            bad=bytearray(self.cart)
            bad[i]^=1
            with self.assertRaises(ValueError):
                a.tests.directory(bytes(bad))

    def test_changed_bid(self):
        left,right=[a.r.read_trace(a.firms.ROOT/h[:8]/'normal')for h in (a.base.SHA,a.SHA)]
        bad=[(i,k,v.replace('00083076','00092532'))for i,k,v in right]
        with self.assertRaisesRegex(ValueError,'trade state'):
            a.tests.compare(left,bad,False)

    def test_protected_gap(self):
        with self.assertRaisesRegex(ValueError,'Unsafe business'):
            list(a.firms.guarded(a.base.read(),{0x2210:b'x'}))
