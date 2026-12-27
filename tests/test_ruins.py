import unittest
from tools import acorn as b

u,t=b.u,b.tests


class Ruins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_staged_scenes(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels','menus')],
                         [25,58,9,6,60,55,64840,11])
        samples=proof['samples']
        self.assertEqual(len(samples),22)
        self.assertEqual(samples['kat']['requests'],['0ED'])
        self.assertEqual(samples['lost']['choices'],[])
        self.assertEqual(samples['ship']['choices'],['0 2'])
        self.assertEqual(samples['wreck']['choices'],['1 2'])
        self.assertEqual(samples['stone']['changes'],[(0xf4fa,0,4)])

    def test_overlapping_targets(self):
        a,z=t.residents_check.bounds(self.cart,0x8c)
        for index in (6,11,13):
            with self.subTest(offset=index):
                data=bytearray(self.cart)
                data[a+index]-=1
                with self.assertRaisesRegex(ValueError,'Katarina destination|Reunion greeting'):
                    t.ship(data,a,z)

    def test_source_and_names(self):
        rows=u.groups(self.before)
        self.assertEqual(rows[0x84][0][5]['en'],'Sis!')
        self.assertEqual(rows[0x87][0][7]['en'],'Lady @!')
        self.assertEqual(rows[0x8c][0][-2]['en'],"We've got to get going.")
        self.assertIn('I was here',rows[0x8c][0][3]['en'])

    def test_gallery(self):
        self.assertEqual(len(list(b.comparisons())),29)
        for key,_,left,right in b.comparisons():
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
