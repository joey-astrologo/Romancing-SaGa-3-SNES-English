import unittest
from tools import bellflower as b, cartridge_audit

u,t = b.u,b.tests


class Residents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent = b.base.read()
        cls.rows = u.source(cls.parent)
        cls.cart = u.trial()

    def test_cartridge(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        self.assertEqual(t.directory(self.cart,self.rows),
                         dict(records=86,pages=118,bytes=11022,blocks=2267,free73=23568))

    def test_windows_and_words(self):
        for i,row in self.rows.items():
            with self.subTest(event=i):
                self.assertEqual(' '.join(row['en'].replace('⏸',' ').split()),
                                 ' '.join(line for page in row['pages'] for line in page))
                self.assertGreaterEqual(len(row['pages'])-1+row['wait'],row['native'])
                for page in row['pages']:
                    self.assertTrue(0<len(page)<=row['height'])
                    for line in page:
                        self.assertLessEqual(u.batch.width(line),16*(row['width']-1))
        self.assertEqual(len(self.rows[0xa1]['pages']),2)
        self.assertTrue(self.rows[0x5c6]['wait'])
        self.assertEqual(self.rows[0x661]['ja'],self.rows[0x662]['ja'])
        self.assertNotEqual(self.rows[0x661]['en'],self.rows[0x662]['en'])

    def test_manual_breaks(self):
        self.assertEqual(u.pages('First.⏸ Second.⏸',9,3),(('First.',),('Second.',)))
        for bad in ('','W'*32,'Hi☀'):
            with self.assertRaises(ValueError):
                u.pages(bad,9,3)

    def test_paired_samples(self):
        results = [t.compare(self.cart,i,self.rows[t.TARGETS.get(i,i)]) for i in u.CASES]
        self.assertEqual(len(results),11)
        self.assertEqual(sum(row['pages'] for row in results),21)
        self.assertEqual(sum(row['pixels'] for row in results),33057)

    def test_overlap(self):
        pool = cartridge_audit.pool
        span = (0x737ff8,0x738008,[0x737fff])
        with self.assertRaisesRegex(ValueError,'Overlapping'):
            pool.map_many(pool.build(pool.b.read()),[span,span])

    def test_bad_flag(self):
        broken = bytearray(self.cart)
        _,end = t.bounds(self.cart,0x4d)
        broken[end-1]^=1
        with self.assertRaisesRegex(ValueError,'Control 04D'):
            t.directory(bytes(broken),self.rows)
