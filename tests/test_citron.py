import unittest
from tools import citron as b,residents_check
u=b.u


class Citron(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=u.trial()
        cls.before=u.base.read()

    def test_evidence(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        _,_,pairs,_,data=b.review(self.cart)
        self.assertEqual(len(pairs),22)
        for label,a,z in pairs:
            self.assertTrue(a.is_file() and z.is_file(),label)
        self.assertEqual((data['records'],data['screens'],data['panels'],data['pixels'],data['probes']),
                         (16,25,13,57701,18117))

    def test_actors(self):
        self.assertEqual(u.speakers(self.cart),{(1,19):3,(0xae,60):20})
        bad=bytearray(self.cart)
        bad[0x389bbf+17]=0
        with self.assertRaisesRegex(ValueError,'speaker location'):
            u.speakers(bad)

    def test_window_and_destinations(self):
        a,b=residents_check.bounds(self.cart,1)
        self.assertEqual(self.cart[a:a+15],u.h('4f1d3386664e054f16064e034f1607'))
        for i in range(2,8):
            lo,hi=residents_check.bounds(self.cart,i)
            self.assertEqual(self.cart[lo:hi],self.before[lo:hi])
        self.assertEqual(self.cart[0x75f625:0x75f6b7],self.before[0x75f625:0x75f6b7])

    def test_status_guard(self):
        bad=bytearray(self.cart)
        a,z=residents_check.bounds(bad,0xb21)
        bad[a+2]=1
        with self.assertRaisesRegex(ValueError,'Citron script'):
            b.tests.check_directory(self.before,bad)

    def test_no_reinstall(self):
        with self.assertRaisesRegex(ValueError,'Expected Fig'):
            u.changes(self.cart)
