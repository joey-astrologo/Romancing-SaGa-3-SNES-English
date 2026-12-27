import unittest
from tools import locust as b

u,t=b.u,b.tests


class Khalid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=u.base.read()
        cls.cart=u.trial()

    def test_opening_and_rumor(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        proof=t.verify(self.cart)
        self.assertEqual([proof[k] for k in ('records','segments','events','pages','screens','pixels')],
                         [34,35,2,49,152,172770])
        self.assertEqual(proof['routes']['edited']['closing'],[138]*4)
        self.assertEqual(proof['routes']['wide']['closing'],[38]*4)
        self.assertEqual(proof['samples']['again']['requests'],['760'])
        self.assertEqual(proof['samples']['long']['changes'],[(0xf477,0,32)])

    def test_pages(self):
        memory,tail=u.memory(self.before)
        self.assertEqual(tuple(row['line']for row in memory),u.m.LINES)
        self.assertEqual(sum(len(row['pages'])for row in memory if row['post']==b'\x2c'),27)
        self.assertEqual(sum(len(row['pages'])for row in memory[-3:]),4)
        self.assertEqual(tail,u.h('2b081e53174b2b08110432084a'))
        self.assertEqual([r['line'] for r in memory if '@' in r['en']],[59445])
        self.assertEqual([r['line'] for r in u.rumor(self.before)[0] if '@' in r['en']],[46762,46775])
        self.assertEqual(self.cart[u.m.OLD:u.m.LIMIT],self.before[u.m.OLD:u.m.LIMIT])

    def test_report(self):
        pairs=list(b.comparisons())
        self.assertEqual(len(pairs),53)
        for key,_,left,right in pairs:
            self.assertTrue((u.folder(self.before,key)/(left+'.png')).is_file(),(key,left))
            self.assertTrue((u.folder(self.cart,key)/(right+'.png')).is_file(),(key,right))
