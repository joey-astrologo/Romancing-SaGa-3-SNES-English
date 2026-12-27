import unittest
from tools import walnut as b

u,t=b.u,b.tests


class Paul(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_hideout(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k]for k in ('records','versions','scripts','gates','pages','screens','pixels')],
                         [15,41,6,5,48,58,78167])
        samples=proof['samples']
        self.assertEqual(len(samples),14)
        self.assertEqual(samples['rescue']['requests'],['042','B4D'])
        self.assertEqual(samples['full']['requests'],['042','043'])
        self.assertEqual(samples['secret']['requests'],['048','A4B'])
        self.assertEqual(samples['stranger']['requests'],['A4B'])
        self.assertEqual(samples['quiet']['changes'],[])

    def test_size_guard(self):
        a,z=t.residents_check.bounds(self.cart,0x41)
        pc=self.cart.index(u.PARTY,a,z)+len(u.PARTY)
        for offset in (1,self.cart[pc+1]+1):
            data=bytearray(self.cart)
            data[pc+offset]-=1
            with self.assertRaisesRegex(ValueError,'Bad .* skip'):
                t.party(data,a,z)

    def test_rescue_guard(self):
        a,z=t.residents_check.bounds(self.cart,0x41)
        data=bytearray(self.cart)
        data[data.index(u.h('333fac0042'),a,z)+1]=0x3e
        with self.assertRaisesRegex(ValueError,'Changed rescue conditions'):
            t.directory(data)

    def test_speakers(self):
        lines,_=t.directory(self.cart)
        self.assertNotEqual(lines[73757,3]['en'],lines[73802,3]['en'])
        for j in range(4,8):
            self.assertEqual(lines[73757,j]['en'],lines[73802,j]['en'])
        self.assertEqual(lines[37940,0]['roles'],range(4))

    def test_report(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),35)
        for key,_,left,right in pairs:
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
