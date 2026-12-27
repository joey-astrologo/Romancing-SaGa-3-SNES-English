import unittest
from tools import moses as u,moses_check as tests,mullein as b,residents_check


class Moses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=b.base.read()
        cls.groups=u.storage(cls.before)
        cls.cart=u.trial()

    def test_choices_and_screens(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        data=tests.verify(self.cart,self.groups)
        samples=data.pop('samples')
        self.assertEqual(len(samples),26)
        self.assertEqual([samples[k]['wallet'] for k in ('northYes','southYes','northPay','southPay')],
                         [2100,2100,5100,6100])
        self.assertEqual(data,dict(records=98,events=28,pages=124,options=10,size=10470,blocks=1902,
                         free4F=1464,free75=5904,pixels=116996,captured_records=59,screens=97,menus=13))
        self.assertEqual(len(set(sum(u.LINES.values(),()))),58)
        self.assertEqual(len(u.LINES),22)
        shots=tests.pictures()
        for k,_,old,new in b.comparisons():
            self.assertIn((k,new),shots)
            self.assertTrue((u.folder(self.before,k)/(old+'.png')).is_file(),(k,old))

    def test_past_and_present(self):
        c=bytearray(self.cart)
        a,b=residents_check.bounds(c,0x665)
        tests.tense(c,a,b)
        index=c.index(u.h('3398bf'),a,b)
        c[index+2]=10
        with self.assertRaisesRegex(ValueError,'Rumor gate'):
            tests.tense(c,a,b)

    def test_shared_question(self):
        for i in u.QUESTIONS:
            self.assertEqual(u.town.compile_group(self.groups[i]).data.count(u.h('07a0')),1)
        self.assertEqual(self.groups[0x7a0][1],u.h('07a1'))
        c=bytearray(self.cart)
        a,b=residents_check.bounds(c,0x7a1)
        c[a+2]=0
        with self.assertRaisesRegex(ValueError,'Wrong voice order'):
            u.voices.check_gates(c,a,self.groups[0x7a1],roles=range(4,8))
