import unittest
from tools import honeydew as b

u=b.u


class FourthGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_branches_and_bags(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=b.tests.verify(self.cart)
        self.assertEqual([proof[k] for k in ('records','versions','events','pages','screens','pixels')],
                         [24,25,10,28,48,38695])
        self.assertEqual(len(proof['samples']),18)
        self.assertEqual(proof['captured_records'],proof['versions'])
        self.assertEqual(proof['samples']['leave']['beats'],['64','32','32','64'])
        self.assertEqual(proof['samples']['destiny']['beats'],['64'])
        self.assertEqual(proof['samples']['tyrese']['requests'],['751'])

    def test_wrong_address(self):
        event=0x757
        group=u.groups(self.before)[event]
        start,end=b.tests.residents_check.bounds(self.cart,event)
        data=bytearray(self.cart)
        data[data.index(u.h('3335cc4e02'),start,end)+1]=0x36
        with self.assertRaisesRegex(ValueError,'Gate address'):
            b.tests.branches(data,event,group)

    def test_report(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),36)
        for key,_,left,right in pairs:
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
