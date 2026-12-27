import unittest
from tools import fig as b,residents_check
u=b.u


class Fig(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=u.trial()
        cls.before=u.base.read()

    def test_review(self):
        self.assertEqual(u.r.sha(self.cart),b.SHA)
        _,_,pairs,_,data=b.review(self.cart)
        self.assertEqual(len(pairs),30)
        for title,a,z in pairs:
            self.assertTrue(a.is_file() and z.is_file(),title)
        self.assertEqual((data['scripts'],data['versions'],data['pixels'],data['probes']),(11,64,22393,14062))
        self.assertEqual(len(set(sum(b.LINES.values(),()))),12)

    def test_titles(self):
        self.assertEqual(len(u.pairs()),255)
        self.assertEqual(u.substitute('%!',0x10),'An Evil Eye!')
        self.assertEqual(u.substitute('Nice, #!',0xc2),'Nice, Shoes!')
        self.assertEqual(u.substitute('@!',0x56),'Dragon Scale Shield!')
        for i,rows in u.source(self.before).items():
            for _,text in rows:
                lines=u.wrap(text)
                self.assertEqual(' '.join(lines),text)
                for value in (range(255) if i in u.ITEMS else (0,9,10,255,256,9999,10240,65535)):
                    for line in lines:
                        self.assertLessEqual(u.batch.width(u.substitute(line,value)),128 if i==0xb4e else 208)

    def test_native_branches(self):
        for i,pre in u.START.items():
            a,b=residents_check.bounds(self.cart,i)
            self.assertEqual(self.cart[a:b].replace(u.h('4f1d28'),u.h('4d28'))[:len(pre)],pre)
            self.assertTrue(self.cart[a:b].endswith(u.TAIL.get(i,b'')))
        self.assertEqual(self.cart[0x75f625:0x75f6d0],self.before[0x75f625:0x75f6d0])

    def test_wrong_title_reader(self):
        bad=bytearray(self.cart)
        bad[0x499000]^=1
        with self.assertRaisesRegex(ValueError,'Title pointer'):
            b.hoard_check.inventory(bad)

    def test_no_second_install(self):
        with self.assertRaisesRegex(ValueError,'Treasure parent'):
            u.changes(self.cart)
