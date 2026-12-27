import unittest
from tools import catmint as b, residents_check

u,t = b.u,b.tests


class TownChoices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = u.groups(b.base.read())
        cls.cart = u.trial()

    def test_cart_and_samples(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof = t.verify(self.cart,self.groups)
        self.assertEqual(set(proof.pop('samples')),set(b.LABELS))
        self.assertEqual(proof,dict(records=145,events=73,pages=170,options=67,size=11062,
                                   blocks=2092,free73=12144,pixels=66416,captured_records=57,screens=56))

    def test_damaged_control(self):
        _,end = residents_check.bounds(self.cart,0x420)
        broken = bytearray(self.cart)
        broken[end-1] ^= 1
        with self.assertRaisesRegex(ValueError,'Wrong field control'):
            t.directory(bytes(broken),self.groups)

    def test_fixed_names_only(self):
        self.assertEqual(u.resolve('[*NPCname $82] in [*place $01]'),'Nina in Faros')
        with self.assertRaises(KeyError):
            u.resolve('[*NPCname $00]')
        with self.assertRaises(ValueError):
            u.resolve('[*party $00]')

    def test_shared_reply_and_options(self):
        self.assertEqual(len(self.groups[2][0][0]['pages']),2)
        self.assertEqual(len(t.MENUS),13)
        self.assertEqual((t.MENUS['east'],t.MENUS['restricted']),(3,2))
        self.assertEqual((t.MENUS['pub'],t.MENUS['early']),(3,2))
        for rows,_ in self.groups.values():
            for row in rows:
                for page in row['pages']:
                    for line in page:
                        self.assertLessEqual(u.batch.width(line),16*(row['width']-1))
