import unittest
from tools import wintergreen as b

u,t=b.u,b.tests


class Johannes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_leaders_and_anna(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k] for k in ('records','versions','events','gates','pages','screens','pixels')],
                         [14,29,5,3,32,99,172675])
        self.assertEqual(proof['captured_versions'],proof['versions'])
        cases=proof['samples']
        self.assertEqual(len(cases),11)
        self.assertEqual([k for k,s in cases.items() if s.get('target')=='boy'],['sarah'])
        self.assertEqual(cases['forecast']['choices'],['4 6'])
        self.assertEqual(cases['sister']['requests'],['985','989','98B'])
        self.assertEqual(cases['about']['changes'],[(0xf4c7,0,16)])

    def test_rescue_skip(self):
        start,end=t.residents_check.bounds(self.cart,0x75f)
        data=bytearray(self.cart)
        data[start+6]-=1
        with self.assertRaisesRegex(ValueError,'Rescue return'):
            t.rescue(data,start,end)

    def test_sarah_source(self):
        lines,_=t.directory(self.cart)
        for n in u.VOICED:
            for key in ('ja','en'):
                self.assertEqual(lines[n,4][key],lines[n,5][key])
        self.assertIn('the boy',lines[35842]['en'])
        self.assertIn('Sarah',lines[35837]['en'])

    def test_report(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),31)
        for key,_,left,right in pairs:
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
