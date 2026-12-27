import unittest
from tools import oak as b

u,t=b.u,b.tests


class Palace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_dialogue_and_choices(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels','menus')],
                         [52,55,13,2,72,151,206302,9])
        samples=proof['samples']
        self.assertEqual(len(samples),24)
        self.assertEqual(samples['fate']['changes'],[])
        self.assertEqual(samples['escape']['changes'],[(0xf4c8,1,8),(0xf4c9,96,128)])
        self.assertEqual(samples['julian']['requests'],['43A','43C','431'])
        self.assertEqual(samples['walk']['changes'],[(0xf4b9,16,48)])
        self.assertEqual(samples['full']['choices'],[])
        self.assertEqual(samples['hair']['changes'],[(0xf4b9,0,48)])
        self.assertEqual(samples['short']['changes'],[(0xf4b9,0,16)])

    def test_shared_name(self):
        a,z=t.residents_check.bounds(self.cart,0x431)
        data=bytearray(self.cart)
        data[a+15]-=1
        with self.assertRaisesRegex(ValueError,'Thanks branch'):
            t.shared(data,a,z)

    def test_decline_branch(self):
        a,z=t.residents_check.bounds(self.cart,0x432)
        data=bytearray(self.cart)
        data[data.index(u.h('272a2a2f4e'),a,z)+5]-=1
        with self.assertRaisesRegex(ValueError,'Palace skip'):
            t.directory(data)

    def test_duke_pause(self):
        rows=u.groups(self.before)[0x424][0]
        duke=next(row for row in rows if row['number']==51304)
        self.assertEqual((len(duke['pages']),duke['post']),(2,b'\x2c'))
        self.assertIn((51304,16,15,2),t.screens('duke')['page9'])

    def test_report(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),72)
        for key,_,left,right in pairs:
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
