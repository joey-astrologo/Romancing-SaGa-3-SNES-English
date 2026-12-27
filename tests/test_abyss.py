import unittest
from tools import thistle as b

u=b.u


class Abyss(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_reunion(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=b.tests.verify(self.cart)
        self.assertEqual([proof[k] for k in ('records','versions','scripts','gates','pages','screens','pixels')],
                         [23,50,2,5,62,94,125870])
        self.assertEqual(len(proof['samples']),5)
        self.assertEqual(proof['captured_records'],34)
        self.assertIn('A39',proof['samples']['solo']['requests'])
        self.assertIn('A3B',proof['samples']['monika']['requests'])
        self.assertEqual(proof['samples']['sarah']['requests'][0],'A22')

    def test_voice_routes(self):
        groups=u.groups(self.before)
        for n in (37514,37551):
            rows,_=groups[u.HELPERS[n]]
            self.assertEqual([r['line']for r in rows],[(n,k)for k in (0,1,2,3,5,6,7)])
        event=u.HELPERS[44256]
        start,end=b.tests.residents_check.bounds(self.cart,event)
        data=bytearray(self.cart)
        data[data.index(u.h('33a9114e02'),start,end)+2]=1
        with self.assertRaisesRegex(ValueError,'Overlapping voice'):
            u.voices.check_gates(data,start,groups[event])

    def test_report(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),43)
        for key,_,left,right in pairs:
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
