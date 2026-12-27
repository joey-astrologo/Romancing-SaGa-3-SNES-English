import unittest
from tools import mulberry as b

u,t=b.u,b.tests


class Nina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_dialogue(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels')],
                         [19,59,4,8,64,234,455909])
        self.assertEqual(proof['versions'],proof['captured_versions'])
        cases=proof['samples']
        self.assertEqual(len(cases),24)
        self.assertEqual(cases['paul7']['changes'],[(0xf4c1,32,48)])
        self.assertEqual(cases['flee']['requests'],['01B','01C','01D'])
        self.assertEqual(cases['saved']['requests'],['01B'])
        self.assertEqual(cases['julian']['requests'],['01B','A47','A49'])
        for delayed,normal in zip(cases['hold']['finish'],cases['katarina']['finish']):
            self.assertEqual(delayed-normal,120)

    def test_retreat_branch(self):
        data=bytearray(self.cart)
        start,_=t.residents_check.bounds(data,0x19)
        data[start+2+len(u.h(t.BATTLE))+4]+=1
        with self.assertRaisesRegex(ValueError,'Changed battle or victory'):
            t.directory(data)

    def test_names_and_timing(self):
        lines,_=t.directory(self.cart)
        self.assertEqual(lines[43087]['pages'][0][0],'@, thank you for coming.')
        self.assertEqual(lines[42765,6]['pages'][0]+lines[42800,6]['pages'][0],
                         ('Nina... This should','never have happened.',"This shouldn't have happened.",
                          "You didn't need to die for me."))
        self.assertEqual(lines[37897,4]['roles'],range(4,8))

    def test_report(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),43)
        for key,_,left,right in pairs:
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
