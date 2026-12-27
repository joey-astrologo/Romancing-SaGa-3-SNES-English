import unittest
from tools import peach as b

u=b.u


class East(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_quest(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=b.tests.verify(self.cart)
        self.assertEqual([proof[k] for k in ('records','versions','events','pages','screens','pixels')],
                         [49,70,14,108,103,127113])
        self.assertEqual(len(proof['samples']),14)
        self.assertEqual(proof['voices'],24)
        self.assertIn((0xf4a5,255,1),proof['samples']['research']['changes'])
        self.assertIn((0xf4a5,1,255),proof['samples']['xuan']['changes'])

    def test_report(self):
        for key,_,left,right in b.comparisons():
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))

    def test_voice_collision(self):
        data=bytearray(self.cart)
        i=0xd1
        group=u.groups(self.before)[i]
        start,end=b.tests.residents_check.bounds(data,i)
        pos=data.index(u.h('33a9114e02'),start,end)
        data[pos+2]=1
        with self.assertRaisesRegex(ValueError,'Overlapping voice ranges'):
            u.voices.check_gates(data,start,group)
