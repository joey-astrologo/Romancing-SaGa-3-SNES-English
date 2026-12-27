import unittest
from tools import pecan as b

u,t=b.u,b.tests


class Court(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_staged_scenes(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels')],
                         [11,13,9,2,17,22,16439])
        self.assertEqual(len(proof['samples']),13)
        self.assertEqual(proof['samples']['nora']['changes'],[(0xf48e,16,19),(0xf4ca,1,17)])

    def test_guard_skip(self):
        a,z=t.residents_check.bounds(self.cart,0x458)
        data=bytearray(self.cart)
        data[data.index(u.h('33a9034e024e'),a,z)+6]-=1
        with self.assertRaisesRegex(ValueError,'speech skip'):
            t.directory(data)

    def test_live_name_and_timers(self):
        groups=u.groups(self.before)
        self.assertEqual(groups[0x421][0][0]['pages'][0],('@...',))
        self.assertEqual(groups[0x50a][1][:2],u.h('2b70'))
        self.assertEqual(groups[0x50a][1][-8:-6],u.h('2b20'))

    def test_report(self):
        self.assertEqual(len(list(b.comparisons())),17)
        for key,_,left,right in b.comparisons():
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
