import unittest
from tools import hyacinth_check as h


class Hyacinth(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(h.verify(),dict(pairs=6,frames=44307,panels=7,marks=65,grant=41460))
        self.assertEqual(h.gallery(),(h.ROOT/'index.html').read_text())

    def test_grant(self):
        m=h.m
        profile=m.event(m.parent.read())
        body=dict(profile['edits'])[m.FIRST]
        place=profile['waits'][0x626][0]-m.FIRST
        self.assertEqual(body[place-12:place+3],m.h('4e0150')*3+m.h('350c812c4f40'))
        self.assertEqual(body.count(m.h('350c81')),1)
        self.assertEqual(max(m.f.batch.width(line)for p in m.PAGES[79006]for line in p),125)

    def test_collision(self):
        cart=h.m.parent.read()
        with self.assertRaises(ValueError):
            h.verify(image=cart)
        with self.assertRaises(ValueError):
            h.m.event(h.m.build(cart))

    def test_extra_press(self):
        for key in h.u.CASES:
            a,b=[h.u.inputs(key,en)[1]for en in (False,True)]
            self.assertEqual([i for i,(x,y)in enumerate(zip(a,b))if x!=y],
                             [41596,41597,41598]if key in ('known','trade')else[])
