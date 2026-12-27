import unittest
from tools import marula as b

u,t=b.u,b.tests


class Wonders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_scenes(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels','menus')],
                         [24,32,12,2,34,39,33396,9])
        samples=proof['samples']
        self.assertEqual(len(samples),20)
        self.assertEqual(samples['exact']['wallet'],[10,0])
        self.assertEqual(samples['paid']['wallet'],[5,5])
        self.assertEqual(samples['short']['requests'],['8F5'])
        self.assertEqual(samples['buy']['changes'],[(0xf4c0,0,15)])
        self.assertEqual(samples['figurine']['changes'],[(0xf4b8,4,5)])
        self.assertEqual(samples['full']['changes'],[])

    def test_item_skip(self):
        a,z=t.residents_check.bounds(self.cart,0x686)
        data=bytearray(self.cart)
        data[a+15]-=1
        with self.assertRaisesRegex(ValueError,'Figurine branch'):
            t.grant(data,a,z)

    def test_second_charge_rejected(self):
        log=t.trace(self.cart,u.folder(self.cart,'paid'))
        j=max(i for i,(_,tag,_)in enumerate(log)if tag=='account')
        f,tag,raw=log[j]
        log=list(log)
        log[j]=(f,tag,'00'+raw[2:])
        with self.assertRaisesRegex(ValueError,'Wallet or inventory'):
            t.account(log,'paid')

    def test_gallery(self):
        self.assertEqual(len(list(b.comparisons())),27)
        for key,_,left,right in b.comparisons():
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
