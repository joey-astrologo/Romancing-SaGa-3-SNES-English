import unittest
from tools import goldenrod as b

u=b.u


class Contracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_transactions(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=b.tests.verify(self.cart)
        self.assertEqual([data[k] for k in ('records','events','options','pages','screens','pixels')],
                         [31,14,6,37,63,86175])
        self.assertEqual(len(data['samples']),20)
        self.assertEqual(data['balances']['stanleyvictory']['final'],(3500,0))
        self.assertEqual(data['balances']['farosdefeat']['final'],(1500,0))

    def test_comparisons(self):
        for k,_,a,z in b.comparisons():
            self.assertTrue((u.folder(self.before,k)/(a+'.png')).is_file(),(k,a))
            self.assertTrue((u.folder(self.cart,k)/(z+'.png')).is_file(),(k,z))

    def test_bad_marker(self):
        bad=bytearray(self.cart)
        a,_=b.tests.field_samples.residents_check.bounds(bad,0x88d)
        bad[a]=0x2c
        with self.assertRaises(ValueError):
            b.tests.verify(bytes(bad))
