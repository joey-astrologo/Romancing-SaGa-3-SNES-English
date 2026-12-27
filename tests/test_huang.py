import unittest
from tools import bramble as b

u=b.u


class Huang(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_gate_and_rooftop(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=b.tests.verify(self.cart)
        self.assertEqual([proof[k] for k in ('records','events','pages','screens','pixels')],[11,8,14,37,29767])
        checks=proof['samples']
        self.assertEqual(len(checks),15)
        self.assertEqual([checks[k]['removed'] for k in b.tests.FULL[:5]],['0101','0303','0404','0606','0707'])
        self.assertEqual(checks['entry']['after'],'6 0000 0808 1818 2212 2910 0908')
        self.assertEqual(checks['room']['after'],'6 0000 0101 0303 0404 0606 0908')

    def test_reader_caller(self):
        changes=u.changes(self.before)
        shifted=[(a,old,new[:-2]+u.h('a508') if a==0x410000+0xa1a*5 else new) for a,old,new in changes]
        with self.assertRaisesRegex(ValueError,'caller bounds'):
            u.reader(self.before,shifted)

    def test_report(self):
        for key,_,left,right in b.comparisons():
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
