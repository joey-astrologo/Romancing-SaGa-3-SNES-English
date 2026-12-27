import unittest
from tools import apricot as b,residents_check


class Apricot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.cart=b.scene.trial()

    def test_review(self):
        self.assertEqual(b.r.sha(self.cart),b.SHA)
        _,_,pairs,_,proof=b.review(self.cart)
        self.assertEqual(len(pairs),43)
        for title,a,z in pairs:
            self.assertTrue(a.is_file() and z.is_file(),title)
        for k,expected in [('palace',[19,1,24,75,74160]),('other',[12,3,14,23,30680])]:
            self.assertEqual([proof[k][x] for x in ('records','scripts','pages','screens','pixels')],expected)
        self.assertEqual(proof['other']['samples']['cap']['requests'],['123'])
        self.assertEqual(proof['other']['samples']['grail']['requests'],['4E8'])

    def test_disguise(self):
        for start,_,_ in b.scene.SPANS.values():
            bad=bytearray(self.cart)
            bad[b.scene.ORIGIN+start+3]-=1
            with self.assertRaisesRegex(ValueError,'call or skip'):
                b.impostor_check.boundary(self.before,bad)

    def test_live_names(self):
        rows=[row for group,_ in b.scene.groups(self.before).values()for row in group]
        self.assertEqual([r['number'] for r in rows for p in r['pages']for s in p if '@' in s],[71829,71913])

    def test_grail_destination(self):
        a,z=residents_check.bounds(self.cart,0x4e6)
        start=self.cart.index(bytes.fromhex('04e84e020123'),a,z)
        for n in range(6):
            bad=bytearray(self.cart)
            bad[start+n]^=1
            with self.assertRaisesRegex(ValueError,'Grail destinations'):
                b.frostfall_check.grant(bad,a,z)

    def test_extra_grail(self):
        bag=bytearray(336)
        bag[16:18]=bytes([79,99])
        before=bag.hex()
        b.frostfall_check.inventory('cap',[before,before])
        bag[17]+=1
        with self.assertRaisesRegex(ValueError,'Changed Grail'):
            b.frostfall_check.inventory('cap',[before,bag.hex()])
