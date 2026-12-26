import unittest
from tools import zweig_streets_check as v


class ZweigStreets(unittest.TestCase):
    def test_walk(self):
        self.assertEqual(v.verify(),dict(pairs=9,frames=38657,panels=15,marks=133))
        self.assertEqual(v.gallery(),(v.ROOT/'index.html').read_text())

    def test_manual_breaks(self):
        for key in v.u.ALL:
            a,b=[v.u.inputs(key,x)[0]for x in (False,True)]
            self.assertEqual(len(a),len(b))
            self.assertEqual([i for i,(x,y)in enumerate(zip(a,b))if x!=y],
                             [28734,28735,28736,28924,28925,28926]if key=='village'else[])

    def test_grant(self):
        t=v.t
        cart=t.parent.read()
        info=t.event(cart)
        trial=t.build(cart)
        at=info['paths'][0x5a1][-4]
        self.assertEqual(trial[at-3:at],t.h('351582'))
        with self.assertRaises(ValueError):
            t.event(trial)
        with self.assertRaises(ValueError):
            v.verify(image=cart)
