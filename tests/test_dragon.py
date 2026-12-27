import unittest
from tools import jacaranda as b

u=b.u


class Dragon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_outcomes(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=b.tests.verify(self.cart)
        self.assertEqual([data[k] for k in ('records','events','options','pages','screens','pixels')],
                         [22,4,2,28,66,80059])
        self.assertEqual(len(data['samples']),9)
        self.assertEqual(data['samples']['join']['changes'],[(0xf486,0,10),(0xf4d3,0,2)])
        self.assertEqual(data['samples']['long']['changes'],[])

    def test_comparisons(self):
        for k,_,a,z in b.comparisons():
            self.assertTrue((u.folder(self.before,k)/(a+'.png')).is_file(),(k,a))
            self.assertTrue((u.folder(self.cart,k)/(z+'.png')).is_file(),(k,z))

    def test_full_rows(self):
        groups=u.groups(self.before)
        row=groups[0x6e7][0][-1]
        self.assertEqual(row['line'],39513)
        self.assertEqual([u.batch.width(t) for t in row['pages'][0]],[132,142,48])
        row['auto_wrap']=False
        with self.assertRaisesRegex(ValueError,'Ink 39513'):
            b.tests.town.directory(self.cart,groups,bank=u.BANK)
